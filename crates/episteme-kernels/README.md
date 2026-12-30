# episteme-kernels

Standard-library-only Rust kernels for the measured P77 Python hot loops.
No external crates; `rlib + cdylib`.

| Kernel (C ABI) | Replaces (Python reference) | Measured workload |
|---|---|---|
| `episteme_calculate`, `episteme_calculate_batch` | `p77_w68_zero_support_statistics.calculate` / `calculate_python` | W72 `subset_scan` (684 blocks), `ordering_invariance` (720 permutations) |
| `episteme_f_survival`, `episteme_f_survival_grid` | `p77_w71_workbook_source_reconciliation.f_survival_general` / `f_survival_general_python` | W72 `df_grid_scan` (600 pairs + bisection), W72 fingerprint variance-ratio p, `p77_metric_guards` F-tail checks |
| `episteme_label_shift_scan`, `episteme_reversal_scan` | `p77_w66_parser_factorial_and_label_court.label_consistency` / `reversal` | W66 circular-offset label-consistency and rank-reversal controls (800 offsets) |

Every kernel is a bit-exact port of the Python it accelerates:

* `anova.rs` reproduces CPython 3.12 `sum()` (Neumaier compensation) and calls
  libm `pow(d, 2.0)` through a runtime exponent so LLVM cannot fold `d**2` into
  `d*d` (the two differ in the last bit for some inputs).
* `fdist.rs` ports the incomplete-beta continued fraction and CPython's own
  `math.lgamma` (Lanczos N=13, g=6.024680040776729583740234375) from
  `Modules/mathmodule.c`; platform `lgamma` is not bit-identical to CPython's.
* `shift.rs` counts token x label frequencies per circular shift and evaluates
  the exact strict-rank-reversal sign test; token normalisation and hit flags
  stay in Python (`str.casefold`, `contains`).

## Build and test

```
cargo test --offline --manifest-path crates/episteme-kernels/Cargo.toml
cargo clippy --offline --all-targets --manifest-path crates/episteme-kernels/Cargo.toml -- -D warnings
cargo build --release --offline --manifest-path crates/episteme-kernels/Cargo.toml
```

The ctypes loader `analysis/episteme_kernels.py` looks for
`target/release/libepisteme_kernels.so` (or `.dylib` / `episteme_kernels.dll`)
relative to the repository root, or `EPISTEME_KERNELS_LIB`. Set
`EPISTEME_KERNELS=0` to force the pure-Python path; the Python test suite runs
with and without the library. Measured before/after numbers live in
`analysis/episteme_kernels_profile_1c39a0e_20261231.csv` and
`analysis/episteme_kernels_speedup_20261231.csv` (all rows `parity=exact`).
