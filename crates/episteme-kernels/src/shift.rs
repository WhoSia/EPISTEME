//! W66 circular-shift label-conflict and rank-reversal scans.
//!
//! Bit-exact ports of the two O(n^2) loops in
//! `p77_w66_parser_factorial_and_label_court`:
//!
//! * `label_consistency(rows, rotate(labels, k))` for every `k` in `0..n`
//!   becomes [`episteme_label_shift_scan`]: the caller normalizes each row's
//!   `BioSample.tissue` token once and maps tokens and labels to dense ids;
//!   the kernel counts per-shift token x label frequencies and returns the
//!   minority-conflict row count, repeat-supported row count and
//!   multiple-label token count for every shift.
//! * `reversal(model, source, rotate(labels, k), query, metric)` for every
//!   `k` becomes [`episteme_reversal_scan`]: the caller builds the four hit
//!   arrays (model/source x exact/normalized) and the truth array once; the
//!   kernel computes precision, recall and F1 for every shift and reports
//!   whether the strict rank reversal holds.
//!
//! Shift convention matches Python's `rotate(seq, k) = seq[k:] + seq[:k]`:
//! position `i` receives `seq[(i + k) % n]`.

/// Success.
pub const SHIFT_OK: i32 = 0;
/// Bad pointer, empty input or inconsistent id range.
pub const SHIFT_INVALID_INPUT: i32 = 1;

const SIGN_EPS: f64 = 1e-12;

/// Per-shift counts over `tokens[i]` x `labels[(i + shift) % n]`.
///
/// For every shift `k`:
/// * `out_conflict[k]` = sum over tokens of (rows - largest label count), the
///   W66 `minority_label_rows_within_same_tissue`;
/// * `out_repeat[k]` = rows whose token appears at least twice, the W66
///   `rows_with_other_same_tissue_rows`;
/// * `out_multi[k]` = tokens carrying more than one distinct label, the W66
///   `tissue_values_with_multiple_labels`.
///
/// `tokens` must hold `n` ids in `0..n_tokens` and `labels` `n` ids in
/// `0..n_labels`, with `n >= 1`. The output arrays must hold `n` elements.
///
/// # Safety
/// All pointers must be valid for the lengths described above.
#[no_mangle]
pub unsafe extern "C" fn episteme_label_shift_scan(
    tokens: *const u32,
    labels: *const u32,
    n: usize,
    n_tokens: usize,
    n_labels: usize,
    out_conflict: *mut u64,
    out_repeat: *mut u64,
    out_multi: *mut u64,
) -> i32 {
    if n == 0
        || n_tokens == 0
        || n_labels == 0
        || n_tokens > n
        || tokens.is_null()
        || labels.is_null()
        || out_conflict.is_null()
        || out_repeat.is_null()
        || out_multi.is_null()
    {
        return SHIFT_INVALID_INPUT;
    }
    let token_ids = std::slice::from_raw_parts(tokens, n);
    let label_ids = std::slice::from_raw_parts(labels, n);
    for i in 0..n {
        if token_ids[i] as usize >= n_tokens || label_ids[i] as usize >= n_labels {
            return SHIFT_INVALID_INPUT;
        }
    }
    let stride = n_labels;
    let mut counts = vec![0u32; n_tokens.saturating_mul(stride)];
    for shift in 0..n {
        for value in counts.iter_mut() {
            *value = 0;
        }
        for i in 0..n {
            let label = label_ids[(i + shift) % n] as usize;
            counts[token_ids[i] as usize * stride + label] += 1;
        }
        let mut conflict: u64 = 0;
        let mut repeat: u64 = 0;
        let mut multi: u64 = 0;
        for token in 0..n_tokens {
            let base = token * stride;
            let mut total: u64 = 0;
            let mut largest: u32 = 0;
            let mut distinct: u64 = 0;
            for label in 0..n_labels {
                let count = counts[base + label];
                if count > 0 {
                    total += count as u64;
                    if count > largest {
                        largest = count;
                    }
                    distinct += 1;
                }
            }
            conflict += total - largest as u64;
            if total >= 2 {
                repeat += total;
            }
            if distinct > 1 {
                multi += 1;
            }
        }
        *out_conflict.add(shift) = conflict;
        *out_repeat.add(shift) = repeat;
        *out_multi.add(shift) = multi;
    }
    SHIFT_OK
}

#[inline]
fn precision(tp: u64, fp: u64) -> f64 {
    let denominator = tp + fp;
    if denominator != 0 {
        tp as f64 / denominator as f64
    } else {
        0.0
    }
}

#[inline]
fn recall(tp: u64, fn_: u64) -> f64 {
    let denominator = tp + fn_;
    if denominator != 0 {
        tp as f64 / denominator as f64
    } else {
        0.0
    }
}

#[inline]
fn f1(tp: u64, fp: u64, fn_: u64) -> f64 {
    let denominator = 2 * tp + fp + fn_;
    if denominator != 0 {
        (2 * tp) as f64 / denominator as f64
    } else {
        0.0
    }
}

#[inline]
fn sign(value: f64) -> i32 {
    if value > SIGN_EPS {
        1
    } else if value < -SIGN_EPS {
        -1
    } else {
        0
    }
}

#[inline]
fn reversed_exact(model_0: f64, source_0: f64, model_1: f64, source_1: f64) -> u8 {
    let delta_0 = model_0 - source_0;
    let delta_1 = model_1 - source_1;
    if sign(delta_0) * sign(delta_1) == -1 {
        1
    } else {
        0
    }
}

#[allow(clippy::too_many_arguments)]
fn count_confusion(
    hits: &[u8],
    truth: &[u8],
    shift: usize,
    n: usize,
) -> (u64, u64, u64) {
    let mut tp: u64 = 0;
    let mut fp: u64 = 0;
    let mut fn_: u64 = 0;
    for i in 0..n {
        let hit = hits[i] != 0;
        let relevant = truth[(i + shift) % n] != 0;
        match (hit, relevant) {
            (true, true) => tp += 1,
            (true, false) => fp += 1,
            (false, true) => fn_ += 1,
            _ => {}
        }
    }
    (tp, fp, fn_)
}

/// Per-shift strict rank reversal flags for precision, recall and F1.
///
/// `hits_model_exact`, `hits_model_norm`, `hits_source_exact`,
/// `hits_source_norm` and `truth` each hold `n` bytes (0/1). For every shift
/// `k in 0..n` the partial order of `metrics(model, rotate(labels, k))` minus
/// `metrics(source, rotate(labels, k))` is compared between the exact and the
/// normalized parser; `out_*[k]` is 1 when the signs are opposite.
///
/// # Safety
/// All pointers must be valid for `n` bytes.
#[no_mangle]
pub unsafe extern "C" fn episteme_reversal_scan(
    hits_model_exact: *const u8,
    hits_model_norm: *const u8,
    hits_source_exact: *const u8,
    hits_source_norm: *const u8,
    truth: *const u8,
    n: usize,
    out_precision: *mut u8,
    out_recall: *mut u8,
    out_f1: *mut u8,
) -> i32 {
    if n == 0
        || hits_model_exact.is_null()
        || hits_model_norm.is_null()
        || hits_source_exact.is_null()
        || hits_source_norm.is_null()
        || truth.is_null()
        || out_precision.is_null()
        || out_recall.is_null()
        || out_f1.is_null()
    {
        return SHIFT_INVALID_INPUT;
    }
    let model_exact = std::slice::from_raw_parts(hits_model_exact, n);
    let model_norm = std::slice::from_raw_parts(hits_model_norm, n);
    let source_exact = std::slice::from_raw_parts(hits_source_exact, n);
    let source_norm = std::slice::from_raw_parts(hits_source_norm, n);
    let truth_slice = std::slice::from_raw_parts(truth, n);
    for shift in 0..n {
        let (me_tp, me_fp, me_fn) = count_confusion(model_exact, truth_slice, shift, n);
        let (mn_tp, mn_fp, mn_fn) = count_confusion(model_norm, truth_slice, shift, n);
        let (se_tp, se_fp, se_fn) = count_confusion(source_exact, truth_slice, shift, n);
        let (sn_tp, sn_fp, sn_fn) = count_confusion(source_norm, truth_slice, shift, n);
        *out_precision.add(shift) = reversed_exact(
            precision(me_tp, me_fp),
            precision(se_tp, se_fp),
            precision(mn_tp, mn_fp),
            precision(sn_tp, sn_fp),
        );
        *out_recall.add(shift) = reversed_exact(
            recall(me_tp, me_fn),
            recall(se_tp, se_fn),
            recall(mn_tp, mn_fn),
            recall(sn_tp, sn_fn),
        );
        *out_f1.add(shift) = reversed_exact(
            f1(me_tp, me_fp, me_fn),
            f1(se_tp, se_fp, se_fn),
            f1(mn_tp, mn_fp, mn_fn),
            f1(sn_tp, sn_fp, sn_fn),
        );
    }
    SHIFT_OK
}

#[cfg(test)]
mod tests {
    use super::*;

    fn naive_label_scan(tokens: &[u32], labels: &[u32], n_tokens: usize, n_labels: usize) -> Vec<(u64, u64, u64)> {
        let n = tokens.len();
        let mut out = Vec::new();
        for shift in 0..n {
            let mut counts = vec![vec![0u64; n_labels]; n_tokens];
            for i in 0..n {
                counts[tokens[i] as usize][labels[(i + shift) % n] as usize] += 1;
            }
            let mut conflict = 0;
            let mut repeat = 0;
            let mut multi = 0;
            for row in &counts {
                let total: u64 = row.iter().sum();
                let largest = row.iter().copied().max().unwrap_or(0);
                let distinct = row.iter().filter(|&&c| c > 0).count();
                conflict += total - largest;
                if total >= 2 {
                    repeat += total;
                }
                if distinct > 1 {
                    multi += 1;
                }
            }
            out.push((conflict, repeat, multi));
        }
        out
    }

    fn run_label_scan(tokens: &[u32], labels: &[u32], n_tokens: usize, n_labels: usize) -> Vec<(u64, u64, u64)> {
        let n = tokens.len();
        let mut conflict = vec![0u64; n];
        let mut repeat = vec![0u64; n];
        let mut multi = vec![0u64; n];
        let status = unsafe {
            episteme_label_shift_scan(
                tokens.as_ptr(),
                labels.as_ptr(),
                n,
                n_tokens,
                n_labels,
                conflict.as_mut_ptr(),
                repeat.as_mut_ptr(),
                multi.as_mut_ptr(),
            )
        };
        assert_eq!(status, SHIFT_OK);
        (0..n).map(|k| (conflict[k], repeat[k], multi[k])).collect()
    }

    #[test]
    fn label_scan_matches_naive_reference_on_small_cases() {
        let tokens = [0u32, 1, 0, 2, 1, 0, 2];
        let labels = [0u32, 1, 0, 1, 1, 2, 0];
        assert_eq!(
            run_label_scan(&tokens, &labels, 3, 3),
            naive_label_scan(&tokens, &labels, 3, 3)
        );
        // n = 1 boundary: single row, always conflict-free.
        assert_eq!(run_label_scan(&[0], &[0], 1, 1), vec![(0, 0, 0)]);
        // all rows same token, labels all distinct -> every shift has conflict.
        let labels5 = [0u32, 1, 2, 3, 4];
        assert_eq!(
            run_label_scan(&[0, 0, 0, 0, 0], &labels5, 1, 5),
            naive_label_scan(&[0, 0, 0, 0, 0], &labels5, 1, 5)
        );
    }

    #[test]
    fn label_scan_rejects_bad_input() {
        let tokens = [0u32, 3];
        let labels = [0u32, 0];
        let mut out = [0u64; 2];
        let status = unsafe {
            episteme_label_shift_scan(
                tokens.as_ptr(),
                labels.as_ptr(),
                2,
                1,
                1,
                out.as_mut_ptr(),
                out.as_mut_ptr(),
                out.as_mut_ptr(),
            )
        };
        assert_eq!(status, SHIFT_INVALID_INPUT);
        let status = unsafe {
            episteme_label_shift_scan(
                std::ptr::null(),
                labels.as_ptr(),
                0,
                1,
                1,
                out.as_mut_ptr(),
                out.as_mut_ptr(),
                out.as_mut_ptr(),
            )
        };
        assert_eq!(status, SHIFT_INVALID_INPUT);
    }

    #[allow(clippy::too_many_arguments)]
    fn naive_reversal_scan(
        model_exact: &[u8],
        model_norm: &[u8],
        source_exact: &[u8],
        source_norm: &[u8],
        truth: &[u8],
    ) -> (Vec<u8>, Vec<u8>, Vec<u8>) {
        let n = truth.len();
        let mut prec = Vec::new();
        let mut rec = Vec::new();
        let mut f1s = Vec::new();
        for shift in 0..n {
            let mut counts = [[0u64; 3]; 4];
            let arrays = [model_exact, model_norm, source_exact, source_norm];
            for (idx, arr) in arrays.iter().enumerate() {
                for i in 0..n {
                    let hit = arr[i] != 0;
                    let rel = truth[(i + shift) % n] != 0;
                    match (hit, rel) {
                        (true, true) => counts[idx][0] += 1,
                        (true, false) => counts[idx][1] += 1,
                        (false, true) => counts[idx][2] += 1,
                        _ => {}
                    }
                }
            }
            let vals = |which: usize, idx: usize| -> f64 {
                let (tp, fp, fn_) = (counts[idx][0], counts[idx][1], counts[idx][2]);
                match which {
                    0 => precision(tp, fp),
                    1 => recall(tp, fn_),
                    _ => f1(tp, fp, fn_),
                }
            };
            let flag = |which: usize| -> u8 {
                let d0 = vals(which, 0) - vals(which, 2);
                let d1 = vals(which, 1) - vals(which, 3);
                if sign(d0) * sign(d1) == -1 { 1 } else { 0 }
            };
            prec.push(flag(0));
            rec.push(flag(1));
            f1s.push(flag(2));
        }
        (prec, rec, f1s)
    }

    fn run_reversal_scan(a: &[u8], b: &[u8], c: &[u8], d: &[u8], t: &[u8]) -> (Vec<u8>, Vec<u8>, Vec<u8>) {
        let n = t.len();
        let mut out_p = vec![0u8; n];
        let mut out_r = vec![0u8; n];
        let mut out_f = vec![0u8; n];
        let status = unsafe {
            episteme_reversal_scan(
                a.as_ptr(),
                b.as_ptr(),
                c.as_ptr(),
                d.as_ptr(),
                t.as_ptr(),
                n,
                out_p.as_mut_ptr(),
                out_r.as_mut_ptr(),
                out_f.as_mut_ptr(),
            )
        };
        assert_eq!(status, SHIFT_OK);
        (out_p, out_r, out_f)
    }

    #[test]
    fn reversal_scan_matches_naive_reference_on_small_cases() {
        let model_exact = [0u8, 1, 0, 1, 1, 0, 1];
        let model_norm = [1u8, 1, 0, 1, 0, 1, 1];
        let source_exact = [0u8, 0, 1, 0, 1, 0, 0];
        let source_norm = [1u8, 0, 1, 1, 0, 0, 1];
        let truth = [1u8, 0, 1, 1, 0, 0, 1];
        assert_eq!(
            run_reversal_scan(&model_exact, &model_norm, &source_exact, &source_norm, &truth),
            naive_reversal_scan(&model_exact, &model_norm, &source_exact, &source_norm, &truth)
        );
        // n = 3 with a strict reversal at shift 0 (zero denominators allowed).
        let a = [1u8, 0, 0];
        let b = [1u8, 1, 0];
        let c = [0u8, 0, 0];
        let d = [0u8, 1, 0];
        let t = [1u8, 0, 0];
        assert_eq!(
            run_reversal_scan(&a, &b, &c, &d, &t),
            naive_reversal_scan(&a, &b, &c, &d, &t)
        );
    }

    #[test]
    fn reversal_scan_rejects_bad_input() {
        let arr = [0u8; 2];
        let mut out = [0u8; 2];
        let status = unsafe {
            episteme_reversal_scan(
                std::ptr::null(),
                arr.as_ptr(),
                arr.as_ptr(),
                arr.as_ptr(),
                arr.as_ptr(),
                2,
                out.as_mut_ptr(),
                out.as_mut_ptr(),
                out.as_mut_ptr(),
            )
        };
        assert_eq!(status, SHIFT_INVALID_INPUT);
    }

    #[test]
    fn shift_convention_matches_python_rotate() {
        // rotate([a, b, c], 1) == [b, c, a]: position i reads source (i+1)%3.
        let tokens = [0u32, 0, 0];
        let labels = [0u32, 1, 1];
        let out = run_label_scan(&tokens, &labels, 1, 2);
        // shift 0: [0,1,1] -> conflict 1; shift 1: [1,1,0] -> conflict 1; shift 2: [1,0,1] -> conflict 1
        assert_eq!(out, vec![(1, 3, 1), (1, 3, 1), (1, 3, 1)]);
    }
}
