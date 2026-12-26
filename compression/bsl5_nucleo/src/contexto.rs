//! O que os contextos enxergam: memória dos bytes conhecidos, casamentos longos e regras.

use crate::programa::{Programa, Termo, ESP, MASCARAS, MAX_CTX, MAX_SEL, QUEDA, ULT};

#[inline(always)]
pub fn mix(h: u32, v: u32) -> u32 {
    let x = (h ^ v).wrapping_mul(0x9E37_79B1);
    x ^ (x >> 15)
}

/// Tudo que os contextos podem consultar. Só depende dos bytes já conhecidos.
#[derive(Clone)]
pub struct Memoria {
    pub c8: u64,
    pub palavras: [u32; 4],
    pub classes: u64,
    pub linha: usize,
    pub anterior: usize,
    pub campos: [Vec<u32>; 2],
    pub pilha: Vec<u8>,
    pub chave: u32,
    pub ind: [Vec<u16>; 3],
    pub indpos: [usize; 3],
    pub corrida: u32,
    pub inicio: u32,
    pub hlinha: u32,
    pub inst: crate::x86::Instrucao,
    pub sorte: [u32; 8],
    recuos: [u32; 2], // brancos no começo da linha | (sinal seguinte + 1) << 8
    etiquetas: Etiquetas,
    topo: u32, // últimas aberturas da pilha, um byte cada
    usa_ind: [bool; 3],
    usa: u32, // operações presentes no programa, um bit por código
}

const fn classe(c: u8) -> u8 {
    match c {
        b'0'..=b'9' => 1,
        b'a'..=b'z' => 2,
        b'A'..=b'Z' => 3,
        b' ' => 4,
        b'\n' | b'\r' => 5,
        0 => 6,
        255 => 7,
        b'.' | b',' => 8,
        b'"' | b'\'' => 9,
        b'(' | b'[' | b'{' | b'<' => 10,
        b')' | b']' | b'}' | b'>' => 11,
        b'_' | b'-' => 12,
        1..=31 => 13,
        128..=254 => 14,
        _ => 15,
    }
}

static CLASSES: [u8; 256] = {
    let mut t = [0; 256];
    let mut c = 0;
    while c < 256 {
        t[c] = classe(c as u8);
        c += 1;
    }
    t
};

impl Memoria {
    fn nova(p: &Programa) -> Self {
        let (mut usa, mut usa_ind) = (0, [false; 3]);
        for t in p.ctx.iter().flatten().chain(p.sel.iter()) {
            usa |= 1u32 << t.op;
            if t.op == 11 {
                usa_ind[t.a as usize - 1] = true;
            }
        }
        let tam = |i: usize| if usa_ind[i] { [256usize, 65536, 65536][i] } else { 1 };
        Memoria {
            c8: 0,
            palavras: [0; 4],
            classes: 0,
            linha: 0,
            anterior: 0,
            campos: [vec![0], vec![0]],
            pilha: Vec::with_capacity(64),
            chave: 0,
            ind: [vec![0; tam(0)], vec![0; tam(1)], vec![0; tam(2)]],
            indpos: [0; 3],
            corrida: 0,
            inicio: 0,
            hlinha: 0,
            inst: Default::default(),
            sorte: [0; 8],
            recuos: [0; 2],
            etiquetas: Default::default(),
            topo: 0,
            usa_ind,
            usa,
        }
    }

    #[inline(always)]
    fn usa(&self, ops: u32) -> bool {
        self.usa & ops != 0
    }

    /// Incorpora o byte recém-conhecido. `n` já conta esse byte.
    #[inline(always)]
    fn avancar(&mut self, buf: &[u8], n: usize) {
        let c = buf[n - 1];
        let ant = (self.c8 & 255) as u8;
        self.corrida = if n > 1 && c == ant { (self.corrida + 1).min(65535) } else { 0 };
        self.c8 = self.c8 << 8 | c as u64;
        if self.usa(1 << 4) {
            self.classes = self.classes << 4 | CLASSES[c as usize] as u64;
        }
        if self.usa(1 << 21) {
            self.inst.avancar(c);
        }
        if self.usa(1 << 22) {
            self.hlinha = if c == b'\n' { 0 } else { mix(self.hlinha.wrapping_add(7), c as u32) };
        }
        if self.usa(1 << 3 | 1 << 10) {
            self.palavra(c);
        }
        if self.usa(1 << 5 | 1 << 6 | 1 << 7 | 1 << 8 | 1 << 19) {
            self.linhas(c, n);
        }
        if self.usa(1 << 30) {
            if c == b'\n' {
                self.recuos = [0, self.recuos[0]];
            } else if self.recuos[0] < 256 {
                self.recuos[0] = if matches!(c, b' ' | b'\t') { (self.recuos[0] + 1).min(255) } else { self.recuos[0] | (c as u32 + 1) << 8 };
            }
        }
        if self.usa(1 << 31) {
            self.etiquetas.avancar(c);
        }
        if self.usa(1 << 9) {
            self.abrir_fechar(c);
        }
        for o in 0..3 {
            if self.usa_ind[o] {
                let q = self.indpos[o];
                self.ind[o][q] = self.ind[o][q] << 8 | c as u16;
                self.indpos[o] = match o {
                    0 => c as usize,
                    1 => (self.c8 & 0xFFFF) as usize,
                    _ => (mix(0, (self.c8 & 0xFF_FFFF) as u32) >> 16) as usize,
                };
            }
        }
    }

    #[inline(always)]
    fn palavra(&mut self, c: u8) {
        if c.is_ascii_alphanumeric() || c >= 128 || c == b'_' {
            self.palavras[0] = mix(self.palavras[0].wrapping_add(1), c.to_ascii_lowercase() as u32);
        } else if self.palavras[0] != 0 {
            if matches!(c, b':' | b'=' | b'>' | b'"') {
                self.chave = self.palavras[0];
            }
            self.palavras.copy_within(0..3, 1);
            self.palavras[0] = 0;
        }
    }

    #[inline(always)]
    fn linhas(&mut self, c: u8, n: usize) {
        match c {
            b'\n' => {
                self.anterior = self.linha;
                self.linha = n;
                self.campos.swap(0, 1);
                self.campos[0].clear();
                self.campos[0].push(n as u32);
                self.inicio = 0;
            }
            b',' | b';' | b'\t' | b'|' | b' ' => {
                if self.campos[0].len() < 4096 {
                    self.campos[0].push(n as u32);
                }
            }
            _ => {}
        }
        if n - self.linha <= 4 && c != b'\n' {
            self.inicio = self.inicio << 8 | c as u32;
        }
    }

    #[inline(always)]
    fn abrir_fechar(&mut self, c: u8) {
        let par = match c {
            b'(' | b'[' | b'{' | b'<' | b'"' => 0,
            b')' => b'(',
            b']' => b'[',
            b'}' => b'{',
            b'>' => b'<',
            _ => return,
        };
        let ultimo = self.pilha.last().copied();
        if par != 0 {
            if ultimo == Some(par) {
                self.pilha.pop();
            }
        } else if c == b'"' && ultimo == Some(b'"') {
            self.pilha.pop();
        } else {
            if self.pilha.len() == 64 {
                if c == b'"' {
                    return;
                }
                self.pilha.remove(0);
            }
            self.pilha.push(c);
        }
        let m = self.pilha.len();
        self.topo = self.pilha[m.saturating_sub(4)..].iter().fold(0, |h, &c| h << 8 | c as u32);
    }

    #[inline(always)]
    fn at(&self, buf: &[u8], n: usize, d: usize) -> u32 {
        if d <= n && d > 0 { unsafe { *buf.get_unchecked(n - d) as u32 } } else { 0 }
    }

    /// Diferença para b bytes atrás que vence a votação entre os vizinhos a, 2a, ... 7a.
    #[inline(always)]
    fn passo(&self, buf: &[u8], n: usize, a: usize, b: usize) -> (u32, u32) {
        let mut d = [0u32; 7];
        for k in 0..7 {
            let p = a * (k + 1);
            d[k] = self.at(buf, n, p).wrapping_sub(self.at(buf, n, p + b)) & 255;
        }
        let (mut passo, mut saldo) = (d[6], 0u32);
        for k in (0..7).rev() {
            if saldo == 0 {
                (passo, saldo) = (d[k], 1);
            } else if d[k] == passo {
                saldo += 1;
            } else {
                saldo -= 1;
            }
        }
        (passo, d.iter().filter(|&&x| x == passo).count() as u32)
    }

    #[inline(always)]
    fn valor(&self, buf: &[u8], n: usize, t: &Termo, casa: u32) -> u32 {
        let (a, b) = (t.a as usize, t.b as usize);
        match t.op {
            0 => {
                if a == 0 {
                    0
                } else if a <= 4 {
                    (self.c8 as u32) & (0xFFFF_FFFFu32 >> (32 - 8 * a))
                } else if a <= 8 {
                    let v = self.c8 & (u64::MAX >> (64 - 8 * a));
                    mix(mix(a as u32, v as u32), (v >> 32) as u32)
                } else {
                    let mut h = a as u32;
                    for &c in &buf[n.saturating_sub(a)..n] {
                        h = (h.wrapping_add(c as u32 + 1)).wrapping_mul(0x2F0B_4C47);
                    }
                    h ^ h >> 15
                }
            }
            1 => self.at(buf, n, a) & MASCARAS[b] as u32,
            2 => n as u32 % t.a,
            3 => self.palavras[a],
            4 => {
                let v = self.classes & (u64::MAX >> (64 - 4 * a));
                if a <= 8 { v as u32 } else { mix(v as u32, (v >> 32) as u32) }
            }
            5 => (n - self.linha).min(1023) as u32,
            6 => {
                let q = self.anterior + (n - self.linha) + a;
                if q > 0 && q <= self.linha { buf[q - 1] as u32 } else { 256 }
            }
            7 => self.campos[0].len() as u32,
            8 => {
                let k = self.campos[0].len() - 1;
                match self.campos[1].get(k) {
                    Some(&i) => {
                        let q = i as usize + n - self.campos[0][k] as usize + a;
                        if q < self.linha { buf[q] as u32 } else { 256 }
                    }
                    None => 257,
                }
            }
            9 => self.topo & (u32::MAX >> (32 - 8 * a)),
            10 => self.chave,
            11 => {
                let v = self.ind[a - 1][self.indpos[a - 1]] as u32;
                if b == 1 { v & 255 } else { v }
            }
            12 => self.at(buf, n, a).wrapping_sub(self.at(buf, n, b)) & 255,
            13 => (2 * self.at(buf, n, a)).wrapping_sub(self.at(buf, n, 2 * a)) & 255,
            14 => (self.at(buf, n, a) + self.at(buf, n, b)).wrapping_sub(self.at(buf, n, a + b)) & 255,
            15 => (self.at(buf, n, a) + self.at(buf, n, b)) >> 1,
            23 => {
                let (passo, votos) = self.passo(buf, n, a, b);
                (self.at(buf, n, b) + passo) & 255 | votos << 8
            }
            27 => {
                // Mesmo passo, agora com consenso entre as cinco voltas anteriores.
                let (passo, _) = self.passo(buf, n, a, b);
                let mut v = [256u32; 5];
                for k in 0..5 {
                    let p = b * (k + 1);
                    if p <= n {
                        v[k] = (buf[n - p] as u32 + (k as u32 + 1) * passo) & 255;
                    }
                }
                let (mut melhor, mut votos) = (v[0], 0);
                for k in 0..5 {
                    let c = v.iter().filter(|&&x| x == v[k] && x < 256).count() as u32;
                    if c > votos {
                        (melhor, votos) = (v[k], c);
                    }
                }
                let voltas = v.iter().filter(|&&x| x < 256).count() as u32;
                melhor & 255 | (votos * 6 + voltas) << 8
            }
            16 => {
                // Alinhado à palavra corrente: 1 é a última palavra completa.
                let ini = n / a * a;
                let mut z = 0;
                if ini >= a * b {
                    for i in 0..a {
                        let c = buf[ini - a * b + i];
                        if c != 0 {
                            z = 8 * (a - i) as u32 - c.leading_zeros();
                            break;
                        }
                    }
                }
                z
            }
            17 => self.corrida.min(255),
            18 => casa,
            21 => self.inst.valor(t.a),
            24 => self.sorte[a],
            26 => {
                let (x, y, z) = (self.at(buf, n, a), self.at(buf, n, b), self.at(buf, n, a + b));
                if z >= x.max(y) {
                    x.min(y)
                } else if z <= x.min(y) {
                    x.max(y)
                } else {
                    x + y - z
                }
            }
            22 => self.hlinha,
            30 => match a {
                2 => mix(self.recuos[0], self.recuos[1]),
                _ => self.recuos[a],
            },
            31 => self.etiquetas.valor(a),
            20 => {
                let ini = n / a * a;
                let mut soma = 0u64;
                for j in 1..=b.min(ini / a) {
                    let mut v = 0u64;
                    for i in 0..a {
                        v = v << 8 | buf[ini - a * j + i] as u64;
                    }
                    soma += v.min(1 << 56);
                }
                let v = soma * 8 / b as u64 + 1;
                // 3*log2 por comparação com as raízes cúbicas de 2.
                let e = 63 - v.leading_zeros();
                let f = if e >= 10 { v >> (e - 10) } else { v << (10 - e) };
                3 * e + (f >= 1290) as u32 + (f >= 1625) as u32
            }
            _ => {
                let k = (n - self.linha).min(4).min(a);
                let tem = (n - self.linha).min(4);
                (self.inicio >> (8 * (tem - k))) & if k == 4 { u32::MAX } else { (1 << (8 * k)) - 1 }
            }
        }
    }
}

/// Pilha de etiquetas de XML e HTML. O fechamento procura o nome, então elemento sem par não a estraga.
#[derive(Clone, Default)]
struct Etiquetas {
    fase: u8, // 0 fora, 1 depois de <, 2 nome, 3 atributos, 4 fechamento, 5 comentário ou declaração, 6 aspas
    nome: u32,
    ant: u8,
    pilha: Vec<u32>,
}
impl Etiquetas {
    fn avancar(&mut self, c: u8) {
        let letra = c.is_ascii_alphanumeric() || matches!(c, b'-' | b'_' | b':' | b'.');
        match self.fase {
            0 if c == b'<' => (self.fase, self.nome) = (1, 0),
            1 => {
                self.fase = match c {
                    b'/' => 4,
                    b'!' | b'?' => 5,
                    _ if letra => 2,
                    _ => 0,
                };
                if letra {
                    self.nome = mix(1, c as u32);
                }
            }
            2 if letra => self.nome = mix(self.nome, c as u32),
            2 | 3 => {
                self.fase = 3;
                if c == b'>' {
                    self.fase = 0;
                    if self.ant != b'/' {
                        if self.pilha.len() == 64 {
                            self.pilha.remove(0);
                        }
                        self.pilha.push(self.nome);
                    }
                } else if c == b'"' {
                    self.fase = 6;
                }
            }
            4 if letra => self.nome = mix(if self.nome == 0 { 1 } else { self.nome }, c as u32),
            4 => {
                if let Some(i) = self.pilha.iter().rposition(|&x| x == self.nome) {
                    self.pilha.truncate(i);
                }
                self.fase = if c == b'>' { 0 } else { 5 };
            }
            5 if c == b'>' => self.fase = 0,
            6 if c == b'"' => self.fase = 3,
            _ => {}
        }
        self.ant = c;
    }
    fn valor(&self, a: usize) -> u32 {
        self.pilha.iter().rev().take(a).fold((self.fase == 4) as u32, |h, &x| mix(h.rotate_left(5), x))
    }
}

#[derive(Clone, Copy, Default)]
pub struct Casa {
    p: usize,
    pub n: u32,
    min: usize,
    pub e: u32,      // byte previsto
    pub hist: u32, // acertos recentes da mesma origem, um bit por byte
    segue: bool, // há uma origem, mesmo que o último byte tenha errado
    lugar: usize, // onde mora o contexto que terminava um byte atrás, já pedido à memória
}

/// Uma fórmula que aponta o próximo byte. O que se aprende é quando ela acerta, não o valor.
#[derive(Clone, Copy, Default)]
pub struct Regra {
    pub e: u32,
    pub hist: u32,
    pub media: u32,
    seguidos: u32,
    pub chave: usize,
}

/// O último byte que veio depois de um contexto e quantas vezes seguidas ele se repetiu.
#[derive(Clone, Copy, Default)]
pub struct Ultimo {
    lugar: u32,
    selo: u32,
    pub e: u32, // byte | 256, ou 0 em contexto novo
    n: u32,
    hist: u32, // acertos recentes
}
/// Confianças distintas de cada `ult`: repetições e os dois últimos acertos.
pub const VEZES: usize = 256;
impl Ultimo {
    #[inline(always)]
    pub fn confianca(&self) -> usize {
        (self.n.min(63) << 2 | self.hist & 3) as usize
    }
}

/// Índices das três leituras da regra: média de acertos, últimos seis acertos e chave dada.
pub const LEITURAS: [usize; 4] = [0, 16 * 8, 16 * 8 + 64 * 8, 16 * 8 + 64 * 8 + 1024 * 8];
pub const FORCAS: usize = 32;

/// Com um casamento de pelo menos FIRME bytes, uma decisão só pode confirmar os próximos SALTO. Ela só
/// é oferecida quando a chance de dar certo, observada em casos parecidos, chega à que o programa pede.
pub const FIRME: u32 = 64;
pub const SALTO: usize = 64;
pub const ERROS: usize = 16;

pub fn forca(n: u32) -> usize {
    (if n < 16 { n } else { (16 + ((n - 16) >> 3)).min(31) }) as usize
}

/// Programa preparado. O endereço de um contexto é uma soma de produtos: cada parcela lê uma
/// palavra de 64 bits, aplica uma máscara e multiplica por um fator ímpar próprio.
#[derive(Clone)]
struct Receita {
    parcelas: Vec<Parcela>,
    demais: Vec<Termo>, // o que não cabe em máscara é calculado antes, uma vez por byte
    palavras: [u64; 64],
    inicio: [u64; MAX_CTX],
}

#[derive(Clone, Copy)]
struct Parcela {
    contexto: u32,
    palavra: u32,
    mascara: u64,
    fator: u64,
}

const LIVRES: usize = 17; // primeiras posições de `palavras` têm uso fixo

impl Receita {
    fn nova(ctx: &[Vec<Termo>]) -> Self {
        let mut r = Receita { parcelas: vec![], demais: vec![], palavras: [0; 64], inicio: [0; MAX_CTX] };
        let mut m = 0x9E37_79B9_7F4A_7C15u64;
        let mut sorteio = || {
            m = (m ^ m >> 29).wrapping_mul(0xBF58_476D_1CE4_E5B9).wrapping_add(0x94D0_49BB_1331_11EB);
            (m ^ m >> 32) | 1
        };
        for (i, c) in ctx.iter().enumerate() {
            r.inicio[i] = sorteio();
            for t in c.iter().filter(|t| !matches!(t.op, ULT | QUEDA)) {
                let b = |n: u32| u64::MAX >> (64 - 8 * n);
                let lidas = match t.op {
                    0 if t.a == 0 => vec![],
                    0 if t.a <= 8 => vec![(0, b(t.a))],
                    0 if t.a <= 16 => vec![(0, u64::MAX), (1, b(t.a - 8))],
                    1 if t.a <= 8 => vec![(0, (MASCARAS[t.b as usize] as u64) << (8 * (t.a - 1)))],
                    3 => vec![(3 + t.a as usize, u64::MAX)],
                    4 => vec![(2, u64::MAX >> (64 - 4 * t.a))],
                    5 => vec![(11, u64::MAX)],
                    7 => vec![(10, u64::MAX)],
                    9 => vec![(13, b(t.a))],
                    10 => vec![(7, u64::MAX)],
                    11 => vec![(13 + t.a as usize, b(t.b))],
                    17 => vec![(8, u64::MAX)],
                    18 => vec![(9, u64::MAX)],
                    22 => vec![(12, u64::MAX)],
                    _ => {
                        let j = r.demais.iter().position(|x| x == t).unwrap_or(r.demais.len());
                        if j < r.demais.len() || LIVRES + j < r.palavras.len() {
                            if j == r.demais.len() {
                                r.demais.push(*t);
                            }
                            vec![(LIVRES + j, u64::MAX)]
                        } else {
                            vec![] // além do espaço: o programa perde a parcela, igual nos dois lados
                        }
                    }
                };
                for (palavra, mascara) in lidas {
                    r.parcelas.push(Parcela { contexto: i as u32, palavra: palavra as u32, mascara, fator: sorteio() });
                }
            }
        }
        r
    }
}

/// Fornece, a cada byte, os endereços dos contextos, os bytes esperados e os seletores.
/// É comum a todos os previsores: eles só diferem no que fazem com esses valores.
#[derive(Clone)]
pub struct Fonte {
    pub mem: Memoria,
    receita: Receita,
    pub hash: [u32; MAX_CTX],
    pub nc: usize,
    pub casas: [Casa; 2],
    tabcasa: [Vec<u32>; 2],
    pub ultimos: Vec<Ultimo>,
    tabult: Vec<u32>, // selo de 16 bits, byte e repetições
    pub regras: Vec<Regra>,
    formulas: Vec<Vec<Termo>>,
    sel: Vec<Termo>,
    dom: [u32; MAX_SEL],
    pub porbit: [bool; MAX_SEL],
    pub ativo: [usize; MAX_SEL],
    pub n: usize,
    certo: u16,
    chances: [u16; 128], // de um salto dar certo, por duração do casamento e últimos quatro resultados
    ultimos4: usize,
    ensaio: Option<usize>, // chance em observação: nada foi gravado, só se confere se teria dado certo
    espera: usize,         // fim dos bytes em observação ou do salto recusado
    frio: bool,    // o que se esperava do byte que chega ficou para trás em um salto
}

impl Casa {
    /// Confere o byte n - 1, que acabou de chegar, com a origem. Depois de um erro ela continua
    /// valendo, com menos confiança.
    #[inline(always)]
    fn seguir(&mut self, buf: &[u8], n: usize) {
        if self.segue {
            let ok = buf[self.p] == buf[n - 1];
            self.p += 1;
            self.n = if ok { (self.n + 1).min(65535) } else { 0 };
            self.hist = self.hist << 1 | ok as u32;
            if self.hist & 0xFF == 0 {
                self.segue = false;
            }
        }
    }
    /// Lugar do contexto que termina em n, sem o byte que ainda vai chegar.
    #[inline(always)]
    fn situar(&mut self, buf: &[u8], n: usize, c8: u64, linhas: usize) {
        if n + 1 >= self.min {
            self.lugar = resumo(&buf[n + 1 - self.min..n], c8) & (linhas - 1);
        }
    }
}

/// Resumo dos bytes que terminam na posição corrente. `c8` traz os oito últimos.
#[inline(always)]
fn resumo(b: &[u8], c8: u64) -> usize {
    const K: u64 = 0x9E37_79B9_7F4A_7C15;
    let l = b.len();
    let h = if l <= 8 {
        (c8 & u64::MAX >> (64 - 8 * l)).wrapping_mul(K)
    } else {
        let ler = |i: usize| u64::from_le_bytes(b[i..i + 8].try_into().unwrap());
        let mut h = c8.wrapping_mul(K);
        let mut i = 0;
        while i + 8 < l {
            h = (h ^ h >> 32 ^ ler(i)).wrapping_mul(K);
            i += 8;
        }
        h
    };
    (h >> 40 ^ h >> 20) as usize
}

pub fn dominio(t: &Termo) -> usize {
    match t.op {
        0 if t.a == 0 => 256,
        0 | 1 => 256,
        2 => t.a.min(256) as usize,
        5 | 7 | 17 => 64,
        4 if t.a == 1 => 16,
        9 => 256,
        16 => 65,
        20 => 192,
        18 => FORCAS + 1,
        24 => 16,
        _ => 256,
    }
}

impl Fonte {
    pub fn nova(pr: &Programa, total: usize) -> Self {
        let nr = pr.ctx.iter().filter(|c| c[0].op == ESP).count();
        let nu = pr.ctx.iter().filter(|c| c[0].op == ULT).count();
        let nc = pr.ctx.len() - nr - nu;
        let logu = (usize::BITS - (total * nu / 2).leading_zeros()).clamp(10, 22);
        let logc = (usize::BITS - total.max(1024).leading_zeros()).min(22) as usize;
        let casa = |k: usize| Casa { min: pr.casa[k] as usize, ..Default::default() };
        let (mut porbit, mut dom) = ([false; MAX_SEL], [1; MAX_SEL]);
        for (k, s) in pr.sel.iter().enumerate() {
            porbit[k] = s.op == 0 && s.a == 0;
            dom[k] = dominio(s) as u32;
        }
        let mut f = Fonte {
            mem: Memoria::nova(pr),
            receita: Receita::nova(&pr.ctx[..nc + nu]),
            hash: [0; MAX_CTX],
            nc,
            casas: [casa(0), casa(1)],
            tabcasa: [vec![0; 1 << logc], vec![0; 1 << logc]],
            ultimos: vec![Ultimo::default(); nu],
            tabult: vec![0; if nu > 0 { 1 << logu } else { 1 }],
            regras: vec![Regra::default(); nr],
            formulas: pr.ctx[nc + nu..].to_vec(),
            sel: pr.sel.clone(),
            dom,
            porbit,
            ativo: [0; MAX_SEL],
            n: 0,
            certo: pr.certo,
            chances: [60_000; 128],
            ultimos4: 15,
            ensaio: None,
            espera: 0,
            frio: false,
        };
        f.preparar(&[]);
        f
    }

    /// Recebe o byte que acabou de ser conhecido, já no fim de `buf`.
    #[inline(always)]
    pub fn avancar(&mut self, buf: &[u8]) {
        self.n += 1;
        self.mem.avancar(buf, self.n);
        self.preparar(buf);
    }

    /// Origem de um salto que vale a pena oferecer e a chance, em 2^-22, de ele dar certo.
    #[inline(always)]
    pub fn oferta(&mut self, resta: usize) -> Option<(usize, u32)> {
        let [a, b] = self.casas;
        let c = if b.n >= a.n { b } else { a };
        if let Some(i) = self.ensaio {
            if c.n >= FIRME && self.n < self.espera {
                return None;
            }
            self.anotar(i, c.n >= FIRME);
            self.ensaio = None;
        }
        if c.n < FIRME || self.n < self.espera {
            return None;
        }
        let i = self.indice();
        if self.chances[i] >= self.certo && resta >= SALTO {
            return Some((c.p, (self.chances[i] as u32) << 6));
        }
        self.ensaio = Some(i);
        self.espera = self.n + SALTO;
        None
    }

    #[inline(always)]
    fn indice(&self) -> usize {
        (self.casas[0].n.max(self.casas[1].n) / FIRME).ilog2().min(7) as usize * 16 + self.ultimos4
    }

    #[inline(always)]
    fn anotar(&mut self, i: usize, deu: bool) {
        let v = &mut self.chances[i];
        *v = if deu { *v + (65_504 - *v >> 5) } else { *v - (*v - 32 >> 5) };
        self.ultimos4 = (self.ultimos4 << 1 | deu as usize) & 15;
    }

    /// O salto oferecido foi recusado: há um erro nos próximos bytes.
    pub fn recusar(&mut self) {
        self.anotar(self.indice(), false);
        self.espera = self.n + SALTO;
    }

    /// Depois de uma recusa e até o erro aparecer: quão perto está o fim dos SALTO bytes, de 0 a 12.
    #[inline(always)]
    pub fn aviso(&self, c: &Casa) -> Option<usize> {
        let r = self.espera.wrapping_sub(self.n);
        (r.wrapping_sub(1) < SALTO && c.n >= FIRME && self.ensaio.is_none()).then(|| {
            let e = r.ilog2() as usize;
            2 * e + (r << 1 >> e & 1)
        })
    }

    /// Passa por cima dos SALTO bytes no fim de `buf`, que vieram como o casamento previa. Só anda o
    /// que depende de todos os bytes. O último prepara a próxima previsão.
    pub fn saltar(&mut self, buf: &[u8]) {
        self.anotar(self.indice(), true);
        while self.n + 1 < buf.len() {
            self.n += 1;
            self.mem.avancar(buf, self.n);
            for c in &mut self.casas {
                c.seguir(buf, self.n);
            }
            let w = &mut self.receita.palavras;
            w[1] = w[1] << 8 | w[0] >> 56;
            w[0] = self.mem.c8;
        }
        for (c, t) in self.casas.iter_mut().zip(&self.tabcasa) {
            c.situar(buf, self.n, self.mem.c8, t.len());
        }
        self.frio = true;
        self.avancar(buf);
        self.frio = false;
    }

    #[inline(always)]
    fn preparar(&mut self, buf: &[u8]) {
        let n = self.n;
        // Casamentos longos.
        for k in 0..2 {
            let c = &mut self.casas[k];
            let tabela = &mut self.tabcasa[k];
            if n > 0 {
                c.seguir(buf, n);
            }
            // A tabela é consultada um byte depois do pedido: o byte novo já serve de conferência.
            if n >= c.min {
                let q = std::mem::replace(&mut tabela[c.lugar], n as u32 - 1) as usize;
                if c.n == 0 && q > 0 && buf[q] == buf[n - 1] {
                    let mut l = 1;
                    while l < 400 && l <= q && buf[q - l] == buf[n - 1 - l] {
                        l += 1;
                    }
                    if l >= c.min.min(6) {
                        if !c.segue || c.p != q + 1 {
                            c.hist = 0xFFFF;
                        }
                        c.n = l as u32;
                        c.p = q + 1;
                        c.segue = true;
                    }
                }
            }
            c.situar(buf, n, self.mem.c8, tabela.len());
            if n + 1 >= c.min {
                #[cfg(target_arch = "x86_64")]
                unsafe {
                    use core::arch::x86_64::*;
                    _mm_prefetch::<_MM_HINT_T0>(tabela.as_ptr().add(c.lugar) as *const i8);
                }
            }
            c.e = if c.segue { buf[c.p] as u32 | 256 } else { 0 };
        }
        let melhor = if self.casas[1].n > 0 || !self.casas[0].segue { self.casas[1] } else { self.casas[0] };
        let aviso = self.aviso(&melhor);
        let casa = match aviso {
            _ if !melhor.segue => 0x1_0000,
            Some(r) => 0x1000 | (melhor.e & 255) << 4 | r as u32,
            None => (melhor.e & 255) << 4 | (forca(melhor.n) as u32 >> 1),
        };
        let (r, m) = (&mut self.receita, &self.mem);
        let w = &mut r.palavras;
        w[1] = w[1] << 8 | w[0] >> 56; // bytes 9 a 16
        w[0] = m.c8;
        w[2] = m.classes;
        for k in 0..4 {
            w[3 + k] = m.palavras[k] as u64;
        }
        w[7] = m.chave as u64;
        w[8] = m.corrida.min(255) as u64;
        w[9] = casa as u64;
        w[10] = m.campos[0].len() as u64;
        w[11] = (n - m.linha).min(1023) as u64;
        w[12] = m.hlinha as u64;
        w[13] = m.topo as u64;
        for k in 0..3 {
            w[14 + k] = m.ind[k][m.indpos[k]] as u64;
        }
        for (k, t) in r.demais.iter().enumerate() {
            w[LIVRES + k] = m.valor(buf, n, t, casa) as u64;
        }
        let mut h = r.inicio;
        for p in &r.parcelas {
            unsafe {
                let v = r.palavras.get_unchecked(p.palavra as usize) & p.mascara;
                let a = h.get_unchecked_mut(p.contexto as usize);
                *a = a.wrapping_add(v.wrapping_mul(p.fator));
            }
        }
        for (h, d) in h.iter().zip(self.hash.iter_mut()) {
            *d = (h >> 32) as u32 ^ (*h as u32 >> 7);
        }
        self.lembrar(buf);
        self.regrar(buf, casa);
        for (k, s) in self.sel.iter().enumerate() {
            self.ativo[k] = if self.porbit[k] {
                0 // índice pelo prefixo do byte, ajustado a cada bit
            } else if s.op == 18 {
                if aviso.is_some() { FORCAS } else { forca(melhor.n) }
            } else {
                (self.mem.valor(buf, n, s, casa) % self.dom[k]) as usize
            };
        }
    }

    /// Guarda o byte que chegou em cada contexto `ult` e pede à memória o lugar do próximo.
    #[inline(always)]
    fn lembrar(&mut self, buf: &[u8]) {
        let folga = self.tabult.len().leading_zeros() + 1 - (usize::BITS - 32);
        for (k, u) in self.ultimos.iter_mut().enumerate() {
            if let Some(&c) = buf.last().filter(|_| !self.frio) {
                let ok = u.e == c as u32 | 256;
                if u.e != 0 {
                    u.hist = u.hist << 1 | ok as u32;
                }
                let n = if ok { (u.n + 1).min(255) } else { 1 };
                self.tabult[u.lugar as usize] = u.selo | (c as u32) << 8 | n;
            }
            let g = mix(self.hash[self.nc + k], 0x7A1C_E68D);
            u.lugar = g.wrapping_mul(0x2545_F491) >> folga;
            u.selo = g << 16;
            #[cfg(target_arch = "x86_64")]
            unsafe {
                use core::arch::x86_64::*;
                _mm_prefetch::<_MM_HINT_T0>(self.tabult.as_ptr().add(u.lugar as usize) as *const i8);
            }
        }
    }

    /// Lê o que `lembrar` pediu. Fica para depois do aprendizado, quando a memória já respondeu.
    #[inline(always)]
    pub fn recordar(&mut self) {
        for u in &mut self.ultimos {
            let v = self.tabult[u.lugar as usize];
            let vale = (v ^ u.selo) >> 16 == 0 && v & 255 != 0;
            (u.e, u.n) = if vale { (v >> 8 & 255 | 256, v & 255) } else { (0, 0) };
        }
    }

    /// Confere as regras com o byte que chegou e calcula o que cada uma espera a seguir.
    #[inline(always)]
    fn regrar(&mut self, buf: &[u8], casa: u32) {
        let n = self.n;
        for k in 0..self.regras.len() {
            let r = &mut self.regras[k];
            if n > 0 && !self.frio {
                let ok = (r.e == buf[n - 1] as u32) as u32;
                r.hist = r.hist << 1 | ok;
                r.media = (r.media as i32 + (((ok * 65535) as i32 - r.media as i32) >> 5)) as u32;
                r.seguidos = if ok == 1 { r.seguidos + 1 } else { 0 };
            }
            if k < 8 {
                self.mem.sorte[k] = (forca(r.seguidos) as u32).min(15);
            }
        }
        for k in 0..self.regras.len() {
            let f = &self.formulas[k];
            let v = self.mem.valor(buf, n, &f[1], casa);
            let mut h = v >> 8;
            for t in &f[2..] {
                h = mix(h.rotate_left(9), self.mem.valor(buf, n, t, casa).wrapping_add(t.op as u32 + 1));
            }
            let r = &mut self.regras[k];
            r.e = v & 255;
            r.chave = ((if f.len() > 2 { mix(h, 0) >> 24 } else { h & 255 }) << 2 | r.hist & 3) as usize;
        }
    }
}
