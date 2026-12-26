//! Autômato de estados de contagem usado pelo modelo de estudo. Só inteiros: igual em qualquer máquina.

pub struct Tabelas {
    pub prox: [[u8; 2]; 256],
    pub pares: Vec<(u8, u8)>,
}

/// Limite da maior contagem conforme a menor. Os pares cabem em um byte.
const TETO: [u8; 9] = [48, 30, 16, 11, 9, 8, 8, 8, 8];

fn desconto(n: u8) -> u8 {
    // Evidência contrária envelhece: guarda pouco mais que o logaritmo da contagem.
    match n {
        0..=2 => n,
        3..=4 => n - 1,
        5..=7 => 4,
        8..=12 => 5,
        13..=24 => 6,
        _ => 7,
    }
}

impl Tabelas {
    pub fn nova() -> Self {
        let mut pares = vec![(0u8, 0u8)];
        for total in 1..=96u32 {
            for a in 0..=total {
                let b = total - a;
                let m = a.min(b) as usize;
                if m < TETO.len() && a.max(b) <= TETO[m] as u32 {
                    pares.push((a as u8, b as u8));
                }
            }
        }
        assert!(pares.len() <= 256);
        let achar = |a: u8, b: u8| -> u8 {
            let (mut a, mut b) = (a, b);
            loop {
                if let Some(i) = pares.iter().position(|&q| q == (a, b)) {
                    return i as u8;
                }
                if a >= b {
                    a -= 1
                } else {
                    b -= 1
                }
            }
        };
        let mut prox = [[0u8; 2]; 256];
        for (i, &(a, b)) in pares.iter().enumerate() {
            prox[i][0] = achar(a + 1, desconto(b));
            prox[i][1] = achar(desconto(a), b + 1);
        }
        Tabelas { prox, pares }
    }
}
