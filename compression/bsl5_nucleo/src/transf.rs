//! Transformações reversíveis. Todas preservam o comprimento e deixam a sobra final intacta.
//!
//! Programa: quantidade de passos e, para cada passo, código e argumentos em base 128.

use crate::programa::{Leitor, Res};

fn ler(x: &[u8], w: usize, i: usize) -> u64 {
    let mut v = 0u64;
    for k in (0..w).rev() {
        v = v << 8 | x[i * w + k] as u64;
    }
    v
}
fn por(x: &mut [u8], w: usize, i: usize, v: u64) {
    for k in 0..w {
        x[i * w + k] = (v >> (8 * k)) as u8;
    }
}
fn mascara(w: usize) -> u64 {
    if w == 8 { u64::MAX } else { (1 << (8 * w)) - 1 }
}

fn delta(x: &mut [u8], w: usize, r: usize, xor: bool, inv: bool) {
    let n = x.len() / w;
    let passo = |x: &mut [u8], i: usize| {
        let (a, b) = (ler(x, w, i), ler(x, w, i - r));
        por(x, w, i, if xor { a ^ b } else if inv { a.wrapping_add(b) } else { a.wrapping_sub(b) });
    };
    if inv {
        (r..n).for_each(|i| passo(x, i))
    } else {
        (r..n).rev().for_each(|i| passo(x, i))
    }
}

/// Resíduo de x[i] = c + a1 x[i-s] + a2 x[i-2s] + ... módulo 2^(8w).
fn linear(x: &mut [u8], w: usize, s: usize, c: u64, a: &[u64], inv: bool) {
    let (n, k) = (x.len() / w, a.len() * s);
    let passo = |x: &mut [u8], i: usize| {
        let p = a.iter().enumerate().fold(c, |p, (j, q)| p.wrapping_add(q.wrapping_mul(ler(x, w, i - (j + 1) * s))));
        let v = ler(x, w, i);
        por(x, w, i, if inv { v.wrapping_add(p) } else { v.wrapping_sub(p) });
    };
    if inv {
        (k..n).for_each(|i| passo(x, i))
    } else {
        (k..n).rev().for_each(|i| passo(x, i))
    }
}

/// Troca números de ponto flutuante iguais a k/10^d pelo inteiro k, e vice-versa.
///
/// Os inteiros ocupam os códigos dos subnormais, que nunca são k/10^d. Assim a troca é uma
/// involução em todos os padrões de bits e dispensa a marcação de exceções.
fn decimal(u: u64, w: usize, d: u32) -> u64 {
    let (meio, pot) = (if w == 8 { 1i64 << 51 } else { 1 << 22 }, POT[d as usize]);
    let real = |u: u64| if w == 8 { f64::from_bits(u) } else { f32::from_bits(u as u32) as f64 };
    let padrao = |k: i64| if w == 8 { (k as f64 / pot).to_bits() } else { ((k as f64 / pot) as f32).to_bits() as u64 };
    let inteiro = |u: u64| {
        let v = real(u) * pot;
        let k = if v.abs() < meio as f64 - 1.0 { v.round() as i64 } else { return None };
        (k.abs() < meio && padrao(k) == u).then_some(k)
    };
    if let Some(k) = inteiro(u) {
        return (k + meio) as u64;
    }
    if u < 2 * meio as u64 {
        let q = padrao(u as i64 - meio);
        if inteiro(q) == Some(u as i64 - meio) {
            return q;
        }
    }
    u
}
const POT: [f64; 16] = [1e0, 1e1, 1e2, 1e3, 1e4, 1e5, 1e6, 1e7, 1e8, 1e9, 1e10, 1e11, 1e12, 1e13, 1e14, 1e15];

fn dobra(v: u64, w: usize, inv: bool) -> u64 {
    let m = mascara(w);
    if inv {
        ((v >> 1) ^ (0u64.wrapping_sub(v & 1))) & m
    } else {
        let s = v >> (8 * w - 1) & 1;
        ((v << 1) ^ (0u64.wrapping_sub(s))) & m
    }
}

fn planos(x: &[u8], w: usize, inv: bool) -> Vec<u8> {
    let n = x.len() / w;
    let mut y = x.to_vec();
    for i in 0..n {
        for k in 0..w {
            if inv { y[i * w + k] = x[k * n + i] } else { y[k * n + i] = x[i * w + k] }
        }
    }
    y
}

fn bits(x: &[u8], w: usize, inv: bool) -> Vec<u8> {
    let n = x.len() / w;
    let mut y = x.to_vec();
    y[..n * w].fill(0);
    for i in 0..n {
        for k in 0..8 * w {
            let (a, b) = (i * 8 * w + k, k * n + i);
            let (de, para) = if inv { (b, a) } else { (a, b) };
            y[para >> 3] |= (x[de >> 3] >> (7 - (de & 7)) & 1) << (7 - (para & 7));
        }
    }
    y
}

/// Endereços relativos de chamadas e, no modo 1, de acessos relativos ao ponteiro de instrução.
/// A decisão usa só bytes que a própria transformação não altera, então a volta decide igual.
fn x86(x: &mut [u8], modo: u32, inv: bool) {
    let n = x.len();
    let mut i = 0;
    while i + 5 <= n {
        let c = x[i];
        let mut q = 0;
        if c & 0xFE == 0xE8 {
            q = i + 1;
        } else if c == 0x0F && x[i + 1] & 0xF0 == 0x80 {
            q = i + 2;
        } else if modo == 1 && c & 0xF8 == 0x48 && i + 7 <= n && x[i + 2] & 0xC7 == 5
            && matches!(x[i + 1], 0x8B | 0x8D | 0x89 | 0x3B | 0x39 | 0x03 | 0x2B | 0x33 | 0x85)
        {
            q = i + 3;
        } else if modo == 1 && c == 0xFF && matches!(x[i + 1], 0x15 | 0x25) {
            q = i + 2;
        }
        if q == 0 || q + 4 > n {
            i += 1;
            continue;
        }
        if x[q + 3] != 0 && x[q + 3] != 255 {
            // Saltar o operando recusado impede que uma troca sobreposta mude esta decisão na volta.
            i = q + 4;
            continue;
        }
        let v = u32::from_le_bytes([x[q], x[q + 1], x[q + 2], x[q + 3]]);
        let base = (q as u32).wrapping_add(4);
        let s = if inv { v.wrapping_sub(base) } else { v.wrapping_add(base) };
        // Extensão de sinal de 25 bits: o byte alto continua 0 ou 255.
        let s = (((s << 7) as i32) >> 7) as u32;
        x[q..q + 4].copy_from_slice(&s.to_le_bytes());
        i = q + 4;
    }
}

fn paeth(a: u8, b: u8, c: u8) -> u8 {
    let (a, b, c) = (a as i32, b as i32, c as i32);
    let p = a + b - c;
    let (pa, pb, pc) = ((p - a).abs(), (p - b).abs(), (p - c).abs());
    (if pa <= pb && pa <= pc { a } else if pb <= pc { b } else { c }) as u8
}

/// Linhas PNG filtradas <-> tipos de filtro seguidos dos pontos originais.
fn png(x: &[u8], bpp: usize, passo: usize, inv: bool) -> Vec<u8> {
    let linha = passo - 1;
    let n = x.len() / passo;
    let mut y = x.to_vec();
    let valido = (0..n).all(|i| if inv { x[i] < 5 } else { x[i * passo] < 5 });
    if !valido {
        return y;
    }
    let mut ant = vec![0u8; linha];
    let mut cur = vec![0u8; linha];
    for i in 0..n {
        let f = if inv { x[i] } else { x[i * passo] };
        for k in 0..linha {
            let (a, c) = if k >= bpp { (cur[k - bpp], ant[k - bpp]) } else { (0, 0) };
            let b = ant[k];
            let p = match f {
                0 => 0,
                1 => a,
                2 => b,
                3 => ((a as u16 + b as u16) >> 1) as u8,
                _ => paeth(a, b, c),
            };
            if inv {
                cur[k] = x[n + i * linha + k];
                y[i * passo + 1 + k] = cur[k].wrapping_sub(p);
            } else {
                cur[k] = x[i * passo + 1 + k].wrapping_add(p);
                y[n + i * linha + k] = cur[k];
            }
        }
        if inv { y[i * passo] = f } else { y[i] = f }
        std::mem::swap(&mut ant, &mut cur);
    }
    y
}

/// Mínimos quadrados recursivos com esquecimento. Só somas, produtos, divisões e raízes IEEE.
struct Ols {
    n: usize,
    lambda: f64,
    a: Vec<f64>,
    b: Vec<f64>,
    w: Vec<f64>,
    k: u32,
}
impl Ols {
    fn novo(n: usize, lambda: f64) -> Self {
        let mut w = vec![0.0; n];
        w[0] = 1.0;
        Ols { n, lambda, a: vec![0.0; n * n], b: vec![0.0; n], w, k: 0 }
    }
    fn prever(&self, f: &[f64]) -> f64 {
        let mut s = 0.0;
        for (a, b) in f.iter().zip(&self.w) {
            s += a * b;
        }
        s
    }
    fn aprender(&mut self, f: &[f64], y: f64) {
        let n = self.n;
        for i in 0..n {
            let fi = f[i];
            for (a, b) in self.a[i * n..i * n + i + 1].iter_mut().zip(f) {
                *a = *a * self.lambda + fi * b;
            }
            self.b[i] = self.b[i] * self.lambda + fi * y;
        }
        self.k += 1;
        if self.k < 64 && self.k % 4 == 0 || self.k % 16 == 0 {
            self.resolver();
        }
    }
    fn resolver(&mut self) {
        let n = self.n;
        let mut l = self.a.clone();
        let mut traco = 0.0;
        for i in 0..n {
            traco += l[i * n + i];
        }
        let reg = traco * 1e-7 / n as f64 + 1e-3;
        for i in 0..n {
            for j in 0..=i {
                let mut s = l[i * n + j];
                if i == j {
                    s += reg;
                }
                for k in 0..j {
                    s -= l[i * n + k] * l[j * n + k];
                }
                if i == j {
                    if !(s > 0.0) {
                        return;
                    }
                    l[i * n + i] = s.sqrt();
                } else {
                    l[i * n + j] = s / l[j * n + j];
                }
            }
        }
        let mut w = vec![0.0; n];
        for i in 0..n {
            let mut s = self.b[i];
            for k in 0..i {
                s -= l[i * n + k] * w[k];
            }
            w[i] = s / l[i * n + i];
        }
        for i in (0..n).rev() {
            let mut s = w[i];
            for k in i + 1..n {
                s -= l[k * n + i] * w[k];
            }
            w[i] = s / l[i * n + i];
        }
        if w.iter().all(|v| v.is_finite() && v.abs() < 1e6) {
            self.w = w;
        }
    }
}

const ESQUECER: [f64; 6] = [0.99, 0.998, 0.9995, 0.9999, 0.99999, 1.0];
/// Um valor suspeito, como uma sentinela ou um defeito, estragaria a regressão por milhares de números, mas um
/// salto verdadeiro precisa entrar na conta. Quando o erro passa de SUSPEITO vezes o usual, ficam guardadas as
/// duas versões, o valor e a previsão, e os números seguintes dizem qual delas prevê melhor. Até lá vale a que
/// venceu da última vez: no começo, o valor até ABSURDO vezes o usual e a previsão acima disso.
/// Depois de INSISTE suspeitos seguidos a regressão volta a aprender: os dados mudaram.
const SUSPEITO: f64 = 32.0;
const ABSURDO: f64 = 256.0;
const INSISTE: u32 = 2;

struct Duvida {
    pos: usize,
    outro: f64,     // a versão que não está em uso
    previsto: bool, // a que está em uso é a previsão?
    faixa: usize,
}

struct Pred {
    w: usize,
    tipo: u32, // 0 sem sinal, 1 com sinal, 2 ponto flutuante
    canais: usize,
    esq: usize,
    lags: Vec<usize>,
}

impl Pred {
    fn valor(&self, v: u64) -> f64 {
        match self.tipo {
            0 => v as f64,
            1 => {
                let d = 64 - 8 * self.w;
                (((v << d) as i64) >> d) as f64
            }
            _ => {
                let f = if self.w == 4 { f32::from_bits(v as u32) as f64 } else { f64::from_bits(v) };
                // Fora da faixa segura o valor não participa da previsão.
                if f.is_finite() && f.abs() < 1e60 { f } else { 0.0 }
            }
        }
    }
    /// Inteiro na mesma ordem dos valores.
    fn ordem(&self, v: u64) -> u64 {
        if self.tipo < 2 {
            return v;
        }
        let s = v >> (8 * self.w - 1) & 1;
        if s == 1 { !v & mascara(self.w) } else { v | 1 << (8 * self.w - 1) }
    }
    fn desordem(&self, v: u64) -> u64 {
        if self.tipo < 2 {
            return v;
        }
        let topo = 1 << (8 * self.w - 1);
        if v & topo != 0 { v ^ topo } else { !v & mascara(self.w) }
    }
    fn inteiro(&self, p: f64) -> u64 {
        let m = mascara(self.w);
        match self.tipo {
            2 if self.w == 4 => (p as f32).to_bits() as u64,
            2 => p.to_bits(),
            1 => {
                let l = (m >> 1) as f64;
                ((p + 0.5).floor().clamp(-l, l) as i64 as u64) & m
            }
            _ => (p + 0.5).floor().clamp(0.0, m as f64) as u64 & m,
        }
    }
    fn aplicar(&self, x: &mut [u8], inv: bool) {
        let (w, n, m) = (self.w, x.len() / self.w, mascara(self.w));
        let k = self.lags.len();
        let mut mods: Vec<Ols> = (0..self.canais).map(|_| Ols::novo(k, ESQUECER[self.esq])).collect();
        let mut vals = vec![0.0f64; n];
        let mut f = vec![0.0f64; k];
        let piso = if self.tipo < 2 { 1.0 } else { 0.0 };
        let mut usual = vec![(0.0f64, 0u32); self.canais]; // erro médio e suspeitos seguidos
        let alcance = self.lags.iter().copied().max().unwrap_or(0);
        let mut duvidas: Vec<Duvida> = Vec::new();
        let mut gosto = [false, true];
        for i in 0..n {
            for (j, &l) in self.lags.iter().enumerate() {
                f[j] = if l <= i { vals[i - l] } else if i > 0 { vals[i - 1] } else { 0.0 };
            }
            let o = &mut mods[i % self.canais];
            let mut q = o.prever(&f);
            let p = self.ordem(self.inteiro(q));
            let v;
            if inv {
                let mut r = 0u64;
                for b in 0..w {
                    r = r << 8 | x[i * w + b] as u64;
                }
                v = self.desordem(p.wrapping_add(dobra(r, w, true)) & m);
                por(x, w, i, v);
            } else {
                v = ler(x, w, i);
                let r = dobra(self.ordem(v).wrapping_sub(p) & m, w, false);
                for b in 0..w {
                    x[i * w + b] = (r >> (8 * (w - 1 - b))) as u8;
                }
            }
            vals[i] = self.valor(v);
            if !duvidas.is_empty() {
                for d in duvidas.iter_mut() {
                    let mut outra = q;
                    for (j, &l) in self.lags.iter().enumerate() {
                        if d.pos + l == i {
                            outra += o.w[j] * (d.outro - f[j]);
                        }
                    }
                    if (vals[i] - outra).abs() < (vals[i] - q).abs() {
                        q = outra;
                        std::mem::swap(&mut vals[d.pos], &mut d.outro);
                        d.previsto = !d.previsto;
                        for (j, &l) in self.lags.iter().enumerate() {
                            if d.pos + l == i {
                                f[j] = vals[d.pos];
                            }
                        }
                    }
                    if d.pos + alcance <= i {
                        gosto[d.faixa] = d.previsto;
                    }
                }
                duvidas.retain(|d| d.pos + alcance > i);
            }
            let (erro, (media, vezes)) = ((vals[i] - q).abs(), &mut usual[i % self.canais]);
            let suspeito = erro > SUSPEITO * (*media + piso);
            if suspeito && *vezes < INSISTE {
                *vezes += 1;
                let faixa = (erro > ABSURDO * (*media + piso)) as usize;
                let mut d = Duvida { pos: i, outro: q, previsto: gosto[faixa], faixa };
                if d.previsto {
                    std::mem::swap(&mut vals[i], &mut d.outro);
                }
                if duvidas.len() == 8 {
                    duvidas.remove(0);
                }
                duvidas.push(d);
                continue;
            }
            if !suspeito {
                *vezes = 0;
            }
            *media += (erro - *media) / 32.0;
            o.aprender(&f, vals[i]);
        }
    }
}

enum Passo {
    Delta(usize, usize, bool),
    Dobra(usize),
    Planos(usize),
    Troca(usize),
    X86(u32),
    Prever(Pred),
    Girar(usize, u32),
    Bits(usize),
    Png(usize, usize),
    Linear(usize, usize, u64, Vec<u64>),
    Decimal(usize, u32),
}

fn largura(v: u32) -> Res<usize> {
    if (1..=8).contains(&v) { Ok(v as usize) } else { Err("largura inválida") }
}

fn passos(prog: &[u8], total: usize) -> Res<Vec<Passo>> {
    let mut r = Leitor { b: prog, p: 0 };
    let n = r.u8()?;
    if n > 8 {
        return Err("passos demais");
    }
    let mut out = Vec::new();
    for _ in 0..n {
        let op = r.u8()?;
        out.push(match op {
            0 | 4 => {
                let (w, d) = (largura(r.var()?)?, r.var()? as usize);
                if d == 0 || d > 1 << 26 {
                    return Err("distância inválida");
                }
                Passo::Delta(w, d, op == 4)
            }
            1 => Passo::Dobra(largura(r.var()?)?),
            2 => {
                let w = r.var()? as usize;
                if w < 2 || w > 1 << 20 {
                    return Err("largura inválida");
                }
                Passo::Planos(w)
            }
            3 => Passo::Troca(largura(r.var()?)?),
            5 => Passo::X86(r.var()?.min(1)),
            6 => {
                let w = largura(r.var()?)?;
                let tipo = r.var()?;
                let canais = r.var()? as usize;
                let esq = r.var()? as usize;
                let k = r.var()? as usize;
                if tipo > 2 || (tipo == 2 && w != 4 && w != 8) || canais == 0 || canais > 64 || esq > 5 || k == 0 || k > 32 {
                    return Err("previsor inválido");
                }
                let mut lags = Vec::new();
                for _ in 0..k {
                    let l = r.var()? as usize;
                    if l == 0 || l > 1 << 26 {
                        return Err("distância inválida");
                    }
                    lags.push(l);
                }
                Passo::Prever(Pred { w, tipo, canais, esq, lags })
            }
            7 => {
                let (w, k) = (largura(r.var()?)?, r.var()?);
                if k as usize >= 8 * w {
                    return Err("giro inválido");
                }
                Passo::Girar(w, k)
            }
            8 => {
                let w = largura(r.var()?)?;
                if (total / w) % 8 != 0 {
                    return Err("bits exigem múltiplo de oito palavras");
                }
                Passo::Bits(w)
            }
            9 => {
                let (b, p) = (r.var()? as usize, r.var()? as usize);
                if b == 0 || b > 8 || p < 2 || p > 1 << 26 {
                    return Err("imagem inválida");
                }
                Passo::Png(b, p)
            }
            10 => {
                let (w, s, k) = (largura(r.var()?)?, r.var()? as usize, r.var()? as usize);
                if s == 0 || s > 1 << 16 || k == 0 || k > 8 {
                    return Err("recorrência inválida");
                }
                let mut longo = || Ok::<u64, &'static str>(r.var()? as u64 | (r.var()? as u64) << 32);
                let c = longo()?;
                Passo::Linear(w, s, c, (0..k).map(|_| longo()).collect::<Res<Vec<u64>>>()?)
            }
            11 => {
                let (w, d) = (r.var()? as usize, r.var()?);
                if (w != 4 && w != 8) || d > 15 {
                    return Err("decimal inválido");
                }
                Passo::Decimal(w, d)
            }
            _ => return Err("transformação desconhecida"),
        });
    }
    if r.p != prog.len() {
        return Err("bytes excedentes");
    }
    Ok(out)
}

pub fn aplicar(dados: &[u8], prog: &[u8], inv: bool) -> Res<Vec<u8>> {
    let mut ps = passos(prog, dados.len())?;
    if inv {
        ps.reverse();
    }
    let mut x = dados.to_vec();
    for p in &ps {
        match p {
            Passo::Delta(w, r, xor) => delta(&mut x, *w, *r, *xor, inv),
            Passo::Dobra(w) => {
                for i in 0..x.len() / w {
                    let v = dobra(ler(&x, *w, i), *w, inv);
                    por(&mut x, *w, i, v);
                }
            }
            Passo::Planos(w) => x = planos(&x, *w, inv),
            Passo::Troca(w) => x.chunks_exact_mut(*w).for_each(|c| c.reverse()),
            Passo::X86(m) => x86(&mut x, *m, inv),
            Passo::Prever(p) => p.aplicar(&mut x, inv),
            Passo::Girar(w, k) => {
                let b = 8 * *w as u32;
                let k = if inv { (b - k) % b } else { *k };
                for i in 0..x.len() / w {
                    let v = ler(&x, *w, i);
                    let v = if k == 0 { v } else { (v << k | v >> (b - k)) & mascara(*w) };
                    por(&mut x, *w, i, v);
                }
            }
            Passo::Bits(w) => x = bits(&x, *w, inv),
            Passo::Linear(w, s, c, a) => linear(&mut x, *w, *s, *c, a, inv),
            Passo::Decimal(w, d) => {
                for i in 0..x.len() / w {
                    let v = decimal(ler(&x, *w, i), *w, *d);
                    por(&mut x, *w, i, v);
                }
            }
            Passo::Png(b, s) => x = png(&x, *b, *s, inv),
        }
    }
    Ok(x)
}
