//! Modelo de estudo: mede o custo em bits de desenhos alternativos do previsor.
//! Só existe no núcleo de pesquisa. Não define formato nem busca velocidade.

use crate::contexto::{dominio, forca, mix, Fonte, ERROS, FORCAS, LEITURAS};
use crate::numeros::{aperta, estica, CHEIO};
use crate::programa::Programa;
use crate::tabelas::Tabelas;

/// Valores de cada escolha do desenho. Os experimentos trocam estes números.
pub const PADRAO: [f32; 64] = [
    1.5 / 4194304.0, // 0  escala da entrada de confiança
    1.0,             // 1  escala da taxa dos misturadores
    32.0,            // 2  reforço inicial da taxa
    1024.0,          // 3  duração do reforço
    0.5,             // 4  peso da mistura na probabilidade final
    0.0,             // 5
    0.0,             // 6
    0.031_25,        // 7  taxa das correções
    0.005_86,        // 8  taxa do misturador final
    1.5,             // 9  memória inicial dos mapas
    0.0,             // 10 1 = linha nova do misturador começa igual à última usada
    0.0,             // 11 1 = reforço da taxa contado por linha
    1.5,             // 12 peso inicial total
    255.0,           // 13 memória das regras
    1023.0,          // 14 memória dos casamentos
    0.0,             // 15 1 = sem o mapa de estados
    0.0,             // 16 1 = sem o mapa de histórico
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0,             // 32 estudo: 0 mapa de estados, 1 tabelas aditivas, 2 idem com erro comum, 3 probabilidade direta
    0.0,             // 33 estudo: histórico (0 sem, 1 mapa próprio, 2 somado às tabelas)
    0.0,             // 34 estudo: pesos dos seletores (0 por byte, 1 por metade, 2 por bit)
    0.02,            // 35 estudo: taxa das tabelas
    32.0,            // 36 estudo: memória da probabilidade direta
    1.0,             // 37 estudo: pesos aprendidos a cada meio byte
    0.0,             // 38 estudo: tabela de descida
    0.4,             // 39 estudo: partida das tabelas
    0.0,
    1.0,             // 41 estudo: partida do ganho por contagem
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
    0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
];
pub static mut BOTOES: [f32; 64] = PADRAO;
fn b(i: usize) -> f32 {
    unsafe { BOTOES[i] }
}

/// Contagens que os 16 níveis representam.
const NIVEL: [f32; 16] = [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 8.0, 10.0, 12.0, 16.0, 20.0, 24.0, 32.0, 48.0, 64.0];
const SOBE: [u32; 16] = [0, 0, 0, 0, 0, 0, 1, 1, 1, 3, 3, 3, 7, 15, 15, u32::MAX];
const DESCE: [[u32; 16]; 8] = [
    [0, 1, 2, 2, 3, 4, 4, 5, 5, 5, 6, 6, 6, 6, 7, 7],
    [0, 1, 2, 3, 3, 4, 4, 5, 5, 6, 6, 7, 7, 7, 8, 8],
    [0, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5],
    [0, 1, 2, 3, 4, 4, 5, 6, 7, 7, 8, 9, 9, 10, 11, 12],
    [0, 1, 2, 3, 4, 5, 6, 7, 7, 8, 9, 10, 11, 12, 13, 14],
    [0, 1, 2, 2, 3, 4, 5, 5, 6, 6, 7, 8, 8, 9, 10, 10],
    [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 14],
    [0, 0, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5, 5, 5],
];

struct Mapa {
    p: Vec<f32>, // 0..1
    n: Vec<f32>,
    lim: f32,
}
impl Mapa {
    fn novo(ini: Vec<f32>, lim: f32) -> Self {
        Mapa { n: vec![0.0; ini.len()], p: ini, lim }
    }
    fn st(&self, i: usize) -> f32 {
        estica(self.p[i] * CHEIO)
    }
    fn treina(&mut self, i: usize, y: f32) {
        self.p[i] += (y - self.p[i]) / (self.n[i] + 1.5);
        self.n[i] = (self.n[i] + 1.0).min(self.lim);
    }
}

#[target_feature(enable = "avx2,bmi1,bmi2")]
pub unsafe fn custo_avx2(dados: &[u8], t: &Tabelas, pr: Programa) -> f64 {
    custo(dados, t, pr)
}

#[inline(always)]
fn custo(dados: &[u8], t: &Tabelas, pr: Programa) -> f64 {
    let (var, his) = (b(32) as i32, b(33) as i32);
    let (lr_t, lim_d) = (b(35), b(36));
    let atraso = b(37) > 0.0;
    let por_metade = b(34) as i32;
    let desce = &DESCE[b(38) as usize];
    let mut fonte = Fonte::nova(&pr, dados.len());
    let nc = fonte.nc;
    let nr = fonte.regras.len();
    let ns = pr.sel.len();
    let duas = his == 1;
    let modo_u = b(56) as usize;
    let quais: Vec<usize> = (0..nc).filter(|&i| match modo_u { 0 => false, 1 => true, _ => (b(57) as u64) >> i & 1 == 1 }).collect();
    let nu = quais.len() * (1 + (b(58) > 0.0) as usize);
    let fora: Vec<bool> = (0..nc).map(|i| (b(59) as u64) >> i & 1 == 1).collect();
    let nx = nc * (1 + duas as usize) + 3 * nr + 2 + 1 + nu;
    let l = (nx + 7) / 8 * 8;

    let mut est = Vec::new();
    let mut hist = Vec::new();
    for _ in 0..nc {
        for i in 0..256 {
            let (a, c) = t.pares.get(i).copied().unwrap_or((0, 0));
            est.push((c as f32 + 0.4) / (a as f32 + c as f32 + 0.8));
        }
        for h in 0..256u32 {
            let (mut num, mut den, mut w) = (4.0f32, 8.0f32, 10.0f32);
            if h > 0 {
                for i in 0..31 - h.leading_zeros() {
                    den += w;
                    num += (h >> i & 1) as f32 * w;
                    w *= 0.8;
                }
            }
            hist.push(num / den);
        }
    }
    let lim = 255.0;
    let (mut m1, mut m2) = (Mapa::novo(est, lim), Mapa::novo(hist, lim));
    let mut mr = Vec::new();
    for _ in 0..nr {
        for i in 0..LEITURAS[3] {
            let (a, c) = match i {
                i if i < LEITURAS[1] => (i / 8 * 4 + 1, 64),
                i if i < LEITURAS[2] => (((i - LEITURAS[1]) / 8).count_ones() as usize * 2 + 1, 14),
                _ => (1, 2),
            };
            let (a, c) = (a as f32, c as f32);
            mr.push((a * 4.0 + (c - a) * 2.0) / (c * 4.0));
        }
    }
    let mut mr = Mapa::novo(mr, 255.0);
    mr.n.fill(2.0);
    let mut mc = Vec::new();
    let porbit = b(52) > 0.0;
    for _ in 0..2 {
        for i in 0..FORCAS * ERROS {
            let (f, e) = ((i / ERROS) as f32 + 2.0, 4 - (i as u32 % ERROS as u32).count_ones());
            for _ in 0..8 {
                mc.push(f / (f + 1.0 + 2.0 * e as f32));
            }
        }
    }
    let mut mc = Mapa::novo(mc, 1023.0);

    // Tabelas aditivas: por contexto, 16 níveis para cada contagem e 16 históricos curtos.
    let d = b(39);
    let mut t1 = Vec::new();
    let mut ganho = vec![0f32; nc * 16];
    for i in 0..2 * nc {
        for q in 0..32 {
            t1.push(((NIVEL[q & 15] + d) / d).ln());
            ganho[i % nc * 16 + (q & 15)] = NIVEL[q & 15] / (NIVEL[q & 15] + b(41));
        }
    }
    let banco = b(40) > 0.0;
    let por_m = b(60) > 0.0;
    let i1 = |i: usize, s: usize| i * 32 + (s & 15) + if banco && s >> 4 == 0 { 16 } else { 0 };
    let i0 = |i: usize, s: usize| i * 32 + (s >> 4) + if banco && s & 15 == 0 { 16 } else { 0 };
    let mut th2 = vec![0f32; nc * 16];
    let salto = b(48) as usize;
    let fixo = b(49) > 0.0;
    let (qp, qt) = (b(42), b(43));
    let quant = |v: f32, q: f32| if q > 0.0 { (v * q).round() / q } else { v };
    let mut t0: Vec<f32> = t1.iter().map(|v| -v).collect();
    let mut th = vec![0f32; nc * 16];

    let mask = (1usize << pr.tab.min(20)) - 1;
    let mut tab = vec![0u32; 16 * (mask + 1)];
    let mut base = [0; 8];
    let mut np = 0;
    let fator = if por_metade == 2 { 16 } else { 2 };
    for (k, s) in pr.sel.iter().enumerate() {
        base[k] = np;
        np += l * dominio(s).max(256) * fator;
    }
    let mut w = vec![b(12) / nx as f32; np];
    let mut fin = vec![1.0 / ns as f32; ns * 256];
    let herda = b(61) > 0.0;
    let mut usada = vec![false; np / l + 1];
    let mut ultima = [usize::MAX; 8];
    let np_apm = if b(53) > 0.0 { b(53) as usize + 1 } else { 33 };
    let chave_bits = if b(55) > 0.0 { (2 << b(55) as u32) - 1 } else { 0xFFFF };
    let vias = if b(54) > 0.0 { b(54) as usize } else { 3 };
    let mut apm = Vec::new();
    for _ in 0..131072 {
        for j in 0..np_apm {
            apm.push(aperta(j as f32 * 24.0 / (np_apm - 1) as f32 - 12.0));
        }
    }
    let mut x = [[0f32; 144]; 4];
    let mut tu = vec![0u32; 1 << 20];
    let mut mu = Mapa::novo((0..quais.len() * 2 * 1024 * 8).map(|i| { let c = (i / 8 % 1024 / 4) as f32; (c + 1.0) / (c + 1.6) }).collect(), 255.0);
    let mut vagas = vec![(0usize, 0u32, 0u32, 0u32); quais.len()]; // posicao, chave, byte|256, contagem
    let mut hu = vec![0u32; quais.len()];
    let mut custo = 0f64;
    let mut passos = 0f32;
    for n in 0..dados.len() {
        let c = dados[n] as usize;
        let mut c0 = 1usize;
        for (k, &i) in quais.iter().enumerate() {
            let h = mix(fonte.hash[i], 0x1234_5677u32.wrapping_mul(i as u32 + 1));
            let (q, ch) = ((h.wrapping_mul(0x2545_F491) >> 12) as usize, h & 0xFFFF);
            let v = tu[q];
            vagas[k] = if v >> 16 == ch && v & 255 != 0 { (q, ch, v >> 8 & 255 | 256, v & 255) } else { (q, ch, 0, 0) };
        }
        for metade in 0..2 {
            let nib = if metade == 0 { c >> 4 } else { c & 15 };
            // Baldes.
            let mut balde = [0usize; 40];
            for i in 0..nc {
                let h = fonte.hash[i];
                let g = if metade == 0 { h } else { mix(h, (c0 as u32).wrapping_mul(0x3D4D_51CB)) };
                let g = mix(g, 0x5851_F42D);
                let (chave, lugar) = ((g >> 16 & chave_bits) | 1, (g.wrapping_mul(0x2545_F491) >> 5) as usize);
                let mut pior = (0, u32::MAX);
                let mut achou = false;
                for v in 0..vias {
                    let q = ((lugar ^ v) & mask) * 16;
                    if tab[q] >> 16 == chave {
                        balde[i] = q;
                        achou = true;
                        break;
                    }
                    let peso = if tab[q] == 0 { 0 } else { 1 + (tab[q] & 0xFFFF) };
                    if peso < pior.1 {
                        pior = (q, peso);
                    }
                }
                if !achou {
                    let q = pior.0;
                    tab[q..q + 16].fill(0);
                    tab[q] = chave << 16;
                    for v in 1..16 {
                        tab[q + v] = 0x8000_0000;
                    }
                    balde[i] = q;
                }
                let q = balde[i];
                if tab[q] & 0xFFFF < 255 {
                    tab[q] += 1;
                }
            }
            let sels: Vec<usize> = (0..ns).map(|k| if fonte.porbit[k] { usize::MAX } else { fonte.ativo[k] }).collect();
            let mut guarda = [(0usize, 0f32, 0f32); 4]; // c0, prob final, y
            let mut saidas = [[0f32; 8]; 4];
            let mut probs = [[0f32; 8]; 4];
            let mut linhas = [[0usize; 8]; 4];
            for bit in 0..4 {
                let y = nib >> (3 - bit) & 1;
                let yf = y as f32;
                let no = 1 << bit | nib >> (4 - bit);
                let xb = &mut x[bit];
                let pb = metade * 4 + bit;
                let ms = if por_m { metade * nc } else { 0 };
                for i in 0..nc {
                    let e = tab[balde[i] + no];
                    let (s, h) = ((e & 255) as usize, (e >> 8 & 255) as usize);
                    let novo = h == 0;
                    xb[i] = if novo {
                        0.0
                    } else {
                        match var {
                            0 => m1.st(i * 256 + s),
                            3 => estica((e >> 16) as f32 * 64.0) * ganho[i * 16 + s],
                            _ => {
                                let mut v = quant(t1[i1(i + ms, s)], qt) + quant(t0[i0(i + ms, s)], qt);
                                if his >= 2 {
                                    v += quant(th[i * 16 + curto(h)], qt);
                                }
                                if his == 3 {
                                    v += quant(th2[i * 16 + (h >> 4)], qt);
                                }
                                v
                            }
                        }
                    };
                    if duas {
                        xb[nc + i] = if novo { 0.0 } else { m2.st(i * 256 + h) };
                    }
                }
                let mut j = nc * (1 + duas as usize);
                for (k, r) in fonte.regras.iter().enumerate() {
                    let e = r.e as usize | 256;
                    if e >> (8 - pb) == c0 {
                        let s = if e >> (7 - pb) & 1 == 1 { 1.0 } else { -1.0 };
                        let ini = k * LEITURAS[3];
                        xb[j] = s * mr.st(ini + (r.media as usize >> 12) * 8 + pb);
                        xb[j + 1] = s * mr.st(ini + LEITURAS[1] + (r.hist as usize & 63) * 8 + pb);
                        xb[j + 2] = s * mr.st(ini + LEITURAS[2] + r.chave * 8 + pb);
                    } else {
                        xb[j..j + 3].fill(0.0);
                    }
                    j += 3;
                }
                for (k, q) in fonte.casas.iter().enumerate() {
                    let e = q.e as usize;
                    xb[j] = if e >> (8 - pb) == c0 {
                        let s = if e >> (7 - pb) & 1 == 1 { 1.0 } else { -1.0 };
                        s * mc.st(((k * FORCAS + forca(q.n)) * ERROS + (q.hist as usize & (ERROS - 1))) * 8 + if porbit { pb } else { 0 })
                    } else {
                        0.0
                    };
                    j += 1;
                }
                j += 1;
                for k in 0..quais.len() {
                    let (_, _, e, ct) = vagas[k];
                    let e = e as usize;
                    let vale = e != 0 && e >> (8 - pb) == c0;
                    let s = if vale { if e >> (7 - pb) & 1 == 1 { 1.0 } else { -1.0 } } else { 0.0 };
                    let q = (ct.min(63) as usize) << 2 | hu[k] as usize & 3;
                    xb[j] = if vale { s * mu.st((k * 1024 + q) * 8 + pb) } else { 0.0 };
                    j += 1;
                    if b(58) > 0.0 {
                        let q = (ct.min(3) as usize) << 6 | hu[k] as usize & 63;
                        xb[j] = if vale { s * mu.st(((quais.len() + k) * 1024 + q) * 8 + pb) } else { 0.0 };
                        j += 1;
                    }
                }
                j -= 1;
                for i in 0..nc {
                    if fora[i] {
                        xb[i] = 0.0;
                    }
                }
                j += 1;
                xb[j] = 1.0;
                // Mistura.
                let mut s = 0.0;
                for k in 0..ns {
                    let v = if sels[k] == usize::MAX {
                        c0
                    } else {
                        match por_metade {
                            0 => sels[k],
                            1 => sels[k] * 2 + metade,
                            _ => sels[k] * 16 + pb,
                        }
                    };
                    let q = base[k] + v * l;
                    if herda && !usada[q / l] {
                        usada[q / l] = true;
                        if ultima[k] != usize::MAX {
                            w.copy_within(ultima[k]..ultima[k] + l, q);
                        }
                    }
                    ultima[k] = q;
                    linhas[bit][k] = q;
                    saidas[bit][k] = produto(&xb[..l], &w[q..q + l]).clamp(-12.0, 12.0);
                    probs[bit][k] = aperta(saidas[bit][k]);
                    s += saidas[bit][k] * fin[final_em(c0, pb) * ns + k];
                }
                let s = s.clamp(-11.999, 11.999);
                let pf = aperta(s);
                let pos = (s + 12.0) * ((np_apm - 1) as f32 / 24.0);
                let bi = pos as usize;
                let fr = pos - bi as f32;
                let c1 = (fonte.mem.c8 & 255) as usize;
                let outro = if ns > 1 { fonte.ativo[1] & 255 } else { 0 };
                let ia = ((if b(63) == 1.0 { outro } else { c1 }) << 8 | c0) * np_apm + bi;
                let ib = ((outro + 256) << 8 | c0) * np_apm + bi;
                let la = apm[ia] * (1.0 - fr) + apm[ia + 1] * fr;
                let la = if b(63) == 2.0 { (la + apm[ib] * (1.0 - fr) + apm[ib + 1] * fr) * 0.5 } else { la };
                let p = pf * b(4) + la * (1.0 - b(4));
                let p = p.clamp(1.0 / 262144.0, 1.0 - 1.0 / 262144.0);
                custo -= (if y == 1 { p } else { 1.0 - p } as f64).log2();
                let q = &mut apm[ia + (fr >= 0.5) as usize];
                *q += (yf - *q) * b(7);
                if b(63) == 2.0 {
                    let q = &mut apm[ib + (fr >= 0.5) as usize];
                    *q += (yf - *q) * b(7);
                }
                guarda[bit] = (c0, pf, yf);
                c0 = c0 << 1 | y;
                if !atraso {
                    passos += 1.0;
                    aprender_pesos(&x[bit], l, ns, &mut w, &mut fin, &guarda[bit], &saidas[bit], &probs[bit], &linhas[bit], taxa(&pr, passos));
                }
            }
            if atraso {
                passos += 4.0;
                for bit in 0..4 {
                    aprender_pesos(&x[bit], l, ns, &mut w, &mut fin, &guarda[bit], &saidas[bit], &probs[bit], &linhas[bit], taxa(&pr, passos));
                }
                if qp > 0.0 {
                    for bit in 0..4 {
                        for k in 0..ns {
                            let q = linhas[bit][k];
                            for v in &mut w[q..q + l] {
                                *v = (*v * qp).round() / qp;
                            }
                        }
                    }
                }
            }
            // Mapas e estados.
            let sorte = mix(n as u32, metade as u32) >> 7;
            for bit in 0..4 {
                let (_, pf, yf) = guarda[bit];
                let y = yf as usize;
                let no = 1 << bit | nib >> (4 - bit);
                let pb = metade * 4 + bit;
                let ms = if por_m { metade * nc } else { 0 };
                for i in 0..nc {
                    let q = balde[i] + no;
                    let e = tab[q];
                    let (s, h) = ((e & 255) as usize, (e >> 8 & 255) as usize);
                    let mut p = (e >> 16) as f32;
                    if h != 0 {
                        match var {
                            0 => m1.treina(i * 256 + s, yf),
                            3 => {
                                let q = linhas[bit][0] + i;
                                let g = &mut ganho[i * 16 + s];
                                *g = (*g + lr_t * (yf - pf) * w[q] * estica(p * 64.0)).clamp(0.0, 4.0);
                            }
                            _ if salto > 1 && (n * 2 + metade + i) % salto != 0 && n >= b(51) as usize => {}
                            _ => {
                                let v = x[bit][i];
                                let e = if var == 1 { yf - if b(50) > 0.0 { rude(v) } else { aperta(v.clamp(-12.0, 12.0)) } } else { (yf - pf) * w[linhas[bit][0] + i] };
                                let e = lr_t * (1.0 + b(46) * b(47) / (b(47) + n as f32)) * e;
                                if !fixo || s & 15 != 0 {
                                    t1[i1(i + ms, s)] += e;
                                }
                                if !fixo || s >> 4 != 0 {
                                    t0[i0(i + ms, s)] += e;
                                }
                                if his >= 2 {
                                    th[i * 16 + curto(h)] += e;
                                }
                                if his == 3 && (!fixo || h >> 4 != 0) {
                                    th2[i * 16 + (h >> 4)] += e;
                                }
                            }
                        }
                        if duas {
                            m2.treina(i * 256 + h, yf);
                        }
                    }
                    let ns_ = match var {
                        0 => t.prox[s][y] as usize,
                        3 => {
                            let n = NIVEL[s];
                            let taxa = (1.0 / (n + 1.5)).max(1.0 / lim_d);
                            p += (yf * 65535.0 - p) * taxa;
                            if sorte & SOBE[s] == 0 { s + 1 } else { s }
                        }
                        _ => {
                            let (a, c) = if y == 1 { (s & 15, s >> 4) } else { (s >> 4, s & 15) };
                            let a = if sorte & SOBE[a] == 0 { a + 1 } else { a };
                            let c = desce[c] as usize;
                            if y == 1 { a | c << 4 } else { c | a << 4 }
                        }
                    };
                    let h = h.max(1) << 1 | y;
                    let h = if h >= 256 { h & 127 | 128 } else { h };
                    tab[q] = (p.clamp(32.0, 65503.0) as u32) << 16 | (h as u32) << 8 | ns_ as u32;
                }
                // Regras e casamentos aprendem enquanto o prefixo confere.
                let c0 = guarda[bit].0;
                for (k, r) in fonte.regras.iter().enumerate() {
                    let e = r.e as usize | 256;
                    if e >> (8 - pb) == c0 {
                        let certo = (e >> (7 - pb) & 1 == y) as u32 as f32;
                        let ini = k * LEITURAS[3];
                        mr.treina(ini + (r.media as usize >> 12) * 8 + pb, certo);
                        mr.treina(ini + LEITURAS[1] + (r.hist as usize & 63) * 8 + pb, certo);
                        mr.treina(ini + LEITURAS[2] + r.chave * 8 + pb, certo);
                    }
                }
                for k in 0..quais.len() {
                    let (_, _, e, ct) = vagas[k];
                    let e = e as usize;
                    if e != 0 && e >> (8 - pb) == c0 {
                        let certo = (e >> (7 - pb) & 1 == y) as u32 as f32;
                        mu.treina((k * 1024 + ((ct.min(63) as usize) << 2 | hu[k] as usize & 3)) * 8 + pb, certo);
                        if b(58) > 0.0 {
                            mu.treina(((quais.len() + k) * 1024 + ((ct.min(3) as usize) << 6 | hu[k] as usize & 63)) * 8 + pb, certo);
                        }
                    }
                }
                for (k, q) in fonte.casas.iter().enumerate() {
                    let e = q.e as usize;
                    if e >> (8 - pb) == c0 {
                        let certo = (e >> (7 - pb) & 1 == y) as u32 as f32;
                        mc.treina(((k * FORCAS + forca(q.n)) * ERROS + (q.hist as usize & (ERROS - 1))) * 8 + if porbit { pb } else { 0 }, certo);
                    }
                }
            }
        }
        for k in 0..quais.len() {
            let (q, ch, e, ct) = vagas[k];
            if e != 0 {
                hu[k] = hu[k] << 1 | (e & 255 == c as u32) as u32;
            }
            let (byte, ct) = if e & 255 == c as u32 && e != 0 { (c as u32, (ct + 1).min(255)) } else { (c as u32, 1) };
            tu[q] = ch << 16 | byte << 8 | ct;
        }
        fonte.avancar(&dados[..=n]);
    }
    custo
}

/// Sigmoide por segmentos de reta de largura 1, como a versão vetorial fará.
fn rude(x: f32) -> f32 {
    let a = x.abs().min(11.999);
    let i = a.floor();
    let (p, q) = (aperta(i), aperta(i + 1.0));
    let v = p + (q - p) * (a - i);
    if x < 0.0 { 1.0 - v } else { v }
}

/// Últimos três bits, com a marca de início: 1 a 15.
fn curto(h: usize) -> usize {
    if h < 16 { h } else { 8 | h & 7 }
}

/// Conjunto de pesos da junção final: por nó do byte ou por posição do bit.
fn final_em(c0: usize, bit: usize) -> usize {
    if b(62) > 0.0 { bit } else { c0 }
}

fn taxa(pr: &Programa, passos: f32) -> f32 {
    (pr.taxa as f32 * b(1) + b(2) * b(3) / (b(3) + passos)) * (1.0 / 4096.0)
}

#[allow(clippy::too_many_arguments)]
#[inline(always)]
fn aprender_pesos(x: &[f32], l: usize, ns: usize, w: &mut [f32], fin: &mut [f32], g: &(usize, f32, f32), saida: &[f32; 8], prob: &[f32; 8], linha: &[usize; 8], taxa: f32) {
    let (c0, pf, y) = *g;
    let ef = (y - pf) * b(8);
    // Passo normalizado pela energia das entradas, quando ligado.
    let taxa = if b(44) > 0.0 {
        let e2 = x[..l].iter().map(|v| v * v).sum::<f32>() / l as f32;
        taxa * b(44) / (b(45) + e2)
    } else {
        taxa
    };
    for k in 0..ns {
        let q = linha[k];
        treino(&x[..l], &mut w[q..q + l], (y - prob[k]) * taxa);
        let f = &mut fin[final_em(c0, c0.ilog2() as usize) * ns + k];
        *f = (*f + ef * saida[k]).clamp(-2.0, 4.0);
    }
}

/// Produto interno em oito somas parciais, com a ordem das contas fixada.
#[inline(always)]
pub fn produto(x: &[f32], w: &[f32]) -> f32 {
    let mut a = [0f32; 8];
    for (x, w) in x.chunks_exact(8).zip(w.chunks_exact(8)) {
        for k in 0..8 {
            a[k] += x[k] * w[k];
        }
    }
    let b = [a[0] + a[4], a[1] + a[5], a[2] + a[6], a[3] + a[7]];
    (b[0] + b[2]) + (b[1] + b[3])
}

#[inline(always)]
pub fn treino(x: &[f32], w: &mut [f32], e: f32) {
    for (x, w) in x.chunks_exact(8).zip(w.chunks_exact_mut(8)) {
        for k in 0..8 {
            w[k] += x[k] * e;
        }
    }
}
