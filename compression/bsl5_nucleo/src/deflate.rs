//! Fluxos deflate como programa gerador: texto original + parâmetros do zlib + correções.
//!
//! Implementação própria do comportamento publicado do zlib (Gailly e Adler) nos níveis 1 a 9.
//! O fluxo é relido, o casador é simulado sobre o texto e só as divergências são gravadas.
//! Uma variante com mínimo de 4 bytes aproxima geradores como os do Go e do zlib-ng. O que ela
//! errar vira correção: comprimento e posto da origem entre as que servem, da mais recente à mais antiga.

use crate::programa::{Leitor, Res};
use std::borrow::Cow;
use std::cell::OnceCell;
use std::sync::atomic::{AtomicUsize, Ordering::Relaxed};

const MINC: usize = 3;
const MAXC: usize = 258;
const LB: [u16; 29] = [3, 4, 5, 6, 7, 8, 9, 10, 11, 13, 15, 17, 19, 23, 27, 31, 35, 43, 51, 59, 67, 83, 99, 115, 131, 163, 195, 227, 258];
const LX: [u8; 29] = [0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 0];
const DB: [u16; 30] = [1, 2, 3, 4, 5, 7, 9, 13, 17, 25, 33, 49, 65, 97, 129, 193, 257, 385, 513, 769, 1025, 1537, 2049, 3073, 4097, 6145, 8193, 12289, 16385, 24577];
const DX: [u8; 30] = [0, 0, 0, 0, 1, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 8, 8, 9, 9, 10, 10, 11, 11, 12, 12, 13, 13];
const ORDEM: [usize; 19] = [16, 17, 18, 0, 8, 7, 9, 6, 10, 5, 11, 4, 12, 3, 13, 2, 14, 1, 15];
/// bom, preguiça, suficiente, cadeia. O nível 0 imita geradores que olham uma só origem.
const NIVEL: [[usize; 4]; 10] = [
    [4, 0, 258, 1], [4, 4, 8, 4], [4, 5, 16, 8], [4, 6, 32, 32], [4, 4, 16, 16],
    [8, 16, 32, 32], [8, 16, 128, 128], [8, 32, 128, 256], [32, 128, 258, 1024], [32, 258, 258, 4096],
];

#[derive(Clone, Copy, PartialEq, Debug)]
struct Token {
    len: u16, // 0 = literal
    dist: u16,
}

struct Bits<'a> {
    d: &'a [u8],
    p: usize, // em bits
}
impl<'a> Bits<'a> {
    fn ler(&mut self, n: u32) -> Res<u32> {
        let mut v = 0;
        for i in 0..n {
            let b = *self.d.get(self.p >> 3).ok_or("fim")?;
            v |= ((b >> (self.p & 7) & 1) as u32) << i;
            self.p += 1;
        }
        Ok(v)
    }
}

#[derive(Default)]
struct Saida {
    v: Vec<u8>,
    ac: u64,
    n: u32,
}
impl Saida {
    fn por(&mut self, v: u32, n: u32) {
        self.ac |= (v as u64) << self.n;
        self.n += n;
        while self.n >= 8 {
            self.v.push(self.ac as u8);
            self.ac >>= 8;
            self.n -= 8;
        }
    }
    fn alinhar(&mut self) {
        if self.n > 0 {
            self.v.push(self.ac as u8);
            self.ac = 0;
            self.n = 0;
        }
    }
    fn bits(&self) -> usize {
        self.v.len() * 8 + self.n as usize
    }
}

struct Huff {
    cont: [u16; 16],
    sim: Vec<u16>,
}
impl Huff {
    fn nova(l: &[u8]) -> Res<Self> {
        let mut cont = [0u16; 16];
        for &x in l {
            cont[x as usize] += 1;
        }
        cont[0] = 0;
        let mut sobra = 1i32;
        for i in 1..16 {
            sobra = sobra * 2 - cont[i] as i32;
            if sobra < 0 {
                return Err("código impossível");
            }
        }
        if sobra > 0 && cont.iter().sum::<u16>() > 1 {
            return Err("código incompleto");
        }
        let mut pos = [0u16; 16];
        for i in 1..16 {
            pos[i] = pos[i - 1] + cont[i - 1];
        }
        let mut sim = vec![0u16; l.len()];
        for (i, &x) in l.iter().enumerate() {
            if x > 0 {
                sim[pos[x as usize] as usize] = i as u16;
                pos[x as usize] += 1;
            }
        }
        Ok(Huff { cont, sim })
    }
    fn ler(&self, b: &mut Bits) -> Res<usize> {
        let (mut cod, mut pri, mut ini) = (0i32, 0i32, 0i32);
        for k in 1..16 {
            let byte = *b.d.get(b.p >> 3).ok_or("fim")?;
            cod |= (byte >> (b.p & 7) & 1) as i32;
            b.p += 1;
            let c = self.cont[k] as i32;
            if cod - c < pri {
                return Ok(self.sim[(ini + cod - pri) as usize] as usize);
            }
            ini += c;
            pri = (pri + c) << 1;
            cod <<= 1;
        }
        Err("código inválido")
    }
}

struct Bloco {
    tipo: u32,
    simbolos: usize, // tokens. Em bloco cru, cada byte conta como um literal
    cab: (usize, usize), // bits do cabeçalho dinâmico
}

struct Fluxo {
    texto: Vec<u8>,
    tokens: Vec<Token>,
    blocos: Vec<Bloco>,
    fim: usize,
    enchimento: u32,
}

fn fixas() -> (Vec<u8>, Vec<u8>) {
    let l = (0..288).map(|i| if i < 144 { 8 } else if i < 256 { 9 } else if i < 280 { 7 } else { 8 }).collect();
    (l, vec![5u8; 32])
}

fn abrir(d: &[u8], limite: usize) -> Res<Fluxo> {
    let mut b = Bits { d, p: 0 };
    let mut f = Fluxo { texto: Vec::new(), tokens: Vec::new(), blocos: Vec::new(), fim: 0, enchimento: 0 };
    loop {
        let ultimo = b.ler(1)?;
        let tipo = b.ler(2)?;
        match tipo {
            0 => {
                let resto = (8 - (b.p & 7)) & 7;
                if b.ler(resto as u32)? != 0 {
                    return Err("enchimento interno");
                }
                let n = b.ler(16)?;
                if n ^ 0xFFFF != b.ler(16)? {
                    return Err("bloco cru");
                }
                let i = b.p >> 3;
                f.texto.extend_from_slice(d.get(i..i + n as usize).ok_or("fim")?);
                b.p += 8 * n as usize;
                f.tokens.extend((0..n).map(|_| Token { len: 0, dist: 0 }));
                f.blocos.push(Bloco { tipo, simbolos: n as usize, cab: (0, 0) });
            }
            1 | 2 => {
                let ini = b.p;
                let (l, ds) = if tipo == 1 {
                    let (l, ds) = fixas();
                    (l, ds)
                } else {
                    let (nl, nd, nc) = (b.ler(5)? as usize + 257, b.ler(5)? as usize + 1, b.ler(4)? as usize + 4);
                    if nl > 286 || nd > 30 {
                        return Err("contagens");
                    }
                    let mut c = [0u8; 19];
                    for &o in &ORDEM[..nc] {
                        c[o] = b.ler(3)? as u8;
                    }
                    let h = Huff::nova(&c)?;
                    let mut v: Vec<u8> = Vec::with_capacity(nl + nd);
                    while v.len() < nl + nd {
                        let s = h.ler(&mut b)?;
                        let (x, k) = match s {
                            0..=15 => (s as u8, 1),
                            16 => (*v.last().ok_or("repetição")?, 3 + b.ler(2)?),
                            17 => (0, 3 + b.ler(3)?),
                            _ => (0, 11 + b.ler(7)?),
                        };
                        for _ in 0..k {
                            v.push(x);
                        }
                    }
                    if v.len() != nl + nd || v[256] == 0 {
                        return Err("comprimentos");
                    }
                    let ds = v.split_off(nl);
                    (v, ds)
                };
                let cab = (ini, b.p);
                let (hl, hd) = (Huff::nova(&l)?, Huff::nova(&ds)?);
                let t0 = f.tokens.len();
                loop {
                    let s = hl.ler(&mut b)?;
                    if s < 256 {
                        f.texto.push(s as u8);
                        f.tokens.push(Token { len: 0, dist: 0 });
                    } else if s == 256 {
                        break;
                    } else {
                        if s > 285 {
                            return Err("símbolo");
                        }
                        let n = LB[s - 257] as u32 + b.ler(LX[s - 257] as u32)?;
                        let q = hd.ler(&mut b)?;
                        if q > 29 {
                            return Err("distância");
                        }
                        let dist = DB[q] as u32 + b.ler(DX[q] as u32)?;
                        let p = f.texto.len();
                        if dist as usize > p || (s == 284 && n == 258) {
                            return Err("distância");
                        }
                        for i in 0..n as usize {
                            f.texto.push(f.texto[p - dist as usize + i]);
                        }
                        f.tokens.push(Token { len: n as u16, dist: dist as u16 });
                    }
                    if f.texto.len() > limite {
                        return Err("limite");
                    }
                }
                f.blocos.push(Bloco { tipo, simbolos: f.tokens.len() - t0, cab });
            }
            _ => return Err("tipo"),
        }
        if ultimo == 1 {
            break;
        }
    }
    let resto = (8 - (b.p & 7)) & 7;
    f.enchimento = b.ler(resto as u32)?;
    f.fim = b.p >> 3;
    Ok(f)
}

#[derive(Clone, Copy, PartialEq, Debug)]
struct Param {
    nivel: usize,
    mem: usize,
    filtrado: bool,
    janela: usize,
    min4: bool,
}
impl Param {
    fn byte(&self) -> u8 {
        (self.nivel | (self.mem - 8) << 4 | (self.filtrado as usize) << 5 | (self.min4 as usize) << 6) as u8
    }
    fn ler(b: u8, janela: usize) -> Res<Self> {
        let b = b as usize;
        let q = Param { nivel: b & 15, mem: 8 + (b >> 4 & 1), filtrado: b >> 5 & 1 == 1, min4: b >> 6 & 1 == 1, janela };
        if q.nivel <= 9 && (9..=15).contains(&janela) && b < 128 { Ok(q) } else { Err("receita inválida") }
    }
    fn minimo(&self) -> usize {
        if self.min4 { 4 } else { MINC }
    }
}

/// Bytes iguais a partir de a e de b, com a < b e no máximo `teto`, que cabe no texto.
#[inline(always)]
fn iguais(x: &[u8], a: usize, b: usize, teto: usize) -> usize {
    let mut l = 0;
    while l + 8 <= teto {
        let ler = |i: usize| u64::from_le_bytes(x[i..i + 8].try_into().unwrap());
        let d = ler(a + l) ^ ler(b + l);
        if d != 0 {
            return l + d.trailing_zeros() as usize / 8;
        }
        l += 8;
    }
    while l < teto && x[a + l] == x[b + l] {
        l += 1;
    }
    l
}

/// Lugar dos primeiros bytes a partir de p na tabela de cabeças.
#[inline(always)]
fn espalhar(x: &[u8], p: usize, q: &Param) -> usize {
    if q.min4 {
        return (u32::from_be_bytes([x[p], x[p + 1], x[p + 2], x[p + 3]]).wrapping_mul(0x1E35_A7BD) >> 15) as usize;
    }
    let bits = q.mem + 7;
    let d = (bits + 2) / 3;
    ((x[p] as usize) << (2 * d) ^ (x[p + 1] as usize) << d ^ x[p + 2] as usize) & ((1 << bits) - 1)
}
fn cabecas(q: &Param) -> Vec<i32> {
    vec![-1; if q.min4 { 1 << 17 } else { 1 << (q.mem + 7) }]
}

/// Cadeias de um texto inteiro: a origem anterior de cada posição. Nos níveis preguiçosos toda posição entra
/// na tabela, então elas dependem só do texto e servem à simulação a partir de qualquer ponto.
fn encadear(x: &[u8], q: &Param) -> Vec<i32> {
    let (mut cab, mut ant) = (cabecas(q), vec![-1; x.len()]);
    for p in 0..(x.len() + 1).saturating_sub(q.minimo()) {
        let c = &mut cab[espalhar(x, p, q)];
        ant[p] = *c;
        *c = p as i32;
    }
    ant
}

/// O casador do zlib, obrigado a seguir os tokens reais.
struct Casador<'a> {
    x: &'a [u8],
    q: Param,
    cab: Vec<i32>, // vazia quando as cadeias já vieram prontas
    ant: Cow<'a, [i32]>,
    ins: usize,
    guardado: Option<(usize, usize, usize)>, // posição, comprimento, distância
}

impl<'a> Casador<'a> {
    /// Níveis rápidos montam as próprias cadeias, porque o que entra nelas depende dos tokens.
    fn novo(x: &'a [u8], q: Param) -> Self {
        Casador { x, q, cab: cabecas(&q), ant: vec![-1; x.len()].into(), ins: 0, guardado: None }
    }
    fn pronto(x: &'a [u8], q: Param, ant: &'a [i32]) -> Self {
        Casador { x, q, cab: vec![], ant: ant.into(), ins: 0, guardado: None }
    }
    /// Cabeça da cadeia desta posição, que entra na tabela se as cadeias ainda não estão prontas.
    #[inline]
    fn topo(&mut self, p: usize) -> i32 {
        if self.cab.is_empty() {
            return self.ant[p];
        }
        if p + self.q.minimo() > self.x.len() {
            return -1;
        }
        let v = std::mem::replace(&mut self.cab[espalhar(self.x, p, &self.q)], p as i32);
        self.ant.to_mut()[p] = v;
        v
    }
    fn buscar(&self, p: usize, topo: i32, previo: usize) -> (usize, usize) {
        let (x, ant) = (self.x, &self.ant[..]);
        let min = self.q.minimo();
        let max = if self.q.min4 { 1usize << self.q.janela } else { (1usize << self.q.janela) - (MAXC + MINC + 1) };
        // O zlib nunca usa a posição 0 nem, na cadeia, a origem exatamente no limite.
        let lim = if self.q.min4 { p.saturating_sub(max) as i32 - 1 } else { p.saturating_sub(max) as i32 };
        if topo < 0 || topo == 0 && !self.q.min4 || p - topo as usize > max {
            return (min - 1, 0);
        }
        let [bom, _, sufic, cadeia] = NIVEL[self.q.nivel];
        let resta = x.len() - p;
        let mut n = if previo >= bom { cadeia >> 2 } else { cadeia };
        let sufic = sufic.min(resta);
        let (mut melhor, mut onde) = (previo, 0usize);
        let mut c = topo as usize;
        let teto = resta.min(MAXC);
        if melhor >= teto {
            return (resta.min(melhor), 0); // nada pode ser maior
        }
        // Só pode ser maior quem repete também os bytes que terminam no de número `melhor`: até quatro de uma
        // vez. Com menos de quatro bytes no texto, um a um.
        let ler = |i: usize| unsafe { (x.as_ptr().add(i) as *const u32).read_unaligned() };
        let filtro = |melhor: usize| if melhor >= 3 { (melhor - 3, u32::MAX) } else { (0, u32::MAX >> (8 * (3 - melhor))) };
        let largo = resta >= 4;
        let (mut em, mut quais) = filtro(melhor);
        let mut alvo = if largo { ler(p + em) & quais } else { 0 };
        loop {
            // c < p e em + 4 <= resta: tudo dentro do texto. As cadeias só guardam posições já inseridas.
            if !largo || ler(c + em) & quais == alvo {
                let l = iguais(x, c, p, teto);
                if l > melhor && !(self.q.min4 && l == 4 && p - c > 4096) {
                    melhor = l;
                    onde = p - c;
                    if l >= sufic {
                        break;
                    }
                    if largo {
                        (em, quais) = filtro(melhor);
                        alvo = ler(p + em) & quais;
                    }
                }
            }
            let prox = unsafe { *ant.get_unchecked(c) };
            n -= 1;
            if prox <= lim || n == 0 {
                break;
            }
            c = prox as usize;
        }
        (melhor.min(resta), onde)
    }
    /// Avalia a posição como o modo preguiçoso faz.
    fn avaliar(&mut self, p: usize, previo: usize) -> (usize, usize) {
        let (topo, min) = (self.topo(p), self.q.minimo());
        self.ins = p + 1;
        if topo < 0 || previo >= NIVEL[self.q.nivel][1] {
            return (min - 1, 0);
        }
        let (l, d) = self.buscar(p, topo, previo);
        if d == 0 || l <= 5 && (self.q.filtrado || (l == MINC && d > 4096)) {
            return (min - 1, 0);
        }
        (l, d)
    }
    /// Aceita a própria escolha e avança.
    fn passo(&mut self, p: &mut usize) -> Token {
        let t = self.prever(*p);
        self.seguir(*p, t);
        *p += t.len.max(1) as usize;
        t
    }
    fn prever(&mut self, p: usize) -> Token {
        let (lit, min) = (Token { len: 0, dist: 0 }, self.q.minimo());
        if self.q.nivel < 4 {
            let topo = self.topo(p);
            self.ins = p + 1;
            let (l, d) = if topo >= 0 { self.buscar(p, topo, min - 1) } else { (0, 0) };
            return if l >= min && d > 0 { Token { len: l as u16, dist: d as u16 } } else { lit };
        }
        let (l, d) = match self.guardado {
            Some((q, l, d)) if q == p => (l, d),
            _ => self.avaliar(p, min - 1),
        };
        if l < min {
            return lit;
        }
        if p + 1 < self.x.len() {
            let (l1, d1) = self.avaliar(p + 1, l);
            if l1 > l {
                self.guardado = Some((p + 1, l1, d1));
                return lit;
            }
            self.guardado = Some((p + 1, min - 1, 0));
        }
        Token { len: l as u16, dist: d as u16 }
    }
    fn seguir(&mut self, p: usize, t: Token) {
        if t.len == 0 {
            return;
        }
        let fim = p + t.len as usize;
        if !self.cab.is_empty() && (self.q.nivel >= 4 || t.len as usize <= NIVEL[self.q.nivel][1]) {
            for i in self.ins..fim {
                self.topo(i);
            }
        }
        self.ins = fim;
        self.guardado = None;
    }
}

/// Percorre as origens que casam pelo menos `len` bytes. Para no posto ou na distância pedida.
fn origem(x: &[u8], ant: &[i32], p: usize, len: usize, quer: impl Fn(usize, usize) -> bool) -> Option<(usize, usize)> {
    let (mut c, mut posto) = (*ant.get(p)?, 0);
    for _ in 0..8192 {
        if c < 0 || p - c as usize > 32768 {
            return None;
        }
        let k = c as usize;
        if x[k + len - 1] == x[p + len - 1] && x[k..k + len] == x[p..p + len] {
            if quer(posto, p - k) {
                return Some((posto, p - k));
            }
            posto += 1;
        }
        c = ant[k];
    }
    None
}

/// Bytes de texto em cada parte de uma simulação paralela.
const PARTE: usize = 1 << 18;

/// Resultados de f(0) a f(n - 1), em ordem, com até `linhas` tarefas ao mesmo tempo.
fn repartir<T: Send>(n: usize, linhas: usize, f: impl Fn(usize) -> T + Sync) -> Res<Vec<T>> {
    if linhas < 2 || n < 2 {
        return Ok((0..n).map(f).collect());
    }
    let vez = AtomicUsize::new(0);
    let trabalhar = || {
        let proxima = || Some(vez.fetch_add(1, Relaxed)).filter(|&i| i < n);
        std::iter::from_fn(proxima).map(|i| (i, f(i))).collect::<Vec<_>>()
    };
    let feitos: Res<Vec<_>> = std::thread::scope(|s| {
        let v: Vec<_> = (0..linhas.min(n)).map(|_| s.spawn(trabalhar)).collect();
        v.into_iter().map(|t| t.join().map_err(|_| "falha na simulação")).collect()
    });
    let mut feitos: Vec<_> = feitos?.into_iter().flatten().collect();
    feitos.sort_unstable_by_key(|t| t.0);
    Ok(feitos.into_iter().map(|t| t.1).collect())
}

/// Tokens que o casador escolhe sozinho para o texto todo, em um nível preguiçoso.
///
/// Cada parte é simulada como se um casamento terminasse no começo dela. A emenda segue a simulação
/// verdadeira até as duas terminarem um casamento na mesma posição: dali em diante são iguais. O resultado
/// é o da simulação de ponta a ponta, com qualquer número de linhas.
fn escolher(x: &[u8], q: Param, linhas: usize) -> Res<Vec<Token>> {
    let ant = encadear(x, &q);
    let partes = repartir(x.len().div_ceil(PARTE), linhas, |k| {
        let (mut c, mut p, mut ts) = (Casador::pronto(x, q, &ant), k * PARTE, vec![]);
        while p < x.len().min((k + 1) * PARTE) {
            ts.push(c.passo(&mut p));
        }
        (ts, p, c.guardado)
    })?;
    let mut partes = partes.into_iter();
    let (mut tokens, mut p, guardado) = partes.next().unwrap_or_default();
    let mut c = Casador { guardado, ..Casador::pronto(x, q, &ant) };
    for (k, (ts, fim, guardado)) in partes.enumerate() {
        // Token da parte que começa em `aqui`, o primeiro que não ficou para trás.
        let (mut i, mut aqui) = (0, (k + 1) * PARTE);
        while p < fim {
            while aqui < p {
                aqui += ts[i].len.max(1) as usize;
                i += 1;
            }
            if aqui == p && c.guardado.is_none() && (i == 0 || ts[i - 1].len > 0) {
                tokens.extend_from_slice(&ts[i..]);
                (p, c.guardado) = (fim, guardado);
                break;
            }
            tokens.push(c.passo(&mut p));
        }
    }
    Ok(tokens)
}

/// Árvore de Huffman do zlib, com os mesmos desempates.
fn arvore(freq: &mut Vec<u32>, elems: usize, maxl: usize) -> (Vec<u8>, usize) {
    const H: usize = 573;
    let mut f = freq.clone();
    f.resize(2 * elems + 1, 0);
    let mut prof = vec![0u8; 2 * elems + 1];
    let mut pai = vec![0usize; 2 * elems + 1];
    let mut len = vec![0u8; 2 * elems + 1];
    let mut heap = vec![0usize; H + 1];
    let (mut n, mut topo) = (0usize, H);
    let mut maxc = -1i64;
    for i in 0..elems {
        if f[i] != 0 {
            n += 1;
            heap[n] = i;
            maxc = i as i64;
        }
    }
    while n < 2 {
        let no = if maxc < 2 { maxc += 1; maxc as usize } else { 0 };
        n += 1;
        heap[n] = no;
        f[no] = 1;
        freq[no] = 1;
    }
    let maxc = maxc as usize;
    fn desce(heap: &mut [usize], n: usize, f: &[u32], prof: &[u8], mut k: usize) {
        let menor = |a: usize, b: usize| f[a] < f[b] || (f[a] == f[b] && prof[a] <= prof[b]);
        let v = heap[k];
        let mut j = k << 1;
        while j <= n {
            if j < n && menor(heap[j + 1], heap[j]) {
                j += 1;
            }
            if menor(v, heap[j]) {
                break;
            }
            heap[k] = heap[j];
            k = j;
            j <<= 1;
        }
        heap[k] = v;
    }
    for k in (1..=n / 2).rev() {
        desce(&mut heap, n, &f, &prof, k);
    }
    let mut no = elems;
    loop {
        let a = heap[1];
        heap[1] = heap[n];
        n -= 1;
        desce(&mut heap, n, &f, &prof, 1);
        let b = heap[1];
        topo -= 1;
        heap[topo] = a;
        topo -= 1;
        heap[topo] = b;
        f[no] = f[a] + f[b];
        prof[no] = prof[a].max(prof[b]) + 1;
        pai[a] = no;
        pai[b] = no;
        heap[1] = no;
        no += 1;
        desce(&mut heap, n, &f, &prof, 1);
        if n < 2 {
            break;
        }
    }
    topo -= 1;
    heap[topo] = heap[1];
    let mut cont = vec![0i32; 17];
    let mut excesso = 0i32;
    len[heap[topo]] = 0;
    for h in topo + 1..H {
        let i = heap[h];
        let mut b = len[pai[i]] as usize + 1;
        if b > maxl {
            b = maxl;
            excesso += 1;
        }
        len[i] = b as u8;
        if i <= maxc {
            cont[b] += 1;
        }
    }
    if excesso > 0 {
        while excesso > 0 {
            let mut b = maxl - 1;
            while cont[b] == 0 {
                b -= 1;
            }
            cont[b] -= 1;
            cont[b + 1] += 2;
            cont[maxl] -= 1;
            excesso -= 2;
        }
        let mut h = H;
        for b in (1..=maxl).rev() {
            let mut k = cont[b];
            while k > 0 {
                h -= 1;
                let m = heap[h];
                if m > maxc {
                    continue;
                }
                len[m] = b as u8;
                k -= 1;
            }
        }
    }
    len.truncate(elems);
    (len, maxc)
}

fn codigos(len: &[u8]) -> Vec<u32> {
    let mut cont = [0u32; 16];
    for &l in len {
        cont[l as usize] += 1;
    }
    cont[0] = 0;
    let mut prox = [0u32; 17];
    for b in 1..16 {
        prox[b] = (prox[b - 1] + cont[b - 1]) << 1;
    }
    len.iter()
        .map(|&l| {
            if l == 0 {
                return 0;
            }
            let c = prox[l as usize];
            prox[l as usize] += 1;
            c.reverse_bits() >> (32 - l as u32)
        })
        .collect()
}

fn faixa(tab: &[u16], v: u16) -> usize {
    tab.partition_point(|&b| b <= v) - 1
}
fn cod_len(l: u16) -> usize {
    if l == 258 { 28 } else { faixa(&LB[..28], l) }
}

/// Sequência de comprimentos com repetições, como scan_tree e send_tree.
fn repetir(len: &[u8], maxc: usize, saida: &mut Vec<(u8, u32, u32)>) {
    let mut ant = -1i32;
    let mut prox = len[0] as i32;
    let mut n = 0;
    let (mut max, mut min) = if prox == 0 { (138, 3) } else { (7, 4) };
    for i in 0..=maxc {
        let cur = prox;
        prox = if i < maxc { len[i + 1] as i32 } else { 0xFFFF };
        n += 1;
        if n < max && cur == prox {
            continue;
        } else if n < min {
            for _ in 0..n {
                saida.push((cur as u8, 0, 0));
            }
        } else if cur != 0 {
            if cur != ant {
                saida.push((cur as u8, 0, 0));
                n -= 1;
            }
            saida.push((16, n - 3, 2));
        } else if n <= 10 {
            saida.push((17, n - 3, 3));
        } else {
            saida.push((18, n - 11, 7));
        }
        n = 0;
        ant = cur;
        (max, min) = if prox == 0 { (138, 3) } else if cur == prox { (6, 3) } else { (7, 4) };
    }
}

struct Plano {
    tipo: u32,
    len: Vec<u8>,
    dis: Vec<u8>,
    cab: Saida,
}

/// Sequência de comprimentos e a árvore que o zlib faria para ela.
fn resumir(len: &[u8], dis: &[u8], junto: bool) -> (Vec<(u8, u32, u32)>, Vec<u8>) {
    let mut seq = Vec::new();
    if junto {
        let v = [len, dis].concat();
        repetir(&v, v.len() - 1, &mut seq);
    } else {
        repetir(len, len.len() - 1, &mut seq);
        repetir(dis, dis.len() - 1, &mut seq);
    }
    let mut fc = vec![0u32; 19];
    for s in &seq {
        fc[s.0 as usize] += 1;
    }
    let (cl, _) = arvore(&mut fc, 19, 7);
    (seq, cl)
}

fn cabecalho(seq: &[(u8, u32, u32)], cl: &[u8], nl: usize, nd: usize) -> Saida {
    let mut mx = 18;
    while mx >= 3 && cl[ORDEM[mx]] == 0 {
        mx -= 1;
    }
    let mut cab = Saida::default();
    cab.por(nl as u32 - 257, 5);
    cab.por(nd as u32 - 1, 5);
    cab.por(mx as u32 + 1 - 4, 4);
    for &o in &ORDEM[..=mx] {
        cab.por(cl[o] as u32, 3);
    }
    let cc = codigos(cl);
    for &(s, v, n) in seq {
        cab.por(cc[s as usize], cl[s as usize] as u32);
        cab.por(v, n);
    }
    cab
}

/// Diferenças esparsas entre comprimentos reais e previstos: quantidade, saltos e valores.
fn diferencas(real: &[u8], prev: &[u8], o: &mut Vec<u8>) {
    let v: Vec<(usize, u8)> = real.iter().enumerate().map(|(i, &x)| (i, x.wrapping_sub(*prev.get(i).unwrap_or(&0)))).filter(|t| t.1 != 0).collect();
    por_var(o, v.len());
    let mut u = 0;
    for &(i, _) in &v {
        por_var(o, i - u);
        u = i;
    }
    o.extend(v.iter().map(|t| if t.1 < 128 { t.1 << 1 } else { (!t.1) << 1 | 1 }));
}
fn aplicar_diferencas(r: &mut Leitor, prev: &[u8], n: usize, teto: u8) -> Res<Vec<u8>> {
    let mut v = prev.to_vec();
    v.resize(n, 0);
    let k = r.var()? as usize;
    if k > n {
        return Err("diferenças demais");
    }
    let mut onde = Vec::with_capacity(k);
    let mut u = 0;
    for _ in 0..k {
        u += r.var()? as usize;
        onde.push(u);
    }
    for i in onde {
        let z = r.u8()?;
        let x = v.get_mut(i).ok_or("diferença fora da árvore")?;
        *x = x.wrapping_add(if z & 1 == 0 { z >> 1 } else { !(z >> 1) });
    }
    if v.iter().any(|&x| x > teto) {
        return Err("comprimento de código");
    }
    Ok(v)
}

/// Decide o tipo do bloco e monta o cabeçalho que o zlib escreveria.
fn planejar(tokens: &[Token], texto: &[u8], bytes: usize) -> Plano {
    let mut fl = vec![0u32; 286];
    let mut fd = vec![0u32; 30];
    let mut p = 0;
    for t in tokens {
        if t.len == 0 {
            fl[texto[p] as usize] += 1;
            p += 1;
        } else {
            fl[257 + cod_len(t.len)] += 1;
            fd[faixa(&DB, t.dist)] += 1;
            p += t.len as usize;
        }
    }
    fl[256] = 1;
    let (len, ml) = arvore(&mut fl, 286, 15);
    let (dis, md) = arvore(&mut fd, 30, 15);
    let (seq, cl) = resumir(&len[..=ml], &dis[..=md], false);
    let cab = cabecalho(&seq, &cl, ml + 1, md + 1);
    let corpo = |l: &[u8], d: &[u8]| -> usize {
        (0..286).map(|i| fl[i] as usize * (l[i] as usize + if i > 256 { LX[i - 257] as usize } else { 0 })).sum::<usize>()
            + (0..30).map(|i| fd[i] as usize * (d[i] as usize + DX[i] as usize)).sum::<usize>()
    };
    // As frequências forçadas a 1 não existem no fluxo, mas o zlib também não as conta.
    let dyn_ = (cab.bits() + corpo(&len, &dis) + 3 + 7) >> 3;
    let (lf, df) = fixas();
    let fix = (corpo(&lf[..286], &df) + 3 + 7) >> 3;
    let melhor = fix.min(dyn_);
    let tipo = if bytes + 4 <= melhor && bytes > 0 { 0 } else if fix <= dyn_ { 1 } else { 2 };
    Plano { tipo, len, dis, cab }
}

fn por_var(o: &mut Vec<u8>, mut n: usize) {
    while n > 127 {
        o.push(n as u8 | 128);
        n >>= 7;
    }
    o.push(n as u8);
}

/// Divergências entre o casador e os tokens de `de` até `ate`, a partir da posição p. Para quando passam do corte.
fn sondar(c: &mut Casador, f: &Fluxo, crus: &[bool], de: usize, ate: usize, mut p: usize, corte: usize) -> Vec<(usize, usize)> {
    let mut erros = vec![];
    for i in de..ate {
        let t = f.tokens[i];
        if c.prever(p) != t && !crus[i] {
            erros.push((i, p));
            if erros.len() > corte {
                break;
            }
        }
        c.seguir(p, t);
        p += t.len.max(1) as usize;
    }
    erros
}

/// Divergências no fluxo todo, em um nível preguiçoso. Depois de um casamento o casador não lembra de nada,
/// então as partes que começam ali podem ser conferidas em paralelo.
fn sondar_tudo(f: &Fluxo, crus: &[bool], q: Param, ant: &[i32], corte: usize, linhas: usize) -> Res<Vec<(usize, usize)>> {
    let (mut cortes, mut p, mut livre) = (vec![(0, 0)], 0, false);
    for (i, t) in f.tokens.iter().enumerate() {
        if livre && p >= cortes.len() * PARTE {
            cortes.push((i, p));
        }
        livre = t.len > 0;
        p += t.len.max(1) as usize;
    }
    let partes = repartir(cortes.len(), linhas, |k| {
        let ate = cortes.get(k + 1).map_or(f.tokens.len(), |c| c.0);
        sondar(&mut Casador::pronto(&f.texto, q, ant), f, crus, cortes[k].0, ate, cortes[k].1, corte)
    })?;
    Ok(partes.concat())
}

/// Texto, receita e bytes consumidos. A receita reproduz o fluxo exato com `gerar`.
///
/// Receita: parâmetros, blocos e tokens divergentes em quatro listas (saltos, comprimentos,
/// postos e distâncias que o posto não alcança).
pub fn analisar(d: &[u8], janela: usize, dica: u32, limite: usize, linhas: usize) -> Res<(Vec<u8>, Vec<u8>, usize)> {
    let f = abrir(d, limite)?;
    if f.texto.len() < 32 || f.blocos.iter().all(|b| b.tipo == 0) {
        return Err("sem interesse");
    }
    let mut crus = Vec::with_capacity(f.tokens.len());
    for b in &f.blocos {
        crus.resize(crus.len() + b.simbolos, b.tipo == 0);
    }
    let amostra = 6000;
    let mut ordem = Vec::new();
    if dica > 0 {
        ordem.push(Param::ler((dica - 1) as u8, janela)?);
    }
    for nivel in [6, 9, 8, 7, 5, 4, 1, 2, 3, 0] {
        for (mem, filtrado, min4) in [(8, false, false), (8, true, false), (9, false, false), (9, true, false), (8, false, true)] {
            if nivel > 3 || !filtrado {
                ordem.push(Param { nivel, mem, filtrado, janela, min4 });
            }
        }
    }
    // Corrida: a amostra ordena os candidatos e o fluxo inteiro decide, com corte no melhor.
    let total = f.tokens.len();
    let n = total.min(amostra);
    // As cadeias de cada função de espalhamento servem a todos os níveis preguiçosos.
    let qual = |q: &Param| q.mem - 8 + 2 * q.min4 as usize;
    // Uma decisão não enxerga além de um casamento máximo: basta esse tanto de texto depois dos tokens.
    let ver = |k: usize| {
        let p: usize = f.tokens[..k.min(total)].iter().map(|t| t.len.max(1) as usize).sum();
        &f.texto[..f.texto.len().min(p + 2 * MAXC)]
    };
    let provar = |q: Param, tokens: usize, x: &[u8], cadeias: &[OnceCell<Vec<i32>>; 4], corte: usize| {
        let mut c = if q.nivel < 4 { Casador::novo(x, q) } else { Casador::pronto(x, q, cadeias[qual(&q)].get_or_init(|| encadear(x, &q))) };
        sondar(&mut c, &f, &crus, 0, tokens.min(total), 0, corte).len()
    };
    let mut fila: Vec<(usize, usize, Param)> = Vec::new();
    let (x, cadeias) = (ver(amostra), Default::default());
    for (i, q) in ordem.into_iter().enumerate() {
        let corte = fila.iter().map(|t| t.0).min().unwrap_or(n) * 2 + 20;
        let e = provar(q, amostra, x, &cadeias, corte.min(n));
        fila.push((e, i, q));
        if i == 0 && dica > 0 && e * 50 <= n {
            break; // o vizinho do mesmo arquivo costuma acertar. O fluxo inteiro confirma abaixo.
        }
    }
    fila.sort_by_key(|t| (t.0, t.1));
    fila.truncate(8);
    if n * 8 < total && fila[0].0 > 0 {
        // Nenhum acertou tudo: uma amostra maior decide quais merecem o fluxo inteiro.
        let (x, cadeias) = (ver(amostra * 4), Default::default());
        let mut corte = usize::MAX - 1;
        for t in &mut fila {
            t.0 = provar(t.2, amostra * 4, x, &cadeias, corte);
            corte = corte.min(t.0 * 5 / 4);
        }
        fila.sort_by_key(|t| (t.0, t.1));
        fila.truncate(2);
    }
    let teto = total / 2;
    let mut melhor: Option<(Vec<(usize, usize)>, Param, Cow<[i32]>)> = None;
    let cadeias: [OnceCell<Vec<i32>>; 4] = Default::default();
    for &(_, _, q) in &fila {
        let corte = melhor.as_ref().map_or(teto, |m| m.0.len());
        let (erros, ant) = if q.nivel < 4 {
            let mut c = Casador::novo(&f.texto, q);
            (sondar(&mut c, &f, &crus, 0, total, 0, corte), c.ant)
        } else {
            let ant = cadeias[qual(&q)].get_or_init(|| encadear(&f.texto, &q));
            (sondar_tudo(&f, &crus, q, ant, corte, linhas)?, Cow::Borrowed(&ant[..]))
        };
        if erros.len() < corte || melhor.is_none() && erros.len() == corte {
            let fim = erros.is_empty() || n == total; // com o fluxo todo na amostra, a fila já está em ordem
            melhor = Some((erros, q, ant));
            if fim {
                break;
            }
        }
    }
    let (erros, q, ant) = melhor.ok_or("gerador desconhecido")?;
    let cheio = if f.blocos.len() > 1 { f.blocos[0].simbolos } else { (1usize << (q.mem + 6)) - 1 };
    let mut rec = vec![q.byte(), (q.janela | (f.enchimento as usize & 7) << 4) as u8];
    por_var(&mut rec, cheio);
    por_var(&mut rec, f.blocos.len());
    let (mut t0, mut p0) = (0usize, 0usize);
    for (ib, b) in f.blocos.iter().enumerate() {
        let ts = &f.tokens[t0..t0 + b.simbolos];
        let bytes: usize = ts.iter().map(|t| t.len.max(1) as usize).sum();
        let plano = planejar(ts, &f.texto[p0..], bytes);
        let bits = b.cab.1 - b.cab.0;
        let cab = || Bits { d, p: b.cab.0 };
        // Modo do cabeçalho: 0 previsto, 1 ou 2 por diferenças (listas separadas ou juntas), 3 cru.
        let mut modo = 0;
        let mut extra = Vec::new();
        if b.tipo == 2 && !bits_iguais(&plano.cab, cab(), bits) {
            let mut cru = Vec::new();
            let mut r = cab();
            for k in (0..bits).step_by(8) {
                cru.push(r.ler((bits - k).min(8) as u32)? as u8);
            }
            modo = 3;
            let (l, ds, cl) = ler_cabecalho(&cru)?;
            for m in [1u8, 2] {
                let (seq, prev) = resumir(&l, &ds, m == 2);
                if seq.iter().all(|t| cl[t.0 as usize] > 0) && bits_iguais(&cabecalho(&seq, &cl, l.len(), ds.len()), cab(), bits) {
                    modo = m;
                    extra = vec![(l.len() - 257) as u8, (ds.len() - 1) as u8];
                    diferencas(&l, &plano.len, &mut extra);
                    diferencas(&ds, &plano.dis, &mut extra);
                    diferencas(&cl, &prev, &mut extra);
                    break;
                }
            }
            if modo == 3 {
                por_var(&mut extra, bits);
                extra.extend(cru);
            }
        }
        let ultimo = ib + 1 == f.blocos.len(); // fica com os tokens que sobram, sem dizer quantos são
        if b.tipo > 0 && b.tipo == plano.tipo && modo == 0 && (ultimo || b.simbolos == cheio) {
            rec.push(0);
        } else {
            rec.push(1 | (b.tipo as u8) << 1 | modo << 3);
            if !ultimo {
                por_var(&mut rec, b.simbolos);
            }
            rec.extend(extra);
        }
        t0 += b.simbolos;
        p0 += bytes;
    }
    let mut ult = 0usize;
    let (mut saltos, mut comps, mut postos, mut longe) = (vec![], vec![], vec![], vec![]);
    for &(i, p) in &erros {
        // A cadeia de origens de uma posição não muda depois de criada: a do fim do fluxo serve.
        let t = f.tokens[i];
        por_var(&mut saltos, i - ult);
        por_var(&mut comps, t.len as usize);
        if t.len > 0 {
            match origem(&f.texto, &ant, p, t.len as usize, |_, d| d == t.dist as usize) {
                Some((k, _)) => por_var(&mut postos, k + 1),
                None => {
                    postos.push(0);
                    por_var(&mut longe, t.dist as usize);
                }
            }
        }
        ult = i + 1;
    }
    por_var(&mut rec, erros.len());
    for v in [saltos, comps, postos, longe] {
        rec.extend(v);
    }
    if gerar(&f.texto, &rec, linhas)? != d[..f.fim] {
        return Err("reprodução divergente");
    }
    Ok((f.texto, rec, f.fim))
}

fn bits_iguais(s: &Saida, mut r: Bits, n: usize) -> bool {
    if s.bits() != n {
        return false;
    }
    let mut k = 0;
    while k < n {
        let m = (n - k).min(8);
        let v = if k / 8 < s.v.len() { s.v[k / 8] as u32 } else { s.ac as u32 };
        if r.ler(m as u32) != Ok(v & ((1 << m) - 1)) {
            return false;
        }
        k += m;
    }
    true
}

pub fn gerar(texto: &[u8], rec: &[u8], linhas: usize) -> Res<Vec<u8>> {
    let mut r = Leitor { b: rec, p: 0 };
    let (a, b) = (r.u8()?, r.u8()? as usize);
    let q = Param::ler(a, b & 15)?;
    let (cheio, nb) = (r.var()? as usize, r.var()? as usize);
    if nb == 0 || nb > rec.len() {
        return Err("receita inválida");
    }
    // Blocos: tipo pedido (None = previsto), tokens, modo e início do cabeçalho na receita. O último fica com o
    // que sobrar.
    let mut blocos = Vec::with_capacity(nb);
    for ib in 0..nb {
        let (m, ultimo) = (r.u8()?, ib + 1 == nb);
        if m == 0 {
            blocos.push((None, if ultimo { usize::MAX } else { cheio }, 0, 0));
            continue;
        }
        let (tipo, modo, n) = ((m >> 1 & 3) as u32, m >> 3, if ultimo { usize::MAX } else { r.var()? as usize });
        if tipo == 3 || modo > 3 || modo > 0 && tipo != 2 {
            return Err("bloco inválido");
        }
        blocos.push((Some(tipo), n, modo, r.p));
        // Pula o cabeçalho, que só pode ser aberto depois dos tokens.
        if modo == 3 {
            let bits = r.var()? as usize;
            r.p += (bits + 7) / 8;
        } else if modo > 0 {
            r.p += 2;
            for _ in 0..3 {
                let k = r.var()? as usize;
                for _ in 0..k {
                    r.var()?;
                }
                r.p += k;
            }
        }
        if r.p > rec.len() {
            return Err("receita truncada");
        }
    }
    let nc = r.var()? as usize;
    if nc > texto.len() {
        return Err("receita inválida");
    }
    let mut lista = |n: usize| (0..n).map(|_| r.var()).collect::<Res<Vec<u32>>>();
    let (saltos, comps) = (lista(nc)?, lista(nc)?);
    let postos = lista(comps.iter().filter(|&&c| c > 0).count())?;
    let mut longe = lista(postos.iter().filter(|&&k| k == 0).count())?.into_iter();
    let (mut postos, mut correcoes) = (postos.into_iter(), saltos.into_iter().zip(comps));
    if r.p != rec.len() {
        return Err("receita com sobras");
    }
    let mut seguir_correcoes = || {
        let ant = if q.nivel < 4 { vec![] } else { encadear(texto, &q) };
        let mut c = if q.nivel < 4 { Casador::novo(texto, q) } else { Casador::pronto(texto, q, &ant) };
        let (mut tokens, mut p) = (vec![], 0usize);
        let (mut ib, mut restam) = (0, blocos[0].1);
        let mut prox = correcoes.next();
        let mut falta = prox.map_or(u32::MAX, |t| t.0);
        while p < texto.len() {
            while restam == 0 {
                ib += 1; // o último nunca se esgota
                restam = blocos[ib].1;
            }
            restam -= 1;
            let mut t = c.prever(p);
            if falta == 0 {
                let len = prox.ok_or("correção ausente")?.1 as usize;
                let mut dist = 0;
                if len > 0 {
                    if !(3..=258).contains(&len) || p + len > texto.len() {
                        return Err("token inválido");
                    }
                    let k = postos.next().ok_or("posto ausente")? as usize;
                    dist = match k {
                        0 => longe.next().ok_or("distância ausente")? as usize,
                        _ => origem(texto, &c.ant, p, len, |posto, _| posto + 1 == k).ok_or("origem ausente")?.1,
                    };
                    if dist == 0 || dist > 32768 {
                        return Err("token inválido");
                    }
                }
                t = Token { len: len as u16, dist: dist as u16 };
                prox = correcoes.next();
                falta = prox.map_or(u32::MAX, |t| t.0);
            } else if falta != u32::MAX {
                falta -= 1;
            }
            if blocos[ib].0 == Some(0) {
                t = Token { len: 0, dist: 0 };
            }
            if p + t.len.max(1) as usize > texto.len() || t.dist as usize > p {
                return Err("token excede o texto");
            }
            c.seguir(p, t);
            p += t.len.max(1) as usize;
            tokens.push(t);
        }
        if prox.is_some() {
            return Err("receita com sobras");
        }
        Ok(tokens)
    };
    let sozinho = q.nivel >= 4 && nc == 0 && blocos.iter().all(|b| b.0 != Some(0));
    let tokens = if sozinho { escolher(texto, q, linhas)? } else { seguir_correcoes()? };
    let mut s = Saida::default();
    let (mut t0, mut p0) = (0usize, 0usize);
    for (ib, &(tipo, n, modo, onde)) in blocos.iter().enumerate() {
        let fim = if ib + 1 == nb { tokens.len() } else { t0.saturating_add(n) };
        let ts = tokens.get(t0..fim).ok_or("blocos além dos tokens")?;
        t0 = fim;
        s.por((ib + 1 == nb) as u32, 1);
        if tipo == Some(0) {
            let n = ts.len();
            if n > 65535 {
                return Err("bloco cru longo demais");
            }
            s.por(0, 2);
            s.alinhar();
            s.por(n as u32, 16);
            s.por(n as u32 ^ 0xFFFF, 16);
            s.v.extend_from_slice(&texto[p0..p0 + n]);
            p0 += n;
            continue;
        }
        let bytes: usize = ts.iter().map(|t| t.len.max(1) as usize).sum();
        let plano = planejar(ts, &texto[p0..], bytes);
        let tipo = tipo.unwrap_or(plano.tipo);
        s.por(tipo, 2);
        let copiar = |s: &mut Saida, cab: &Saida| {
            cab.v.iter().for_each(|&x| s.por(x as u32, 8));
            s.por(cab.ac as u32, cab.n);
        };
        let mut h = Leitor { b: rec, p: onde };
        let (len, dis) = match (tipo, modo) {
            (1, _) => fixas(),
            (2, 0) => {
                copiar(&mut s, &plano.cab);
                (plano.len, plano.dis)
            }
            (2, 3) => {
                let bits = h.var()? as usize;
                let cru = rec.get(h.p..h.p + (bits + 7) / 8).ok_or("cabeçalho truncado")?;
                let mut l = Bits { d: cru, p: 0 };
                for k in (0..bits).step_by(8) {
                    let z = (bits - k).min(8) as u32;
                    s.por(l.ler(z)?, z);
                }
                let (l, ds, _) = ler_cabecalho(cru)?;
                (l, ds)
            }
            (2, _) => {
                let (nl, nd) = (h.u8()? as usize + 257, h.u8()? as usize + 1);
                if nl > 286 || nd > 30 {
                    return Err("contagens");
                }
                let l = aplicar_diferencas(&mut h, &plano.len[..nl], nl, 15)?;
                let ds = aplicar_diferencas(&mut h, &plano.dis[..nd], nd, 15)?;
                let (seq, prev) = resumir(&l, &ds, modo == 2);
                let cl = aplicar_diferencas(&mut h, &prev, 19, 7)?;
                Huff::nova(&l)?;
                Huff::nova(&ds)?;
                Huff::nova(&cl)?;
                copiar(&mut s, &cabecalho(&seq, &cl, nl, nd));
                (l, ds)
            }
            _ => return Err("tipo de bloco"),
        };
        let (cl, cd) = (codigos(&len), codigos(&dis));
        let usa = |s: &mut Saida, l: &[u8], c: &[u32], i: usize| -> Res<()> {
            match l.get(i) {
                Some(&n) if n > 0 => {
                    s.por(c[i], n as u32);
                    Ok(())
                }
                _ => Err("símbolo sem código"),
            }
        };
        for t in ts {
            if t.len == 0 {
                usa(&mut s, &len, &cl, texto[p0] as usize)?;
                p0 += 1;
            } else {
                let i = cod_len(t.len);
                usa(&mut s, &len, &cl, 257 + i)?;
                s.por((t.len - LB[i]) as u32, LX[i] as u32);
                let j = faixa(&DB, t.dist);
                usa(&mut s, &dis, &cd, j)?;
                s.por((t.dist - DB[j]) as u32, DX[j] as u32);
                p0 += t.len as usize;
            }
        }
        usa(&mut s, &len, &cl, 256)?;
    }
    if s.n > 0 {
        s.ac |= ((b >> 4 & 7) as u64) << s.n;
    }
    s.alinhar();
    Ok(s.v)
}

/// Comprimentos dos códigos de literais, de distâncias e da própria árvore do cabeçalho.
fn ler_cabecalho(cru: &[u8]) -> Res<(Vec<u8>, Vec<u8>, Vec<u8>)> {
    let mut b = Bits { d: cru, p: 0 };
    let (nl, nd, nc) = (b.ler(5)? as usize + 257, b.ler(5)? as usize + 1, b.ler(4)? as usize + 4);
    let mut c = vec![0u8; 19];
    for &o in &ORDEM[..nc] {
        c[o] = b.ler(3)? as u8;
    }
    let h = Huff::nova(&c)?;
    let mut v: Vec<u8> = Vec::new();
    while v.len() < nl + nd {
        let s = h.ler(&mut b)?;
        let (x, k) = match s {
            0..=15 => (s as u8, 1),
            16 => (*v.last().ok_or("repetição")?, 3 + b.ler(2)?),
            17 => (0, 3 + b.ler(3)?),
            _ => (0, 11 + b.ler(7)?),
        };
        for _ in 0..k {
            v.push(x);
        }
    }
    if v.len() != nl + nd {
        return Err("comprimentos");
    }
    let d = v.split_off(nl);
    Ok((v, d, c))
}
