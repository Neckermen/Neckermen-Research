//! Leitor incremental de instruções x86-64. Só acompanha a fronteira e o papel de cada byte.

#[derive(Clone, Copy, Default)]
pub struct Instrucao {
    pub fase: u8, // 0 início, 1 mapa 0F, 2 mapa 0F38, 3 mapa 0F3A, 4 ModRM, 5 SIB, 6 desloc., 7 imediato, 8 VEX
    pub resta: u8,
    pub op: u16,
    pub modrm: u8,
    pub ant: [u16; 4],
    mapa: u8,
    w: bool,
    curto: bool,
    imed: u8,
}

fn tem_modrm(mapa: u8, c: u8) -> bool {
    match mapa {
        0 => (c < 0x40 && c & 7 < 4)
            || matches!(c, 0x63 | 0x69 | 0x6B | 0x80..=0x8F | 0xC0 | 0xC1 | 0xC6 | 0xC7 | 0xD0..=0xD3 | 0xD8..=0xDF | 0xF6 | 0xF7 | 0xFE | 0xFF),
        1 => !matches!(c, 0x05..=0x09 | 0x0B | 0x0E | 0x30..=0x37 | 0x77 | 0x80..=0x8F | 0xA0..=0xA2 | 0xA8..=0xAA | 0xC8..=0xCF),
        _ => true,
    }
}

impl Instrucao {
    fn imediato(&self, c: u8) -> u8 {
        let grande = if self.curto { 2 } else { 4 };
        match self.mapa {
            0 => match c {
                0x00..=0x3F if c & 7 == 4 => 1,
                0x00..=0x3F if c & 7 == 5 => grande,
                0x68 | 0x69 | 0x81 | 0xA9 | 0xC7 => grande,
                0xE8 | 0xE9 => 4,
                0x6A | 0x6B | 0x70..=0x7F | 0x80 | 0x82 | 0x83 | 0xA8 | 0xB0..=0xB7 | 0xC0 | 0xC1 | 0xC6 | 0xCD | 0xE0..=0xE7 | 0xEB => 1,
                0xA0..=0xA3 => 8,
                0xB8..=0xBF => if self.w { 8 } else { grande },
                0xC2 => 2,
                0xC8 => 3,
                _ => 0,
            },
            1 => match c {
                0x80..=0x8F => 4,
                0x70..=0x73 | 0xA4 | 0xAC | 0xBA | 0xC2 | 0xC4..=0xC6 => 1,
                _ => 0,
            },
            3 => 1,
            _ => 0,
        }
    }
    fn fim(&mut self) {
        self.ant = [self.op, self.ant[0], self.ant[1], self.ant[2]];
        self.fase = 0;
        self.resta = 0;
        self.mapa = 0;
        self.w = false;
        self.curto = false;
    }
    fn depois(&mut self) {
        if self.imed > 0 {
            self.fase = 7;
            self.resta = self.imed;
            self.imed = 0;
        } else {
            self.fim();
        }
    }
    fn codigo(&mut self, c: u8) {
        self.op = (self.mapa as u16) << 8 | c as u16;
        self.modrm = 0;
        self.imed = self.imediato(c);
        if tem_modrm(self.mapa, c) { self.fase = 4 } else { self.depois() }
    }
    #[inline]
    pub fn avancar(&mut self, c: u8) {
        match self.fase {
            0 => match c {
                0x40..=0x4F => self.w = c & 8 != 0,
                0x66 => self.curto = true,
                0xF0 | 0xF2 | 0xF3 | 0x2E | 0x36 | 0x3E | 0x26 | 0x64 | 0x65 => {}
                0x0F => {
                    self.fase = 1;
                    self.mapa = 1;
                }
                0xC5 | 0xC4 | 0x62 => {
                    self.fase = 8;
                    self.resta = if c == 0xC5 { 1 } else if c == 0xC4 { 2 } else { 3 };
                    self.mapa = 1;
                }
                _ => self.codigo(c),
            },
            1 => match c {
                0x38 => { self.fase = 2; self.mapa = 2 }
                0x3A => { self.fase = 3; self.mapa = 3 }
                _ => self.codigo(c),
            },
            2 | 3 => self.codigo(c),
            4 => {
                self.modrm = c;
                let (m, r) = (c >> 6, c & 7);
                if matches!(self.op, 0xF6 | 0xF7) && c & 0x30 == 0 {
                    self.imed = if self.op == 0xF6 { 1 } else if self.curto { 2 } else { 4 };
                }
                if m != 3 && r == 4 {
                    self.fase = 5;
                } else {
                    let d = if m == 1 { 1 } else if m == 2 || (m == 0 && r == 5) { 4 } else { 0 };
                    if d > 0 { self.fase = 6; self.resta = d } else { self.depois() }
                }
            }
            5 => {
                let m = self.modrm >> 6;
                let d = if m == 1 { 1 } else if m == 2 || (m == 0 && c & 7 == 5) { 4 } else { 0 };
                if d > 0 { self.fase = 6; self.resta = d } else { self.depois() }
            }
            6 => {
                self.resta -= 1;
                if self.resta == 0 { self.depois() }
            }
            7 => {
                self.resta -= 1;
                if self.resta == 0 { self.fim() }
            }
            _ => {
                if self.resta == 2 && self.mapa == 1 {
                    self.mapa = (c & 31).clamp(1, 3);
                }
                self.resta -= 1;
                if self.resta == 0 { self.fase = self.mapa }
            }
        }
    }
    #[inline]
    pub fn valor(&self, a: u32) -> u32 {
        let base = (self.fase as u32) << 4 | self.resta as u32;
        let op = if self.fase == 0 { 0xFFFF } else { self.op as u32 };
        match a {
            0 => base,
            1 => base << 16 | op,
            2 => (base << 16 | op).wrapping_mul(0x9E37_79B1) ^ self.modrm as u32,
            3 => (base << 16 | op).wrapping_mul(0x9E37_79B1) ^ self.ant[0] as u32,
            4 => ((base << 16 | op).wrapping_mul(0x9E37_79B1) ^ self.ant[0] as u32).wrapping_mul(0x9E37_79B1) ^ self.ant[1] as u32,
            5 => (base << 16 | (self.modrm & 0x38) as u32) ^ (self.ant[0] as u32) << 6,
            6 => self.ant.iter().fold(base << 16 | op, |h, &o| (h ^ h >> 15).wrapping_mul(0x9E37_79B1) ^ o as u32),
            _ => ((base << 16 | op).wrapping_mul(0x9E37_79B1) ^ self.modrm as u32).wrapping_mul(0x9E37_79B1) ^ self.ant[0] as u32,
        }
    }
}
