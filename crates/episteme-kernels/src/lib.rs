//! EPISTEME P77 standard-library-only native kernels.
//!
//! Three kernels accelerate measured pure-Python hot loops (see
//! `analysis/episteme_kernels_benchmark.py` and the CSV receipts it writes):
//!
//! * [`episteme_calculate`] / [`episteme_calculate_batch`]: the W68/W72
//!   repeated-measures ANOVA F and tie-corrected Friedman cell statistic
//!   (`p77_w68_zero_support_statistics.calculate`).
//! * [`episteme_f_survival`] / [`episteme_f_survival_grid`]: the W71 F
//!   upper-tail probability (`p77_w71_workbook_source_reconciliation.
//!   f_survival_general`) with CPython's own Lanczos `lgamma`.
//! * [`episteme_label_shift_scan`] / [`episteme_reversal_scan`]: the W66
//!   circular-shift label-conflict and rank-reversal scans
//!   (`p77_w66_parser_factorial_and_label_court`).
//!
//! Every kernel is a bit-exact port of the Python code it accelerates. The
//! ctypes loader in `analysis/episteme_kernels.py` returns `None` when
//! `EPISTEME_KERNELS=0`, when the library is missing, or when an input is not
//! acceptable; every caller then runs the original Python unchanged.

mod anova;
mod fdist;
mod shift;

/// ABI version reported by [`episteme_kernels_abi_version`].
pub const ABI_VERSION: u32 = 1;

/// Return the kernel ABI version (the loader refuses other versions).
#[no_mangle]
pub extern "C" fn episteme_kernels_abi_version() -> u32 {
    ABI_VERSION
}

pub use anova::{
    episteme_calculate, episteme_calculate_batch, CALC_INVALID_INPUT, CALC_NO_RESIDUAL,
    CALC_NO_TIE_DENOMINATOR, CALC_OK, CALC_OUT_LEN,
};
pub use fdist::{episteme_f_survival, episteme_f_survival_grid, FDIST_INVALID_INPUT, FDIST_OK};
pub use shift::{
    episteme_label_shift_scan, episteme_reversal_scan, SHIFT_INVALID_INPUT, SHIFT_OK,
};
