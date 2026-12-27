//! Funções numéricas do previsor. Só usam soma, produto e divisão IEEE, sem fusão de operações:
//! dão o mesmo valor em qualquer máquina.

/// Probabilidades dos mapas em unidades de 2^-22.
pub const CHEIO: f32 = 4_194_304.0;

/// ln(p / (1 - p)). Só soma, produto e divisão IEEE: o mesmo valor em qualquer máquina.
#[inline(always)]
pub fn estica(p: f32) -> f32 {
    let t = (p + 0.5) / (CHEIO - 0.5 - p);
    let i = t.to_bits() as i32;
    let k = i.wrapping_sub(0x3F35_04F3) >> 23;
    let m = f32::from_bits(i.wrapping_sub(k << 23) as u32) - 1.0;
    k as f32 * 0.693_147_2 + m * (0.999_918_9 + m * (-0.499_233_5 + m * (0.337_344_9 + m * (-0.273_499_45 + m * 0.175_132_31))))
}

/// 1 / (1 + e^-x), com x limitado a ±12.
#[inline(always)]
pub fn aperta(x: f32) -> f32 {
    let x = if x > 12.0 { 12.0 } else { x };
    let x = if x < -12.0 { -12.0 } else { x };
    let t = x * std::f32::consts::LOG2_E;
    let z = t + 12_582_912.0;
    let k = (z.to_bits() as i32).wrapping_sub(0x4B40_0000);
    let f = t - (z - 12_582_912.0);
    let q = 0.999_999_25 + f * (0.693_121_94 + f * (0.240_248_1 + f * (0.055_917_498 + f * 0.009_567_738)));
    let e = f32::from_bits((k.wrapping_add(127) << 23) as u32) * q;
    e / (1.0 + e)
}
