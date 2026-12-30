//! W71 F-distribution upper tail with CPython-exact `lgamma`.
//!
//! Bit-exact port of `p77_w71_workbook_source_reconciliation`:
//! `f_survival_general`, `regularized_incomplete_beta` and
//! `_beta_continued_fraction`. CPython's `math.lgamma` is not the platform
//! `lgamma`: it is a Lanczos N=13, g=6.024680040776729583740234375 rational
//! implementation in `Modules/mathmodule.c` (ported here verbatim). With the
//! same `ln`, `ln_1p`, `exp` and `powf` calls on the same libm, every result
//! equals the Python float bit for bit.

// Coefficients are copied verbatim from CPython's Modules/mathmodule.c; the
// extra decimal digits document their provenance and round to the same f64.
#![allow(clippy::excessive_precision)]

/// Success.
pub const FDIST_OK: i32 = 0;
/// Precondition failed (the Python function would raise ValueError).
pub const FDIST_INVALID_INPUT: i32 = 1;

const LANCZOS_N: usize = 13;
const LANCZOS_G: f64 = 6.024680040776729583740234375;
const LANCZOS_NUM: [f64; LANCZOS_N] = [
    23531376880.410759688572007674451636754734846804940,
    42919803642.649098768957899047001988850926355848959,
    35711959237.355668049440185451547166705960488635843,
    17921034426.037209699919755754458931112671403265390,
    6039542586.3520280050642916443072979210699388420708,
    1439720407.3117216736632230727949123939715485786772,
    248874557.86205415651146038641322942321632125127801,
    31426415.585400194380614231628318205362874684987640,
    2876370.6289353724412254090516208496135991145378768,
    186056.26539522349504029498971604569928220784236328,
    8071.6720023658162106380029022722506138218516325024,
    210.82427775157934587250973392071336271166969580291,
    2.5066282746310002701649081771338373386264310793408,
];
const LANCZOS_DEN: [f64; LANCZOS_N] = [
    0.0, 39916800.0, 120543840.0, 150917976.0, 105258076.0, 45995730.0, 13339535.0,
    2637558.0, 357423.0, 32670.0, 1925.0, 66.0, 1.0,
];

/// CPython `lanczos_sum(x)` for positive x.
fn lanczos_sum(x: f64) -> f64 {
    let mut num = 0.0f64;
    let mut den = 0.0f64;
    if x < 5.0 {
        let mut i = LANCZOS_N;
        while i > 0 {
            i -= 1;
            num = num * x + LANCZOS_NUM[i];
            den = den * x + LANCZOS_DEN[i];
        }
    } else {
        for i in 0..LANCZOS_N {
            num = num / x + LANCZOS_NUM[i];
            den = den / x + LANCZOS_DEN[i];
        }
    }
    num / den
}

/// CPython `m_lgamma(x)` restricted to the positive domain used by the beta
/// function (`a`, `b`, `a + b` are all > 0).
fn m_lgamma(x: f64) -> f64 {
    if !x.is_finite() {
        return if x.is_nan() { x } else { f64::INFINITY };
    }
    if x == x.floor() && x <= 2.0 {
        return if x <= 0.0 { f64::INFINITY } else { 0.0 };
    }
    if x < 0.0 {
        // The reflection branch needs CPython's sinpi; never reached from
        // regularized_incomplete_beta, which validates a > 0 and b > 0.
        return f64::NAN;
    }
    let absx = x.abs();
    if absx < 1e-20 {
        return -absx.ln();
    }
    let mut r = lanczos_sum(absx).ln() - LANCZOS_G;
    r += (absx - 0.5) * ((absx + LANCZOS_G - 0.5).ln() - 1.0);
    if r.is_infinite() {
        return f64::INFINITY;
    }
    r
}

/// Evaluate the incomplete-beta continued fraction (Lentz) for 0 <= x < 1.
fn beta_continued_fraction(a: f64, b: f64, x: f64) -> f64 {
    let tiny = 1e-300f64;
    let qab = a + b;
    let qap = a + 1.0;
    let qam = a - 1.0;
    let mut c = 1.0f64;
    let mut d = 1.0 - qab * x / qap;
    if d.abs() < tiny {
        d = tiny;
    }
    d = 1.0 / d;
    let mut h = d;
    for m in 1..201 {
        let mf = m as f64;
        let m2 = (2 * m) as f64;
        let mut aa = mf * (b - mf) * x / ((qam + m2) * (a + m2));
        d = 1.0 + aa * d;
        if d.abs() < tiny {
            d = tiny;
        }
        c = 1.0 + aa / c;
        if c.abs() < tiny {
            c = tiny;
        }
        d = 1.0 / d;
        h *= d * c;
        aa = -(a + mf) * (qab + mf) * x / ((a + m2) * (qap + m2));
        d = 1.0 + aa * d;
        if d.abs() < tiny {
            d = tiny;
        }
        c = 1.0 + aa / c;
        if c.abs() < tiny {
            c = tiny;
        }
        d = 1.0 / d;
        let delta = d * c;
        h *= delta;
        if (delta - 1.0).abs() < 3e-15 {
            break;
        }
    }
    h
}

/// Regularized incomplete beta I_x(a, b) for a, b > 0 and x in [0, 1].
fn regularized_incomplete_beta(a: f64, b: f64, x: f64) -> Result<f64, i32> {
    if !(a > 0.0 && b > 0.0) || !(0.0..=1.0).contains(&x) {
        return Err(FDIST_INVALID_INPUT);
    }
    if x == 0.0 {
        return Ok(0.0);
    }
    if x == 1.0 {
        return Ok(1.0);
    }
    let front = (m_lgamma(a + b) - m_lgamma(a) - m_lgamma(b) + a * x.ln() + b * (-x).ln_1p()).exp();
    if x < (a + 1.0) / (a + b + 2.0) {
        Ok(front * beta_continued_fraction(a, b, x) / a)
    } else {
        Ok(1.0 - front * beta_continued_fraction(b, a, 1.0 - x) / b)
    }
}

fn f_survival_inner(f_value: f64, df1: f64, df2: f64) -> Result<f64, i32> {
    if !(f_value.is_finite() && f_value >= 0.0 && df1 > 0.0 && df2 > 0.0 && df1.is_finite() && df2.is_finite()) {
        return Err(FDIST_INVALID_INPUT);
    }
    if f_value == 0.0 {
        return Ok(1.0);
    }
    let x = df2 / (df2 + df1 * f_value);
    regularized_incomplete_beta(df2 / 2.0, df1 / 2.0, x)
}

/// Standard F(df1, df2) upper-tail probability, matching
/// `f_survival_general` bit for bit.
///
/// Returns [`FDIST_OK`] and writes the probability to `out`, or
/// [`FDIST_INVALID_INPUT`] without touching `out`.
///
/// # Safety
/// `out` must point to one writable double.
#[no_mangle]
pub unsafe extern "C" fn episteme_f_survival(
    f_value: f64,
    df1: f64,
    df2: f64,
    out: *mut f64,
) -> i32 {
    if out.is_null() {
        return FDIST_INVALID_INPUT;
    }
    match f_survival_inner(f_value, df1, df2) {
        Ok(p) => {
            *out = p;
            FDIST_OK
        }
        Err(code) => code,
    }
}

/// Evaluate the F upper tail for `count` (F, df1, df2) triples in one call.
///
/// Returns [`FDIST_OK`] when every element succeeded, or
/// [`FDIST_INVALID_INPUT`] if the call was malformed. On success each
/// `out[i]` equals `episteme_f_survival(f_values[i], df1_values[i],
/// df2_values[i])`; a failing element stops the batch and returns its status
/// code.
///
/// # Safety
/// The three input arrays must hold `count` readable doubles and `out` must
/// hold `count` writable doubles.
#[no_mangle]
pub unsafe extern "C" fn episteme_f_survival_grid(
    f_values: *const f64,
    df1_values: *const f64,
    df2_values: *const f64,
    count: usize,
    out: *mut f64,
) -> i32 {
    if count == 0 {
        return FDIST_OK;
    }
    if f_values.is_null() || df1_values.is_null() || df2_values.is_null() || out.is_null() {
        return FDIST_INVALID_INPUT;
    }
    for i in 0..count {
        let f_value = *f_values.add(i);
        let df1 = *df1_values.add(i);
        let df2 = *df2_values.add(i);
        match f_survival_inner(f_value, df1, df2) {
            Ok(p) => *out.add(i) = p,
            Err(code) => return code,
        }
    }
    FDIST_OK
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn f_survival_matches_committed_receipt_values() {
        assert_eq!(f_survival_inner(1.08, 2.0, 10.0).unwrap(), 0.3761249346716249);
        assert_eq!(f_survival_inner(1.08, 10.0, 13.0).unwrap(), 0.43922272576819954);
        assert_eq!(f_survival_inner(27.68, 2.0, 10.0).unwrap(), 8.383778242804631e-05);
        assert_eq!(
            f_survival_inner(27.682386100450653, 2.0, 10.0).unwrap(),
            8.380718243424197e-05
        );
    }

    #[test]
    fn closed_form_df1_two_agrees_with_general_beta() {
        // f_survival_numerator_df2 closed form used by W67/W68.
        for &denominator_df in &[2.0f64, 4.0, 6.0, 8.0, 10.0] {
            for &f_value in &[0.1f64, 1.08, 2.5, 27.68, 100.0] {
                let closed = (denominator_df / (denominator_df + 2.0 * f_value)).powf(denominator_df / 2.0);
                let general = f_survival_inner(f_value, 2.0, denominator_df).unwrap();
                assert!((general - closed).abs() <= 1e-12, "F={f_value} df2={denominator_df}");
            }
        }
    }

    #[test]
    fn boundary_and_monotonicity() {
        assert_eq!(f_survival_inner(0.0, 2.0, 10.0).unwrap(), 1.0);
        let small = f_survival_inner(1.0, 3.0, 7.0).unwrap();
        let large = f_survival_inner(2.0, 3.0, 7.0).unwrap();
        assert!(small > large && large > 0.0);
        assert_eq!(f_survival_inner(f64::NAN, 2.0, 10.0).unwrap_err(), FDIST_INVALID_INPUT);
        assert_eq!(f_survival_inner(1.0, 0.0, 10.0).unwrap_err(), FDIST_INVALID_INPUT);
        assert_eq!(f_survival_inner(1.0, 2.0, -1.0).unwrap_err(), FDIST_INVALID_INPUT);
    }

    #[test]
    fn grid_matches_single_calls_and_rejects_bad_elements() {
        let f_values = [1.08f64, 1.08, 27.68];
        let df1 = [2.0f64, 10.0, 2.0];
        let df2 = [10.0f64, 13.0, 10.0];
        let mut out = [0.0f64; 3];
        let status = unsafe {
            episteme_f_survival_grid(
                f_values.as_ptr(),
                df1.as_ptr(),
                df2.as_ptr(),
                3,
                out.as_mut_ptr(),
            )
        };
        assert_eq!(status, FDIST_OK);
        for i in 0..3 {
            assert_eq!(out[i], f_survival_inner(f_values[i], df1[i], df2[i]).unwrap());
        }
        let bad_df1 = [2.0f64, 0.0];
        let status = unsafe {
            episteme_f_survival_grid(f_values.as_ptr(), bad_df1.as_ptr(), df2.as_ptr(), 2, out.as_mut_ptr())
        };
        assert_eq!(status, FDIST_INVALID_INPUT);
    }
}
