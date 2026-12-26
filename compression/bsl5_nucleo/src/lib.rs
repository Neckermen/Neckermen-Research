//! Núcleo do BSL5. Interface C para o Python, sem dependências externas.

mod contexto;
mod deflate;
#[cfg(feature = "pesquisa")]
mod estudo;
mod jpeg;
mod numeros;
mod previsor;
mod programa;
mod repete;
#[cfg(feature = "pesquisa")]
mod tabelas;
mod transf;
mod x86;

use contexto::SALTO;
use previsor::Previsor;
use programa::{Programa, Res};
use std::panic::{catch_unwind, AssertUnwindSafe};
use std::slice::{from_raw_parts, from_raw_parts_mut};

/// Intervalo do codificador aritmético binário: 64 bits, com probabilidade de 22 bits.
struct Intervalo {
    a: u64,
    b: u64,
}
impl Intervalo {
    #[inline(always)]
    fn meio(&self, p: u32) -> u64 {
        self.a + ((self.b - self.a) >> 22) * p as u64
    }
    /// Fica com o lado do bit e devolve quantos bits, múltiplo de 8, já estão decididos.
    #[inline(always)]
    fn escolher(&mut self, meio: u64, y: usize) -> u32 {
        let m = (y as u64).wrapping_neg();
        self.a = self.a & m | (meio + 1) & !m;
        self.b = meio & m | self.b & !m;
        (self.a ^ self.b).leading_zeros() & 56
    }
    #[inline(always)]
    fn abrir(&mut self, n: u32) {
        self.a <<= n;
        self.b = self.b << n | ((1 << n) - 1);
    }
}

/// Codifica `dados[antes..]`. O modelo já viu o começo.
#[inline(always)]
fn comprimir_base<const A: bool>(m: &mut Previsor, dados: &[u8], antes: usize, cap: usize) -> Res<Vec<u8>> {
    let n = dados.len() - antes;
    let mut v = Intervalo { a: 0, b: u64::MAX };
    let mut out = vec![0u8; n / 3 + 256];
    let (mut fim, mut i) = (0, antes);
    while i < dados.len() {
        if fim + 128 > out.len() {
            out.resize(out.len() * 2, 0);
        }
        if let Some((q, p)) = m.oferta(dados.len() - i) {
            let igual = (0..SALTO).all(|j| dados[q + j] == dados[i + j]);
            let n = v.escolher(v.meio(p), igual as usize);
            out[fim..fim + 8].copy_from_slice(&v.b.to_be_bytes());
            fim += n as usize / 8;
            v.abrir(n);
            m.saltar::<A>(igual, &dados[..i + SALTO]);
            if igual {
                i += SALTO;
                continue;
            }
        }
        let c = dados[i];
        for nib in [c >> 4, c & 15] {
            m.prever::<A>();
            let mut no = 1usize;
            for k in (0..4).rev() {
                let y = (nib >> k & 1) as usize;
                let n = v.escolher(v.meio(m.p(no)), y);
                out[fim..fim + 8].copy_from_slice(&v.b.to_be_bytes());
                fim += n as usize / 8;
                v.abrir(n);
                no = no << 1 | y;
            }
            m.aprender::<A>(nib as usize, &dados[..=i]);
        }
        i += 1;
        if fim > cap {
            return Err("sem ganho");
        }
    }
    out.truncate(fim);
    // Menor quantidade de bytes que identifica o intervalo. O leitor completa com zeros.
    if n > 0 {
        for n in 0..=8u32 {
            let passo = 1u128 << (64 - 8 * n);
            let x = (v.a as u128 + passo - 1) / passo * passo;
            if x <= v.b as u128 {
                out.extend((0..n).map(|i| (x >> (56 - 8 * i)) as u8));
                break;
            }
        }
        while out.last() == Some(&0) {
            out.pop();
        }
    }
    Ok(out)
}

/// Acrescenta n bytes a `out`, que traz os que o modelo já viu.
#[inline(always)]
fn expandir_base<const A: bool>(m: &mut Previsor, cod: &[u8], out: &mut Vec<u8>, n: usize) {
    let mut v = Intervalo { a: 0, b: u64::MAX };
    let ler = |i: usize| {
        let mut w = [0u8; 8];
        let resto = cod.get(i..).unwrap_or(&[]);
        let k = resto.len().min(8);
        w[..k].copy_from_slice(&resto[..k]);
        u64::from_be_bytes(w)
    };
    let (mut x, mut pos) = (ler(0), 8);
    let total = out.len() + n;
    while out.len() < total {
        if let Some((q, p)) = m.oferta(total - out.len()) {
            let meio = v.meio(p);
            let igual = x <= meio;
            let n = v.escolher(meio, igual as usize);
            v.abrir(n);
            x = x << n | ler(pos) >> 1 >> (63 - n);
            pos += n as usize / 8;
            if igual {
                for j in 0..SALTO {
                    out.push(out[q + j]);
                }
            }
            m.saltar::<A>(igual, out);
            if igual {
                continue;
            }
        }
        let mut c = 0;
        for metade in 0..2 {
            m.prever::<A>();
            m.adiantar();
            let mut no = 1usize;
            for _ in 0..4 {
                let meio = v.meio(m.p(no));
                let y = (x <= meio) as usize;
                let n = v.escolher(meio, y);
                v.abrir(n);
                let novos = match cod.get(pos..pos + 8) {
                    Some(w) => u64::from_be_bytes(w.try_into().unwrap()),
                    None => ler(pos),
                };
                x = x << n | novos >> 1 >> (63 - n);
                pos += n as usize / 8;
                no = no << 1 | y;
            }
            c = c << 4 | no & 15;
            if metade == 1 {
                out.push(c as u8);
            }
            m.aprender::<A>(no & 15, out);
        }
    }
}

/// Dois caminhos com os mesmos resultados. AVX2 muda apenas a velocidade.
macro_rules! duplo {
    ($nome:ident, $base:ident, $avx2:ident, ($($a:ident: $t:ty),*) -> $r:ty) => {
        #[cfg(target_arch = "x86_64")]
        #[target_feature(enable = "avx2,bmi1,bmi2")]
        unsafe fn $avx2($($a: $t),*) -> $r {
            $base::<true>($($a),*)
        }
        fn $nome($($a: $t),*) -> $r {
            #[cfg(target_arch = "x86_64")]
            if rapido() {
                return unsafe { $avx2($($a),*) };
            }
            $base::<false>($($a),*)
        }
    };
}
duplo!(comprimir, comprimir_base, comprimir_avx2, (m: &mut Previsor, dados: &[u8], antes: usize, cap: usize) -> Res<Vec<u8>>);
duplo!(expandir, expandir_base, expandir_avx2, (m: &mut Previsor, cod: &[u8], out: &mut Vec<u8>, n: usize) -> ());

/// Modelo parado no fim de um trecho e os bytes que ele viu. Outros trechos podem continuar daqui,
/// cada um com a sua cópia.
pub struct Parado {
    m: Previsor,
    visto: Vec<u8>,
}

/// Bytes já vistos, com espaço para mais n. Falta de memória é erro, não queda.
fn com_espaco(visto: &[u8], n: usize) -> Res<Vec<u8>> {
    let mut v = Vec::new();
    v.try_reserve_exact(visto.len() + n).map_err(|_| "sem memória")?;
    v.extend_from_slice(visto);
    Ok(v)
}

/// Código de um trecho e, se pedido, o modelo no fim dele.
fn codificar(d: &[u8], prog: &[u8], mae: Option<&Parado>, cap: usize, guardar: bool) -> Res<(Vec<u8>, Option<Parado>)> {
    let Some(mae) = mae else {
        let mut m = Previsor::novo(Programa::ler(prog)?, d.len())?;
        let c = comprimir(&mut m, d, 0, cap)?;
        return Ok((c, guardar.then(|| Parado { m, visto: d.to_vec() })));
    };
    let mut m = mae.m.copiar()?;
    let mut visto = com_espaco(&mae.visto, d.len())?;
    visto.extend_from_slice(d);
    let c = comprimir(&mut m, &visto, mae.visto.len(), cap)?;
    Ok((c, guardar.then_some(Parado { m, visto })))
}

/// O contrário. Os bytes do trecho ficam no fim de `visto`.
fn decodificar(cod: &[u8], prog: &[u8], mae: Option<&Parado>, n: usize) -> Res<Parado> {
    let (mut m, mut visto) = match mae {
        Some(p) => (p.m.copiar()?, com_espaco(&p.visto, n)?),
        None => (Previsor::novo(Programa::ler(prog)?, n)?, com_espaco(&[], n)?),
    };
    expandir(&mut m, cod, &mut visto, n);
    Ok(Parado { m, visto })
}

#[cfg(target_arch = "x86_64")]
fn rapido() -> bool {
    is_x86_feature_detected!("avx2") && is_x86_feature_detected!("bmi1") && is_x86_feature_detected!("bmi2") && !simples()
}

/// Os testes forçam o caminho sem AVX2 para conferir que os bytes são os mesmos.
fn simples() -> bool {
    SIMPLES.load(std::sync::atomic::Ordering::Relaxed)
}
static SIMPLES: std::sync::atomic::AtomicBool = std::sync::atomic::AtomicBool::new(false);
#[no_mangle]
pub extern "C" fn b5_simples(v: i32) {
    SIMPLES.store(v != 0, std::sync::atomic::Ordering::Relaxed);
}

fn entregar(r: Res<Vec<u8>>, out: *mut u8, cap: usize) -> i64 {
    match r {
        Ok(v) if v.len() <= cap => {
            unsafe { from_raw_parts_mut(out, v.len()) }.copy_from_slice(&v);
            v.len() as i64
        }
        Ok(_) => -2,
        Err("sem ganho") => -2,
        Err(_) => -1,
    }
}

unsafe fn fatia<'a>(p: *const u8, n: usize) -> &'a [u8] {
    if n == 0 { &[] } else { from_raw_parts(p, n) }
}

fn proteger(f: impl FnOnce() -> i64) -> i64 {
    catch_unwind(AssertUnwindSafe(f)).unwrap_or(-3)
}

/// `mae` é um modelo guardado, e então o programa é o dela, ou nulo. Com `guardar`, o modelo no fim
/// do trecho sai por ali e precisa de b5_soltar.
#[no_mangle]
pub unsafe extern "C" fn b5_comprimir(d: *const u8, n: usize, p: *const u8, np: usize, mae: *const Parado, guardar: *mut *mut Parado, out: *mut u8, cap: usize) -> i64 {
    proteger(|| {
        let r = codificar(fatia(d, n), fatia(p, np), mae.as_ref(), cap, !guardar.is_null());
        entregar(r.map(|(c, fim)| {
            if let Some(fim) = fim {
                *guardar = Box::into_raw(Box::new(fim));
            }
            c
        }), out, cap)
    })
}

#[no_mangle]
pub unsafe extern "C" fn b5_expandir(d: *const u8, nd: usize, p: *const u8, np: usize, mae: *const Parado, guardar: *mut *mut Parado, out: *mut u8, n: usize) -> i64 {
    proteger(|| match decodificar(fatia(d, nd), fatia(p, np), mae.as_ref(), n) {
        Ok(fim) => {
            from_raw_parts_mut(out, n).copy_from_slice(&fim.visto[fim.visto.len() - n..]);
            if !guardar.is_null() {
                *guardar = Box::into_raw(Box::new(fim));
            }
            n as i64
        }
        Err(_) => -1,
    })
}

#[no_mangle]
pub unsafe extern "C" fn b5_soltar(m: *mut Parado) {
    if !m.is_null() {
        drop(Box::from_raw(m));
    }
}

#[no_mangle]
pub unsafe extern "C" fn b5_transformar(d: *const u8, n: usize, p: *const u8, np: usize, inv: i32, out: *mut u8) -> i64 {
    proteger(|| entregar(transf::aplicar(fatia(d, n), fatia(p, np), inv != 0), out, n))
}

/// Trios (início, tamanho, distância) em `out`, que tem lugar para `cap` deles. Devolve quantos são.
#[no_mangle]
pub unsafe extern "C" fn b5_repeticoes(d: *const u8, n: usize, minimo: usize, longe: usize, out: *mut u64, cap: usize) -> i64 {
    proteger(|| {
        let v = repete::achar(fatia(d, n), minimo, longe);
        if v.len() > cap {
            return -2;
        }
        from_raw_parts_mut(out, 3 * v.len()).copy_from_slice(v.as_flattened());
        v.len() as i64
    })
}

/// Saída: texto seguido da receita. `info` recebe tamanho do texto, da receita e bytes consumidos.
#[no_mangle]
pub unsafe extern "C" fn b5_abrir_deflate(d: *const u8, n: usize, janela: u32, dica: u32, linhas: usize, out: *mut u8, cap: usize, info: *mut u64) -> i64 {
    proteger(|| match deflate::analisar(fatia(d, n), janela as usize, dica, cap, linhas) {
        Ok((t, r, fim)) if t.len() + r.len() <= cap => {
            let o = from_raw_parts_mut(out, t.len() + r.len());
            o[..t.len()].copy_from_slice(&t);
            o[t.len()..].copy_from_slice(&r);
            let i = from_raw_parts_mut(info, 3);
            i.copy_from_slice(&[t.len() as u64, r.len() as u64, fim as u64]);
            0
        }
        Ok(_) => -2,
        Err(_) => -1,
    })
}

#[no_mangle]
pub unsafe extern "C" fn b5_gerar_deflate(t: *const u8, nt: usize, r: *const u8, nr: usize, linhas: usize, out: *mut u8, cap: usize) -> i64 {
    proteger(|| entregar(deflate::gerar(fatia(t, nt), fatia(r, nr), linhas), out, cap))
}

/// Saída: cabeçalho seguido dos coeficientes. `info` recebe os dois tamanhos e os bytes consumidos.
/// `faixa` é o mínimo de blocos de cada trecho paralelo; zero não divide.
#[no_mangle]
pub unsafe extern "C" fn b5_abrir_jpeg(d: *const u8, n: usize, linhas: u32, faixa: usize, out: *mut u8, cap: usize, info: *mut u64) -> i64 {
    proteger(|| match jpeg::abrir(fatia(d, n), linhas as usize, faixa) {
        Ok((c, b, fim)) if c.len() + b.len() <= cap => {
            let o = from_raw_parts_mut(out, c.len() + b.len());
            o[..c.len()].copy_from_slice(&c);
            o[c.len()..].copy_from_slice(&b);
            from_raw_parts_mut(info, 3).copy_from_slice(&[c.len() as u64, b.len() as u64, fim as u64]);
            0
        }
        Ok(_) => -2,
        Err(_e) => {
            #[cfg(feature = "pesquisa")]
            eprintln!("jpeg: {_e}");
            -1
        }
    })
}

#[no_mangle]
pub unsafe extern "C" fn b5_fechar_jpeg(c: *const u8, nc: usize, b: *const u8, nb: usize, linhas: u32, out: *mut u8, cap: usize) -> i64 {
    proteger(|| entregar(jpeg::fechar(fatia(c, nc), fatia(b, nb), linhas as usize), out, cap))
}

#[cfg(feature = "pesquisa")]
#[no_mangle]
pub extern "C" fn b5_botao(i: usize, v: f32) {
    // NaN devolve o valor do formato.
    unsafe { estudo::BOTOES[i] = if v.is_nan() { estudo::PADRAO[i] } else { v } }
}

/// Custo em bits no modelo de estudo.
#[cfg(feature = "pesquisa")]
#[no_mangle]
pub unsafe extern "C" fn b5_estudo(d: *const u8, n: usize, p: *const u8, np: usize) -> f64 {
    let r = catch_unwind(AssertUnwindSafe(|| match Programa::ler(fatia(p, np)) {
        Ok(p) => estudo::custo_avx2(fatia(d, n), &tabelas::Tabelas::nova(), p),
        Err(_) => -1.0,
    }));
    r.unwrap_or(-2.0)
}

/// Tempo isolado das partes do previsor: 0 só os contextos, 1 mais os baldes, 2 mais as entradas...
#[cfg(feature = "pesquisa")]
#[no_mangle]
pub unsafe extern "C" fn b5_partes(d: *const u8, n: usize, p: *const u8, np: usize, ate: i32) -> i64 {
    #[target_feature(enable = "avx2,bmi1,bmi2")]
    unsafe fn rodar(d: &[u8], p: Programa, ate: i32) -> i64 {
        let Ok(mut m) = Previsor::novo(p, d.len()) else { return -1 };
        let mut s = 0i64;
        for (i, &c) in d.iter().enumerate() {
            for nib in [c >> 4, c & 15] {
                s = s.wrapping_add(m.parte::<true>(nib as usize, &d[..=i], ate));
            }
        }
        s
    }
    proteger(|| match Programa::ler(fatia(p, np)) {
        Ok(p) => rodar(fatia(d, n), p, ate) & 0xFFFF,
        Err(_) => -1,
    })
}

#[cfg(feature = "pesquisa")]
#[no_mangle]
pub unsafe extern "C" fn b5_jpeg_guardar(d: *const u8, n: usize) -> i64 {
    proteger(|| jpeg::busca::guardar(fatia(d, n)).map_or(-1, |i| i as i64))
}
#[cfg(feature = "pesquisa")]
#[no_mangle]
pub extern "C" fn b5_jpeg_medir(i: usize, faixa: usize) -> i64 {
    proteger(|| jpeg::busca::medir(i, faixa) as i64)
}
/// Troca a característica j do contexto i, ou do grupo de pesos i - 16, de uma classe.
#[cfg(feature = "pesquisa")]
#[no_mangle]
pub extern "C" fn b5_jpeg_tabela(classe: usize, i: usize, j: usize, v: u8) {
    unsafe {
        if i < 16 {
            jpeg::TROCA.0[classe][i][j] = v
        } else {
            jpeg::TROCA.1[classe][i - 16][j] = v
        }
    }
}
