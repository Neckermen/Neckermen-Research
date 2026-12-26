//! Repetições longas e distantes, achadas antes de dividir um arquivo em trechos que não se enxergam.

/// Bytes de cada amostra guardada. Toda repetição com o dobro disso contém uma amostra inteira.
const BLOCO: usize = 256;

/// Trechos (início, tamanho, distância) que repetem bytes anteriores, em ordem e sem sobreposição.
///
/// Só entram os que têm pelo menos `minimo` bytes e cuja cópia mais recente está a mais de `longe`. As
/// próximas o próprio modelo vê, e cortá-las desalinharia linhas de imagem e registros.
pub fn achar(x: &[u8], minimo: usize, longe: usize) -> Vec<[u64; 3]> {
    const M: u64 = 0x9E37_79B9_7F4A_7C15;
    let (n, mut achados) = (x.len(), vec![]);
    if n < 2 * BLOCO {
        return achados;
    }
    let sai = (0..BLOCO).fold(1u64, |s, _| s.wrapping_mul(M));
    let entrar = |h: u64, c: u8| h.wrapping_mul(M).wrapping_add(c as u64 + 1);
    let novo = |p: usize| x[p..p + BLOCO].iter().fold(0, |h, &c| entrar(h, c));
    let bits = (2 * n / BLOCO).next_power_of_two().trailing_zeros();
    let mut tabela = vec![u32::MAX; 1 << bits]; // última amostra com cada hash
    let (mut p, mut livre, mut h) = (0, 0, novo(0));
    let (mut curta, mut ate) = (0, 0); // distância e fim da última repetição recusada por ser curta
    while p + BLOCO < n {
        let lugar = &mut tabela[((h ^ h >> 29).wrapping_mul(M) >> (64 - bits)) as usize];
        let c = *lugar as usize * BLOCO;
        if *lugar != u32::MAX && p - c > longe && (p - c != curta || p >= ate) && x[c..c + BLOCO] == x[p..p + BLOCO] {
            let d = p - c;
            let tras = (livre.max(d)..p).rev().take_while(|&i| x[i] == x[i - d]).count();
            let frente = (p + BLOCO..n).take_while(|&i| x[i] == x[i - d]).count();
            let ini = p - tras;
            let fim = p + BLOCO + frente;
            if fim - ini >= minimo {
                achados.push([ini as u64, (fim - ini) as u64, d as u64]);
                (p, livre) = (fim, fim);
                if p + BLOCO < n {
                    h = novo(p);
                }
                continue;
            }
            (curta, ate) = (d, fim);
        }
        if p % BLOCO == 0 {
            *lugar = (p / BLOCO) as u32;
        }
        h = entrar(h, x[p + BLOCO]).wrapping_sub(sai.wrapping_mul(x[p] as u64 + 1));
        p += 1;
    }
    achados
}
