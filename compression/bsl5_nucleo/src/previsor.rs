//! Previsor em duas metades por byte. Os 15 nós de decisão de meio byte ocupam 15 bytes, então
//! dois contextos são lidos, somados e atualizados por registrador, sem acesso espalhado.
//!
//! Unidades: entradas em 1/2048 de logito, pesos em 1/4096, somas em 1/256. As contas inteiras
//! têm uma versão AVX2 e uma simples, com os mesmos resultados. As de ponto flutuante são só
//! soma, produto e divisão IEEE na ordem escrita.

use crate::contexto::{dominio, forca, mix, Fonte, ERROS, FORCAS, LEITURAS, VEZES};
use crate::numeros::{aperta, estica, CHEIO};
use crate::programa::{Programa, Res, MAX_CTX, MAX_SEL, QUEDA};
#[cfg(target_arch = "x86_64")]
use core::arch::x86_64::*;

/// Dezesseis inteiros de 16 bits: um por nó. O nó n fica na posição n - 1 e a última sobra.
#[repr(C, align(32))]
#[derive(Clone, Copy)]
struct Linha([i16; 16]);
const VAZIA: Linha = Linha([0; 16]);

/// Uma linha de cache: quatro baldes de 15 nós e, no fim, a chave de cada um. O nó guarda quantos
/// uns viu no meio byte baixo e quantos zeros no alto, em níveis.
#[repr(C, align(64))]
#[derive(Clone, Copy)]
struct Quatro([u8; 64]);

/// Memória zerada pelo sistema: páginas nunca usadas não custam tempo. n é maior que zero.
fn zerados(n: usize) -> Res<Vec<Quatro>> {
    let forma = std::alloc::Layout::array::<Quatro>(n).map_err(|_| "tabela grande demais")?;
    unsafe {
        let p = std::alloc::alloc_zeroed(forma) as *mut Quatro;
        if p.is_null() {
            return Err("sem memória");
        }
        Ok(Vec::from_raw_parts(p, n, n))
    }
}

/// Quantidade máxima de entradas do misturador, já com a folga do arredondamento.
const MAXX: usize = 3 * MAX_CTX + 8;
/// Logito máximo das somas: 12, em 1/256.
const TETO: i16 = 3071;
/// Bytes em que os votos de todos os contextos aprendem. Depois é um contexto por vez.
const AQUECE: usize = 1024;

/// Os 16 níveis valem 0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 24, 32, 48 e 64 observações. O voto
/// inicial de n é ln(1 + n / 0,15), em 1/4096, já calculado para não depender do ln de cada máquina.
const VOTO: [i16; 16] = [0, 8343, 10905, 12470, 13599, 14483, 15210, 16364, 17262, 17999, 19165, 20071, 20813, 21985, 23639, 24814];
/// Máscara do sorteio que decide a subida de cada nível.
const SORTEIO: [u8; 16] = [0, 0, 0, 0, 0, 0, 1, 1, 1, 3, 3, 3, 7, 15, 15, 255];
/// Quanto da evidência contrária sobra quando chega um bit do outro lado, de "tudo" a "quase nada".
/// Cada contexto pode ter a sua: os específicos ganham lembrando, os de ordem baixa esquecendo.
const QUEDAS: [[u8; 16]; 8] = [
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15],
    [0, 1, 2, 3, 4, 5, 6, 7, 7, 8, 9, 10, 11, 12, 13, 14],
    [0, 1, 2, 3, 4, 4, 5, 6, 7, 7, 8, 9, 9, 10, 11, 12],
    [0, 1, 2, 2, 3, 4, 5, 5, 6, 6, 7, 8, 8, 9, 10, 10],
    [0, 1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 7, 8, 8],
    [0, 1, 2, 2, 3, 4, 4, 5, 5, 5, 6, 6, 6, 6, 7, 7],
    [0, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5],
    [0, 0, 1, 1, 1, 2, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3],
];

/// Tabelas de esquecimento de dois contextos vizinhos: nível novo e o mesmo no meio byte alto.
#[repr(C, align(32))]
#[derive(Clone, Copy)]
struct Desce([[u8; 32]; 2]);

/// Moldes por valor de meio byte: onde estão os quatro nós do caminho e o bit de cada um.
#[repr(C, align(32))]
struct Guias {
    espalha: [[u8; 32]; 16],  // quatro valores, um por nível, para os nós do caminho
    recolhe: [[u8; 32]; 16],  // o contrário
    sinal: [[i16; 16]; 16],   // +1 ou -1 conforme o bit
    caminho: [[u8; 16]; 16],  // 255 nos nós do caminho
    uns: [[u8; 16]; 16],      // 255 nos nós do caminho em que o bit é 1
    sobe: [[u8; 16]; 16],     // próximo nível da contagem, por sorteio
}

/// Posição, no registrador, do nó alcançado depois de b bits.
#[inline(always)]
const fn lugar(nib: usize, b: usize) -> usize {
    (1 << b | nib >> (4 - b)) - 1
}

static GUIAS: Guias = {
    let mut g = Guias {
        espalha: [[128; 32]; 16],
        recolhe: [[128; 32]; 16],
        sinal: [[0; 16]; 16],
        caminho: [[0; 16]; 16],
        uns: [[0; 16]; 16],
        sobe: [[0; 16]; 16],
    };
    let mut v = 0;
    while v < 16 {
        let mut b = 0;
        while b < 4 {
            let n = lugar(v, b);
            let y = v >> (3 - b) & 1;
            g.caminho[v][n] = 255;
            g.uns[v][n] = 255 * y as u8;
            g.sinal[v][n] = 2 * y as i16 - 1;
            g.espalha[v][2 * n] = 2 * b as u8;
            g.espalha[v][2 * n + 1] = 2 * b as u8 + 1;
            let destino = if n < 8 { 2 * b } else { 16 + 2 * b };
            g.recolhe[v][destino] = 2 * (n % 8) as u8;
            g.recolhe[v][destino + 1] = 2 * (n % 8) as u8 + 1;
            b += 1;
        }
        let mut q = 0;
        while q < 16 {
            g.sobe[v][q] = if q < 15 && v as u8 & SORTEIO[q] == 0 { q as u8 + 1 } else { q as u8 };
            q += 1;
        }
        v += 1;
    }
    g
};
const NIVEL_DO_NO: [usize; 16] = [0, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 3, 3, 3, 3, 3];

/// Sigmoide em 1/32768 nos logitos inteiros de 0 a 16. Entre eles, reta.
const CURVA: [i32; 17] = [16384, 23955, 28862, 31214, 32179, 32549, 32687, 32738, 32757, 32764, 32767, 32767, 32768, 32768, 32768, 32768, 32768];

/// Voto de cada contagem para dois contextos vizinhos: 16 níveis de uns de cada um, depois de zeros.
#[repr(C, align(64))]
#[derive(Clone, Copy)]
struct Quadro([[i8; 32]; 2]);

/// Acertos de uma confiança em cada um dos quatro bits, com o logito já pronto.
#[derive(Clone, Copy)]
struct Crenca {
    p: [f32; 4],
    n: [f32; 4],
    x: [i16; 4],
}
impl Crenca {
    fn nova(p: f32, n: f32) -> Self {
        Crenca { p: [p; 4], n: [n; 4], x: [em_logito(p) as i16; 4] }
    }
}

/// Probabilidade para logito em 1/2048.
#[inline(always)]
fn em_logito(p: f32) -> i32 {
    let v = estica(p * CHEIO) * 2048.0;
    let v = if v > 32000.0 { 32000.0 } else { v };
    let v = if v < -32000.0 { -32000.0 } else { v };
    unsafe { v.to_int_unchecked() }
}

/// Quatro crenças lado a lado: probabilidade, contagem, alcance, acerto e limite.
#[repr(C, align(32))]
struct Lote([[f32; 16]; 5]);

/// Para cada diferença entre o meio byte esperado e o real: bits alcançados e bits certos.
static ACERTOS: [([f32; 4], [f32; 4]); 16] = {
    let mut t = [([0.0; 4], [0.0; 4]); 16];
    let mut d = 0;
    while d < 16 {
        let mut b = 0;
        while b < 4 {
            if d >> (4 - b) == 0 {
                t[d].0[b] = 1.0;
                t[d].1[b] = if d >> (3 - b) == 0 { 1.0 } else { 0.0 };
            }
            b += 1;
        }
        d += 1;
    }
    t
};

#[derive(Clone)]
pub struct Previsor {
    fonte: Fonte,
    nc: usize, // contextos
    nx: usize, // entradas: contextos, três por regra, dois casamentos, últimos bytes e a constante
    nl: usize, // idem, arredondado para 16
    ns: usize,
    taxa: f32,
    quedas: Vec<Desce>, // por par de contextos
    tab: Vec<Quatro>,
    bits: u32,                 // log2 da quantidade de linhas
    resumo: [u32; MAX_CTX],    // identidade do contexto neste byte
    casa: [u32; MAX_CTX],      // linha em que mora a primeira metade
    alvo: [u32; MAX_CTX],      // linha em que a metade corrente será procurada
    chave: [u32; MAX_CTX],     // repetida nos quatro bytes
    novo: [u32; MAX_CTX],      // máscara: a primeira metade acabou de ser criada
    veto: [u32; MAX_CTX],      // balde da primeira metade, que a segunda não pode tomar
    balde: [u32; MAX_CTX + 1], // endereço do balde em uso, em bytes
    x: Box<[Linha; MAXX]>,
    x4: Box<[[i16; 4]; MAXX]>,
    mestre: Vec<[[i16; 16]; 2]>, // votos em 1/4096
    quadros: Vec<Quadro>,        // os mesmos em 1/16
    crencas: Vec<Crenca>,
    iguais: Vec<(u32, u32, f32)>, // crença em uso neste meio byte, valor esperado e memória máxima
    pesos: Vec<Linha>,       // por nó ou por valor do seletor
    base: [usize; MAX_SEL],
    dupla: [bool; MAX_SEL],
    linha: [usize; MAX_SEL],
    s: [Linha; MAX_SEL],
    final_: [[f32; 16]; 2 * MAX_SEL], // por metade e conjunto. Um peso por nível, repetido nos nós
    pf: [f32; 16],
    p22: [i32; 16],
    pos: [i32; 16],
    apm: Vec<u16>,
    duas: bool,
    corr: [usize; 2], // início das linhas de correção em uso
    partida: [u16; 32],
    metade: usize,
    alto: usize, // meio byte já conhecido, ou 16 na primeira metade
    passos: f32,
    vez: usize, // contexto cujos votos aprendem agora
}

impl Previsor {
    pub fn novo(pr: Programa, total: usize) -> Res<Self> {
        let fonte = Fonte::nova(&pr, total);
        let (nc, nr, ns) = (fonte.nc, fonte.regras.len(), pr.sel.len());
        let nu = fonte.ultimos.len();
        let nx = nc + 3 * nr + nu + 3;
        let nl = (nx + 15) / 16 * 16;

        let votos = [VOTO, VOTO.map(|v| -v)];
        let mut crencas = Vec::new();
        for _ in 0..nr {
            for i in 0..LEITURAS[3] / 8 {
                // Partida: a fração de acertos que o próprio índice descreve, repartida nos bits.
                let (a, c) = match i {
                    i if i < LEITURAS[1] / 8 => (i * 4 + 1, 64),
                    i if i < LEITURAS[2] / 8 => ((i - LEITURAS[1] / 8).count_ones() as usize * 2 + 1, 14),
                    _ => (1, 2),
                };
                let (a, c) = (a as f32, c as f32);
                crencas.extend([Crenca::nova((a * 4.0 + (c - a) * 2.0) / (c * 4.0), 2.0); 2]);
            }
        }
        for _ in 0..2 {
            for i in 0..FORCAS * ERROS {
                let (f, e) = ((i / ERROS) as f32 + 2.0, 4 - (i as u32 % ERROS as u32).count_ones());
                crencas.extend([Crenca::nova(f / (f + 1.0 + 2.0 * e as f32), 0.0); 2]);
            }
        }
        for i in 0..nu * VEZES {
            let n = (i % VEZES >> 2) as f32;
            crencas.extend([Crenca::nova((n + 1.0) / (n + 1.6), 4.0); 2]);
        }

        let mut quedas = vec![Desce([[0; 32]; 2]); nc / 2 + 1];
        for i in 0..nc {
            let t = &pr.ctx[i][0];
            let q = if t.op == QUEDA { t.a } else { pr.queda };
            for n in 0..16 {
                let v = QUEDAS[q as usize][n];
                (quedas[i / 2].0[0][i % 2 * 16 + n], quedas[i / 2].0[1][i % 2 * 16 + n]) = (v, v << 4);
            }
        }

        // Pesos: 17 blocos por nó, ou uma linha por valor do seletor.
        let (mut base, mut dupla, mut np) = ([0; MAX_SEL], [false; MAX_SEL], 0);
        for (k, s) in pr.sel.iter().enumerate() {
            base[k] = np;
            dupla[k] = pr.dupla[k];
            np += if fonte.porbit[k] { 17 * nx } else { dominio(s) * (1 + dupla[k] as usize) * nl / 16 };
        }
        let mut partida = [0u16; 32];
        for (j, v) in partida.iter_mut().enumerate().take(25) {
            *v = (aperta(j as f32 - 12.0) * 65536.0) as u16;
        }
        let mut m = Previsor {
            nc,
            nx,
            nl,
            ns,
            taxa: pr.taxa as f32,
            quedas,
            tab: zerados(1 << pr.tab)?,
            bits: pr.tab,
            resumo: [0; MAX_CTX],
            casa: [0; MAX_CTX],
            alvo: [0; MAX_CTX],
            chave: [0; MAX_CTX],
            novo: [0; MAX_CTX],
            veto: [0; MAX_CTX],
            balde: [0; MAX_CTX + 1],
            x: Box::new([VAZIA; MAXX]),
            x4: Box::new([[0; 4]; MAXX]),
            mestre: vec![votos; nc],
            quadros: vec![Quadro([[0; 32]; 2]); nc / 2 + 1],
            crencas,
            iguais: Vec::with_capacity(3 * nr + nu + 2),
            pesos: vec![Linha([(2.0 * 4096.0 / nx as f32) as i16; 16]); np],
            base,
            dupla,
            linha: [0; MAX_SEL],
            s: [VAZIA; MAX_SEL],
            final_: [[1.0 / ns as f32; 16]; 2 * MAX_SEL],
            pf: [0.5; 16],
            p22: [0; 16],
            pos: [0; 16],
            // Zero quer dizer "nunca usado" e vale o ponto de partida: a memória só é tocada quando serve.
            apm: vec![0; 256 * 272 * 32 * (1 + pr.duas as usize)],
            duas: pr.duas,
            corr: [0; 2],
            partida,
            metade: 0,
            alto: 16,
            passos: 0.0,
            vez: 0,
            fonte,
        };
        for i in 0..nc {
            m.encurtar(i);
        }
        m.enderecar::<false>();
        m.localizar::<false>();
        Ok(m)
    }

    /// Cópia para continuar outro trecho a partir daqui.
    pub fn copiar(&self) -> Res<Self> {
        // Vec::clone derruba o processo quando falta memória. A reserva de prova vira erro comum.
        Vec::<Quatro>::new().try_reserve_exact(self.tab.len()).map_err(|_| "sem memória")?;
        Ok(self.clone())
    }

    /// Em um casamento longo, a origem dos próximos SALTO bytes e a chance, em 2^-22, de virem iguais.
    #[inline(always)]
    pub fn oferta(&mut self, resta: usize) -> Option<(usize, u32)> {
        self.fonte.oferta(resta)
    }

    /// O salto oferecido deu certo ou não. `buf` termina nos bytes saltados.
    #[inline(always)]
    pub fn saltar<const A: bool>(&mut self, deu: bool, buf: &[u8]) {
        if !deu {
            return self.fonte.recusar();
        }
        self.fonte.saltar(buf);
        self.enderecar::<A>();
        self.localizar::<A>();
    }

    /// Bloco de nós corrente: 0 na primeira metade, 1 + meio byte alto na segunda.
    #[inline(always)]
    fn bloco(&self) -> usize {
        if self.metade == 0 { 0 } else { 1 + self.alto }
    }

    #[inline(always)]
    fn quatro(&self, l: u32) -> &[u8; 64] {
        unsafe { &self.tab.get_unchecked(l as usize).0 }
    }

    /// Decide em que linha procurar cada contexto e a pede à memória. A segunda metade do byte é
    /// procurada antes na linha da primeira: contexto com um só sucessor cabe todo nela.
    #[inline(always)]
    fn enderecar<const A: bool>(&mut self) {
        let folga = 32 - self.bits;
        if self.metade == 0 {
            for i in 0..MAX_CTX {
                let r = mix(self.fonte.hash[i], 0x5851_F42D);
                self.resumo[i] = r;
                self.casa[i] = r.wrapping_mul(0x2545_F491) >> folga;
                self.chave[i] = (r & 255).max(1).wrapping_mul(0x0101_0101);
            }
            self.alvo = self.casa;
            self.veto = [0; MAX_CTX];
        } else {
            let sal = (self.alto as u32 + 1).wrapping_mul(0x3D4D_51CB);
            let pagina = (1 << self.bits) - 1 & 63;
            for i in 0..MAX_CTX {
                let g = mix(self.resumo[i], sal);
                self.chave[i] = (g >> 24).max(1).wrapping_mul(0x0101_0101);
                self.alvo[i] = self.casa[i] & !pagina | g & pagina;
            }
            self.ficar::<A>();
        }
        #[cfg(target_arch = "x86_64")]
        for &l in &self.alvo[..self.nc] {
            unsafe { _mm_prefetch::<_MM_HINT_T0>(self.quatro(l).as_ptr() as *const i8) };
        }
    }

    /// A segunda metade fica na linha da primeira se já mora lá ou se o contexto é novo.
    #[inline(always)]
    fn ficar<const A: bool>(&mut self) {
        #[cfg(target_arch = "x86_64")]
        if A {
            return unsafe { self.ficar_avx2() };
        }
        for i in 0..self.nc {
            let l = self.casa[i];
            if self.novo[i] != 0 || iguais(chaves(self.quatro(l)), self.chave[i]) & !self.veto[i] != 0 {
                self.alvo[i] = l;
            }
            if self.alvo[i] != l {
                self.veto[i] = 0;
            }
        }
    }

    /// Chaves de oito linhas, marcadas com 0x80 onde são iguais à procurada e não vetadas.
    #[cfg(target_arch = "x86_64")]
    #[inline(always)]
    unsafe fn marcas(&self, l: __m256i, i: usize) -> __m256i {
        let onde = _mm256_or_si256(_mm256_slli_epi32(l, 4), _mm256_set1_epi32(15));
        let w = _mm256_i32gather_epi32::<4>(self.tab.as_ptr() as *const i32, onde);
        let ler = |v: &[u32; MAX_CTX]| _mm256_loadu_si256(v.as_ptr().add(i) as *const __m256i);
        let e = _mm256_and_si256(_mm256_cmpeq_epi8(w, ler(&self.chave)), _mm256_set1_epi8(-128));
        _mm256_andnot_si256(ler(&self.veto), e)
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn ficar_avx2(&mut self) {
        for i in (0..self.nc).step_by(8) {
            let l = _mm256_loadu_si256(self.casa.as_ptr().add(i) as *const __m256i);
            let fora = _mm256_cmpeq_epi32(self.marcas(l, i), _mm256_setzero_si256());
            let fora = _mm256_andnot_si256(_mm256_loadu_si256(self.novo.as_ptr().add(i) as *const __m256i), fora);
            let (alvo, veto) = (self.alvo.as_mut_ptr().add(i) as *mut __m256i, self.veto.as_mut_ptr().add(i) as *mut __m256i);
            let a = _mm256_blendv_epi8(l, _mm256_loadu_si256(alvo), fora);
            _mm256_storeu_si256(alvo, a);
            _mm256_storeu_si256(veto, _mm256_and_si256(_mm256_loadu_si256(veto), _mm256_cmpeq_epi32(a, l)));
        }
    }

    /// Acha o balde de cada contexto. Primeiro todos são procurados, depois os que faltam são criados:
    /// as duas versões têm de respeitar essa ordem.
    #[inline(always)]
    fn localizar<const A: bool>(&mut self) {
        let mut faltam = self.procurar::<A>() & ((1 << self.nc) - 1);
        if self.metade == 0 {
            for i in 0..MAX_CTX {
                self.novo[i] = ((faltam >> i & 1) as u32).wrapping_neg();
            }
        }
        while faltam != 0 {
            let i = faltam.trailing_zeros() as usize;
            faltam &= faltam - 1;
            self.criar(i);
        }
        if self.metade == 0 {
            for i in 0..self.nc {
                self.veto[i] = 0x80 << (8 * ((self.balde[i] & 63) / 15));
            }
        }
        self.balde[self.nc] = self.balde[self.nc - 1]; // par do último, quando a quantidade é ímpar
    }

    /// Endereço dos baldes que já existem. Devolve um bit para cada contexto sem balde.
    #[inline(always)]
    fn procurar<const A: bool>(&mut self) -> u64 {
        #[cfg(target_arch = "x86_64")]
        if A {
            return unsafe { self.procurar_avx2() };
        }
        let mut faltam = 0;
        for i in 0..self.nc {
            let l = self.alvo[i];
            let z = iguais(chaves(self.quatro(l)), self.chave[i]) & !self.veto[i];
            faltam |= ((z == 0) as u64) << i;
            self.balde[i] = l << 6 | 15 * (z.trailing_zeros() >> 3 & 3);
        }
        faltam
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn procurar_avx2(&mut self) -> u64 {
        let (zero, mut faltam) = (_mm256_setzero_si256(), 0u64);
        for i in (0..self.nc).step_by(8) {
            let l = _mm256_loadu_si256(self.alvo.as_ptr().add(i) as *const __m256i);
            let e = self.marcas(l, i);
            faltam |= (_mm256_movemask_ps(_mm256_castsi256_ps(_mm256_cmpeq_epi32(e, zero))) as u64) << i;
            // A primeira marca está no bit 7, 15, 23 ou 31: o expoente do número diz qual.
            let um = _mm256_and_si256(e, _mm256_sub_epi32(zero, e));
            let x = _mm256_srli_epi32(_mm256_castps_si256(_mm256_cvtepi32_ps(um)), 23);
            let v = _mm256_sub_epi32(_mm256_and_si256(x, _mm256_set1_epi32(255)), _mm256_set1_epi32(134));
            let b = _mm256_sub_epi32(_mm256_slli_epi32(v, 1), _mm256_srli_epi32(v, 3));
            _mm256_storeu_si256(self.balde.as_mut_ptr().add(i) as *mut __m256i, _mm256_or_si256(_mm256_slli_epi32(l, 6), b));
        }
        faltam
    }

    /// Toma o balde de menor evidência na linha, se outro contexto não acabou de criar o mesmo.
    #[inline(always)]
    fn criar(&mut self, i: usize) {
        let (l, k, veto) = (self.alvo[i], self.chave[i], self.veto[i]);
        let q = unsafe { &mut self.tab.get_unchecked_mut(l as usize).0 };
        let z = iguais(chaves(q), k) & !veto;
        let b = if z != 0 {
            z.trailing_zeros() >> 3
        } else {
            let b = menor(q, veto);
            for n in 0..15 {
                q[15 * b as usize + n] = 0;
            }
            q[60 + b as usize] = k as u8;
            b
        };
        self.balde[i] = l << 6 | 15 * b;
    }

    #[inline(always)]
    fn nos(&self, i: usize) -> *const u8 {
        unsafe { (self.tab.as_ptr() as *const u8).add(self.balde[i] as usize) }
    }

    /// Entradas dos contextos, que valem para os 15 nós do meio byte.
    #[inline(always)]
    fn ler_contextos<const A: bool>(&mut self) {
        #[cfg(target_arch = "x86_64")]
        if A {
            return unsafe { self.ler_contextos_avx2() };
        }
        for i in 0..self.nc {
            let v = unsafe { *(self.nos(i) as *const [u8; 16]) };
            let (q, d) = (&self.quadros[i / 2].0, i % 2 * 16);
            for n in 0..15 {
                self.x[i].0[n] = (q[0][d + (v[n] & 15) as usize] as i16 + q[1][d + (v[n] >> 4) as usize] as i16) << 7;
            }
        }
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn ler_contextos_avx2(&mut self) {
        let (baixo, um) = (_mm256_set1_epi8(15), _mm256_set1_epi8(1));
        let x = self.x.as_mut_ptr() as *mut __m256i;
        for i in (0..self.nc).step_by(2) {
            let v = _mm256_inserti128_si256::<1>(
                _mm256_castsi128_si256(_mm_loadu_si128(self.nos(i) as *const __m128i)),
                _mm_loadu_si128(self.nos(i + 1) as *const __m128i),
            );
            let q = self.quadros.as_ptr().add(i / 2) as *const __m256i;
            let a = _mm256_shuffle_epi8(_mm256_load_si256(q), _mm256_and_si256(v, baixo));
            let b = _mm256_shuffle_epi8(_mm256_load_si256(q.add(1)), _mm256_and_si256(_mm256_srli_epi16(v, 4), baixo));
            let c = _mm256_slli_epi16(_mm256_maddubs_epi16(um, _mm256_unpacklo_epi8(a, b)), 7);
            let d = _mm256_slli_epi16(_mm256_maddubs_epi16(um, _mm256_unpackhi_epi8(a, b)), 7);
            _mm256_store_si256(x.add(i), _mm256_permute2x128_si256::<0x20>(c, d));
            _mm256_store_si256(x.add(i + 1), _mm256_permute2x128_si256::<0x31>(c, d));
        }
    }

    /// Entradas das regras e dos casamentos: falam só dos nós no caminho do byte esperado.
    #[inline(always)]
    fn ler_regras(&mut self) {
        self.iguais.clear();
        let m = self.metade;
        if m == 0 {
            self.fonte.recordar();
        }
        let mut por = |x: &mut [Linha; MAXX], j: usize, e: u32, c: usize, lim: f32, crencas: &[Crenca]| {
            let nib = if m == 0 { e >> 4 & 15 } else { e & 15 } as usize;
            let (s, v) = (&GUIAS.sinal[nib], &crencas[c].x);
            for n in 0..16 {
                x[j].0[n] = s[n] * v[NIVEL_DO_NO[n]];
            }
            self.iguais.push((c as u32, nib as u32, lim));
        };
        let vale = |e: u32| m == 0 || (e >> 4 & 15) as usize == self.alto;
        let mut j = self.nc;
        for (k, r) in self.fonte.regras.iter().enumerate() {
            if vale(r.e) {
                let ini = k * (LEITURAS[3] / 8);
                por(&mut self.x, j, r.e, (ini + (r.media as usize >> 12)) * 2 + m, 255.0, &self.crencas);
                por(&mut self.x, j + 1, r.e, (ini + LEITURAS[1] / 8 + (r.hist as usize & 63)) * 2 + m, 255.0, &self.crencas);
                por(&mut self.x, j + 2, r.e, (ini + LEITURAS[2] / 8 + r.chave) * 2 + m, 255.0, &self.crencas);
            } else {
                self.x[j..j + 3].fill(VAZIA);
            }
            j += 3;
        }
        let ini = self.fonte.regras.len() * (LEITURAS[3] / 8);
        for (k, c) in self.fonte.casas.iter().enumerate() {
            if c.e != 0 && vale(c.e) {
                // Casamento longo só tem acertos recentes: as outras 15 vagas da força máxima servem ao aviso.
                let q = match self.fonte.aviso(c) {
                    Some(r) => (k * FORCAS + FORCAS - 1) * ERROS + r,
                    None => (k * FORCAS + forca(c.n)) * ERROS + (c.hist as usize & (ERROS - 1)),
                };
                por(&mut self.x, j, c.e, (ini + q) * 2 + m, 1023.0, &self.crencas);
            } else {
                self.x[j] = VAZIA;
            }
            j += 1;
        }
        let ini = ini + 2 * FORCAS * ERROS;
        for (k, u) in self.fonte.ultimos.iter().enumerate() {
            if u.e != 0 && vale(u.e) {
                por(&mut self.x, j, u.e, (ini + k * VEZES + u.confianca()) * 2 + m, 255.0, &self.crencas);
            } else {
                self.x[j] = VAZIA;
            }
            j += 1;
        }
        self.x[j] = Linha([2048; 16]);
    }

    /// Soma ponderada das entradas para cada conjunto de pesos.
    #[inline(always)]
    fn misturar<const A: bool>(&mut self) {
        for k in 0..self.ns {
            self.linha[k] = self.base[k]
                + if self.fonte.porbit[k] {
                    self.bloco() * self.nx
                } else if self.dupla[k] {
                    (self.fonte.ativo[k] * 2 + self.metade) * (self.nl / 16)
                } else {
                    self.fonte.ativo[k] * (self.nl / 16)
                };
        }
        #[cfg(target_arch = "x86_64")]
        if A {
            return unsafe { self.misturar_avx2() };
        }
        for k in 0..self.ns {
            let mut a = [0i16; 16];
            for j in 0..self.nx {
                for n in 0..15 {
                    let w = if self.fonte.porbit[k] { self.pesos[self.linha[k] + j].0[n] } else { self.pesos[self.linha[k] + j / 16].0[j % 16] };
                    a[n] = a[n].saturating_add(vezes(self.x[j].0[n], w));
                }
            }
            self.s[k] = Linha(a.map(|v| v.clamp(-TETO, TETO)));
        }
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn misturar_avx2(&mut self) {
        let x = self.x.as_ptr() as *const __m256i;
        let (teto, piso) = (_mm256_set1_epi16(TETO), _mm256_set1_epi16(-TETO));
        for k in 0..self.ns {
            let mut a = _mm256_setzero_si256();
            let w = self.pesos.as_ptr().add(self.linha[k]);
            if self.fonte.porbit[k] {
                for j in 0..self.nx {
                    a = _mm256_adds_epi16(a, _mm256_mulhrs_epi16(_mm256_load_si256(x.add(j)), _mm256_load_si256(w.add(j) as *const __m256i)));
                }
            } else {
                let w = w as *const i16;
                for j in 0..self.nx {
                    a = _mm256_adds_epi16(a, _mm256_mulhrs_epi16(_mm256_load_si256(x.add(j)), _mm256_set1_epi16(*w.add(j))));
                }
            }
            _mm256_store_si256(self.s.as_mut_ptr().add(k) as *mut __m256i, _mm256_max_epi16(_mm256_min_epi16(a, teto), piso));
        }
    }

    /// Junta os conjuntos e deixa prontas as probabilidades dos 15 nós.
    #[inline(always)]
    fn concluir(&mut self) {
        let f = &self.final_[self.metade * MAX_SEL..][..self.ns];
        let mut s = [0f32; 16];
        for k in 0..self.ns {
            for n in 0..16 {
                s[n] += self.s[k].0[n] as i32 as f32 * f[k][n];
            }
        }
        for n in 0..16 {
            let v = if s[n] > 3071.0 { 3071.0 } else { s[n] };
            let v = if v < -3071.0 { -3071.0 } else { v };
            self.pf[n] = aperta(v * (1.0 / 256.0));
            unsafe {
                self.p22[n] = (self.pf[n] * CHEIO).to_int_unchecked();
                self.pos[n] = (v + 3072.0).to_int_unchecked();
            }
        }
    }

    #[inline(always)]
    pub fn prever<const A: bool>(&mut self) {
        self.ler_contextos::<A>();
        self.ler_regras();
        self.misturar::<A>();
        self.concluir();
        self.corrigiveis();
    }

    /// Linhas de correção deste meio byte: pelo byte anterior e, se o programa pede, pelo segundo seletor.
    #[inline(always)]
    fn corrigiveis(&mut self) {
        let ini = |v: usize, bloco: usize| (v * 272 + bloco * 16) * 32;
        self.corr[0] = ini((self.fonte.mem.c8 & 255) as usize, self.bloco());
        if self.duas {
            self.corr[1] = ini(256 + (self.fonte.ativo[1] & 255), self.bloco());
        }
    }

    /// Pede à memória as correções dos 15 nós. Quem expande só conhece o caminho bit a bit e
    /// esperaria por elas uma a uma.
    #[inline(always)]
    pub fn adiantar(&self) {
        #[cfg(target_arch = "x86_64")]
        for &corr in &self.corr[..1 + self.duas as usize] {
            for c in 0..15 {
                let i = corr + c * 32 + (self.pos[c] as usize >> 8);
                unsafe { _mm_prefetch::<_MM_HINT_T0>(self.apm.as_ptr().add(i) as *const i8) };
            }
        }
    }

    /// Probabilidade, em 2^-22, de o próximo bit ser 1 no nó n (1 a 15).
    #[inline(always)]
    pub fn p(&self, n: usize) -> u32 {
        let c = n.wrapping_sub(1) & 15;
        let pos = self.pos[c] as usize;
        let (b, f) = (pos >> 8, (pos & 255) as u32);
        let ler = |i: usize, b: usize| unsafe {
            let v = *self.apm.get_unchecked(i);
            (if v == 0 { *self.partida.get_unchecked(b & 31) } else { v }) as u32
        };
        let valor = |ini: usize| ler(ini + c * 32 + b, b) * (256 - f) + ler(ini + c * 32 + b + 1, b + 1) * f;
        let l = if self.duas { (valor(self.corr[0]) + valor(self.corr[1])) >> 1 } else { valor(self.corr[0]) };
        ((self.p22[c] as u32 + (l >> 2)) >> 1).clamp(16, (1 << 22) - 16)
    }

    /// Incorpora o meio byte. Na segunda metade, `buf` já traz o byte inteiro.
    #[inline(always)]
    pub fn aprender<const A: bool>(&mut self, nib: usize, buf: &[u8]) {
        let nib = nib & 15;
        let (n, metade) = (self.fonte.n, self.metade);
        let e = self.erros(nib);
        self.corrigir(nib);
        self.treinar_regras(nib);
        // Endereços da próxima metade: enquanto a memória responde, os pesos e contagens aprendem.
        if metade == 0 {
            (self.metade, self.alto) = (1, nib);
        } else {
            self.fonte.avancar(buf);
            (self.metade, self.alto) = (0, 16);
        }
        self.enderecar::<A>();
        self.treinar_pesos::<A>(nib, &e);
        self.treinar_votos(nib, n);
        self.contar::<A>(nib, (mix(n as u32, metade as u32) >> 7 & 15) as usize);
        self.localizar::<A>();
    }

    /// Correção final: anda 1/32 até o bit visto, no ponto mais próximo.
    #[inline(always)]
    fn corrigir(&mut self, nib: usize) {
        for b in 0..4 {
            let c = lugar(nib, b);
            let p = (self.pos[c] as usize + 128) >> 8;
            let alvo = if nib >> (3 - b) & 1 == 1 { 65535 } else { 0 };
            for &corr in &self.corr[..1 + self.duas as usize] {
                let v = &mut self.apm[corr + c * 32 + p];
                let de = if *v == 0 { self.partida[p] } else { *v } as i32;
                *v = (de + ((alvo - de) >> 5)).max(1) as u16;
            }
        }
    }

    /// Crenças das regras e dos casamentos que falaram neste meio byte, quatro de cada vez.
    #[inline(always)]
    fn treinar_regras(&mut self, nib: usize) {
        for lote in self.iguais.chunks(4) {
            let mut b = Lote([[0.0; 16]; 5]);
            for (i, &(c, e, lim)) in lote.iter().enumerate() {
                let (vale, certo) = &ACERTOS[e as usize ^ nib];
                let c = &self.crencas[c as usize];
                b.0[0][4 * i..][..4].copy_from_slice(&c.p);
                b.0[1][4 * i..][..4].copy_from_slice(&c.n);
                b.0[2][4 * i..][..4].copy_from_slice(vale);
                b.0[3][4 * i..][..4].copy_from_slice(certo);
                b.0[4][4 * i..][..4].fill(lim);
            }
            let mut x = [0i32; 16];
            for i in 0..16 {
                let (p, n, vale) = (b.0[0][i], b.0[1][i], b.0[2][i]);
                let p = p + (b.0[3][i] - p) * vale / (n + 1.5);
                let n = n + vale;
                b.0[0][i] = p;
                b.0[1][i] = if n > b.0[4][i] { b.0[4][i] } else { n };
                x[i] = em_logito(p);
            }
            for (i, &(c, ..)) in lote.iter().enumerate() {
                let c = &mut self.crencas[c as usize];
                c.p.copy_from_slice(&b.0[0][4 * i..][..4]);
                c.n.copy_from_slice(&b.0[1][4 * i..][..4]);
                for k in 0..4 {
                    c.x[k] = x[4 * i + k] as i16;
                }
            }
        }
    }

    /// Passo de cada conjunto em cada bit do caminho. Aproveita para ajustar a junção final.
    #[inline(always)]
    fn erros(&mut self, nib: usize) -> [[i16; 4]; MAX_SEL] {
        self.passos = (self.passos + 4.0).min(16_777_216.0);
        let taxa = 32.0 * self.taxa + 32.0 * 16.0 * 4096.0 / (4096.0 + self.passos);
        let (mut s, mut e) = ([0f32; 4 * MAX_SEL], [0f32; 4 * MAX_SEL]);
        let c = [0, 1, 2, 3].map(|b| lugar(nib, b));
        let y = [3, 2, 1, 0].map(|d| (nib >> d & 1) as f32);
        let ef = [0, 1, 2, 3].map(|b| (y[b] - self.pf[c[b]]) * (0.005_86 / 256.0));
        for k in 0..self.ns {
            let f = &mut self.final_[self.metade * MAX_SEL + k];
            let v = c.map(|c| self.s[k].0[c] as i32 as f32);
            let w = [f[0], f[1], f[3], f[7]];
            let mut u = [0f32; 4];
            for b in 0..4 {
                let w = w[b] + ef[b] * v[b];
                let w = if w > 4.0 { 4.0 } else { w };
                u[b] = if w < -2.0 { -2.0 } else { w };
                s[4 * k + b] = v[b] * (1.0 / 256.0);
                e[4 * k + b] = y[b];
            }
            *f = NIVEL_DO_NO.map(|n| u[n]);
        }
        for (e, s) in e.chunks_exact_mut(8).zip(s.chunks_exact(8)).take((self.ns + 1) / 2) {
            for j in 0..8 {
                e[j] = (e[j] - aperta(s[j])) * taxa + 4096.5;
            }
        }
        let mut r = [[0i16; 4]; MAX_SEL];
        for k in 0..self.ns {
            for b in 0..4 {
                r[k][b] = (unsafe { e[4 * k + b].to_int_unchecked::<i32>() } - 4096) as i16;
            }
        }
        r
    }

    #[inline(always)]
    fn treinar_pesos<const A: bool>(&mut self, nib: usize, e: &[[i16; 4]; MAX_SEL]) {
        #[cfg(target_arch = "x86_64")]
        if A {
            return unsafe { self.treinar_pesos_avx2(nib, e) };
        }
        for j in 0..self.nx {
            for b in 0..4 {
                self.x4[j][b] = self.x[j].0[lugar(nib, b)];
            }
        }
        for k in 0..self.ns {
            for j in 0..self.nx {
                let x = &self.x4[j];
                if self.fonte.porbit[k] {
                    let w = &mut self.pesos[self.linha[k] + j].0;
                    for b in 0..4 {
                        let c = lugar(nib, b);
                        w[c] = w[c].saturating_add(vezes(x[b], e[k][b]));
                    }
                } else {
                    let s: i32 = (0..4).map(|b| x[b] as i32 * e[k][b] as i32).sum();
                    let w = &mut self.pesos[self.linha[k] + j / 16].0[j % 16];
                    *w = w.saturating_add((s + 16384 >> 15).clamp(-32768, 32767) as i16);
                }
            }
        }
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn treinar_pesos_avx2(&mut self, nib: usize, e: &[[i16; 4]; MAX_SEL]) {
        let x = self.x.as_ptr() as *const __m256i;
        let m = _mm256_loadu_si256(GUIAS.recolhe[nib].as_ptr() as *const __m256i);
        for j in 0..self.nx {
            let t = _mm256_shuffle_epi8(_mm256_load_si256(x.add(j)), m);
            let r = _mm_or_si128(_mm256_castsi256_si128(t), _mm256_extracti128_si256::<1>(t));
            _mm_storel_epi64(self.x4.as_mut_ptr().add(j) as *mut __m128i, r);
        }
        let espalha = _mm256_loadu_si256(GUIAS.espalha[nib].as_ptr() as *const __m256i);
        let (meio, ordem) = (_mm256_set1_epi32(16384), _mm256_setr_epi32(0, 4, 1, 5, 2, 6, 3, 7));
        for k in 0..self.ns {
            if e[k] == [0; 4] {
                continue;
            }
            let q = _mm256_set1_epi64x(i64::from_le_bytes(std::mem::transmute::<[i16; 4], [u8; 8]>(e[k])));
            let w = self.pesos.as_mut_ptr().add(self.linha[k]) as *mut __m256i;
            if self.fonte.porbit[k] {
                let q = _mm256_shuffle_epi8(q, espalha);
                for j in 0..self.nx {
                    let d = _mm256_mulhrs_epi16(_mm256_load_si256(x.add(j)), q);
                    _mm256_store_si256(w.add(j), _mm256_adds_epi16(_mm256_load_si256(w.add(j)), d));
                }
            } else {
                let x4 = self.x4.as_ptr() as *const __m256i;
                for j in 0..self.nl / 16 {
                    let v = |i: usize| _mm256_madd_epi16(_mm256_loadu_si256(x4.add(4 * j + i)), q);
                    let a = _mm256_hadd_epi32(v(0), v(1));
                    let b = _mm256_hadd_epi32(v(2), v(3));
                    let a = _mm256_srai_epi32::<15>(_mm256_add_epi32(a, meio));
                    let b = _mm256_srai_epi32::<15>(_mm256_add_epi32(b, meio));
                    let d = _mm256_permutevar8x32_epi32(_mm256_packs_epi32(a, b), ordem);
                    _mm256_store_si256(w.add(j), _mm256_adds_epi16(_mm256_load_si256(w.add(j)), d));
                }
            }
        }
    }

    /// Votos das contagens: um contexto por vez basta para seguir os dados. O ciclo é ímpar para que
    /// todos vejam as duas metades do byte. A versão curta é refeita no passo seguinte, quando as
    /// escritas de agora já chegaram à memória.
    #[inline(always)]
    fn treinar_votos(&mut self, nib: usize, n: usize) {
        if n < AQUECE {
            for i in 0..self.nc {
                self.encurtar(i);
                self.treinar_voto(i, nib);
            }
            return;
        }
        if self.vez < self.nc {
            self.encurtar(self.vez);
        }
        self.vez = if self.vez + 1 >= self.nc | 1 { 0 } else { self.vez + 1 };
        if self.vez < self.nc {
            self.treinar_voto(self.vez, nib);
        }
    }

    /// Corrige os votos do contexto pelo erro da sua própria previsão nos quatro nós.
    #[inline(always)]
    fn treinar_voto(&mut self, i: usize, nib: usize) {
        let l = self.nos(i);
        let m = unsafe { self.mestre.get_unchecked_mut(i) };
        let x = &self.x4[i];
        for b in 0..4 {
            let v = unsafe { *l.add(lugar(nib, b)) } as usize;
            let a = x[b].unsigned_abs() as usize;
            let (c, f) = (a >> 11 & 15, (a & 2047) as i32);
            let p = CURVA[c] + ((CURVA[c + 1] - CURVA[c]) * f >> 11);
            let p = if x[b] < 0 { 32768 - p } else { p };
            let alvo = ((nib >> (3 - b) & 1) as i32) << 15;
            // Nó nunca visto não previu nada: sem contagem, a correção é nula.
            let d = ((alvo - p) * 82 + 16384 >> 15) & -((v != 0) as i32);
            for (k, q) in [v & 15, v >> 4].into_iter().enumerate() {
                let w = &mut m[k][q];
                *w = (*w as i32 + d).clamp(-32512, 32512) as i16;
            }
        }
    }

    #[inline(always)]
    fn encurtar(&mut self, i: usize) {
        let (m, t) = (&self.mestre[i], &mut self.quadros[i / 2].0);
        for k in 0..2 {
            let t: &mut [i8; 16] = (&mut t[k][i % 2 * 16..][..16]).try_into().unwrap();
            for q in 0..16 {
                t[q] = (m[k][q].wrapping_add(128) >> 8) as i8;
            }
            t[0] = 0; // sem contagem, sem voto
        }
    }

    /// Conta o bit em cada nó do caminho. Os dois baldes de um par são lidos antes de qualquer
    /// escrita e cada escrita cobre 16 bytes: as duas versões têm de respeitar essa ordem.
    #[inline(always)]
    fn contar<const A: bool>(&mut self, nib: usize, sorte: usize) {
        #[cfg(target_arch = "x86_64")]
        if A {
            return unsafe { self.contar_avx2(nib, sorte) };
        }
        let sobe = &GUIAS.sobe[sorte];
        for i in (0..self.nc).step_by(2) {
            let p = [self.nos(i) as *mut [u8; 16], self.nos(i + 1) as *mut [u8; 16]];
            let mut v = unsafe { [*p[0], *p[1]] };
            for (k, (l, p)) in v.iter_mut().zip(p).enumerate() {
                let desce = &self.quedas[i / 2].0[0][16 * k..];
                for b in 0..4 {
                    let c = lugar(nib, b);
                    let (um, zero) = ((l[c] & 15) as usize, (l[c] >> 4) as usize);
                    l[c] = if nib >> (3 - b) & 1 == 1 { sobe[um] | desce[zero] << 4 } else { desce[um] | sobe[zero] << 4 };
                }
                unsafe { *p = *l };
            }
        }
    }

    #[cfg(target_arch = "x86_64")]
    #[target_feature(enable = "avx2")]
    unsafe fn contar_avx2(&mut self, nib: usize, sorte: usize) {
        let tabela = |t: &[u8; 16]| _mm256_broadcastsi128_si256(_mm_loadu_si128(t.as_ptr() as *const __m128i));
        let sobe = tabela(&GUIAS.sobe[sorte]);
        let sobe4 = _mm256_slli_epi16(sobe, 4);
        let (caminho, uns) = (tabela(&GUIAS.caminho[nib]), tabela(&GUIAS.uns[nib]));
        let baixo = _mm256_set1_epi8(15);
        for i in (0..self.nc).step_by(2) {
            let (p, q) = (self.nos(i) as *mut __m128i, self.nos(i + 1) as *mut __m128i);
            let v = _mm256_inserti128_si256::<1>(_mm256_castsi128_si256(_mm_loadu_si128(p)), _mm_loadu_si128(q));
            let (a, b) = (_mm256_and_si256(v, baixo), _mm256_and_si256(_mm256_srli_epi16(v, 4), baixo));
            let t = self.quedas.as_ptr().add(i / 2) as *const __m256i;
            let (desce, desce4) = (_mm256_load_si256(t), _mm256_load_si256(t.add(1)));
            let um = _mm256_or_si256(_mm256_shuffle_epi8(sobe, a), _mm256_shuffle_epi8(desce4, b));
            let zero = _mm256_or_si256(_mm256_shuffle_epi8(desce, a), _mm256_shuffle_epi8(sobe4, b));
            let v = _mm256_blendv_epi8(v, _mm256_blendv_epi8(zero, um, uns), caminho);
            _mm_storeu_si128(p, _mm256_castsi256_si128(v));
            _mm_storeu_si128(q, _mm256_extracti128_si256::<1>(v));
        }
    }

    /// Só para medir tempo: executa as partes até a de número `ate`.
    #[cfg(feature = "pesquisa")]
    #[inline(always)]
    pub fn parte<const A: bool>(&mut self, nib: usize, buf: &[u8], ate: i32) -> i64 {
        let (n, metade) = (self.fonte.n, self.metade);
        if ate >= 3 {
            self.ler_contextos::<A>();
        }
        if ate >= 4 {
            self.ler_regras();
        }
        if ate >= 5 {
            self.misturar::<A>();
        }
        if ate >= 6 {
            self.concluir();
            self.corrigiveis();
        }
        let mut e = [[1i16; 4]; MAX_SEL];
        if ate >= 7 {
            e = self.erros(nib);
            self.corrigir(nib);
        }
        if ate >= 8 {
            self.treinar_regras(nib);
        }
        if metade == 0 {
            (self.metade, self.alto) = (1, nib);
        } else {
            self.fonte.avancar(buf);
            (self.metade, self.alto) = (0, 16);
        }
        if ate >= 1 {
            self.enderecar::<A>();
        }
        if ate >= 9 {
            self.treinar_pesos::<A>(nib, &e);
        }
        if ate >= 10 {
            self.treinar_votos(nib, n);
        }
        if ate >= 11 {
            self.contar::<A>(nib, n & 15);
        }
        if ate >= 2 {
            self.localizar::<A>();
        }
        self.fonte.hash[0] as i64
    }
}

/// As quatro chaves de uma linha.
#[inline(always)]
fn chaves(q: &[u8; 64]) -> u32 {
    u32::from_le_bytes([q[60], q[61], q[62], q[63]])
}

/// Marca com 0x80 os baldes cuja chave é a procurada, que vem repetida nos quatro bytes.
#[inline(always)]
fn iguais(chaves: u32, k: u32) -> u32 {
    let w = chaves ^ k;
    !((w & 0x7F7F_7F7F).wrapping_add(0x7F7F_7F7F) | w | 0x7F7F_7F7F)
}

/// Balde de menor evidência no primeiro nó. Chave zero é vaga.
#[inline(always)]
fn menor(q: &[u8; 64], veto: u32) -> u32 {
    let n = u32::from_le_bytes([q[0], q[15], q[30], q[45]]);
    let k = chaves(q);
    let ocupado = ((k & 0x7F7F_7F7F).wrapping_add(0x7F7F_7F7F) | k) >> 7 & 0x0101_0101;
    let e = (n & 0x0F0F_0F0F) + (n >> 4 & 0x0F0F_0F0F) + ocupado;
    let e = e << 2 | 0x0302_0100 | veto;
    let [a, b, c, d] = e.to_le_bytes();
    (a.min(b).min(c.min(d)) & 3) as u32
}

/// Produto com arredondamento, igual à instrução pmulhrsw.
#[inline(always)]
fn vezes(a: i16, b: i16) -> i16 {
    ((a as i32 * b as i32 + 16384) >> 15) as i16
}
