//! W68/W72 repeated-measures ANOVA F and tie-corrected Friedman statistic.
//!
//! Bit-exact port of `p77_w68_zero_support_statistics.calculate` for an
//! `n x 3` matrix of recall triples in `[0, 1]`. CPython 3.12's builtin
//! `sum()` accumulates float items with Neumaier compensation, so [`py_sum`]
//! reproduces that loop step for step and every output double equals the
//! Python value bit for bit.

/// Success.
pub const CALC_OK: i32 = 0;
/// Shape, finiteness or range precondition failed (Python raises ValueError).
pub const CALC_INVALID_INPUT: i32 = 1;
/// `ss_e <= 0` (no estimable residual variance).
pub const CALC_NO_RESIDUAL: i32 = 2;
/// Tie-correction denominator non-positive.
pub const CALC_NO_TIE_DENOMINATOR: i32 = 3;
/// Number of doubles written per matrix: means[0..3], F, p, friedman,
/// friedman_p, one spare slot kept for a future field.
pub const CALC_OUT_LEN: usize = 8;

/// CPython's `d ** 2` calls libm `pow(d, 2.0)`, which is correctly rounded
/// and therefore not always equal to `d * d`; the runtime exponent keeps
/// LLVM from folding the call into a multiplication.
#[inline]
fn square(d: f64) -> f64 {
    d.powf(std::hint::black_box(2.0))
}

/// CPython 3.12 float `sum()`: first item seeds the accumulator, every later
/// float item goes through Neumaier compensation, and the finite compensation
/// is folded in at the end.
fn py_sum<I: Iterator<Item = f64>>(mut iter: I) -> f64 {
    let first = match iter.next() {
        Some(value) => value,
        None => return 0.0,
    };
    let mut f_result = first;
    let mut c = 0.0f64;
    for x in iter {
        let t = f_result + x;
        if f_result.abs() >= x.abs() {
            c += (f_result - t) + x;
        } else {
            c += (x - t) + f_result;
        }
        f_result = t;
    }
    if c != 0.0 && c.is_finite() {
        f_result += c;
    }
    f_result
}

fn calculate_into(n: usize, matrix: &[f64], out: &mut [f64; CALC_OUT_LEN]) -> i32 {
    if n < 2 || matrix.len() != n * 3 {
        return CALC_INVALID_INPUT;
    }
    for &value in matrix {
        if !value.is_finite() || !(0.0..=1.0).contains(&value) {
            return CALC_INVALID_INPUT;
        }
    }
    let k: usize = 3;
    let nf = n as f64;
    let kf = k as f64;
    let mut rows = Vec::with_capacity(n);
    for i in 0..n {
        rows.push([matrix[i * 3], matrix[i * 3 + 1], matrix[i * 3 + 2]]);
    }

    let grand = py_sum(rows.iter().map(|r| py_sum(r.iter().copied()))) / (nf * kf);
    let mut col_means = [0.0f64; 3];
    for (j, mean) in col_means.iter_mut().enumerate() {
        *mean = py_sum(rows.iter().map(|r| r[j])) / nf;
    }
    let mut row_means = Vec::with_capacity(n);
    for r in &rows {
        row_means.push(py_sum(r.iter().copied()) / kf);
    }

    let ss_m = nf
        * py_sum(col_means.iter().map(|mean| {
            let d = mean - grand;
            square(d)
        }));
    let mut squared_residuals = Vec::with_capacity(n * k);
    for i in 0..n {
        for j in 0..k {
            let d = rows[i][j] - col_means[j] - row_means[i] + grand;
            squared_residuals.push(square(d));
        }
    }
    let ss_e = py_sum(squared_residuals.into_iter());
    if ss_e <= 0.0 {
        return CALC_NO_RESIDUAL;
    }
    let stat = (ss_m / ((k - 1) as f64)) / (ss_e / (((n - 1) * (k - 1)) as f64));

    // Tie-corrected Friedman with mid-ranks; chi-square df = k-1 = 2,
    // sf = exp(-x/2). `order` mirrors Python's stable `sorted(range(k), key=...)`.
    let mut ranks = [0.0f64; 3];
    let mut tie_sum: u64 = 0;
    for r in &rows {
        let mut order = [0usize, 1, 2];
        order.sort_by(|&a, &b| r[a].partial_cmp(&r[b]).unwrap());
        let mut i = 0usize;
        while i < k {
            let mut j = i;
            while j + 1 < k && r[order[j + 1]] == r[order[i]] {
                j += 1;
            }
            let avg = ((i + j) as f64) / 2.0 + 1.0;
            for &index in &order[i..=j] {
                ranks[index] += avg;
            }
            let count = (j - i + 1) as u64;
            tie_sum += count * count * count - count;
            i = j + 1;
        }
    }
    let chi = 12.0 / ((n * k * (k + 1)) as f64) * py_sum(ranks.iter().map(|v| v * v))
        - (3 * n * (k + 1)) as f64;
    let denom = 1.0 - (tie_sum as f64) / ((n * (k * k * k - k)) as f64);
    if denom <= 0.0 {
        return CALC_NO_TIE_DENOMINATOR;
    }
    let friedman = chi / denom;

    // f_survival_numerator_df2(stat, (n-1)*(k-1)): exact closed form for df1 = 2.
    let df2 = ((n - 1) * (k - 1)) as f64;
    let p = (df2 / (df2 + 2.0 * stat)).powf(df2 / 2.0);
    let friedman_p = (-friedman / 2.0).exp();

    out[0] = col_means[0];
    out[1] = col_means[1];
    out[2] = col_means[2];
    out[3] = stat;
    out[4] = p;
    out[5] = friedman;
    out[6] = friedman_p;
    out[7] = 0.0;
    CALC_OK
}

/// Compute the W68 cell statistic for one `n x 3` row-major matrix.
///
/// Writes [`CALC_OUT_LEN`] doubles to `out` only on success and returns a
/// `CALC_*` status code. `n` must be at least 2.
///
/// # Safety
/// `matrix` must point to `n * 3` readable doubles and `out` to
/// [`CALC_OUT_LEN`] writable doubles.
#[no_mangle]
pub unsafe extern "C" fn episteme_calculate(n: usize, matrix: *const f64, out: *mut f64) -> i32 {
    if matrix.is_null() || out.is_null() || n > 1_000_000 {
        return CALC_INVALID_INPUT;
    }
    let values = std::slice::from_raw_parts(matrix, n * 3);
    let mut result = [0.0f64; CALC_OUT_LEN];
    let status = calculate_into(n, values, &mut result);
    if status == CALC_OK {
        std::ptr::copy_nonoverlapping(result.as_ptr(), out, CALC_OUT_LEN);
    }
    status
}

/// Compute the W68 cell statistic for `count` matrices that share `n` rows.
///
/// Returns [`CALC_OK`] when the call itself was valid; each matrix's own
/// `CALC_*` status is written to `status[index]` and its result (on success)
/// to `out[index * CALC_OUT_LEN .. (index + 1) * CALC_OUT_LEN]`.
///
/// # Safety
/// `matrices` must point to `count * n * 3` readable doubles, `out` to
/// `count * CALC_OUT_LEN` writable doubles and `status` to `count` writable
/// ints.
#[no_mangle]
pub unsafe extern "C" fn episteme_calculate_batch(
    count: usize,
    n: usize,
    matrices: *const f64,
    out: *mut f64,
    status: *mut i32,
) -> i32 {
    if count == 0 {
        return CALC_OK;
    }
    if matrices.is_null() || out.is_null() || status.is_null() {
        return CALC_INVALID_INPUT;
    }
    if !(2..=1_000_000).contains(&n) {
        for idx in 0..count {
            *status.add(idx) = CALC_INVALID_INPUT;
        }
        return CALC_OK;
    }
    for idx in 0..count {
        let values = std::slice::from_raw_parts(matrices.add(idx * n * 3), n * 3);
        let mut result = [0.0f64; CALC_OUT_LEN];
        let code = calculate_into(n, values, &mut result);
        *status.add(idx) = code;
        if code == CALC_OK {
            std::ptr::copy_nonoverlapping(result.as_ptr(), out.add(idx * CALC_OUT_LEN), CALC_OUT_LEN);
        }
    }
    CALC_OK
}

#[cfg(test)]
mod tests {
    use super::*;

    fn run(n: usize, matrix: &[f64]) -> Result<[f64; CALC_OUT_LEN], i32> {
        let mut out = [0.0f64; CALC_OUT_LEN];
        let status = calculate_into(n, matrix, &mut out);
        if status == CALC_OK {
            Ok(out)
        } else {
            Err(status)
        }
    }

    const GEO_RECALL: [f64; 18] = [
        0.0, 0.0, 0.435897435897435,
        0.0942760942760942, 0.0, 0.646319569120287,
        0.0, 0.122807017543859, 0.91578947368421,
        0.0, 0.0, 0.0,
        0.8, 0.0, 0.0,
        0.0, 0.0, 0.642276422764227,
    ];

    #[test]
    fn geo_recall_matrix_matches_committed_receipt_bits() {
        let out = run(6, &GEO_RECALL).unwrap();
        assert_eq!(out[0], 0.14904601571268236);
        assert_eq!(out[1], 0.020467836257309833);
        assert_eq!(out[2], 0.44004715024435986);
        assert_eq!(out[3], 2.740247265706394);
        assert_eq!(out[4], 0.11248014006749693);
        assert_eq!(out[5], 4.588235294117648);
        assert_eq!(out[6], 0.1008503396152757);
    }

    #[test]
    fn two_row_subset_matches_w72_closest_block() {
        // overview GEO precision rows 0 and 5 from the W55 receipt.
        let matrix = [
            0.0, 0.0, 0.22077922077922,
            0.0, 1.0, 0.5625,
        ];
        let out = run(2, &matrix).unwrap();
        assert_eq!(out[3], 1.0712142965828595);
        assert_eq!(out[4], 0.48280856386991183);
    }

    #[test]
    fn py_sum_uses_neumaier_compensation() {
        let tenths = [0.1f64; 10];
        assert_eq!(py_sum(tenths.iter().copied()), 1.0);
        let mut naive = 0.0f64;
        for value in tenths {
            naive += value;
        }
        assert_ne!(naive, 1.0);
    }

    #[test]
    fn rejects_bad_shape_and_values() {
        assert_eq!(run(1, &[0.5, 0.5, 0.5]).unwrap_err(), CALC_INVALID_INPUT);
        assert_eq!(run(2, &[0.5, 0.5, 0.5]).unwrap_err(), CALC_INVALID_INPUT);
        assert_eq!(run(2, &[0.5, 1.5, 0.5, 0.1, 0.2, 0.3]).unwrap_err(), CALC_INVALID_INPUT);
        assert_eq!(run(2, &[f64::NAN, 0.1, 0.2, 0.3, 0.4, 0.5]).unwrap_err(), CALC_INVALID_INPUT);
    }

    #[test]
    fn constant_rows_have_no_residual_variance() {
        let matrix = [0.2, 0.3, 0.4, 0.2, 0.3, 0.4];
        assert_eq!(run(2, &matrix).unwrap_err(), CALC_NO_RESIDUAL);
    }

    #[test]
    fn tie_correction_matches_python_reference() {
        // Rows 1-2 tie columns 0 and 1, row 3 ties the same pair.
        let matrix = [0.1, 0.1, 0.2, 0.3, 0.3, 0.4, 0.5, 0.5, 0.9];
        let out = run(3, &matrix).unwrap();
        assert_eq!(out[3], 4.0);
        assert_eq!(out[4], 0.1111111111111111);
        assert_eq!(out[5], 6.0);
        assert_eq!(out[6], 0.049787068367863944);
    }

    #[test]
    fn ffi_round_trip_and_batch() {
        let mut out = [0.0f64; CALC_OUT_LEN];
        let status = unsafe { episteme_calculate(6, GEO_RECALL.as_ptr(), out.as_mut_ptr()) };
        assert_eq!(status, CALC_OK);
        assert_eq!(out[3], 2.740247265706394);

        let constant = [0.2f64; 18];
        let zero_residual = [0.0, 0.5, 1.0].repeat(6);
        let mut flat = Vec::new();
        flat.extend_from_slice(&GEO_RECALL);
        flat.extend_from_slice(&constant);
        flat.extend_from_slice(&zero_residual);
        let mut batch_out = [0.0f64; 3 * CALC_OUT_LEN];
        let mut codes = [0i32; 3];
        let status = unsafe {
            episteme_calculate_batch(
                3,
                6,
                flat.as_ptr(),
                batch_out.as_mut_ptr(),
                codes.as_mut_ptr(),
            )
        };
        assert_eq!(status, CALC_OK);
        assert_eq!(codes[0], CALC_OK);
        assert_eq!(codes[1], CALC_NO_TIE_DENOMINATOR);
        assert_eq!(codes[2], CALC_NO_RESIDUAL);
        assert_eq!(batch_out[3], 2.740247265706394);
    }
}
