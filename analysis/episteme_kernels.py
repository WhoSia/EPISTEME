"""ctypes loader for the optional Rust std-only kernels (`crates/episteme-kernels`).

The pure-Python implementations in `analysis/` remain the reference and the
fallback. This module returns `None` (never raises) when:

* `EPISTEME_KERNELS=0` is set in the environment,
* the shared library has not been built,
* the library reports a different ABI version, or
* an input fails conversion or the kernel's own precondition check.

Library discovery order: `EPISTEME_KERNELS_LIB` (explicit path), then
`crates/episteme-kernels/target/release/` and `.../debug/` for
`libepisteme_kernels.so`, `libepisteme_kernels.dylib` or
`episteme_kernels.dll` relative to the repository root.

Build with: cargo build --release --manifest-path crates/episteme-kernels/Cargo.toml
"""
from __future__ import annotations

import ctypes
import os
from pathlib import Path

_ABI_VERSION = 1
_CALC_OUT_LEN = 8
_LIB_NAMES = ('libepisteme_kernels.so', 'libepisteme_kernels.dylib', 'episteme_kernels.dll')
_REPO_ROOT = Path(__file__).resolve().parent.parent
_CACHE: dict = {'checked': False, 'lib': None}


def _configure(lib: ctypes.CDLL) -> None:
    p_double = ctypes.POINTER(ctypes.c_double)
    p_uint32 = ctypes.POINTER(ctypes.c_uint32)
    p_uint64 = ctypes.POINTER(ctypes.c_uint64)
    p_uint8 = ctypes.POINTER(ctypes.c_uint8)
    lib.episteme_kernels_abi_version.restype = ctypes.c_uint32
    lib.episteme_calculate.argtypes = [ctypes.c_size_t, p_double, p_double]
    lib.episteme_calculate.restype = ctypes.c_int32
    lib.episteme_calculate_batch.argtypes = [
        ctypes.c_size_t, ctypes.c_size_t, p_double, p_double, ctypes.POINTER(ctypes.c_int32)]
    lib.episteme_calculate_batch.restype = ctypes.c_int32
    lib.episteme_f_survival.argtypes = [
        ctypes.c_double, ctypes.c_double, ctypes.c_double, p_double]
    lib.episteme_f_survival.restype = ctypes.c_int32
    lib.episteme_f_survival_grid.argtypes = [
        p_double, p_double, p_double, ctypes.c_size_t, p_double]
    lib.episteme_f_survival_grid.restype = ctypes.c_int32
    lib.episteme_label_shift_scan.argtypes = [
        p_uint32, p_uint32, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_size_t,
        p_uint64, p_uint64, p_uint64]
    lib.episteme_label_shift_scan.restype = ctypes.c_int32
    lib.episteme_reversal_scan.argtypes = [
        p_uint8, p_uint8, p_uint8, p_uint8, p_uint8, ctypes.c_size_t, p_uint8, p_uint8, p_uint8]
    lib.episteme_reversal_scan.restype = ctypes.c_int32


def _candidate_paths():
    override = os.environ.get('EPISTEME_KERNELS_LIB')
    if override:
        yield Path(override)
    target = _REPO_ROOT / 'crates' / 'episteme-kernels' / 'target'
    for profile in ('release', 'debug'):
        for name in _LIB_NAMES:
            yield target / profile / name


def _load():
    """Return the loaded kernel library, or None when disabled or unavailable."""
    if os.environ.get('EPISTEME_KERNELS', '1').strip() == '0':
        return None
    if _CACHE['checked']:
        return _CACHE['lib']
    for path in _candidate_paths():
        if not path.is_file():
            continue
        try:
            lib = ctypes.CDLL(str(path))
            _configure(lib)
            if lib.episteme_kernels_abi_version() != _ABI_VERSION:
                continue
        except (OSError, AttributeError):
            continue
        _CACHE['lib'] = lib
        break
    _CACHE['checked'] = True
    return _CACHE['lib']


def available() -> bool:
    """Return True when the native kernels will be used."""
    return _load() is not None


def _calc_dict(out, base: int, n: int) -> dict:
    return {'means': [out[base], out[base + 1], out[base + 2]], 'F': out[base + 3],
            'df': [2, (n - 1) * 2], 'p': out[base + 4], 'friedman': out[base + 5],
            'friedman_p': out[base + 6]}


def calculate(matrix):
    """Return the W68 cell statistic dict, or None to fall back to Python."""
    lib = _load()
    if lib is None:
        return None
    try:
        rows = [[float(v) for v in row] for row in matrix]
    except (TypeError, ValueError):
        return None
    n = len(rows)
    if n < 2 or any(len(row) != 3 for row in rows):
        return None
    flat = (ctypes.c_double * (n * 3))()
    index = 0
    for row in rows:
        for j in range(3):
            flat[index] = row[j]
            index += 1
    out = (ctypes.c_double * _CALC_OUT_LEN)()
    if lib.episteme_calculate(n, flat, out) != 0:
        return None
    return _calc_dict(out, 0, n)


def calculate_many(matrices):
    """Batch W68 cell statistic for matrices sharing one row count.

    Returns a list with the result dict (or None where the Python statistic
    raises ValueError) per matrix, or None when the kernel cannot be used.
    """
    lib = _load()
    if lib is None:
        return None
    try:
        rows_all = [[[float(v) for v in row] for row in matrix] for matrix in matrices]
    except (TypeError, ValueError):
        return None
    if not rows_all:
        return []
    n = len(rows_all[0])
    if n < 2 or n > 1_000_000:
        return None
    if any(len(matrix) != n or any(len(row) != 3 for row in matrix) for matrix in rows_all):
        return None
    count = len(rows_all)
    flat = (ctypes.c_double * (count * n * 3))()
    index = 0
    for matrix in rows_all:
        for row in matrix:
            for j in range(3):
                flat[index] = row[j]
                index += 1
    out = (ctypes.c_double * (count * _CALC_OUT_LEN))()
    status = (ctypes.c_int32 * count)()
    if lib.episteme_calculate_batch(count, n, flat, out, status) != 0:
        return None
    results = []
    for i in range(count):
        results.append(None if status[i] != 0 else _calc_dict(out, i * _CALC_OUT_LEN, n))
    return results


def f_survival(f_value, df1, df2):
    """Return the F upper-tail probability, or None to fall back to Python."""
    lib = _load()
    if lib is None:
        return None
    try:
        f = float(f_value)
        d1 = float(df1)
        d2 = float(df2)
    except (TypeError, ValueError):
        return None
    out = ctypes.c_double()
    if lib.episteme_f_survival(f, d1, d2, ctypes.byref(out)) != 0:
        return None
    return out.value


def f_survival_many(f_values, df1_values, df2_values):
    """Batch F upper-tail probabilities for equal-length sequences, else None."""
    lib = _load()
    if lib is None:
        return None
    try:
        f_list = [float(v) for v in f_values]
        d1_list = [float(v) for v in df1_values]
        d2_list = [float(v) for v in df2_values]
    except (TypeError, ValueError):
        return None
    count = len(f_list)
    if count == 0 or len(d1_list) != count or len(d2_list) != count:
        return None
    f_arr = (ctypes.c_double * count)(*f_list)
    d1_arr = (ctypes.c_double * count)(*d1_list)
    d2_arr = (ctypes.c_double * count)(*d2_list)
    out = (ctypes.c_double * count)()
    if lib.episteme_f_survival_grid(f_arr, d1_arr, d2_arr, count, out) != 0:
        return None
    return list(out)


def label_shift_scan(tokens, labels, n_tokens, n_labels):
    """Run the W66 label-conflict scan; returns (conflict, repeat, multi) lists or None."""
    lib = _load()
    if lib is None:
        return None
    try:
        n = len(tokens)
        if n == 0 or len(labels) != n or n_tokens <= 0 or n_labels <= 0:
            return None
        token_arr = (ctypes.c_uint32 * n)(*tokens)
        label_arr = (ctypes.c_uint32 * n)(*labels)
    except (TypeError, ValueError, OverflowError):
        return None
    conflict = (ctypes.c_uint64 * n)()
    repeat = (ctypes.c_uint64 * n)()
    multi = (ctypes.c_uint64 * n)()
    if lib.episteme_label_shift_scan(token_arr, label_arr, n, n_tokens, n_labels,
                                     conflict, repeat, multi) != 0:
        return None
    return list(conflict), list(repeat), list(multi)


def reversal_scan(model_exact, model_norm, source_exact, source_norm, truth):
    """Run the W66 rank-reversal scan; returns (precision, recall, f1) flag lists or None."""
    lib = _load()
    if lib is None:
        return None
    try:
        n = len(truth)
        if n == 0 or any(len(seq) != n for seq in (model_exact, model_norm, source_exact, source_norm)):
            return None
        arrays = [bytes(1 if value else 0 for value in seq)
                  for seq in (model_exact, model_norm, source_exact, source_norm, truth)]
    except (TypeError, ValueError):
        return None
    buffers = [(ctypes.c_uint8 * n).from_buffer_copy(data) for data in arrays]
    out_precision = (ctypes.c_uint8 * n)()
    out_recall = (ctypes.c_uint8 * n)()
    out_f1 = (ctypes.c_uint8 * n)()
    if lib.episteme_reversal_scan(buffers[0], buffers[1], buffers[2], buffers[3], buffers[4], n,
                                  out_precision, out_recall, out_f1) != 0:
        return None
    return list(out_precision), list(out_recall), list(out_f1)


def reset() -> None:
    """Forget the cached library handle (used by tests)."""
    _CACHE['checked'] = False
    _CACHE['lib'] = None
