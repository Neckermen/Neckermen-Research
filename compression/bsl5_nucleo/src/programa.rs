//! Linguagem de contextos. Um programa viaja no arquivo e o leitor só o interpreta.

pub type Res<T> = Result<T, &'static str>;

#[derive(Clone, Copy, Debug, PartialEq)]
pub struct Termo {
    pub op: u8,
    pub a: u32,
    pub b: u32,
}

/// Quantidade de argumentos por operação. A ordem define o código gravado.
pub const OPS: [(&str, u8); 32] = [
    ("ord", 1),    // 0  últimos a bytes
    ("byte", 2),   // 1  byte à distância a, com a máscara b
    ("pos", 1),    // 2  posição módulo a
    ("pal", 1),    // 3  a-ésima palavra anterior (0 = em curso)
    ("cls", 1),    // 4  classes dos últimos a bytes
    ("col", 0),    // 5  coluna desde a última quebra de linha
    ("acima", 1),  // 6  byte na mesma coluna da linha anterior, deslocado de a-1
    ("campo", 0),  // 7  número do campo na linha
    ("campoac", 1),// 8  byte no mesmo campo da linha anterior, deslocado de a
    ("ninho", 1),  // 9  abertura ainda não fechada (a níveis)
    ("chave", 0),  // 10 último identificador seguido de : = ou >
    ("ind", 2),    // 11 o que veio depois das ocorrências anteriores do contexto de ordem a (b bytes)
    ("dif", 2),    // 12 byte(a) - byte(b)
    ("lin", 1),    // 13 2*byte(a) - byte(2a)
    ("grad", 2),   // 14 byte(a) + byte(b) - byte(a+b)
    ("media", 2),  // 15 (byte(a) + byte(b)) / 2
    ("mag", 2),    // 16 número de bits do inteiro big-endian de a bytes, b palavras atrás
    ("corrida", 0),// 17 comprimento da repetição do último byte
    ("casa", 0),   // 18 byte previsto pelo casamento longo e sua força
    ("inicio", 1), // 19 primeiros a bytes da linha
    ("esc", 2),    // 20 escala: 3*log2 da média dos últimos b inteiros big-endian de a bytes
    ("inst", 1),   // 21 papel do byte na instrução x86-64, com a = 0 a 7 graus de detalhe
    ("linha", 0),  // 22 tudo que já foi escrito na linha corrente
    ("voto", 2),   // 23 byte(b) + passo, com o passo decidido por maioria nos vizinhos a, 2a, ... 7a
    ("regra", 1),  // 24 acertos seguidos da a-ésima regra do programa (0 a 15)
    ("esp", 0),    // 25 só no início: o termo seguinte é o byte esperado e os demais dizem quando confiar
    ("med", 2),    // 26 mediana de byte(a), byte(b) e grad(a, b)
    ("moda", 2),   // 27 consenso entre byte(b) + passo, byte(2b) + 2*passo, ... até cinco voltas
    ("ult", 0),    // 28 só no início: em vez de contagens, o contexto guarda o último byte visto e suas repetições
    ("q", 1),      // 29 só no início: esquecimento próprio do contexto, no lugar do geral do programa
    ("recuo", 1),  // 30 brancos que abrem a linha e o sinal que os encerra: 0 corrente, 1 anterior, 2 as duas
    ("etiq", 1),   // 31 nomes das a etiquetas <...> abertas mais internas
];
pub const MASCARAS: [u8; 8] = [0xFF, 0xF0, 0xE0, 0xC0, 0xDF, 0xF8, 0xFC, 0x0F];

/// Chances mínimas que um programa pode pedir para um salto. A primeira nunca é alcançada.
const CERTOS: [u16; 8] = [65_535, 52_428, 55_705, 58_982, 60_948, 62_259, 63_569, 64_880];

#[derive(Clone, Debug)]
pub struct Programa {
    pub ctx: Vec<Vec<Termo>>,
    pub sel: Vec<Termo>,
    pub dupla: Vec<bool>,  // o seletor tem um conjunto de pesos para cada metade do byte
    pub taxa: u32,   // taxa final do misturador
    pub queda: u32,  // velocidade de esquecimento, de 0 (nunca) a 7
    pub duas: bool,  // há uma segunda correção final, pelo segundo seletor
    pub casa: [u32; 2],
    pub tab: u32, // log2 do número de linhas de 64 bytes
    pub certo: u16, // chance, em 1/65536, a partir da qual um salto é oferecido
}

pub const ESP: u8 = 25;
pub const ULT: u8 = 28;
pub const QUEDA: u8 = 29;
pub const MAX_CTX: usize = 40;
pub const MAX_SEL: usize = 6;

pub struct Leitor<'a> {
    pub b: &'a [u8],
    pub p: usize,
}
impl<'a> Leitor<'a> {
    pub fn u8(&mut self) -> Res<u8> {
        let v = *self.b.get(self.p).ok_or("programa truncado")?;
        self.p += 1;
        Ok(v)
    }
    pub fn var(&mut self) -> Res<u32> {
        let mut v = 0u32;
        for i in 0..5 {
            let c = self.u8()?;
            if i == 4 && c > 15 {
                return Err("número longo demais");
            }
            v |= ((c & 127) as u32) << (7 * i);
            if c < 128 {
                return Ok(v);
            }
        }
        Err("número longo demais")
    }
}

fn termo(r: &mut Leitor, op: u8) -> Res<Termo> {
    let &(_, n) = OPS.get(op as usize).ok_or("operação desconhecida")?;
    let mut t = Termo { op, a: 0, b: 0 };
    if n > 0 {
        t.a = r.var()?;
    }
    if n > 1 {
        t.b = r.var()?;
    }
    let ok = match op {
        0 => t.a <= 64,
        1 => t.a >= 1 && t.b < 8,
        2 => t.a >= 1,
        3 => t.a < 4,
        4 => t.a >= 1 && t.a <= 12,
        6 | 8 => t.a < 256,
        9 => t.a >= 1 && t.a <= 3,
        11 => t.a >= 1 && t.a <= 3 && t.b >= 1 && t.b <= 2,
        12 | 14 | 15 | 23 | 26 | 27 => t.a >= 1 && t.b >= 1 && t.a < 1 << 27 && t.b < 1 << 27,
        13 => t.a >= 1 && t.a < 1 << 27,
        16 => t.a >= 1 && t.a <= 8 && t.b >= 1 && t.b < 1 << 24,
        19 => t.a >= 1 && t.a <= 4,
        20 => t.a >= 1 && t.a <= 8 && t.b >= 1 && t.b <= 32,
        21 => t.a <= 7,
        24 => t.a < 8,
        29 => t.a < 8,
        30 => t.a < 3,
        31 => t.a >= 1 && t.a <= 3,
        _ => true,
    };
    if ok { Ok(t) } else { Err("argumento fora do domínio") }
}

impl Programa {
    pub fn ler(b: &[u8]) -> Res<Self> {
        let mut r = Leitor { b, p: 0 };
        let n = r.u8()? as usize;
        if n == 0 || n > MAX_CTX {
            return Err("quantidade de contextos");
        }
        let mut ctx = Vec::with_capacity(n);
        for _ in 0..n {
            // O primeiro byte traz a operação e avisa se há outra em seguida.
            let mut c = Vec::new();
            loop {
                let x = r.u8()?;
                if matches!(x & 127, ESP | ULT | QUEDA) && (!c.is_empty() || x < 128) {
                    return Err("marca fora do início ou sem fórmula");
                }
                c.push(termo(&mut r, x & 127)?);
                if x < 128 {
                    break;
                }
                if c.len() == 6 {
                    return Err("contexto longo demais");
                }
            }
            ctx.push(c);
        }
        let k = r.u8()? as usize;
        if k == 0 || k > MAX_SEL {
            return Err("quantidade de seletores");
        }
        let (mut sel, mut dupla) = (Vec::new(), Vec::new());
        for _ in 0..k {
            let x = r.u8()?;
            if matches!(x & 127, ESP | ULT | QUEDA) {
                return Err("marca não é seletor");
            }
            sel.push(termo(&mut r, x & 127)?);
            dupla.push(x > 127);
        }
        // Contagens, últimos bytes e regras, nesta ordem: os laços quentes tratam cada tipo em bloco.
        ctx.sort_by_key(|c| match c[0].op {
            ESP => 2,
            ULT => 1,
            _ => 0,
        });
        if matches!(ctx[0][0].op, ESP | ULT) {
            return Err("falta um contexto de contagens");
        }
        let t = r.u8()?;
        let l = r.u8()?;
        let m = r.u8()?;
        let ajuste = r.u8()?;
        let (tab, certo) = (ajuste as u32 & 31, CERTOS[ajuste as usize >> 5]);
        if t == 0 || t > 32 || l > 15 || tab > 21 || tab < 4 {
            return Err("parâmetros do modelo");
        }
        let casa = [(m & 15) as u32 + 3, (m >> 4) as u32 * 2 + 8];
        if r.p != b.len() {
            return Err("bytes excedentes no programa");
        }
        Ok(Programa { ctx, sel, dupla, taxa: t as u32, queda: (l & 7) as u32, duas: l > 7 && k > 1, casa, tab, certo })
    }
}
