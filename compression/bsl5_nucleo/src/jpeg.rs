//! JPEG: tira o código de Huffman, descreve os coeficientes com um modelo próprio e refaz o
//! arquivo bit a bit. O cabeçalho (tudo que não é código de Huffman) segue por fora, em bytes.
//!
//! Atende os modos sequencial e progressivo de 8 bits com Huffman. Quem abre refaz o arquivo e
//! compara antes de aceitar: qualquer codificador fora do padrão vira "não reconhecido".

use crate::numeros::{aperta, CHEIO};
use crate::programa::Res;
use crate::Intervalo;

/// Posição natural (linha * 8 + coluna) de cada índice em zigue-zague.
const NATURAL: [u8; 64] = [
    0, 1, 8, 16, 9, 2, 3, 10, 17, 24, 32, 25, 18, 11, 4, 5, 12, 19, 26, 33, 40, 48, 41, 34, 27, 20, 13, 6, 7, 14, 21, 28, 35, 42, 49, 56, 57, 50, 43, 36, 29, 22,
    15, 23, 30, 37, 44, 51, 58, 59, 52, 45, 38, 31, 39, 46, 53, 60, 61, 54, 47, 55, 62, 63,
];
const ZIGUE: [u8; 64] = {
    let mut t = [0; 64];
    let mut k = 0;
    while k < 64 {
        t[NATURAL[k] as usize] = k as u8;
        k += 1;
    }
    t
};
const MAX_BLOCOS: usize = 3 << 20;

type Bloco = [i16; 64]; // em zigue-zague

#[derive(Clone)]
struct Componente {
    id: u8,
    h: usize,
    v: usize,
    tq: usize,
    larg: usize, // blocos por linha, com a folga da MCU
    larg_real: usize, // blocos que uma varredura só deste componente percorre
    alt_real: usize,
    blocos: Vec<Bloco>,
}

struct Tabela {
    olha: Vec<u16>, // 16 bits seguintes -> tamanho << 8 | símbolo
    cod: [(u32, u32); 256],
}
impl Tabela {
    fn nova(quantos: &[u8], simbolos: &[u8]) -> Res<Self> {
        let (mut olha, mut cod) = (vec![0u16; 1 << 16], [(0, 0); 256]);
        let (mut c, mut i) = (0usize, 0);
        for l in 1..=16 {
            for _ in 0..quantos[l - 1] {
                let s = simbolos[i];
                i += 1;
                let (de, ate) = (c << (16 - l), (c + 1) << (16 - l));
                if ate > 1 << 16 {
                    return Err("tabela de Huffman inválida");
                }
                olha[de..ate].fill((l as u16) << 8 | s as u16);
                cod[s as usize] = (c as u32, l as u32);
                c += 1;
            }
            c <<= 1;
        }
        Ok(Tabela { olha, cod })
    }
}

/// O que os marcadores já disseram até o ponto corrente.
struct Estado {
    comps: Vec<Componente>,
    mcux: usize,
    mcuy: usize,
    progressivo: bool,
    quant: [[u16; 64]; 4],
    dc: [Option<Tabela>; 4],
    ac: [Option<Tabela>; 4],
    intervalo: usize,
}

struct Varredura {
    comps: Vec<(usize, usize, usize)>, // componente, tabela DC, tabela AC
    ini: usize,
    fim: usize,
    alto: u32,
    baixo: u32,
}

fn be16(d: &[u8], p: usize) -> Res<usize> {
    Ok((*d.get(p).ok_or("jpeg curto")? as usize) << 8 | *d.get(p + 1).ok_or("jpeg curto")? as usize)
}

impl Estado {
    fn vazio() -> Self {
        let sem = || [None, None, None, None];
        Estado { comps: vec![], mcux: 0, mcuy: 0, progressivo: false, quant: [[1; 64]; 4], dc: sem(), ac: sem(), intervalo: 0 }
    }

    fn quadro(&mut self, s: &[u8], progressivo: bool) -> Res<()> {
        if !self.comps.is_empty() || s.len() < 6 || s[0] != 8 {
            return Err("quadro não atendido");
        }
        let (alt, larg, n) = (be16(s, 1)?, be16(s, 3)?, s[5] as usize);
        if alt == 0 || larg == 0 || n == 0 || n > 4 || s.len() != 6 + 3 * n {
            return Err("quadro inválido");
        }
        let c: Vec<_> = (0..n).map(|i| &s[6 + 3 * i..][..3]).collect();
        if c.iter().any(|c| c[1] >> 4 == 0 || c[1] >> 4 > 4 || c[1] & 15 == 0 || c[1] & 15 > 4 || c[2] > 3) {
            return Err("amostragem inválida");
        }
        let hm = c.iter().map(|c| c[1] >> 4).max().unwrap() as usize;
        let vm = c.iter().map(|c| c[1] & 15).max().unwrap() as usize;
        (self.mcux, self.mcuy, self.progressivo) = (larg.div_ceil(8 * hm), alt.div_ceil(8 * vm), progressivo);
        let total: usize = c.iter().map(|c| self.mcux * self.mcuy * (c[1] >> 4) as usize * (c[1] & 15) as usize).sum();
        if total > MAX_BLOCOS {
            return Err("imagem grande demais");
        }
        self.comps = c
            .iter()
            .map(|c| {
                let (h, v) = ((c[1] >> 4) as usize, (c[1] & 15) as usize);
                let (l, a) = (self.mcux * h, self.mcuy * v);
                Componente {
                    id: c[0],
                    h,
                    v,
                    tq: c[2] as usize,
                    larg: l,
                    larg_real: (larg * h).div_ceil(hm).div_ceil(8),
                    alt_real: (alt * v).div_ceil(vm).div_ceil(8),
                    blocos: vec![[0; 64]; l * a],
                }
            })
            .collect();
        Ok(())
    }

    fn varredura(&self, s: &[u8]) -> Res<Varredura> {
        let n = *s.first().ok_or("varredura vazia")? as usize;
        if n == 0 || n > 4 || s.len() != 4 + 2 * n || self.comps.is_empty() {
            return Err("varredura inválida");
        }
        let mut comps = vec![];
        for i in 0..n {
            let j = self.comps.iter().position(|c| c.id == s[1 + 2 * i]).ok_or("componente desconhecido")?;
            comps.push((j, (s[2 + 2 * i] >> 4) as usize & 3, s[2 + 2 * i] as usize & 3));
        }
        let (a, b, c) = (s[1 + 2 * n] as usize, s[2 + 2 * n] as usize, s[3 + 2 * n]);
        let v = Varredura { comps, ini: a, fim: b, alto: (c >> 4) as u32, baixo: (c & 15) as u32 };
        let ok = if self.progressivo {
            a <= b && b < 64 && v.baixo < 14 && if a == 0 { b == 0 } else { n == 1 }
        } else {
            a == 0 && b == 63 && c == 0
        };
        if ok { Ok(v) } else { Err("varredura não atendida") }
    }

    /// Blocos da varredura na ordem do arquivo, um chamado por bloco. `corte` avisa cada reinício.
    fn percorrer(&mut self, v: &Varredura, mut f: impl FnMut(&mut Bloco, usize, usize, bool) -> Res<()>) -> Res<()> {
        let (so, ri) = (v.comps.len() == 1, self.intervalo);
        let total = if so {
            let c = &self.comps[v.comps[0].0];
            c.larg_real * c.alt_real
        } else {
            self.mcux * self.mcuy
        };
        for m in 0..total {
            let mut corte = ri > 0 && m > 0 && m % ri == 0;
            for (i, &(j, ..)) in v.comps.iter().enumerate() {
                let c = &mut self.comps[j];
                if so {
                    f(&mut c.blocos[m / c.larg_real * c.larg + m % c.larg_real], i, m, corte)?;
                    continue;
                }
                for y in 0..c.v {
                    for x in 0..c.h {
                        let p = (m / self.mcux * c.v + y) * c.larg + m % self.mcux * c.h + x;
                        f(&mut c.blocos[p], i, m, corte)?;
                        corte = false;
                    }
                }
            }
        }
        Ok(())
    }
}

/// Percorre os marcadores de `d`, copiando-os para `out`. `ao_varrer` trata o código de Huffman
/// que vem depois de cada SOS e devolve a posição em que os marcadores continuam.
fn andar(d: &[u8], e: &mut Estado, out: &mut Vec<u8>, mut ao_varrer: impl FnMut(&mut Estado, &Varredura, usize, &mut Vec<u8>) -> Res<usize>) -> Res<usize> {
    if d.len() < 4 || d[..2] != [0xFF, 0xD8] {
        return Err("sem início de jpeg");
    }
    out.extend(&d[..2]);
    let (mut p, mut varreduras) = (2, 0);
    loop {
        let ini = p;
        if *d.get(p).ok_or("jpeg curto")? != 0xFF {
            return Err("marcador esperado");
        }
        while *d.get(p).ok_or("jpeg curto")? == 0xFF {
            p += 1;
        }
        let m = d[p];
        p += 1;
        if m == 0xD9 {
            out.extend(&d[ini..p]);
            return if varreduras > 0 { Ok(p) } else { Err("jpeg sem imagem") };
        }
        if m == 0x01 || (0xD0..=0xD8).contains(&m) || m == 0 {
            return Err("marcador fora de lugar");
        }
        let n = be16(d, p)?;
        if n < 2 || p + n > d.len() {
            return Err("segmento inválido");
        }
        let s = &d[p + 2..p + n];
        p += n;
        out.extend(&d[ini..p]);
        match m {
            0xC0..=0xC2 => e.quadro(s, m == 0xC2)?,
            0xC3 | 0xC5..=0xC7 | 0xC9..=0xCB | 0xCD..=0xCF => return Err("modo não atendido"),
            0xC4 => {
                let mut q = 0;
                while q < s.len() {
                    if q + 17 > s.len() || s[q] & 0xEC != 0 {
                        return Err("tabela inválida");
                    }
                    let k: usize = s[q + 1..q + 17].iter().map(|&x| x as usize).sum();
                    if k > 256 || q + 17 + k > s.len() {
                        return Err("tabela inválida");
                    }
                    let t = Tabela::nova(&s[q + 1..q + 17], &s[q + 17..q + 17 + k])?;
                    let grupo = if s[q] >> 4 == 0 { &mut e.dc } else { &mut e.ac };
                    grupo[s[q] as usize & 3] = Some(t);
                    q += 17 + k;
                }
            }
            0xDB => {
                let mut q = 0;
                while q < s.len() {
                    let (largo, i) = ((s[q] >> 4) as usize, s[q] as usize & 15);
                    if largo > 1 || i > 3 || q + 1 + 64 * (largo + 1) > s.len() {
                        return Err("quantização inválida");
                    }
                    for k in 0..64 {
                        e.quant[i][k] = if largo == 1 { be16(s, q + 1 + 2 * k)? as u16 } else { s[q + 1 + k] as u16 };
                    }
                    q += 1 + 64 * (largo + 1);
                }
            }
            0xDD => e.intervalo = be16(s, 0)?,
            0xDA => {
                let v = e.varredura(s)?;
                varreduras += 1;
                p = ao_varrer(e, &v, p, out)?;
            }
            _ => {}
        }
    }
}

// ---------------------------------------------------------------- Huffman para coeficientes

struct Bits<'a> {
    d: &'a [u8],
    p: usize, // em bits
}
impl Bits<'_> {
    #[inline(always)]
    fn ver(&self) -> u32 {
        let i = self.p / 8;
        let w = if i + 8 <= self.d.len() {
            u64::from_be_bytes(self.d[i..i + 8].try_into().unwrap())
        } else {
            let mut w = [0; 8];
            let resto = self.d.get(i..).unwrap_or(&[]);
            w[..resto.len()].copy_from_slice(resto);
            u64::from_be_bytes(w)
        };
        (w << (self.p % 8) >> 32) as u32
    }
    #[inline(always)]
    fn tirar(&mut self, n: u32) -> u32 {
        if n == 0 {
            return 0;
        }
        let v = self.ver() >> (32 - n);
        self.p += n as usize;
        v
    }
    #[inline(always)]
    fn simbolo(&mut self, t: &Tabela) -> Res<u32> {
        let x = t.olha[(self.ver() >> 16) as usize];
        if x < 256 {
            return Err("código de Huffman desconhecido");
        }
        self.p += (x >> 8) as usize;
        Ok(x as u32 & 255)
    }
    /// Valor com sinal de n bits, na convenção do JPEG.
    #[inline(always)]
    fn valor(&mut self, n: u32) -> i32 {
        let v = self.tirar(n) as i32;
        if n > 0 && v < 1 << (n - 1) { v - (1 << n) + 1 } else { v }
    }
}

/// Lê o código de uma varredura para os coeficientes. `pad` guarda o bit de enchimento do arquivo.
fn ler_varredura(e: &mut Estado, v: &Varredura, d: &[u8], ini: usize, pad: &mut Option<bool>) -> Res<usize> {
    // Trechos entre reinícios, já sem os zeros de escape.
    let (mut trechos, mut atual, mut p) = (vec![], vec![], ini);
    loop {
        let q = d[p..].iter().position(|&c| c == 0xFF).ok_or("jpeg cortado")? + p;
        atual.extend(&d[p..q]);
        let m = *d.get(q + 1).ok_or("jpeg cortado")?;
        if m == 0 {
            atual.push(0xFF);
        } else if (0xD0..=0xD7).contains(&m) {
            if m as usize & 7 != trechos.len() & 7 || e.intervalo == 0 {
                return Err("reinício fora de ordem");
            }
            trechos.push(std::mem::take(&mut atual));
        } else {
            p = q;
            break;
        }
        p = q + 2;
    }
    trechos.push(atual);
    let (dc, ac) = (std::mem::take(&mut e.dc), std::mem::take(&mut e.ac));
    let mut b = Bits { d: &trechos[0], p: 0 };
    let (mut t, mut preds, mut eob) = (0, [0i32; 4], 0u32);
    let mut fechar = |b: &Bits| -> Res<()> {
        let resto = b.d.len() as isize * 8 - b.p as isize;
        if !(0..8).contains(&resto) {
            return Err("sobra ou falta código");
        }
        if resto > 0 {
            let x = b.d[b.d.len() - 1] as u32 & ((1 << resto) - 1);
            let um = x != 0;
            if (um && x != (1 << resto) - 1) || *pad.get_or_insert(um) != um {
                return Err("enchimento irregular");
            }
        }
        Ok(())
    };
    let (prog, tr) = (e.progressivo, &trechos);
    let r = e.percorrer(v, |c, i, _, corte| {
        if corte {
            fechar(&b)?;
            t += 1;
            b = Bits { d: tr.get(t).ok_or("faltam reinícios")?, p: 0 };
            (preds, eob) = ([0; 4], 0);
        }
        let (_, td, ta) = v.comps[i];
        let (td, ta) = (dc[td].as_ref(), ac[ta].as_ref());
        if v.ini == 0 {
            if v.alto == 0 {
                let n = b.simbolo(td.ok_or("sem tabela")?)?;
                if n > 11 {
                    return Err("diferença grande demais");
                }
                preds[i] += b.valor(n);
                c[0] = i16::try_from(preds[i] << v.baixo).map_err(|_| "coeficiente grande demais")?;
            } else {
                c[0] |= (b.tirar(1) << v.baixo) as i16;
            }
            if prog {
                return Ok(());
            }
        }
        let ta = ta.ok_or("sem tabela")?;
        if v.alto == 0 {
            if eob > 0 {
                eob -= 1;
                return Ok(());
            }
            let mut k = v.ini.max(1);
            while k <= v.fim {
                let s = b.simbolo(ta)?;
                let (r, s) = (s as usize >> 4, s & 15);
                if s == 0 {
                    if r == 15 {
                        k += 16;
                        continue;
                    }
                    if !prog && r > 0 {
                        return Err("fim de bloco estranho");
                    }
                    eob = (1 << r) + b.tirar(r as u32) - 1;
                    break;
                }
                k += r;
                if k > v.fim || s > 10 {
                    return Err("coeficiente fora do bloco");
                }
                c[k] = (b.valor(s) << v.baixo) as i16;
                k += 1;
            }
            return Ok(());
        }
        // Refinamento: bits de correção nos já conhecidos e os que nascem agora.
        let (mais, menos) = (1i16 << v.baixo, -1i16 << v.baixo);
        let mut k = v.ini;
        let ajustar = |b: &mut Bits, x: &mut i16| {
            if b.tirar(1) == 1 && *x & mais == 0 {
                *x += if *x >= 0 { mais } else { menos };
            }
        };
        if eob == 0 {
            while k <= v.fim {
                let s = b.simbolo(ta)?;
                let (mut r, s) = (s >> 4, s & 15);
                let mut novo = 0;
                if s == 1 {
                    novo = if b.tirar(1) == 1 { mais } else { menos };
                } else if s != 0 {
                    return Err("refinamento inválido");
                } else if r != 15 {
                    eob = (1 << r) + b.tirar(r);
                    break;
                }
                while k <= v.fim {
                    if c[k] != 0 {
                        ajustar(&mut b, &mut c[k]);
                    } else if r == 0 {
                        break;
                    } else {
                        r -= 1;
                    }
                    k += 1;
                }
                if novo != 0 {
                    if k > v.fim {
                        return Err("coeficiente fora do bloco");
                    }
                    c[k] = novo;
                }
                k += 1;
            }
        }
        if eob > 0 {
            for x in &mut c[k.min(64)..=v.fim] {
                if *x != 0 {
                    ajustar(&mut b, x);
                }
            }
            eob -= 1;
        }
        Ok(())
    });
    r?;
    if eob > 0 || t + 1 != trechos.len() {
        return Err("varredura incompleta");
    }
    fechar(&b)?;
    (e.dc, e.ac) = (dc, ac);
    Ok(p)
}

// ---------------------------------------------------------------- coeficientes para Huffman

struct Escritor<'a> {
    out: &'a mut Vec<u8>,
    a: u64,
    n: u32,
}
impl Escritor<'_> {
    #[inline(always)]
    fn por(&mut self, v: u32, n: u32) {
        self.a = self.a << n | v as u64 & ((1 << n) - 1);
        self.n += n;
        while self.n >= 8 {
            self.n -= 8;
            let c = (self.a >> self.n) as u8;
            self.out.push(c);
            if c == 0xFF {
                self.out.push(0);
            }
        }
    }
    #[inline(always)]
    fn simbolo(&mut self, t: &Tabela, s: u32) -> Res<()> {
        let (c, n) = t.cod[s as usize & 255];
        if n == 0 {
            return Err("símbolo sem código");
        }
        self.por(c, n);
        Ok(())
    }
    fn alinhar(&mut self, pad: bool) {
        if self.n > 0 {
            self.por(if pad { 255 } else { 0 }, 8 - self.n);
        }
    }
}

/// Fim de bloco adiado do modo progressivo, com os bits de correção que esperam por ele.
#[derive(Default)]
struct Adiado {
    blocos: u32,
    bits: Vec<u8>,
}
impl Adiado {
    fn soltar(&mut self, w: &mut Escritor, t: &Tabela) -> Res<()> {
        if self.blocos > 0 {
            let n = self.blocos.ilog2();
            w.simbolo(t, n << 4)?;
            w.por(self.blocos, n);
            self.blocos = 0;
            for b in self.bits.drain(..) {
                w.por(b as u32, 1);
            }
        }
        Ok(())
    }
}

fn gravar_varredura(e: &mut Estado, v: &Varredura, out: &mut Vec<u8>, pad: bool) -> Res<()> {
    let (dc, ac) = (std::mem::take(&mut e.dc), std::mem::take(&mut e.ac));
    let mut w = Escritor { out, a: 0, n: 0 };
    let (mut t, mut preds, mut eob, prog) = (0u8, [0i32; 4], Adiado::default(), e.progressivo);
    let tab_ac = ac[v.comps[0].2].as_ref();
    e.percorrer(v, |c, i, _, corte| {
        if corte {
            if let Some(ta) = tab_ac {
                eob.soltar(&mut w, ta)?;
            }
            w.alinhar(pad);
            w.out.extend([0xFF, 0xD0 + t]);
            t = t + 1 & 7;
            preds = [0; 4];
        }
        let (_, td, ta) = v.comps[i];
        let (td, ta) = (dc[td].as_ref(), ac[ta].as_ref());
        let parte = |x: i32| -> (u32, u32) {
            let n = 32 - x.unsigned_abs().leading_zeros();
            ((if x < 0 { x - 1 } else { x }) as u32, n)
        };
        if v.ini == 0 {
            if v.alto == 0 {
                let x = c[0] as i32 >> v.baixo;
                let (bits, n) = parte(x - preds[i]);
                preds[i] = x;
                w.simbolo(td.ok_or("sem tabela")?, n)?;
                w.por(bits, n);
            } else {
                w.por(c[0] as u32 >> v.baixo & 1, 1);
            }
            if prog {
                return Ok(());
            }
        }
        let ta = ta.ok_or("sem tabela")?;
        let menor = |x: i16| (x.unsigned_abs() >> v.baixo) as i32;
        if v.alto == 0 {
            let mut r = 0;
            for &x in &c[v.ini.max(1)..=v.fim] {
                let a = menor(x);
                if a == 0 {
                    r += 1;
                    continue;
                }
                eob.soltar(&mut w, ta)?;
                while r > 15 {
                    w.simbolo(ta, 0xF0)?;
                    r -= 16;
                }
                let (bits, n) = parte(if x < 0 { -a } else { a });
                w.simbolo(ta, r << 4 | n)?;
                w.por(bits, n);
                r = 0;
            }
            if r > 0 {
                eob.blocos += 1;
                if !prog || eob.blocos == 0x7FFF {
                    eob.soltar(&mut w, ta)?;
                }
            }
            return Ok(());
        }
        // Refinamento, na mesma ordem de decisões da biblioteca de referência.
        let ultimo = (v.ini..=v.fim).rev().find(|&k| menor(c[k]) == 1).unwrap_or(0);
        let (mut r, mut novos) = (0, vec![]);
        for k in v.ini..=v.fim {
            let a = menor(c[k]);
            if a == 0 {
                r += 1;
                continue;
            }
            while r > 15 && k <= ultimo {
                eob.soltar(&mut w, ta)?;
                w.simbolo(ta, 0xF0)?;
                r -= 16;
                for b in novos.drain(..) {
                    w.por(b as u32, 1);
                }
            }
            if a > 1 {
                novos.push(a as u8 & 1);
                continue;
            }
            eob.soltar(&mut w, ta)?;
            w.simbolo(ta, r << 4 | 1)?;
            w.por((c[k] > 0) as u32, 1);
            for b in novos.drain(..) {
                w.por(b as u32, 1);
            }
            r = 0;
        }
        if r > 0 || !novos.is_empty() {
            eob.blocos += 1;
            eob.bits.append(&mut novos);
            if eob.blocos == 0x7FFF || eob.bits.len() > 1000 - 64 + 1 {
                eob.soltar(&mut w, ta)?;
            }
        }
        Ok(())
    })?;
    if let Some(ta) = tab_ac {
        eob.soltar(&mut w, ta)?;
    }
    w.alinhar(pad);
    (e.dc, e.ac) = (dc, ac);
    Ok(())
}

// ---------------------------------------------------------------- modelo dos coeficientes

const N: usize = 16; // contextos por decisão
const F: usize = 48; // características de cada classe
const CLASSES: usize = 5; // quantidade de internos, internos, quantidade e valor das bordas, média
const BITS: u32 = 13; // log2 das linhas de 16 decisões por contexto
const LIMITE: u32 = 250; // teto das contagens
const HERDADA: u32 = 20; // teto das contagens que uma faixa herda da primeira
const PESO: f32 = 0.15; // peso inicial de cada contexto

/// Contextos descobertos por pesquisa/sintese_jpeg.py. Cada linha junta até cinco características,
/// numeradas nas listas de `bloco`. Zero não acrescenta nada.
#[rustfmt::skip]
const CONTEXTOS: [[[u8; 5]; N]; CLASSES] = [
    [
        [1, 0, 0, 0, 0], [1, 4, 0, 0, 0], [1, 2, 3, 0, 0], [5, 9, 17, 0, 0],
        [1, 5, 0, 0, 0], [1, 6, 7, 0, 0], [1, 2, 0, 0, 0], [3, 0, 0, 0, 0],
        [1, 8, 9, 0, 0], [1, 22, 0, 0, 0], [1, 18, 0, 0, 0], [1, 11, 17, 0, 0],
        [10, 12, 0, 0, 0], [10, 20, 0, 0, 0], [12, 22, 0, 0, 0], [1, 15, 0, 0, 0],
    ],
    [
        [2, 9, 15, 39, 0], [1, 10, 0, 0, 0], [29, 43, 0, 0, 0], [1, 21, 0, 0, 0],
        [1, 13, 33, 42, 0], [15, 23, 0, 0, 0], [1, 32, 0, 0, 0], [16, 17, 43, 0, 0],
        [1, 9, 12, 17, 0], [1, 11, 12, 29, 0], [10, 0, 0, 0, 0], [2, 5, 35, 0, 0],
        [9, 21, 29, 42, 0], [41, 0, 0, 0, 0], [32, 40, 43, 0, 0], [24, 38, 0, 0, 0],
    ],
    [
        [8, 15, 0, 0, 0], [2, 3, 8, 18, 0], [1, 3, 4, 8, 0], [1, 5, 6, 0, 0],
        [1, 2, 0, 0, 0], [3, 9, 0, 0, 0], [1, 7, 0, 0, 0], [6, 8, 15, 0, 0],
        [1, 4, 6, 9, 14], [15, 18, 0, 0, 0], [4, 6, 7, 0, 0], [4, 15, 0, 0, 0],
        [10, 17, 0, 0, 0], [1, 9, 0, 0, 0], [1, 6, 0, 0, 0], [1, 11, 16, 0, 0],
    ],
    [
        [3, 5, 7, 25, 0], [16, 31, 0, 0, 0], [5, 35, 0, 0, 0], [10, 28, 0, 0, 0],
        [1, 9, 11, 13, 0], [3, 9, 0, 0, 0], [1, 4, 9, 10, 0], [5, 11, 28, 0, 0],
        [1, 10, 22, 0, 0], [4, 12, 20, 23, 0], [13, 24, 26, 0, 0], [3, 13, 30, 0, 0],
        [1, 5, 13, 0, 0], [2, 3, 4, 10, 0], [5, 10, 30, 0, 0], [9, 13, 16, 22, 0],
    ],
    [
        [1, 2, 0, 0, 0], [1, 17, 0, 0, 0], [16, 21, 0, 0, 0], [1, 5, 20, 23, 0],
        [2, 16, 23, 25, 0], [1, 5, 16, 27, 0], [1, 4, 9, 20, 23], [1, 3, 5, 0, 0],
        [8, 0, 0, 0, 0], [1, 2, 7, 14, 25], [1, 3, 27, 0, 0], [4, 16, 0, 0, 0],
        [19, 20, 21, 0, 0], [14, 22, 24, 0, 0], [1, 11, 12, 0, 0], [1, 2, 18, 23, 0],
    ],
];
/// Características que escolhem os dois grupos de pesos de cada classe.
#[rustfmt::skip]
const GRUPOS: [[[u8; 3]; 2]; CLASSES] = [[[1, 0, 0], [1, 10, 0]], [[3, 0, 0], [39, 0, 0]], [[1, 0, 0], [16, 0, 0]], [[2, 27, 0], [13, 0, 0]], [[1, 0, 0], [2, 26, 0]]];

/// A busca troca as tabelas com o programa rodando. No formato elas são fixas.
#[cfg(feature = "pesquisa")]
pub static mut TROCA: ([[[u8; 5]; N]; CLASSES], [[[u8; 3]; 2]; CLASSES]) = (CONTEXTOS, GRUPOS);
#[inline(always)]
fn tabelas(c: usize) -> ([[u8; 5]; N], [[u8; 3]; 2]) {
    #[cfg(feature = "pesquisa")]
    return unsafe { (TROCA.0[c], TROCA.1[c]) };
    #[cfg(not(feature = "pesquisa"))]
    (CONTEXTOS[c], GRUPOS[c])
}

/// Características consultadas por algum contexto. As outras nem chegam a ser calculadas.
const USADA: [[bool; F]; CLASSES] = {
    let mut u = [[cfg!(feature = "pesquisa"); F]; CLASSES];
    let mut c = 0;
    while c < CLASSES {
        let mut i = 0;
        while i < N * 5 {
            u[c][CONTEXTOS[c][i / 5][i % 5] as usize] = true;
            i += 1;
        }
        i = 0;
        while i < 6 {
            u[c][GRUPOS[c][i / 3][i % 3] as usize] = true;
            i += 1;
        }
        c += 1;
    }
    u
};
macro_rules! caracteristicas {
    ($c:literal: $($i:literal => $e:expr,)*) => {{
        let mut f = [0u32; F];
        $(if USADA[$c][$i] { f[$i] = $e; })*
        f
    }};
}

const MEIO: u32 = 0x8000_0000; // probabilidade 1/2 e nenhuma contagem: a memória nova pode ser só zeros
static RITMO: [i32; 256] = {
    let mut t = [0; 256];
    let mut n = 0;
    while n < 256 {
        t[n] = 65536 * 2 / (2 * n as i32 + 3);
        n += 1;
    }
    t
};

/// Tudo que o modelo aprende. Os valores guardados são diferenças para o estado inicial.
#[derive(Clone)]
struct Memoria {
    tab: Vec<[u32; 16]>, // probabilidade em 22 bits e contagem em 10
    pesos: [Vec<[f32; N]>; 2],
    apm: Vec<i16>,
    raro: Vec<i16>, // bits baixos dos valores grandes
    vistas: f32, // decisões já tomadas
}

/// Codifica ou decodifica decisões binárias. A mesma sequência de chamadas serve aos dois lados.
struct Codec<'a> {
    v: Intervalo,
    ler: Option<&'a [u8]>,
    x: u64,
    p: usize,
    out: Vec<u8>,
    m: Memoria,
    onde: [usize; N],
    grupo: [usize; 2],
    estica: Box<[f32; 4096]>,
    curva: [f32; 34],
}

impl<'a> Codec<'a> {
    fn novo(ler: Option<&'a [u8]>, base: Option<&Memoria>) -> Self {
        let m = base.cloned().unwrap_or_else(|| Memoria {
            tab: vec![[0; 16]; N << BITS],
            pesos: [vec![[0.0; N]; 1 << 16], vec![[0.0; N]; 1 << 16]],
            apm: vec![0; 33 << 16],
            raro: vec![0; 256],
            vistas: 0.0,
        });
        let mut c = Codec {
            v: Intervalo { a: 0, b: u64::MAX },
            ler,
            x: 0,
            p: 8,
            out: vec![],
            m,
            onde: [0; N],
            grupo: [0; 2],
            estica: Box::new(std::array::from_fn(|i| crate::numeros::estica((i as f32 + 0.5) * 1024.0))),
            curva: std::array::from_fn(|i| (aperta(i as f32 * 0.5 - 8.0) * 65535.0).trunc()),
        };
        if let Some(d) = ler {
            let mut w = [0; 8];
            let k = d.len().min(8);
            w[..k].copy_from_slice(&d[..k]);
            c.x = u64::from_be_bytes(w);
        }
        c
    }

    /// Passa um bit pelo codificador aritmético com probabilidade p, em 2^-22, de ser 1.
    #[inline(always)]
    fn passar(&mut self, y: usize, p: u32) -> usize {
        let meio = self.v.meio(p);
        if let Some(d) = self.ler {
            let y = (self.x <= meio) as usize;
            let n = self.v.escolher(meio, y);
            self.v.abrir(n);
            for _ in 0..n / 8 {
                self.x = self.x << 8 | d.get(self.p).copied().unwrap_or(0) as u64;
                self.p += 1;
            }
            return y;
        }
        let n = self.v.escolher(meio, y);
        if n > 0 {
            self.out.extend_from_slice(&self.v.b.to_be_bytes()[..n as usize / 8]);
            self.v.abrir(n);
        }
        y
    }

    /// Prepara um valor: cada contexto aponta uma linha de 16 decisões.
    #[inline(always)]
    fn apontar(&mut self, ctx: [u32; N], grupo: [usize; 2]) {
        for i in 0..N {
            self.onde[i] = (i << BITS) + (ctx[i].wrapping_mul(0x9E37_79B1) >> (32 - BITS)) as usize;
        }
        self.grupo = grupo;
    }

    /// Uma decisão: o nó escolhe a coluna, os contextos apontados escolhem as linhas.
    #[inline(always)]
    fn bit(&mut self, y: usize, no: usize) -> usize {
        let no = no & 15;
        let (mut e, mut x) = ([0u32; N], [0f32; N]);
        for i in 0..N {
            e[i] = self.m.tab[self.onde[i]][no] ^ MEIO;
        }
        for i in 0..N {
            // Poucas observações falam mais baixo.
            let n = (e[i] & 1023) as i32 as f32;
            x[i] = self.estica[(e[i] >> 20) as usize] * (n / (n + 0.9));
        }
        let g = self.grupo.map(|g| g * 16 + no);
        let soma = |w: &[f32; N]| {
            let mut a = [0f32; 8];
            for i in 0..N {
                a[i % 8] += x[i] * (w[i] + PESO);
            }
            (a[0] + a[4]) + (a[1] + a[5]) + ((a[2] + a[6]) + (a[3] + a[7]))
        };
        let s = [soma(&self.m.pesos[0][g[0]]), soma(&self.m.pesos[1][g[1]])];
        let t = (s[0] + s[1]) * 0.5;
        let t = if t > 7.999 { 7.999 } else { t };
        let t = if t < -7.999 { -7.999 } else { t };
        // Correção: o que realmente aconteceu nas vezes em que o modelo disse quase o mesmo.
        let q = (t + 8.0) * 2.0;
        let b = q as usize & 31;
        let (f, ia) = (q - b as f32, g[0] * 33 + b);
        let (u, v) = (self.curva[b] + self.m.apm[ia] as f32, self.curva[b + 1] + self.m.apm[ia + 1] as f32);
        let p = (aperta(t) + (u * (1.0 - f) + v * f) * (1.0 / 65536.0)) * 0.5;
        let y = self.passar(y, ((p * CHEIO) as u32).clamp(64, (1 << 22) - 64));
        // Aprendizado: contagens, pesos e correção.
        let alvo = if y == 1 { (1 << 22) - 1 } else { 0 };
        for i in 0..N {
            let (p, n) = ((e[i] >> 10) as i32, e[i] & 1023);
            let p = p + (((alvo - p) >> 7) * RITMO[n as usize & 255] >> 9);
            e[i] = ((p as u32) << 10 | (n + 1).min(LIMITE)) ^ MEIO;
        }
        for i in 0..N {
            self.m.tab[self.onde[i]][no] = e[i];
        }
        self.m.vistas += 1.0;
        let passo = 0.007 + 0.012 * (60_000.0 / (60_000.0 + self.m.vistas));
        for k in 0..2 {
            let erro = (y as f32 - aperta(s[k])) * passo;
            for (w, x) in self.m.pesos[k][g[k]].iter_mut().zip(&x) {
                *w += erro * x;
            }
        }
        let j = (f >= 0.5) as usize;
        let d = &mut self.m.apm[ia + j];
        *d += ((if y == 1 { 65535 } else { 0 }) - self.curva[b + j] as i32 - *d as i32 >> 6) as i16;
        y
    }

    /// Bit de pouco proveito, com uma probabilidade adaptativa só.
    #[inline(always)]
    fn bit_raro(&mut self, y: usize, c: usize) -> usize {
        let p = self.m.raro[c] as i32 + 32768;
        let y = self.passar(y, ((p as u32) << 6).clamp(4096, (1 << 22) - 4096));
        self.m.raro[c] += ((if y == 1 { 65535 } else { 0 }) - p >> 5) as i16;
        y
    }

    /// Inteiro com sinal: é zero?, sinal, expoente em unário e bits restantes.
    #[inline(always)]
    fn valor(&mut self, v: i32, zero_possivel: bool) -> i32 {
        if zero_possivel && self.bit((v != 0) as usize, 0) == 0 {
            return 0;
        }
        let neg = self.bit((v < 0) as usize, 8) == 1;
        let m = v.unsigned_abs();
        let alvo = 32 - m.leading_zeros(); // 1 para o módulo 1, 2 para 2 e 3...
        let mut e = 1;
        while e < 16 && self.bit((alvo > e) as usize, (e as usize).min(7)) == 1 {
            e += 1;
        }
        let mut r = 1u32;
        for b in (0..e - 1).rev() {
            let y = (m >> b & 1) as usize;
            // O bit logo abaixo do expoente ainda tem contexto. Os demais quase não têm.
            let y = if b + 2 == e { self.bit(y, 7 + (e as usize).clamp(2, 8)) } else { self.bit_raro(y, (e as usize - 1) << 4 | b as usize) };
            r = r << 1 | y as u32;
        }
        if neg { -(r as i32) } else { r as i32 }
    }

    /// Inteiro de n bits, do mais alto para o mais baixo, em linhas de sete nós.
    #[inline(always)]
    fn numero(&mut self, v: usize, n: u32, ctx: [u32; N], grupo: [usize; 2]) -> usize {
        let mut r = 1usize;
        for i in 0..n {
            if i % 3 == 0 {
                self.apontar(ctx.map(|c| (c ^ r as u32).wrapping_mul(0x2F0B_4C47)), grupo);
            }
            let no = 1 << (i % 3) | r & ((1 << (i % 3)) - 1);
            r = r << 1 | self.bit(v >> (n - 1 - i) & 1, no);
        }
        r & ((1 << n) - 1)
    }

    /// Fecha o código e devolve também o que foi aprendido.
    fn terminar(mut self) -> (Vec<u8>, Memoria) {
        for n in 0..=8u32 {
            let passo = 1u128 << (64 - 8 * n);
            let x = (self.v.a as u128 + passo - 1) / passo * passo;
            if x <= self.v.b as u128 {
                self.out.extend((0..n).map(|i| (x >> (56 - 8 * i)) as u8));
                break;
            }
        }
        while self.out.last() == Some(&0) {
            self.out.pop();
        }
        (self.out, self.m)
    }
}

/// Classe logarítmica com meio passo: 0, 1, 2, 3, 4-5, 6-7, 8-11, 12-15...
#[inline(always)]
fn faixa(v: u32) -> u32 {
    if v < 4 {
        return v;
    }
    let e = v.ilog2();
    2 * e + (v >> (e - 1) & 1)
}
#[inline(always)]
fn sinal(v: i32) -> u32 {
    (v > 0) as u32 + 2 * (v < 0) as u32
}
/// Sinal e tamanho de uma previsão em um número só.
#[inline(always)]
fn seta(v: i32) -> u32 {
    faixa(v.unsigned_abs()) * 2 + (v < 0) as u32
}
/// Um número por contexto, a partir das características que ele junta.
#[inline(always)]
fn juntar(c: usize, f: &[u32; F]) -> [u32; N] {
    let t = tabelas(c).0;
    let mut h = [c as u32 + 1; N];
    for j in 0..5 {
        for i in 0..N {
            let q = t[i][j] as usize % F;
            h[i] = (h[i] ^ (f[q] + 128 * q as u32)).wrapping_mul(0x2F0B_4C47).rotate_left(11);
        }
    }
    h
}
#[inline(always)]
fn grupos(c: usize, f: &[u32; F]) -> [usize; 2] {
    tabelas(c).1.map(|t| {
        let h = t.iter().fold(c as u32 + 1, |h, &q| h * 64 + f[q as usize % F].min(63));
        (h.wrapping_mul(0x9E37_79B1) >> 20) as usize
    })
}

struct Plano {
    larg: usize,
    quant: [i32; 64],
}

/// Percorre os blocos de uma faixa de MCUs e passa cada coeficiente pelo codec.
struct Modelo {
    planos: Vec<Plano>,
    dentro: [usize; 49], // índices em zigue-zague com linha e coluna maiores que zero
}

/// Resumo de um bloco já conhecido: coeficientes que não são zero e erro da previsão da média.
#[derive(Clone, Copy, Default)]
struct Resumo {
    dentro: u8,
    borda: [u8; 2],
    erro: i16,
}
const NADA: Bloco = [0; 64];

/// Vizinhos conhecidos: acima, ao lado, os dois cantos de cima e o bloco do componente anterior.
#[derive(Clone, Copy)]
struct Vizinhos<'a> {
    acima: Option<(&'a Bloco, Resumo)>,
    lado: Option<(&'a Bloco, Resumo)>,
    canto: (&'a Bloco, Resumo),
    outro: (&'a Bloco, Resumo),
    par: (&'a Bloco, Resumo),
}

impl Modelo {
    fn novo(e: &Estado) -> Self {
        let mut dentro = [0; 49];
        let mut i = 0;
        for k in 1..64 {
            if NATURAL[k] >= 8 && NATURAL[k] % 8 > 0 {
                dentro[i] = k;
                i += 1;
            }
        }
        let planos = e.comps.iter().map(|c| Plano { larg: c.larg, quant: e.quant[c.tq].map(|q| (q as i32).max(1)) }).collect();
        Modelo { planos, dentro }
    }

    /// As mesmas contas nos dois caminhos: AVX2 muda apenas a velocidade.
    fn faixa(&self, blocos: &mut [&mut [Bloco]], c: &mut Codec) {
        #[cfg(target_arch = "x86_64")]
        {
            #[target_feature(enable = "avx2,bmi1,bmi2")]
            unsafe fn rapida(m: &Modelo, b: &mut [&mut [Bloco]], c: &mut Codec) {
                m.faixa_base(b, c)
            }
            if crate::rapido() {
                return unsafe { rapida(self, blocos, c) };
            }
        }
        self.faixa_base(blocos, c)
    }

    /// Componentes em sequência; cada um pode olhar o anterior no mesmo lugar da imagem.
    #[inline(always)]
    fn faixa_base(&self, blocos: &mut [&mut [Bloco]], c: &mut Codec) {
        let mut resumos: Vec<Vec<Resumo>> = blocos.iter().map(|b| vec![Resumo::default(); b.len()]).collect();
        for j in 0..blocos.len() {
            let (antes, agora) = blocos.split_at_mut(j);
            let (rant, rag) = resumos.split_at_mut(j);
            let (p, bl, re) = (&self.planos[j], &mut *agora[0], &mut rag[0]);
            let alt = bl.len() / p.larg;
            for y in 0..alt {
                for x in 0..p.larg {
                    let i = y * p.larg + x;
                    let (ja, atual) = bl.split_at_mut(i);
                    let ver = |tem: bool, volta: usize| tem.then(|| (&ja[i - volta], re[i - volta]));
                    let nada = (&NADA, Resumo::default());
                    // Bloco correspondente do componente anterior: o de Cb para Cr, o de Y para Cb.
                    let par = j.checked_sub(1).map_or(nada, |q| {
                        let (l, n) = (self.planos[q].larg, antes[q].len());
                        let k = (y * (n / l) / alt) * l + x * l / p.larg;
                        (&antes[q][k], rant[q][k])
                    });
                    let v = Vizinhos {
                        acima: ver(y > 0, p.larg),
                        lado: ver(x > 0, 1),
                        canto: ver(x > 0 && y > 0, p.larg + 1).unwrap_or(nada),
                        outro: ver(y > 0 && x + 1 < p.larg, p.larg.wrapping_sub(1)).unwrap_or(nada),
                        par,
                    };
                    re[i] = self.bloco(&mut atual[0], j.min(2) as u32, p, v, c);
                }
            }
        }
    }

    #[inline(always)]
    fn bloco(&self, b: &mut Bloco, tp: u32, p: &Plano, viz: Vizinhos, c: &mut Codec) -> Resumo {
        // Na margem da imagem, o vizinho que falta empresta só o resumo do outro.
        let (a, ra) = viz.acima.unwrap_or((&NADA, viz.lado.map_or(Resumo::default(), |v| v.1)));
        let (l, rl) = viz.lado.unwrap_or((&NADA, viz.acima.map_or(Resumo::default(), |v| v.1)));
        let ((d, rd), (u, ru), (o, ro)) = (viz.canto, viz.outro, viz.par);
        let mut res = Resumo::default();
        let abs = |b: &Bloco, k: usize| b[k].unsigned_abs() as u32;
        let bordas = |r: &Resumo| (r.borda[0] + r.borda[1]) as u32;

        // Quantos coeficientes internos não são zero.
        let real = self.dentro.iter().filter(|&&k| b[k] != 0).count();
        let (na, nl, no, nd, nu) = (ra.dentro as u32, rl.dentro as u32, ro.dentro as u32, rd.dentro as u32, ru.dentro as u32);
        let f = caracteristicas![0:
            1 => tp,
            2 => na,
            3 => nl,
            4 => (na + nl) / 2,
            5 => no,
            6 => faixa(na),
            7 => faixa(nl),
            8 => (ra.borda[0] + rl.borda[0]) as u32,
            9 => (ra.borda[1] + rl.borda[1]) as u32,
            10 => (bordas(&ra) + bordas(&rl)) / 2,
            11 => bordas(&ro),
            12 => na.max(nl),
            13 => na.min(nl),
            14 => (na * 3 + nl) / 4,
            15 => (na + 3 * nl) / 4,
            16 => faixa((na + nl) / 2),
            17 => (na + nl) / 4,
            18 => faixa(no),
            19 => viz.acima.is_some() as u32 + 2 * viz.lado.is_some() as u32,
            20 => nd,
            21 => nu,
            22 => (2 * (na + nl) + nd + nu) / 6,
            23 => faixa((2 * (na + nl) + nd + nu) / 6),
            24 => (na + nl).abs_diff(nd + nu) / 3,
            25 => (na + nl).saturating_sub(nd).min(49),
            26 => faixa(na.abs_diff(nl)),
        ];
        let n = c.numero(real, 6, juntar(0, &f), grupos(0, &f)) as u32;
        res.dentro = n as u8;

        // Internos, da frequência baixa para a alta.
        let (mut resta, mut ant, mut maior) = (n, [0u32; 2], 0u32);
        for (i, &k) in self.dentro.iter().enumerate() {
            if resta == 0 {
                for &k in &self.dentro[i..] {
                    b[k] = 0;
                }
                break;
            }
            let (nat, i) = (NATURAL[k] as usize, i as u32);
            let (kc, kl, kd) = (ZIGUE[nat - 8] as usize, ZIGUE[nat - 1] as usize, ZIGUE[nat - 9] as usize);
            // Frequências vizinhas já lidas deste bloco. As bordas ainda não são conhecidas.
            let dc = if nat >= 16 { abs(b, kc) } else { 0 };
            let dl = if nat % 8 > 1 { abs(b, kl) } else { 0 };
            let perto = 2 * dc + 2 * dl + if nat >= 16 && nat % 8 > 1 { abs(b, kd) } else { 0 };
            let em_volta = 13 * (abs(a, k) + abs(l, k)) + 6 * abs(d, k) + 3 * abs(u, k);
            let altos = || faixa((k + 1..64).take(6).map(|q| abs(a, q) + abs(l, q)).sum::<u32>());
            // As quatro frequências ao redor desta em outro bloco.
            let cruz = |b: &Bloco| {
                let baixo = if nat < 56 { abs(b, ZIGUE[nat + 8] as usize) } else { 0 };
                let direita = if nat % 8 < 7 { abs(b, ZIGUE[nat + 1] as usize) } else { 0 };
                abs(b, kc) + abs(b, kl) + baixo + direita
            };
            // Continuidade: o que a emenda com o vizinho pede desta coluna, ou linha, de frequências.
            let pede = |v: &Bloco, ini: usize, passo: usize| {
                let mut s = 0i32;
                for q in 1..8 {
                    let z = ZIGUE[ini + passo * q] as usize;
                    let e = if q % 2 == 1 { -(v[z] as i32) } else { v[z] as i32 };
                    s += (e - if z < k { b[z] as i32 } else { 0 }) * p.quant[z];
                }
                s * 2 / p.quant[k]
            };
            let (pa, pl) = (pede(a, nat % 8, 8), pede(l, nat / 8 * 8, 1));
            let f = caracteristicas![1:
                1 => k as u32 | tp << 6,
                2 => tp,
                3 => i / 6 | tp << 4,
                4 => faixa(em_volta / 8),
                5 => faixa(abs(a, k)),
                6 => faixa(abs(l, k)),
                7 => faixa(abs(d, k)),
                8 => faixa(abs(u, k)),
                9 => faixa(perto),
                10 => resta.min(15),
                11 => resta,
                12 => n,
                13 => ant[0].min(7),
                14 => ant[1].min(7),
                15 => faixa(abs(o, k)),
                16 => sinal(a[k] as i32) * 3 + sinal(l[k] as i32),
                17 => sinal(o[k] as i32),
                18 => altos(),
                19 => (na + nl) / 4,
                20 => (49 - i) / 4,
                21 => resta * 8 / (49 - i),
                22 => seta(pa),
                23 => seta(pl),
                24 => seta(pa + pl),
                25 => faixa(cruz(a) + cruz(l)),
                26 => faixa(cruz(a)),
                27 => faixa(cruz(l)),
                28 => maior.min(15),
                29 => faixa((ant[0] + ant[1]) * 2 + perto),
                30 => faixa(abs(a, k) + abs(l, k) + abs(d, k) + abs(u, k)),
                31 => faixa(em_volta / 3),
                32 => (pa < 0) as u32 * 2 + (pl < 0) as u32,
                33 => faixa(cruz(o)),
                34 => no / 4,
                35 => faixa((em_volta / 4 + cruz(a) + cruz(l)) / 2),
                36 => resta.min(7),
                37 => faixa(em_volta / 8) / 2,
                38 => resta.min(15) / 2,
                39 => faixa(perto) / 2,
                40 => faixa(cruz(a) + cruz(l)) / 2,
                41 => faixa(dc),
                42 => faixa(dl),
                43 => sinal(b[kd] as i32 * (nat >= 16 && nat % 8 > 1) as i32) * 9 + sinal(b[kc] as i32 * (nat >= 16) as i32) * 3 + sinal(b[kl] as i32 * (nat % 8 > 1) as i32),
            ];
            c.apontar(juntar(1, &f), grupos(1, &f));
            let v = c.valor(b[k] as i32, 49 - i != resta);
            b[k] = v as i16;
            resta -= (v != 0) as u32;
            ant = [v.unsigned_abs(), ant[0]];
            maior = maior.max(ant[0]);
        }

        // Bordas: a continuidade com o vizinho prevê o valor. A primeira linha de frequências olha
        // o bloco de cima e a primeira coluna olha o do lado.
        for eixo in 0..2 {
            // Na ordem natural: distância entre termos da borda e entre os que somam para cada um.
            let (passo, cruz) = if eixo == 0 { (1, 8) } else { (8, 1) };
            let vizinho = if eixo == 0 { viz.acima } else { viz.lado };
            let kz = |q: usize| ZIGUE[q * passo] as usize;
            let kc = |q: usize| ZIGUE[q * passo + cruz] as usize; // primeiro termo interno
            let conta = |b: &Bloco, k: &dyn Fn(usize) -> usize| (1..8).filter(|&q| b[k(q)] != 0).count() as u32;
            let (va, vl, vo, e) = (ra.borda[eixo] as u32, rl.borda[eixo] as u32, ro.borda[eixo] as u32, eixo as u32 | tp << 1);
            let (vd, vu) = (rd.borda[eixo] as u32, ru.borda[eixo] as u32);
            let real = conta(b, &kz) as usize;
            let f = caracteristicas![2:
                1 => e,
                2 => va,
                3 => vl,
                4 => va + vl,
                5 => (va + vl) / 2,
                6 => vo,
                7 => n,
                8 => faixa(n),
                9 => res.borda[0] as u32,
                10 => n / 3,
                11 => n / 6,
                12 => va.max(vl),
                13 => va.min(vl),
                14 => faixa((na + nl) / 2),
                15 => conta(b, &kc),
                16 => vd,
                17 => vu,
                18 => (va + vl + vd + vu) / 2,
                19 => tp,
            ];
            let nb = c.numero(real, 3, juntar(2, &f), grupos(2, &f)) as u32;
            res.borda[eixo] = nb as u8;
            let (mut resta, mut ant) = (nb, [0u32; 2]);
            for q in 1..8 {
                let k = kz(q);
                if resta == 0 {
                    b[k] = 0;
                    continue;
                }
                let prev = vizinho.map_or(0, |v| continuar(v.0, b, p, q * passo, cruz));
                let m = prev.unsigned_abs();
                let media = faixa((13 * (abs(a, k) + abs(l, k)) + 6 * abs(d, k)) / 8);
                let f = caracteristicas![3:
                    1 => (q as u32) << 3 | e,
                    2 => e,
                    3 => faixa(m / 2),
                    4 => sinal(prev / 4),
                    5 => resta,
                    6 => faixa(abs(a, k)),
                    7 => faixa(abs(l, k)),
                    8 => media,
                    9 => faixa(abs(o, k)),
                    10 => sinal(o[k] as i32),
                    11 => ant[0].min(15),
                    12 => sinal(a[k] as i32) * 3 + sinal(l[k] as i32),
                    13 => faixa(n),
                    14 => nb,
                    15 => m.min(63) + 1,
                    16 => faixa(ant[0] * 2 + abs(l, k) + abs(a, k)),
                    17 => faixa(m / 2) / 2,
                    18 => seta(prev / 2),
                    19 => seta(prev),
                    20 => seta(if eixo == 0 { l[k] } else { a[k] } as i32),
                    21 => if eixo == 1 { faixa(abs(b, ZIGUE[q] as usize)) } else { 0 },
                    22 => faixa(abs(b, kc(q))),
                    23 => sinal(b[kc(q)] as i32),
                    24 => seta(prev / 4),
                    25 => seta(prev / 8),
                    26 => faixa(m / 2) / 3,
                    27 => q as u32,
                    28 => if q < 7 { faixa(abs(b, kc(q + 1))) } else { 0 },
                    29 => seta(prev / 2).min(20),
                    30 => ant[1].min(15),
                    31 => seta(vizinho.map_or(0, |v| v.0[k] as i32)),
                    32 => media / 2,
                    33 => faixa(n) / 2,
                    34 => tp,
                    35 => media * 2 + (prev < 0) as u32,
                    36 => (m & 3) + 4 * (m / 4).min(5),
                ];
                c.apontar(juntar(3, &f), grupos(3, &f));
                let v = c.valor(b[k] as i32, 8 - q as u32 != resta);
                b[k] = v as i16;
                resta -= (v != 0) as u32;
                ant = [v.unsigned_abs(), ant[0]];
            }
        }

        // Média do bloco, prevista pelas duas emendas. Sem vizinhos, vale zero.
        let pa = viz.acima.map(|v| continuar(v.0, b, p, 0, 8));
        let pl = viz.lado.map(|v| continuar(v.0, b, p, 0, 1));
        let (prev, dif) = match (pa, pl) {
            (Some(x), Some(y)) => ((x + y) / 2, x - y),
            (Some(x), None) | (None, Some(x)) => (x, 40),
            _ => (0, 400),
        };
        let ambos = pa.is_some() && pl.is_some();
        let folga = dif.unsigned_abs();
        // Quanto cada emenda erra nas primeiras frequências: a mais lisa merece mais confiança.
        let torta = |v: &Bloco, passo: usize, cruz: usize| {
            let erro = |q: usize| {
                let k = ZIGUE[q * passo] as usize;
                (continuar(v, b, p, q * passo, cruz) - 4 * b[k] as i32) * p.quant[k] / p.quant[0]
            };
            erro(1).unsigned_abs() + erro(2).unsigned_abs() + erro(3).unsigned_abs()
        };
        let ea = || viz.acima.map_or(0, |v| torta(v.0, 1, 8));
        let el = || viz.lado.map_or(0, |v| torta(v.0, 8, 1));
        let base = (prev + if prev < 0 { -2 } else { 2 }) / 4;
        let media = if ambos { (a[0] as i32 + l[0] as i32) / 2 - base } else { 0 };
        let (rea, rel) = (ra.erro.unsigned_abs() as u32, rl.erro.unsigned_abs() as u32);
        let nb = bordas(&res);
        let f = caracteristicas![4:
            1 => tp,
            2 => faixa(folga / 2),
            3 => faixa(n),
            4 => nb,
            5 => seta(media),
            6 => sinal(o[0] as i32),
            7 => faixa(abs(o, 0)),
            8 => (folga / 3).min(63),
            9 => faixa(ea() / 2),
            10 => faixa(el() / 2),
            11 => faixa(rel),
            12 => faixa(rea),
            13 => faixa(rel + rea),
            14 => sinal(rl.erro as i32) * 3 + sinal(ra.erro as i32),
            15 => (na + nl) / 4,
            16 => if ambos { sinal(dif) + 1 } else { 0 },
            17 => seta(ro.erro as i32),
            18 => faixa(ea().min(el()) / 2),
            19 => viz.acima.is_some() as u32 + 2 * viz.lado.is_some() as u32,
            20 => faixa((ea() + el()) / 4),
            21 => faixa(folga / 2) / 2,
            22 => faixa(rel + rea) / 2,
            23 => (prev & 3) as u32,
            24 => if ambos { seta(dif / 4) } else { 0 },
            25 => seta(media).min(21),
            26 => faixa(n + nb),
            27 => faixa(ro.erro.unsigned_abs() as u32),
        ];
        c.apontar(juntar(4, &f), grupos(4, &f));
        let v = c.valor(b[0] as i32 - base, true);
        res.erro = v.clamp(-32000, 32000) as i16;
        b[0] = (base + v) as i16;
        res
    }
}

/// Valor, em quartos do passo de quantização, que iguala o bloco ao vizinho na linha que os separa.
/// Ali toda função da base vale 1, ou +1 e -1 alternados do lado oposto; as de frequência zero pesam
/// 1 e as outras a raiz de 2.
#[inline(always)]
fn continuar(viz: &Bloco, b: &Bloco, p: &Plano, nat: usize, cruz: usize) -> i32 {
    let z = |i: usize| ZIGUE[nat + i * cruz] as usize;
    let mut soma = 0i32;
    for i in 1..8 {
        let k = z(i);
        let v = viz[k] as i32;
        soma = soma.wrapping_add((if i % 2 == 1 { -v } else { v } - b[k] as i32).wrapping_mul(p.quant[k]));
    }
    let k = z(0);
    (viz[k] as i32).wrapping_mul(p.quant[k]).wrapping_mul(4).wrapping_add(soma.wrapping_mul(181) / 32) / p.quant[k]
}

/// Limites, em linhas de MCU, de n faixas.
fn faixas(e: &Estado, n: usize) -> Vec<usize> {
    (0..=n).map(|i| e.mcuy * i / n).collect()
}

/// Roda o modelo em n faixas. A do meio vai primeiro e as outras, em paralelo, partem do que ela
/// aprendeu. Na leitura, `dados` traz o código de cada uma.
fn modelar(e: &mut Estado, n: usize, dados: Option<&[&[u8]]>, linhas: usize) -> Res<Vec<Vec<u8>>> {
    let (cortes, modelo) = (faixas(e, n), Modelo::novo(e));
    let mut partes: Vec<Vec<&mut [Bloco]>> = (0..n).map(|_| vec![]).collect();
    for c in &mut e.comps {
        let linha = c.larg * c.v;
        let mut resto = &mut c.blocos[..];
        for (i, q) in cortes.windows(2).enumerate() {
            let (a, b) = resto.split_at_mut((q[1] - q[0]) * linha);
            partes[i].push(a);
            resto = b;
        }
    }
    let uma = |i: usize, b: &mut Vec<&mut [Bloco]>, base: Option<&Memoria>| {
        let mut c = Codec::novo(dados.map(|d| d[i]), base);
        modelo.faixa(b, &mut c);
        c.terminar()
    };
    let mut out = vec![vec![]; n];
    let meio = n / 2;
    let (feito, mut base) = uma(meio, &mut partes[meio], None);
    out[meio] = feito;
    for l in base.tab.iter_mut().filter(|_| n > 1).flatten() {
        let v = *l ^ MEIO;
        *l = (v & !1023 | (v & 1023).min(HERDADA)) ^ MEIO;
    }
    let mut fila: Vec<_> = out.iter_mut().zip(&mut partes).enumerate().filter(|t| t.0 != meio).collect();
    for grupo in fila.chunks_mut(linhas.max(1)) {
        std::thread::scope(|s| {
            let (uma, base) = (&uma, &base);
            let v: Vec<_> = grupo.iter_mut().map(|(i, (saida, b))| s.spawn(move || **saida = uma(*i, b, Some(base)).0)).collect();
            v.into_iter().try_for_each(|t| t.join().map_err(|_| "falha no modelo"))
        })?;
    }
    Ok(out)
}

fn por_var(out: &mut Vec<u8>, mut n: usize) {
    while n > 127 {
        out.push(n as u8 | 128);
        n >>= 7;
    }
    out.push(n as u8);
}

/// Separa um JPEG no início de `d` em cabeçalho e coeficientes. Devolve também os bytes usados.
/// Imagens com mais de `faixa` blocos são divididas para rodar em paralelo; zero nunca divide.
pub fn abrir(d: &[u8], linhas: usize, faixa: usize) -> Res<(Vec<u8>, Vec<u8>, usize)> {
    let (mut e, mut cab, mut pad, mut quant) = (Estado::vazio(), vec![], None, None);
    let usado = andar(d, &mut e, &mut cab, |e, v, p, _| {
        // Os coeficientes só ficam completos na última varredura; o leitor conhece a tabela da primeira.
        quant.get_or_insert(e.quant);
        ler_varredura(e, v, d, p, &mut pad)
    })?;
    let pad = pad.unwrap_or(true);
    // Só vale se o mesmo caminho de volta devolver o arquivo, byte por byte.
    let (mut refeito, mut comps) = (Vec::with_capacity(usado + 16), std::mem::take(&mut e.comps));
    andar(&cab, &mut Estado::vazio(), &mut refeito, |e, v, p, out| {
        std::mem::swap(&mut e.comps, &mut comps);
        let r = gravar_varredura(e, v, out, pad);
        std::mem::swap(&mut e.comps, &mut comps);
        r.map(|_| p)
    })?;
    if refeito != d[..usado] {
        return Err("jpeg não se refaz igual");
    }
    (e.comps, e.quant) = (comps, quant.ok_or("jpeg sem imagem")?);
    let blocos: usize = e.comps.iter().map(|c| c.blocos.len()).sum();
    let n = if faixa == 0 { 1 } else { (blocos / faixa).clamp(1, 64).min(e.mcuy) };
    let codigos = modelar(&mut e, n, None, linhas)?;
    let mut blob = vec![pad as u8 | (n as u8 - 1) << 1];
    for c in &codigos {
        por_var(&mut blob, c.len());
    }
    blob.extend(codigos.concat());
    Ok((cab, blob, usado))
}

/// Refaz o arquivo a partir do cabeçalho e dos coeficientes.
pub fn fechar(cab: &[u8], blob: &[u8], linhas: usize) -> Res<Vec<u8>> {
    let (mut out, mut lido) = (vec![], false);
    let mut r = crate::programa::Leitor { b: blob, p: 0 };
    let x = r.u8()?;
    let (pad, n) = (x & 1 == 1, (x >> 1) as usize + 1);
    let usado = andar(cab, &mut Estado::vazio(), &mut out, |e, v, p, out| {
        if !lido {
            if n > e.mcuy.min(64) {
                return Err("faixas demais");
            }
            let tam = (0..n).map(|_| r.var().map(|v| v as usize)).collect::<Res<Vec<_>>>()?;
            let mut partes = vec![];
            for n in tam {
                partes.push(blob.get(r.p..).and_then(|b| b.get(..n)).ok_or("coeficientes cortados")?);
                r.p += n;
            }
            if r.p != blob.len() {
                return Err("sobras nos coeficientes");
            }
            modelar(e, n, Some(&partes), linhas)?;
            lido = true;
        }
        gravar_varredura(e, v, out, pad)?;
        Ok(p)
    })?;
    if usado == cab.len() { Ok(out) } else { Err("sobras no cabeçalho") }
}

/// Imagens já abertas, para a busca de contextos repetir só o modelo.
#[cfg(feature = "pesquisa")]
pub mod busca {
    use super::*;
    static BANCO: std::sync::Mutex<Vec<std::sync::Arc<Estado>>> = std::sync::Mutex::new(vec![]);

    pub fn guardar(d: &[u8]) -> Res<usize> {
        let (mut e, mut pad, mut quant) = (Estado::vazio(), None, None);
        andar(d, &mut e, &mut vec![], |e, v, p, _| {
            quant.get_or_insert(e.quant);
            ler_varredura(e, v, d, p, &mut pad)
        })?;
        e.quant = quant.ok_or("jpeg sem imagem")?;
        let mut b = BANCO.lock().map_err(|_| "banco")?;
        b.push(std::sync::Arc::new(e));
        Ok(b.len() - 1)
    }

    /// Bytes da faixa do meio, de até `faixa` blocos, com as tabelas do momento.
    pub fn medir(i: usize, faixa: usize) -> usize {
        let e = BANCO.lock().unwrap()[i].clone();
        let blocos: usize = e.comps.iter().map(|c| c.blocos.len()).sum();
        let (n, modelo) = ((blocos / faixa.max(1)).clamp(1, e.mcuy), Modelo::novo(&e));
        let (de, ate) = (e.mcuy * (n / 2) / n, e.mcuy * (n / 2 + 1) / n);
        let mut b: Vec<Vec<Bloco>> = e.comps.iter().map(|c| c.blocos[de * c.larg * c.v..ate * c.larg * c.v].to_vec()).collect();
        let mut c = Codec::novo(None, None);
        modelo.faixa(&mut b.iter_mut().map(|b| &mut b[..]).collect::<Vec<_>>(), &mut c);
        c.terminar().0.len()
    }
}
