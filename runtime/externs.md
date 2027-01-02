# Lean 4.35.0 extern inventory

Compiled images scanned: Init: 653, Lean: 1227, Mathlib: 3085, Std: 494. Mathlib sources without a built image are outside this count.

554,186 distinct IR function bodies; 922 distinct named foreign symbols; 801 routines declared or defined in lean.h. FAP counts direct full-application instructions; PAP counts named closure creation sites. Counts include generated wrappers and exclude indirect invocations through a register. Header-only routines may be used by other C code without any named IR sites.

**Step C:** F means statically reachable from Lean.Elab.IO.processCommands, Lean.Elab.runFrontend. This is not a trace of Init/Prelude.lean: not every branch runs, and indirect calls, initializers and dynamic dispatch can reach unmarked functions. Actual per-file requirements remain unmeasured.

Kernel admission (lean_add_decl) must call Löb’s public kernel API. Expression and level substitution, metavariable instantiation, defeq, whnf, environment updates and ShareCommon require their Lean C++ semantics. A missing extern must report its name.

Reproduce: compile runtime/extern_inventory.lean with Lean 4.35.0 and leanc; feed batches of up to 80 trusted .ir paths on stdin, concatenate stdout, gzip it, then run `python3 runtime/extern_inventory.py edges.tsv.gz include/lean/lean.h runtime/externs.md`. Scan each image once, with its .ir.sig beside it; each batch process releases its compacted regions on exit.

## Arrays and buffers

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_array_push` | 17616 | 0 | F | IR + header |
| `lean_array_get_size` | 13725 | 0 | F | IR + header |
| `lean_mk_empty_array_with_capacity` | 8403 | 0 | F | IR + header |
| `lean_array_uget_borrowed` | 6543 | 0 | F | IR + header |
| `lean_array_uset` | 6186 | 0 | F | IR + header |
| `lean_array_size` | 5205 | 0 | F | IR + header |
| `lean_array_fget_borrowed` | 4499 | 0 | F | IR + header |
| `lean_array_fget` | 2711 | 0 | F | IR + header |
| `lean_array_fset` | 2520 | 0 | F | IR + header |
| `lean_array_uget` | 1877 | 0 | F | IR + header |
| `lean_array_get_borrowed` | 1832 | 0 | F | IR + header |
| `lean_mk_array` | 1678 | 0 | F | IR + header |
| `lean_array_to_list` | 1223 | 0 | F | IR + header |
| `lean_array_get` | 1158 | 0 | F | IR + header |
| `lean_array_fswap` | 707 | 0 | F | IR + header |
| `lean_array_mk` | 451 | 0 | F | IR + header |
| `lean_array_set` | 437 | 0 | F | IR + header |
| `lean_array_propagate_mark` | 436 | 0 | F | IR + header |
| `lean_byte_array_size` | 371 | 0 | F | IR + header |
| `lean_byte_array_fget` | 241 | 0 | F | IR + header |
| `lean_array_pop` | 134 | 0 | F | IR + header |
| `lean_byte_array_push` | 87 | 0 | F | IR + header |
| `lean_byte_array_copy_slice` | 26 | 0 | F | IR |
| `lean_byte_array_get` | 23 | 0 | F | IR + header |
| `lean_byte_array_mk` | 15 | 0 | F | IR + header |
| `lean_sarray_dec_eq` | 14 | 0 |  | IR + header |
| `lean_byte_array_data` | 12 | 0 | F | IR + header |
| `lean_byte_array_uget` | 12 | 0 | F | IR + header |
| `lean_array_mark_linear` | 11 | 0 |  | IR + header |
| `lean_mk_empty_byte_array` | 11 | 0 | F | IR + header |
| `lean_array_swap` | 8 | 0 | F | IR + header |
| `lean_sarray_size` | 8 | 0 |  | IR + header |
| `lean_byte_array_set` | 3 | 0 |  | IR + header |
| `lean_io_get_random_bytes` | 3 | 0 |  | IR |
| `lean_llvm_array_type` | 2 | 0 |  | IR |
| `lean_llvm_create_memory_buffer_with_contents_of_file` | 2 | 0 |  | IR |
| `lean_sarray_mark_linear` | 2 | 0 |  | IR + header |
| `lean_sarray_propagate_mark` | 2 | 0 |  | IR + header |
| `lean_byte_array_fset` | 1 | 0 |  | IR + header |
| `lean_byte_array_uset` | 1 | 0 |  | IR + header |
| `lean_byteslice_beq` | 1 | 0 |  | IR |
| `lean_llvm_const_array` | 1 | 0 |  | IR |
| `lean_alloc_array` | 0 | 0 |  | header |
| `lean_alloc_sarray` | 0 | 0 |  | header |
| `lean_alloc_sarray_would_overflow` | 0 | 0 |  | header |
| `lean_array_byte_size` | 0 | 0 |  | header |
| `lean_array_capacity` | 0 | 0 |  | header |
| `lean_array_cptr` | 0 | 0 |  | header |
| `lean_array_data_byte_size` | 0 | 0 |  | header |
| `lean_array_get_core` | 0 | 0 |  | header |
| `lean_array_get_panic` | 0 | 0 |  | header |
| `lean_array_is_marked_linear` | 0 | 0 |  | header |
| `lean_array_mark_linear_core` | 0 | 0 |  | header |
| `lean_array_set_core` | 0 | 0 |  | header |
| `lean_array_set_panic` | 0 | 0 |  | header |
| `lean_array_set_size` | 0 | 0 |  | header |
| `lean_array_sz` | 0 | 0 |  | header |
| `lean_array_uswap` | 0 | 0 |  | header |
| `lean_copy_expand_array` | 0 | 0 |  | header |
| `lean_copy_expand_array_nonlinear` | 0 | 0 |  | header |
| `lean_copy_sarray` | 0 | 0 |  | header |
| `lean_copy_sarray_nonlinear` | 0 | 0 |  | header |
| `lean_ensure_exclusive_array` | 0 | 0 |  | header |
| `lean_is_array` | 0 | 0 |  | header |
| `lean_is_sarray` | 0 | 0 |  | header |
| `lean_mk_empty_array` | 0 | 0 |  | header |
| `lean_sarray_byte_size` | 0 | 0 |  | header |
| `lean_sarray_capacity` | 0 | 0 |  | header |
| `lean_sarray_cptr` | 0 | 0 |  | header |
| `lean_sarray_data_byte_size` | 0 | 0 |  | header |
| `lean_sarray_elem_size` | 0 | 0 |  | header |
| `lean_sarray_ensure_exclusive` | 0 | 0 |  | header |
| `lean_sarray_eq` | 0 | 0 |  | header |
| `lean_sarray_eq_cold` | 0 | 0 |  | header |
| `lean_sarray_is_marked_linear` | 0 | 0 |  | header |
| `lean_sarray_mark_linear_core` | 0 | 0 |  | header |
| `lean_sarray_set_size` | 0 | 0 |  | header |
| `lean_to_array` | 0 | 0 |  | header |
| `lean_to_sarray` | 0 | 0 |  | header |

## Diagnostics and control

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_panic_fn_borrowed` | 904 | 0 | F | IR + header |
| `lean_dbg_trace` | 29 | 0 | F | IR + header |
| `lean_dbg_sleep` | 2 | 0 |  | IR + header |
| `lean_dbg_stack_trace` | 2 | 0 |  | IR |
| `lean_internal_get_default_max_heartbeat` | 2 | 0 |  | IR |
| `lean_internal_set_exit_on_panic` | 2 | 0 |  | IR |
| `lean_internal_set_max_heartbeat` | 2 | 0 |  | IR |
| `lean_dbg_trace_if_shared` | 1 | 0 |  | IR + header |
| `lean_idbg_client_loop` | 1 | 0 |  | IR |
| `lean_sorry` | 1 | 0 |  | IR |
| `lean_internal_panic` | 0 | 0 |  | header |
| `lean_internal_panic_out_of_memory` | 0 | 0 |  | header |
| `lean_internal_panic_overflow` | 0 | 0 |  | header |
| `lean_internal_panic_unreachable` | 0 | 0 |  | header |
| `lean_panic` | 0 | 0 |  | header |
| `lean_panic_fn` | 0 | 0 |  | header |
| `lean_set_exit_on_panic` | 0 | 0 |  | header |
| `lean_set_panic_messages` | 0 | 0 |  | header |

## Fixed-width integers and characters

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_usize_add` | 7106 | 0 | F | IR + header |
| `lean_usize_of_nat` | 6781 | 0 | F | IR + header |
| `lean_usize_dec_lt` | 4649 | 0 | F | IR + header |
| `lean_usize_dec_eq` | 4259 | 0 | F | IR + header |
| `lean_uint64_shift_right` | 3228 | 0 | F | IR + header |
| `lean_uint64_xor` | 3167 | 0 | F | IR + header |
| `lean_uint64_to_usize` | 2676 | 0 | F | IR + header |
| `lean_usize_land` | 2417 | 0 | F | IR + header |
| `lean_usize_sub` | 2209 | 0 | F | IR + header |
| `lean_usize_shift_right` | 1394 | 0 | F | IR + header |
| `lean_uint32_dec_eq` | 1339 | 0 | F | IR + header |
| `lean_uint32_dec_le` | 855 | 0 | F | IR + header |
| `lean_uint8_dec_eq` | 667 | 0 | F | IR + header |
| `lean_uint64_of_nat` | 381 | 0 | F | IR + header |
| `lean_uint8_dec_le` | 345 | 0 | F | IR + header |
| `lean_usize_mul` | 337 | 0 | F | IR + header |
| `lean_usize_dec_le` | 335 | 0 | F | IR + header |
| `lean_usize_to_uint64` | 287 | 0 |  | IR + header |
| `lean_uint8_land` | 224 | 0 | F | IR + header |
| `lean_uint32_to_nat` | 195 | 0 | F | IR + header |
| `lean_uint32_to_uint8` | 195 | 0 | F | IR + header |
| `lean_uint16_dec_eq` | 163 | 0 | F | IR + header |
| `lean_uint8_to_uint32` | 162 | 0 | F | IR + header |
| `lean_uint8_to_nat` | 145 | 0 | F | IR + header |
| `lean_uint64_dec_eq` | 133 | 0 | F | IR + header |
| `lean_uint16_to_nat` | 117 | 0 | F | IR + header |
| `lean_int16_to_int` | 110 | 0 |  | IR + header |
| `lean_int32_to_int` | 108 | 0 |  | IR + header |
| `lean_int8_to_int` | 108 | 0 |  | IR + header |
| `lean_usize_shift_left` | 86 | 0 | F | IR + header |
| `lean_uint32_add` | 77 | 0 | F | IR + header |
| `lean_uint32_shift_left` | 72 | 0 | F | IR + header |
| `lean_uint32_lor` | 71 | 0 | F | IR + header |
| `lean_int16_dec_le` | 64 | 0 |  | IR + header |
| `lean_uint32_dec_lt` | 55 | 0 | F | IR + header |
| `lean_int64_dec_le` | 53 | 0 | F | IR + header |
| `lean_int32_dec_le` | 51 | 0 |  | IR + header |
| `lean_int8_dec_le` | 51 | 0 |  | IR + header |
| `lean_uint64_shift_left` | 43 | 0 | F | IR + header |
| `lean_int32_of_nat` | 42 | 0 |  | IR + header |
| `lean_uint8_sub` | 42 | 0 | F | IR + header |
| `lean_uint64_dec_lt` | 40 | 0 | F | IR + header |
| `lean_uint64_lor` | 39 | 0 | F | IR + header |
| `lean_uint32_of_nat` | 35 | 0 | F | IR + header |
| `lean_uint16_dec_le` | 34 | 0 | F | IR + header |
| `lean_uint16_dec_lt` | 33 | 0 | F | IR + header |
| `lean_uint8_of_nat` | 27 | 0 |  | IR + header |
| `lean_int16_of_nat` | 25 | 0 |  | IR + header |
| `lean_uint64_to_uint32` | 25 | 0 | F | IR + header |
| `lean_int64_of_nat` | 23 | 0 | F | IR + header |
| `lean_isize_to_int` | 22 | 0 |  | IR + header |
| `lean_int8_of_nat` | 20 | 0 |  | IR + header |
| `lean_uint32_to_uint64` | 20 | 0 | F | IR + header |
| `lean_uint64_to_uint8` | 20 | 0 | F | IR + header |
| `lean_uint8_add` | 20 | 0 | F | IR + header |
| `lean_uint8_to_uint64` | 20 | 0 | F | IR + header |
| `lean_uint8_dec_lt` | 19 | 0 | F | IR + header |
| `lean_bool_to_uint64` | 18 | 0 | F | IR + header |
| `lean_int16_add` | 16 | 0 |  | IR + header |
| `lean_int16_dec_eq` | 16 | 0 |  | IR + header |
| `lean_uint16_of_nat` | 16 | 0 | F | IR + header |
| `lean_isize_of_int` | 15 | 0 |  | IR + header |
| `lean_uint32_sub` | 15 | 0 | F | IR + header |
| `lean_int32_dec_eq` | 13 | 0 |  | IR + header |
| `lean_int64_dec_eq` | 13 | 0 |  | IR + header |
| `lean_int8_dec_eq` | 13 | 0 |  | IR + header |
| `lean_uint32_shift_right` | 13 | 0 | F | IR + header |
| `lean_uint8_lor` | 13 | 0 |  | IR + header |
| `lean_uint8_shift_left` | 13 | 0 |  | IR + header |
| `lean_int16_of_int` | 11 | 0 |  | IR + header |
| `lean_int32_of_int` | 11 | 0 |  | IR + header |
| `lean_int64_of_int` | 11 | 0 |  | IR + header |
| `lean_int8_of_int` | 11 | 0 |  | IR + header |
| `lean_uint64_land` | 11 | 0 | F | IR + header |
| `lean_usize_mod` | 11 | 0 |  | IR + header |
| `lean_int64_neg` | 9 | 0 | F | IR + header |
| `lean_isize_of_nat` | 9 | 0 |  | IR + header |
| `lean_uint16_shift_left` | 9 | 0 | F | IR + header |
| `lean_uint64_add` | 9 | 0 | F | IR + header |
| `lean_uint64_dec_le` | 9 | 0 |  | IR + header |
| `lean_int16_neg` | 8 | 0 |  | IR + header |
| `lean_uint16_lor` | 8 | 0 | F | IR + header |
| `lean_bool_to_uint8` | 7 | 0 |  | IR + header |
| `lean_int16_mul` | 7 | 0 |  | IR + header |
| `lean_int32_mul` | 7 | 0 |  | IR + header |
| `lean_int32_neg` | 7 | 0 |  | IR + header |
| `lean_int64_mul` | 7 | 0 |  | IR + header |
| `lean_int8_mul` | 7 | 0 |  | IR + header |
| `lean_int8_neg` | 7 | 0 |  | IR + header |
| `lean_uint16_mul` | 7 | 0 |  | IR + header |
| `lean_uint32_mul` | 7 | 0 |  | IR + header |
| `lean_uint64_mul` | 7 | 0 |  | IR + header |
| `lean_uint64_sub` | 7 | 0 |  | IR + header |
| `lean_uint64_to_float` | 7 | 0 | F | IR + header |
| `lean_uint8_mul` | 7 | 0 |  | IR + header |
| `lean_int16_sub` | 6 | 0 |  | IR + header |
| `lean_isize_dec_le` | 6 | 0 |  | IR + header |
| `lean_uint32_land` | 6 | 0 | F | IR + header |
| `lean_uint8_shift_right` | 6 | 0 | F | IR + header |
| `lean_bool_to_int8` | 5 | 0 |  | IR + header |
| `lean_int16_dec_lt` | 5 | 0 |  | IR + header |
| `lean_int32_add` | 5 | 0 |  | IR + header |
| `lean_int32_dec_lt` | 5 | 0 |  | IR + header |
| `lean_int64_add` | 5 | 0 |  | IR + header |
| `lean_int64_dec_lt` | 5 | 0 |  | IR + header |
| `lean_int8_add` | 5 | 0 |  | IR + header |
| `lean_int8_dec_lt` | 5 | 0 |  | IR + header |
| `lean_uint16_add` | 5 | 0 |  | IR + header |
| `lean_uint16_to_uint32` | 5 | 0 | F | IR + header |
| `lean_uint64_mod` | 5 | 0 |  | IR + header |
| `lean_uint8_mod` | 5 | 0 |  | IR + header |
| `lean_float_to_uint64` | 4 | 0 |  | IR + header |
| `lean_int16_div` | 4 | 0 |  | IR + header |
| `lean_int16_mod` | 4 | 0 |  | IR + header |
| `lean_int32_div` | 4 | 0 |  | IR + header |
| `lean_int32_mod` | 4 | 0 |  | IR + header |
| `lean_int32_sub` | 4 | 0 |  | IR + header |
| `lean_int64_div` | 4 | 0 |  | IR + header |
| `lean_int64_mod` | 4 | 0 |  | IR + header |
| `lean_int64_sub` | 4 | 0 |  | IR + header |
| `lean_int8_div` | 4 | 0 |  | IR + header |
| `lean_int8_mod` | 4 | 0 |  | IR + header |
| `lean_int8_sub` | 4 | 0 |  | IR + header |
| `lean_isize_dec_eq` | 4 | 0 |  | IR + header |
| `lean_isize_mul` | 4 | 0 |  | IR + header |
| `lean_uint16_div` | 4 | 0 |  | IR + header |
| `lean_uint16_mod` | 4 | 0 |  | IR + header |
| `lean_uint16_shift_right` | 4 | 0 |  | IR + header |
| `lean_uint16_sub` | 4 | 0 |  | IR + header |
| `lean_uint32_div` | 4 | 0 |  | IR + header |
| `lean_uint32_mod` | 4 | 0 |  | IR + header |
| `lean_uint32_to_uint16` | 4 | 0 | F | IR + header |
| `lean_uint64_div` | 4 | 0 |  | IR + header |
| `lean_uint64_to_float32` | 4 | 0 |  | IR + header |
| `lean_uint8_complement` | 4 | 0 |  | IR + header |
| `lean_uint8_div` | 4 | 0 |  | IR + header |
| `lean_int16_complement` | 3 | 0 |  | IR + header |
| `lean_int16_land` | 3 | 0 |  | IR + header |
| `lean_int16_lor` | 3 | 0 |  | IR + header |
| `lean_int16_shift_left` | 3 | 0 |  | IR + header |
| `lean_int16_shift_right` | 3 | 0 |  | IR + header |
| `lean_int16_xor` | 3 | 0 |  | IR + header |
| `lean_int32_complement` | 3 | 0 |  | IR + header |
| `lean_int32_land` | 3 | 0 |  | IR + header |
| `lean_int32_lor` | 3 | 0 |  | IR + header |
| `lean_int32_shift_left` | 3 | 0 |  | IR + header |
| `lean_int32_shift_right` | 3 | 0 |  | IR + header |
| `lean_int32_xor` | 3 | 0 |  | IR + header |
| `lean_int64_complement` | 3 | 0 |  | IR + header |
| `lean_int64_land` | 3 | 0 |  | IR + header |
| `lean_int64_lor` | 3 | 0 |  | IR + header |
| `lean_int64_shift_left` | 3 | 0 |  | IR + header |
| `lean_int64_shift_right` | 3 | 0 |  | IR + header |
| `lean_int64_xor` | 3 | 0 |  | IR + header |
| `lean_int8_complement` | 3 | 0 |  | IR + header |
| `lean_int8_land` | 3 | 0 |  | IR + header |
| `lean_int8_lor` | 3 | 0 |  | IR + header |
| `lean_int8_shift_left` | 3 | 0 |  | IR + header |
| `lean_int8_shift_right` | 3 | 0 |  | IR + header |
| `lean_int8_xor` | 3 | 0 |  | IR + header |
| `lean_uint16_complement` | 3 | 0 |  | IR + header |
| `lean_uint16_land` | 3 | 0 |  | IR + header |
| `lean_uint16_neg` | 3 | 0 |  | IR + header |
| `lean_uint16_to_uint8` | 3 | 0 |  | IR + header |
| `lean_uint16_xor` | 3 | 0 |  | IR + header |
| `lean_uint32_complement` | 3 | 0 |  | IR + header |
| `lean_uint32_neg` | 3 | 0 |  | IR + header |
| `lean_uint32_xor` | 3 | 0 |  | IR + header |
| `lean_uint64_complement` | 3 | 0 |  | IR + header |
| `lean_uint64_neg` | 3 | 0 |  | IR + header |
| `lean_uint8_neg` | 3 | 0 |  | IR + header |
| `lean_uint8_xor` | 3 | 0 |  | IR + header |
| `lean_get_usize_size` | 2 | 0 |  | IR + header |
| `lean_isize_add` | 2 | 0 |  | IR + header |
| `lean_isize_dec_lt` | 2 | 0 |  | IR + header |
| `lean_uint16_to_uint64` | 2 | 0 |  | IR + header |
| `lean_uint32_log2` | 2 | 0 |  | IR + header |
| `lean_uint64_log2` | 2 | 0 |  | IR + header |
| `lean_uint64_to_uint16` | 2 | 0 |  | IR + header |
| `lean_bool_to_int16` | 1 | 0 |  | IR + header |
| `lean_bool_to_int32` | 1 | 0 |  | IR + header |
| `lean_bool_to_int64` | 1 | 0 |  | IR + header |
| `lean_bool_to_uint16` | 1 | 0 |  | IR + header |
| `lean_bool_to_uint32` | 1 | 0 |  | IR + header |
| `lean_float32_to_int16` | 1 | 0 |  | IR + header |
| `lean_float32_to_int32` | 1 | 0 |  | IR + header |
| `lean_float32_to_int64` | 1 | 0 |  | IR + header |
| `lean_float32_to_int8` | 1 | 0 |  | IR + header |
| `lean_float32_to_uint16` | 1 | 0 |  | IR + header |
| `lean_float32_to_uint32` | 1 | 0 |  | IR + header |
| `lean_float32_to_uint64` | 1 | 0 |  | IR + header |
| `lean_float32_to_uint8` | 1 | 0 |  | IR + header |
| `lean_float_to_int16` | 1 | 0 |  | IR + header |
| `lean_float_to_int32` | 1 | 0 |  | IR + header |
| `lean_float_to_int64` | 1 | 0 |  | IR + header |
| `lean_float_to_int8` | 1 | 0 |  | IR + header |
| `lean_float_to_uint16` | 1 | 0 |  | IR + header |
| `lean_float_to_uint32` | 1 | 0 |  | IR + header |
| `lean_float_to_uint8` | 1 | 0 |  | IR + header |
| `lean_int16_abs` | 1 | 0 |  | IR + header |
| `lean_int16_to_float` | 1 | 0 |  | IR + header |
| `lean_int16_to_float32` | 1 | 0 |  | IR + header |
| `lean_int16_to_int32` | 1 | 0 |  | IR + header |
| `lean_int16_to_int64` | 1 | 0 |  | IR + header |
| `lean_int16_to_int8` | 1 | 0 |  | IR + header |
| `lean_int16_to_isize` | 1 | 0 |  | IR + header |
| `lean_int32_abs` | 1 | 0 |  | IR + header |
| `lean_int32_to_float` | 1 | 0 |  | IR + header |
| `lean_int32_to_float32` | 1 | 0 |  | IR + header |
| `lean_int32_to_int16` | 1 | 0 |  | IR + header |
| `lean_int32_to_int64` | 1 | 0 |  | IR + header |
| `lean_int32_to_int8` | 1 | 0 |  | IR + header |
| `lean_int32_to_isize` | 1 | 0 |  | IR + header |
| `lean_int64_abs` | 1 | 0 |  | IR + header |
| `lean_int64_to_float` | 1 | 0 |  | IR + header |
| `lean_int64_to_float32` | 1 | 0 |  | IR + header |
| `lean_int64_to_int16` | 1 | 0 |  | IR + header |
| `lean_int64_to_int32` | 1 | 0 |  | IR + header |
| `lean_int64_to_int8` | 1 | 0 |  | IR + header |
| `lean_int64_to_isize` | 1 | 0 |  | IR + header |
| `lean_int8_abs` | 1 | 0 |  | IR + header |
| `lean_int8_to_float` | 1 | 0 |  | IR + header |
| `lean_int8_to_float32` | 1 | 0 |  | IR + header |
| `lean_int8_to_int16` | 1 | 0 |  | IR + header |
| `lean_int8_to_int32` | 1 | 0 |  | IR + header |
| `lean_int8_to_int64` | 1 | 0 |  | IR + header |
| `lean_int8_to_isize` | 1 | 0 |  | IR + header |
| `lean_isize_abs` | 1 | 0 |  | IR + header |
| `lean_isize_complement` | 1 | 0 |  | IR + header |
| `lean_isize_div` | 1 | 0 |  | IR + header |
| `lean_isize_land` | 1 | 0 |  | IR + header |
| `lean_isize_lor` | 1 | 0 |  | IR + header |
| `lean_isize_mod` | 1 | 0 |  | IR + header |
| `lean_isize_neg` | 1 | 0 |  | IR + header |
| `lean_isize_shift_left` | 1 | 0 |  | IR + header |
| `lean_isize_shift_right` | 1 | 0 |  | IR + header |
| `lean_isize_sub` | 1 | 0 |  | IR + header |
| `lean_isize_to_float` | 1 | 0 |  | IR + header |
| `lean_isize_to_float32` | 1 | 0 |  | IR + header |
| `lean_isize_to_int16` | 1 | 0 |  | IR + header |
| `lean_isize_to_int32` | 1 | 0 |  | IR + header |
| `lean_isize_to_int64` | 1 | 0 |  | IR + header |
| `lean_isize_to_int8` | 1 | 0 |  | IR + header |
| `lean_isize_xor` | 1 | 0 |  | IR + header |
| `lean_uint16_log2` | 1 | 0 |  | IR + header |
| `lean_uint16_to_float` | 1 | 0 |  | IR + header |
| `lean_uint16_to_float32` | 1 | 0 |  | IR + header |
| `lean_uint16_to_usize` | 1 | 0 |  | IR + header |
| `lean_uint32_to_float` | 1 | 0 |  | IR + header |
| `lean_uint32_to_float32` | 1 | 0 |  | IR + header |
| `lean_uint32_to_usize` | 1 | 0 |  | IR + header |
| `lean_uint8_log2` | 1 | 0 |  | IR + header |
| `lean_uint8_to_float` | 1 | 0 |  | IR + header |
| `lean_uint8_to_float32` | 1 | 0 |  | IR + header |
| `lean_uint8_to_uint16` | 1 | 0 |  | IR + header |
| `lean_uint8_to_usize` | 1 | 0 |  | IR + header |
| `lean_usize_complement` | 1 | 0 |  | IR + header |
| `lean_usize_div` | 1 | 0 |  | IR + header |
| `lean_usize_log2` | 1 | 0 |  | IR + header |
| `lean_usize_lor` | 1 | 0 |  | IR + header |
| `lean_usize_neg` | 1 | 0 |  | IR + header |
| `lean_usize_to_float` | 1 | 0 |  | IR + header |
| `lean_usize_to_float32` | 1 | 0 |  | IR + header |
| `lean_usize_to_uint16` | 1 | 0 |  | IR + header |
| `lean_usize_to_uint32` | 1 | 0 |  | IR + header |
| `lean_usize_to_uint8` | 1 | 0 |  | IR + header |
| `lean_usize_xor` | 1 | 0 |  | IR + header |
| `lean_box_uint32` | 0 | 0 |  | header |
| `lean_box_uint64` | 0 | 0 |  | header |
| `lean_char_default_value` | 0 | 0 |  | header |
| `lean_ctor_get_uint16` | 0 | 0 |  | header |
| `lean_ctor_get_uint32` | 0 | 0 |  | header |
| `lean_ctor_get_uint64` | 0 | 0 |  | header |
| `lean_ctor_get_uint8` | 0 | 0 |  | header |
| `lean_ctor_set_uint16` | 0 | 0 |  | header |
| `lean_ctor_set_uint32` | 0 | 0 |  | header |
| `lean_ctor_set_uint64` | 0 | 0 |  | header |
| `lean_ctor_set_uint8` | 0 | 0 |  | header |
| `lean_int64_to_int` | 0 | 0 |  | header |
| `lean_scalar_to_int64` | 0 | 0 |  | header |
| `lean_uint16_once` | 0 | 0 |  | header |
| `lean_uint16_once_cold` | 0 | 0 |  | header |
| `lean_uint32_once` | 0 | 0 |  | header |
| `lean_uint32_once_cold` | 0 | 0 |  | header |
| `lean_uint64_once` | 0 | 0 |  | header |
| `lean_uint64_once_cold` | 0 | 0 |  | header |
| `lean_uint8_once` | 0 | 0 |  | header |
| `lean_uint8_once_cold` | 0 | 0 |  | header |
| `lean_unbox_uint32` | 0 | 0 |  | header |
| `lean_unbox_uint64` | 0 | 0 |  | header |
| `lean_usize_add_checked` | 0 | 0 |  | header |
| `lean_usize_add_would_overflow` | 0 | 0 |  | header |
| `lean_usize_mul_checked` | 0 | 0 |  | header |
| `lean_usize_mul_would_overflow` | 0 | 0 |  | header |
| `lean_usize_once` | 0 | 0 |  | header |
| `lean_usize_once_cold` | 0 | 0 |  | header |

## Floating point

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_float_div` | 640 | 0 | F | IR + header |
| `lean_float_decLt` | 173 | 0 | F | IR + header |
| `lean_float_sub` | 160 | 0 | F | IR + header |
| `lean_float_mul` | 30 | 0 | F | IR + header |
| `lean_float_of_bits` | 28 | 0 | F | IR + header |
| `lean_float_decLe` | 21 | 0 |  | IR + header |
| `lean_float_add` | 17 | 0 |  | IR + header |
| `lean_float32_of_bits` | 16 | 0 |  | IR + header |
| `lean_float_to_string` | 15 | 0 | F | IR + header |
| `lean_float_beq` | 12 | 0 | F | IR + header |
| `lean_float_array_size` | 9 | 0 |  | IR + header |
| `lean_float_negate` | 7 | 0 | F | IR + header |
| `lean_float_array_fget` | 6 | 0 |  | IR + header |
| `lean_float32_to_bits` | 5 | 0 |  | IR + header |
| `lean_float_to_bits` | 5 | 0 |  | IR + header |
| `lean_llvm_double_type_in_context` | 5 | 0 |  | IR |
| `lean_llvm_float_type_in_context` | 5 | 0 |  | IR |
| `lean_float32_decLe` | 4 | 0 |  | IR + header |
| `lean_float_array_uget` | 4 | 0 |  | IR + header |
| `lean_float32_decLt` | 3 | 0 |  | IR + header |
| `lean_float32_negate` | 3 | 0 |  | IR + header |
| `lean_float32_to_string` | 3 | 0 |  | IR + header |
| `lean_float_array_data` | 3 | 0 |  | IR + header |
| `lean_float32_div` | 2 | 0 |  | IR + header |
| `lean_float32_mul` | 2 | 0 |  | IR + header |
| `lean_float_array_push` | 2 | 0 |  | IR + header |
| `lean_float_isinf` | 2 | 0 | F | IR + header |
| `lean_float_isnan` | 2 | 0 | F | IR + header |
| `lean_mk_empty_float_array` | 2 | 0 |  | IR + header |
| `lean_float32_add` | 1 | 0 |  | IR + header |
| `lean_float32_beq` | 1 | 0 |  | IR + header |
| `lean_float32_frexp` | 1 | 0 |  | IR + header |
| `lean_float32_isfinite` | 1 | 0 |  | IR + header |
| `lean_float32_isinf` | 1 | 0 |  | IR + header |
| `lean_float32_isnan` | 1 | 0 |  | IR + header |
| `lean_float32_scaleb` | 1 | 0 |  | IR + header |
| `lean_float32_sub` | 1 | 0 |  | IR + header |
| `lean_float32_to_float` | 1 | 0 |  | IR + header |
| `lean_float32_to_isize` | 1 | 0 |  | IR + header |
| `lean_float32_to_usize` | 1 | 0 |  | IR + header |
| `lean_float_array_fset` | 1 | 0 |  | IR + header |
| `lean_float_array_get` | 1 | 0 |  | IR + header |
| `lean_float_array_mk` | 1 | 0 |  | IR + header |
| `lean_float_array_set` | 1 | 0 |  | IR + header |
| `lean_float_array_uset` | 1 | 0 |  | IR + header |
| `lean_float_frexp` | 1 | 0 |  | IR + header |
| `lean_float_isfinite` | 1 | 0 |  | IR + header |
| `lean_float_scaleb` | 1 | 0 |  | IR + header |
| `lean_float_to_float32` | 1 | 0 |  | IR + header |
| `lean_float_to_isize` | 1 | 0 |  | IR + header |
| `lean_float_to_usize` | 1 | 0 |  | IR + header |
| `lean_box_float` | 0 | 0 |  | header |
| `lean_box_float32` | 0 | 0 |  | header |
| `lean_ctor_get_float` | 0 | 0 |  | header |
| `lean_ctor_get_float32` | 0 | 0 |  | header |
| `lean_ctor_set_float` | 0 | 0 |  | header |
| `lean_ctor_set_float32` | 0 | 0 |  | header |
| `lean_float32_once` | 0 | 0 |  | header |
| `lean_float32_once_cold` | 0 | 0 |  | header |
| `lean_float_array_cptr` | 0 | 0 |  | header |
| `lean_float_once` | 0 | 0 |  | header |
| `lean_float_once_cold` | 0 | 0 |  | header |
| `lean_unbox_float` | 0 | 0 |  | header |
| `lean_unbox_float32` | 0 | 0 |  | header |

## IO and platform

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_io_get_num_heartbeats` | 521 | 0 | F | IR |
| `lean_io_mono_nanos_now` | 468 | 0 | F | IR |
| `lean_io_promise_resolve` | 144 | 0 | F | IR |
| `lean_io_as_task` | 111 | 0 | F | IR |
| `lean_io_promise_new` | 95 | 0 | F | IR |
| `lean_io_promise_result_opt` | 88 | 0 | F | IR |
| `lean_io_bind_task` | 42 | 0 | F | IR |
| `lean_io_basemutex_unlock` | 40 | 0 | F | IR |
| `lean_io_map_task` | 37 | 0 | F | IR |
| `lean_io_basemutex_lock` | 33 | 0 | F | IR |
| `lean_io_get_task_state` | 29 | 0 | F | IR |
| `lean_io_wait` | 28 | 0 |  | IR |
| `lean_io_mono_ms_now` | 19 | 0 |  | IR |
| `lean_io_getenv` | 15 | 0 | F | IR |
| `lean_grind_process_new_facts` | 13 | 0 |  | IR |
| `lean_io_force_exit` | 10 | 0 |  | IR |
| `lean_io_realpath` | 10 | 0 | F | IR |
| `lean_io_prim_handle_mk` | 9 | 0 | F | IR |
| `lean_io_process_child_wait` | 9 | 0 | F | IR |
| `lean_io_process_spawn` | 9 | 0 | F | IR |
| `lean_runtime_mark_persistent` | 9 | 0 | F | IR |
| `lean_io_prim_handle_flush` | 8 | 0 |  | IR |
| `lean_io_prim_handle_put_str` | 8 | 0 | F | IR |
| `lean_io_remove_file` | 6 | 0 |  | IR |
| `lean_io_set_heartbeats` | 6 | 0 |  | IR |
| `lean_io_cancel` | 5 | 0 |  | IR |
| `lean_io_metadata` | 5 | 0 | F | IR |
| `lean_io_app_path` | 4 | 0 |  | IR |
| `lean_io_check_canceled` | 4 | 0 |  | IR |
| `lean_io_create_tempfile` | 4 | 0 |  | IR |
| `lean_io_exit` | 4 | 0 | F | IR |
| `lean_io_process_child_kill` | 4 | 0 |  | IR |
| `lean_io_read_dir` | 4 | 0 |  | IR |
| `lean_io_wait_any` | 4 | 0 |  | IR |
| `lean_io_get_tid` | 3 | 0 | F | IR |
| `lean_io_initializing` | 3 | 0 | F | IR |
| `lean_io_prim_handle_get_line` | 3 | 0 |  | IR |
| `lean_io_prim_handle_read` | 3 | 0 | F | IR |
| `lean_io_prim_handle_write` | 3 | 0 |  | IR |
| `lean_io_process_child_take_stdin` | 3 | 0 |  | IR |
| `lean_runtime_forget` | 3 | 0 | F | IR |
| `lean_io_basemutex_new` | 2 | 0 | F | IR |
| `lean_io_baserecmutex_new` | 2 | 0 |  | IR |
| `lean_io_basesharedmutex_new` | 2 | 0 |  | IR |
| `lean_io_condvar_new` | 2 | 0 |  | IR |
| `lean_io_condvar_notify_all` | 2 | 0 |  | IR |
| `lean_io_condvar_wait` | 2 | 0 |  | IR |
| `lean_io_create_dir` | 2 | 0 |  | IR |
| `lean_io_current_dir` | 2 | 0 |  | IR |
| `lean_io_process_child_try_wait` | 2 | 0 |  | IR |
| `lean_io_remove_dir` | 2 | 0 |  | IR |
| `lean_io_rename` | 2 | 0 |  | IR |
| `lean_io_symlink_metadata` | 2 | 0 |  | IR |
| `lean_system_platform_emscripten` | 2 | 0 |  | IR |
| `lean_system_platform_linux` | 2 | 0 |  | IR |
| `lean_system_platform_nbits` | 2 | 0 | F | IR |
| `lean_system_platform_osx` | 2 | 0 | F | IR |
| `lean_system_platform_target` | 2 | 0 |  | IR + header |
| `lean_system_platform_windows` | 2 | 0 | F | IR |
| `lean_uv_get_process_title` | 2 | 0 |  | IR |
| `lean_uv_set_process_title` | 2 | 0 |  | IR |
| `lean_io_allocprof` | 1 | 0 |  | IR |
| `lean_io_basemutex_try_lock` | 1 | 0 |  | IR |
| `lean_io_baserecmutex_lock` | 1 | 0 |  | IR |
| `lean_io_baserecmutex_try_lock` | 1 | 0 |  | IR |
| `lean_io_baserecmutex_unlock` | 1 | 0 |  | IR |
| `lean_io_basesharedmutex_read` | 1 | 0 |  | IR |
| `lean_io_basesharedmutex_try_read` | 1 | 0 |  | IR |
| `lean_io_basesharedmutex_try_write` | 1 | 0 |  | IR |
| `lean_io_basesharedmutex_unlock_read` | 1 | 0 |  | IR |
| `lean_io_basesharedmutex_unlock_write` | 1 | 0 |  | IR |
| `lean_io_basesharedmutex_write` | 1 | 0 |  | IR |
| `lean_io_condvar_notify_one` | 1 | 0 |  | IR |
| `lean_io_create_tempdir` | 1 | 0 |  | IR |
| `lean_io_hard_link` | 1 | 0 |  | IR |
| `lean_io_prim_handle_is_tty` | 1 | 0 |  | IR |
| `lean_io_prim_handle_lock` | 1 | 0 |  | IR |
| `lean_io_prim_handle_rewind` | 1 | 0 |  | IR |
| `lean_io_prim_handle_truncate` | 1 | 0 |  | IR |
| `lean_io_prim_handle_try_lock` | 1 | 0 |  | IR |
| `lean_io_prim_handle_unlock` | 1 | 0 |  | IR |
| `lean_io_process_child_pid` | 1 | 0 |  | IR |
| `lean_io_process_get_current_dir` | 1 | 0 |  | IR |
| `lean_io_process_get_pid` | 1 | 0 |  | IR |
| `lean_io_process_set_current_dir` | 1 | 0 |  | IR |
| `lean_io_timeit` | 1 | 0 |  | IR |
| `lean_runtime_hold` | 1 | 0 |  | IR + header |
| `lean_runtime_mark_multi_threaded` | 1 | 0 |  | IR |
| `lean_uv_random` | 1 | 0 |  | IR |
| `lean_decode_io_error` | 0 | 0 |  | header |
| `lean_io_cancel_core` | 0 | 0 |  | header |
| `lean_io_check_canceled_core` | 0 | 0 |  | header |
| `lean_io_get_task_state_core` | 0 | 0 |  | header |
| `lean_io_mark_end_initialization` | 0 | 0 |  | header |
| `lean_io_mk_world` | 0 | 0 |  | header |
| `lean_io_result_get_error` | 0 | 0 |  | header |
| `lean_io_result_get_value` | 0 | 0 |  | header |
| `lean_io_result_is_error` | 0 | 0 |  | header |
| `lean_io_result_is_ok` | 0 | 0 |  | header |
| `lean_io_result_mk_error` | 0 | 0 |  | header |
| `lean_io_result_mk_ok` | 0 | 0 |  | header |
| `lean_io_result_show_error` | 0 | 0 |  | header |
| `lean_io_result_take_value` | 0 | 0 |  | header |
| `lean_io_wait_any_core` | 0 | 0 |  | header |
| `lean_mk_io_error_already_exists` | 0 | 0 |  | header |
| `lean_mk_io_error_already_exists_file` | 0 | 0 |  | header |
| `lean_mk_io_error_eof` | 0 | 0 |  | header |
| `lean_mk_io_error_hardware_fault` | 0 | 0 |  | header |
| `lean_mk_io_error_illegal_operation` | 0 | 0 |  | header |
| `lean_mk_io_error_inappropriate_type` | 0 | 0 |  | header |
| `lean_mk_io_error_inappropriate_type_file` | 0 | 0 |  | header |
| `lean_mk_io_error_interrupted` | 0 | 0 |  | header |
| `lean_mk_io_error_invalid_argument` | 0 | 0 |  | header |
| `lean_mk_io_error_invalid_argument_file` | 0 | 0 |  | header |
| `lean_mk_io_error_no_file_or_directory` | 0 | 0 |  | header |
| `lean_mk_io_error_no_such_thing` | 0 | 0 |  | header |
| `lean_mk_io_error_no_such_thing_file` | 0 | 0 |  | header |
| `lean_mk_io_error_other_error` | 0 | 0 |  | header |
| `lean_mk_io_error_permission_denied` | 0 | 0 |  | header |
| `lean_mk_io_error_permission_denied_file` | 0 | 0 |  | header |
| `lean_mk_io_error_protocol_error` | 0 | 0 |  | header |
| `lean_mk_io_error_resource_busy` | 0 | 0 |  | header |
| `lean_mk_io_error_resource_exhausted` | 0 | 0 |  | header |
| `lean_mk_io_error_resource_exhausted_file` | 0 | 0 |  | header |
| `lean_mk_io_error_resource_vanished` | 0 | 0 |  | header |
| `lean_mk_io_error_time_expired` | 0 | 0 |  | header |
| `lean_mk_io_error_unsatisfied_constraints` | 0 | 0 |  | header |
| `lean_mk_io_error_unsupported_operation` | 0 | 0 |  | header |
| `lean_mk_io_user_error` | 0 | 0 |  | header |

## Kernel, environment, expressions and sharing

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_expr_eqv` | 792 | 0 | F | IR |
| `lean_whnf` | 388 | 0 |  | IR |
| `lean_expr_instantiate_rev` | 367 | 0 |  | IR |
| `lean_expr_instantiate1` | 219 | 0 |  | IR |
| `lean_expr_abstract` | 94 | 0 |  | IR |
| `lean_level_eq` | 78 | 0 |  | IR |
| `lean_expr_dbg_to_string` | 58 | 0 | F | IR |
| `lean_expr_has_loose_bvar` | 54 | 0 |  | IR |
| `lean_find_expr` | 53 | 0 |  | IR |
| `lean_expr_abstract_range` | 50 | 0 |  | IR |
| `lean_is_expr_def_eq` | 50 | 0 |  | IR |
| `lean_expr_instantiate_rev_range` | 48 | 0 |  | IR |
| `lean_instantiate_level_mvars` | 38 | 0 |  | IR |
| `lean_expr_lower_loose_bvars` | 29 | 0 |  | IR |
| `lean_replace_expr` | 27 | 0 |  | IR |
| `lean_expr_data` | 21 | 0 | F | IR + header |
| `lean_expr_equal` | 19 | 0 |  | IR |
| `lean_expr_lt` | 18 | 0 |  | IR |
| `lean_is_level_def_eq` | 15 | 0 |  | IR |
| `lean_expr_mk_data` | 14 | 0 | F | IR |
| `lean_sharecommon_quick` | 13 | 0 |  | IR |
| `lean_instantiate_expr_mvars` | 7 | 0 | F | IR |
| `lean_level_mk_data` | 7 | 0 | F | IR |
| `lean_expr_instantiate` | 6 | 0 |  | IR |
| `lean_expr_lift_loose_bvars` | 6 | 0 |  | IR |
| `lean_expr_quick_lt` | 6 | 0 |  | IR |
| `lean_state_sharecommon` | 5 | 0 |  | IR |
| `lean_add_decl` | 4 | 0 |  | IR |
| `lean_expr_instantiate_range` | 3 | 0 |  | IR |
| `lean_add_decl_without_checking` | 2 | 0 |  | IR |
| `lean_elab_add_decl` | 2 | 0 |  | IR |
| `lean_elab_add_decl_without_checking` | 2 | 0 |  | IR |
| `lean_expr_mk_app_data` | 2 | 0 |  | IR |
| `lean_kernel_check` | 2 | 0 |  | IR |
| `lean_kernel_is_def_eq` | 2 | 0 |  | IR |
| `lean_update_env_attributes` | 2 | 0 | F | IR |
| `lean_kernel_whnf` | 1 | 0 |  | IR |
| `lean_sharecommon_eq` | 1 | 0 |  | IR |
| `lean_sharecommon_hash` | 1 | 0 |  | IR |

## Names and hashes

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_name_eq` | 2289 | 0 | F | IR + header |
| `lean_uint64_mix_hash` | 789 | 0 | F | IR + header |
| `lean_string_hash` | 161 | 0 | F | IR + header |
| `lean_byte_array_hash` | 3 | 0 |  | IR + header |
| `lean_get_githash` | 2 | 0 |  | IR |
| `lean_slice_hash` | 1 | 0 |  | IR + header |
| `lean_hashmap_mk_idx` | 0 | 0 |  | header |
| `lean_hashset_mk_idx` | 0 | 0 |  | header |
| `lean_name_hash` | 0 | 0 |  | header |
| `lean_name_hash_ptr` | 0 | 0 |  | header |

## Natural and signed integers

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_nat_add` | 12788 | 0 | F | IR + header |
| `lean_nat_dec_lt` | 11390 | 0 | F | IR + header |
| `lean_nat_dec_eq` | 8278 | 0 | F | IR + header |
| `lean_nat_sub` | 5200 | 0 | F | IR + header |
| `lean_nat_dec_le` | 4908 | 0 | F | IR + header |
| `lean_nat_to_int` | 2234 | 0 | F | IR + header |
| `lean_nat_mul` | 2053 | 0 | F | IR + header |
| `lean_usize_to_nat` | 1082 | 0 | F | IR + header |
| `lean_int_add` | 1080 | 0 | F | IR + header |
| `lean_int_neg` | 924 | 0 | F | IR + header |
| `lean_int_mul` | 719 | 0 | F | IR + header |
| `lean_nat_div` | 710 | 0 | F | IR + header |
| `lean_nat_abs` | 642 | 0 | F | IR + header |
| `lean_int_dec_eq` | 638 | 0 | F | IR + header |
| `lean_int_dec_lt` | 610 | 0 | F | IR + header |
| `lean_int_dec_le` | 459 | 0 | F | IR + header |
| `lean_nat_shiftr` | 398 | 0 | F | IR + header |
| `lean_int_sub` | 359 | 0 | F | IR + header |
| `lean_int_emod` | 309 | 0 | F | IR + header |
| `lean_nat_mod` | 264 | 0 | F | IR + header |
| `lean_uint64_to_nat` | 169 | 0 | F | IR + header |
| `lean_int_mod` | 135 | 0 | F | IR + header |
| `lean_nat_land` | 117 | 0 |  | IR + header |
| `lean_int64_to_int_sint` | 109 | 0 | F | IR + header |
| `lean_int_ediv` | 105 | 0 | F | IR + header |
| `lean_nat_pow` | 94 | 0 | F | IR + header |
| `lean_int_div` | 69 | 0 | F | IR + header |
| `lean_nat_lor` | 69 | 0 | F | IR + header |
| `lean_nat_gcd` | 34 | 0 |  | IR + header |
| `lean_nat_shiftl` | 25 | 0 | F | IR + header |
| `lean_nat_lxor` | 21 | 0 |  | IR + header |
| `lean_nat_log2` | 15 | 0 | F | IR + header |
| `lean_int_div_exact` | 13 | 0 |  | IR + header |
| `lean_nat_div_exact` | 13 | 0 |  | IR + header |
| `lean_llvm_int_type_in_context` | 12 | 0 |  | IR |
| `lean_int_neg_succ_of_nat` | 9 | 0 | F | IR + header |
| `lean_uint32_of_nat_mk` | 9 | 0 |  | IR + header |
| `lean_uint64_of_nat_mk` | 8 | 0 | F | IR + header |
| `lean_uint16_of_nat_mk` | 7 | 0 |  | IR + header |
| `lean_uint8_of_nat_mk` | 7 | 0 |  | IR + header |
| `lean_nat_powmod` | 6 | 0 |  | IR + header |
| `lean_nat_pred` | 5 | 0 |  | IR + header |
| `lean_usize_of_nat_mk` | 5 | 0 |  | IR + header |
| `lean_int_dec_nonneg` | 1 | 0 |  | IR + header |
| `lean_llvm_print_module_to_file` | 1 | 0 |  | IR |
| `lean_llvm_print_module_to_string` | 1 | 0 |  | IR |
| `lean_big_int64_to_int` | 0 | 0 |  | header |
| `lean_big_int_to_int` | 0 | 0 |  | header |
| `lean_big_int_to_nat` | 0 | 0 |  | header |
| `lean_big_size_t_to_int` | 0 | 0 |  | header |
| `lean_big_uint64_to_nat` | 0 | 0 |  | header |
| `lean_big_usize_to_nat` | 0 | 0 |  | header |
| `lean_int16_of_big_int` | 0 | 0 |  | header |
| `lean_int32_of_big_int` | 0 | 0 |  | header |
| `lean_int64_of_big_int` | 0 | 0 |  | header |
| `lean_int8_of_big_int` | 0 | 0 |  | header |
| `lean_int_big_add` | 0 | 0 |  | header |
| `lean_int_big_div` | 0 | 0 |  | header |
| `lean_int_big_div_exact` | 0 | 0 |  | header |
| `lean_int_big_ediv` | 0 | 0 |  | header |
| `lean_int_big_emod` | 0 | 0 |  | header |
| `lean_int_big_eq` | 0 | 0 |  | header |
| `lean_int_big_le` | 0 | 0 |  | header |
| `lean_int_big_lt` | 0 | 0 |  | header |
| `lean_int_big_mod` | 0 | 0 |  | header |
| `lean_int_big_mul` | 0 | 0 |  | header |
| `lean_int_big_neg` | 0 | 0 |  | header |
| `lean_int_big_nonneg` | 0 | 0 |  | header |
| `lean_int_big_sub` | 0 | 0 |  | header |
| `lean_int_eq` | 0 | 0 |  | header |
| `lean_int_le` | 0 | 0 |  | header |
| `lean_int_lt` | 0 | 0 |  | header |
| `lean_int_ne` | 0 | 0 |  | header |
| `lean_int_to_int` | 0 | 0 |  | header |
| `lean_int_to_nat` | 0 | 0 |  | header |
| `lean_is_big_object_tag` | 0 | 0 |  | header |
| `lean_isize_of_big_int` | 0 | 0 |  | header |
| `lean_nat_big_add` | 0 | 0 |  | header |
| `lean_nat_big_div` | 0 | 0 |  | header |
| `lean_nat_big_div_exact` | 0 | 0 |  | header |
| `lean_nat_big_eq` | 0 | 0 |  | header |
| `lean_nat_big_land` | 0 | 0 |  | header |
| `lean_nat_big_le` | 0 | 0 |  | header |
| `lean_nat_big_lor` | 0 | 0 |  | header |
| `lean_nat_big_lt` | 0 | 0 |  | header |
| `lean_nat_big_mod` | 0 | 0 |  | header |
| `lean_nat_big_mul` | 0 | 0 |  | header |
| `lean_nat_big_shiftr` | 0 | 0 |  | header |
| `lean_nat_big_sub` | 0 | 0 |  | header |
| `lean_nat_big_succ` | 0 | 0 |  | header |
| `lean_nat_big_xor` | 0 | 0 |  | header |
| `lean_nat_eq` | 0 | 0 |  | header |
| `lean_nat_le` | 0 | 0 |  | header |
| `lean_nat_lt` | 0 | 0 |  | header |
| `lean_nat_ne` | 0 | 0 |  | header |
| `lean_nat_overflow_mul` | 0 | 0 |  | header |
| `lean_nat_size_in_bytes` | 0 | 0 |  | header |
| `lean_nat_succ` | 0 | 0 |  | header |
| `lean_uint16_of_big_nat` | 0 | 0 |  | header |
| `lean_uint32_of_big_nat` | 0 | 0 |  | header |
| `lean_uint64_of_big_nat` | 0 | 0 |  | header |
| `lean_uint8_of_big_nat` | 0 | 0 |  | header |
| `lean_usize_of_big_nat` | 0 | 0 |  | header |

## Object representation and memory

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_slice_dec_lt` | 3 | 0 |  | IR + header |
| `lean_closure_max_args` | 2 | 0 |  | IR |
| `lean_compacted_region_free` | 2 | 0 |  | IR |
| `lean_get_max_ctor_fields` | 2 | 0 |  | IR + header |
| `lean_get_max_ctor_scalars_size` | 2 | 0 |  | IR + header |
| `lean_get_max_ctor_tag` | 2 | 0 |  | IR + header |
| `lean_llvm_build_alloca` | 2 | 0 |  | IR |
| `lean_uv_get_free_memory` | 2 | 0 |  | IR |
| `lean_is_exclusive_obj` | 1 | 0 |  | IR + header |
| `lean_is_scalar` | 1 | 0 |  | IR + header |
| `lean_alloc_closure` | 0 | 0 |  | header |
| `lean_alloc_ctor` | 0 | 0 |  | header |
| `lean_alloc_ctor_memory` | 0 | 0 |  | header |
| `lean_alloc_external` | 0 | 0 |  | header |
| `lean_alloc_object` | 0 | 0 |  | header |
| `lean_alloc_small_object` | 0 | 0 |  | header |
| `lean_alloc_small_object_core` | 0 | 0 |  | header |
| `lean_apply_1` | 0 | 0 |  | header |
| `lean_apply_10` | 0 | 0 |  | header |
| `lean_apply_11` | 0 | 0 |  | header |
| `lean_apply_12` | 0 | 0 |  | header |
| `lean_apply_13` | 0 | 0 |  | header |
| `lean_apply_14` | 0 | 0 |  | header |
| `lean_apply_15` | 0 | 0 |  | header |
| `lean_apply_16` | 0 | 0 |  | header |
| `lean_apply_2` | 0 | 0 |  | header |
| `lean_apply_3` | 0 | 0 |  | header |
| `lean_apply_4` | 0 | 0 |  | header |
| `lean_apply_5` | 0 | 0 |  | header |
| `lean_apply_6` | 0 | 0 |  | header |
| `lean_apply_7` | 0 | 0 |  | header |
| `lean_apply_8` | 0 | 0 |  | header |
| `lean_apply_9` | 0 | 0 |  | header |
| `lean_apply_m` | 0 | 0 |  | header |
| `lean_apply_n` | 0 | 0 |  | header |
| `lean_box` | 0 | 0 |  | header |
| `lean_box_usize` | 0 | 0 |  | header |
| `lean_closure_arg_cptr` | 0 | 0 |  | header |
| `lean_closure_arity` | 0 | 0 |  | header |
| `lean_closure_byte_size` | 0 | 0 |  | header |
| `lean_closure_data_byte_size` | 0 | 0 |  | header |
| `lean_closure_fun` | 0 | 0 |  | header |
| `lean_closure_get` | 0 | 0 |  | header |
| `lean_closure_num_fixed` | 0 | 0 |  | header |
| `lean_closure_set` | 0 | 0 |  | header |
| `lean_ctor_get` | 0 | 0 |  | header |
| `lean_ctor_get_usize` | 0 | 0 |  | header |
| `lean_ctor_num_objs` | 0 | 0 |  | header |
| `lean_ctor_obj_cptr` | 0 | 0 |  | header |
| `lean_ctor_release` | 0 | 0 |  | header |
| `lean_ctor_scalar_cptr` | 0 | 0 |  | header |
| `lean_ctor_set` | 0 | 0 |  | header |
| `lean_ctor_set_tag` | 0 | 0 |  | header |
| `lean_ctor_set_usize` | 0 | 0 |  | header |
| `lean_dec_ref` | 0 | 0 |  | header |
| `lean_free_object` | 0 | 0 |  | header |
| `lean_free_small_object` | 0 | 0 |  | header |
| `lean_get_rc_mt_addr` | 0 | 0 |  | header |
| `lean_inc_heartbeat` | 0 | 0 |  | header |
| `lean_inc_n` | 0 | 0 |  | header |
| `lean_inc_ref` | 0 | 0 |  | header |
| `lean_internal_panic_rc_overflow` | 0 | 0 |  | header |
| `lean_is_closure` | 0 | 0 |  | header |
| `lean_is_exclusive` | 0 | 0 |  | header |
| `lean_is_never_freed` | 0 | 0 |  | header |
| `lean_mark_linear_core` | 0 | 0 |  | header |
| `lean_mark_mt` | 0 | 0 |  | header |
| `lean_mark_persistent` | 0 | 0 |  | header |
| `lean_object_byte_size` | 0 | 0 |  | header |
| `lean_object_data_byte_size` | 0 | 0 |  | header |
| `lean_small_object_size` | 0 | 0 |  | header |
| `lean_to_closure` | 0 | 0 |  | header |
| `lean_unbox` | 0 | 0 |  | header |
| `lean_unbox_usize` | 0 | 0 |  | header |

## Other runtime and compiler

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_ptr_addr` | 4171 | 0 | F | IR + header |
| `lean_infer_type` | 1301 | 0 | F | IR |
| `lean_st_mk_ref` | 807 | 0 | F | IR + header |
| `lean_grind_internalize` | 67 | 0 |  | IR |
| `lean_grind_mk_eq_proof` | 64 | 0 |  | IR |
| `lean_llvm_function_type` | 57 | 0 |  | IR |
| `lean_llvm_build_call2` | 54 | 0 |  | IR |
| `lean_simp` | 50 | 0 |  | IR |
| `lean_sym_simp` | 37 | 0 |  | IR |
| `lean_sym_def_eq` | 34 | 0 |  | IR |
| `lean_uv_ntop_v4` | 34 | 0 | F | IR |
| `lean_uv_ntop_v6` | 34 | 0 | F | IR |
| `lean_llvm_build_store` | 26 | 0 |  | IR |
| `lean_llvm_position_builder_at_end` | 22 | 0 |  | IR |
| `lean_has_compile_error` | 20 | 0 |  | IR |
| `lean_llvm_void_type_in_context` | 20 | 0 |  | IR |
| `lean_compacted_region_read` | 17 | 0 | F | IR |
| `lean_get_current_time` | 17 | 0 | F | IR |
| `lean_grind_cutsat_assert_eq` | 17 | 0 |  | IR |
| `lean_llvm_build_load2` | 17 | 0 |  | IR |
| `lean_grind_cutsat_assert_le` | 16 | 0 |  | IR |
| `lean_dsimp` | 15 | 0 |  | IR |
| `lean_get_set_stderr` | 14 | 0 | F | IR |
| `lean_llvm_append_basic_block_in_context` | 14 | 0 |  | IR |
| `lean_get_set_stdin` | 13 | 0 | F | IR |
| `lean_get_set_stdout` | 13 | 0 | F | IR |
| `lean_grind_cutsat_mk_var` | 13 | 0 |  | IR |
| `lean_get_stderr` | 12 | 0 | F | IR |
| `lean_grind_preprocess` | 12 | 0 |  | IR |
| `lean_checked_assign` | 11 | 0 |  | IR |
| `lean_get_match_equations_for` | 11 | 0 |  | IR |
| `lean_get_stdout` | 11 | 0 | F | IR |
| `lean_grind_mk_heq_proof` | 11 | 0 |  | IR |
| `lean_sym_dsimp` | 11 | 0 |  | IR |
| `lean_llvm_build_br` | 10 | 0 |  | IR |
| `lean_llvm_build_ret` | 10 | 0 |  | IR |
| `lean_llvm_pointer_type` | 10 | 0 |  | IR |
| `lean_compacted_region_save` | 7 | 0 | F | IR |
| `lean_llvm_build_sext_or_trunc` | 7 | 0 |  | IR |
| `lean_synth_pending` | 7 | 0 |  | IR |
| `lean_uv_tcp_new` | 7 | 0 | F | IR |
| `lean_uv_tcp_recv` | 7 | 0 | F | IR |
| `llvm_get_param` | 7 | 0 |  | IR |
| `lean_eval_suggest_tactic` | 6 | 0 |  | IR |
| `lean_llvm_get_insert_block` | 6 | 0 |  | IR |
| `lean_uv_tcp_bind` | 6 | 0 | F | IR |
| `lean_uv_tcp_send` | 6 | 0 | F | IR |
| `lean_uv_timer_mk` | 6 | 0 | F | IR |
| `lean_uv_timer_next` | 6 | 0 | F | IR |
| `lean_find_ext_expr` | 5 | 0 |  | IR |
| `lean_get_stdin` | 5 | 0 |  | IR |
| `lean_is_reserved_name` | 5 | 0 | F | IR |
| `lean_llvm_build_cond_br` | 5 | 0 |  | IR |
| `lean_llvm_const_int` | 5 | 0 |  | IR |
| `lean_llvm_set_dll_storage_class` | 5 | 0 |  | IR |
| `lean_llvm_set_initializer` | 5 | 0 |  | IR |
| `lean_mk_cases_on` | 5 | 0 |  | IR |
| `lean_run_mod_init_core` | 5 | 0 | F | IR |
| `lean_uv_tcp_getsockname` | 5 | 0 | F | IR |
| `lean_uv_tcp_keepalive` | 5 | 0 |  | IR |
| `lean_uv_tcp_listen` | 5 | 0 | F | IR |
| `lean_uv_tcp_nodelay` | 5 | 0 | F | IR |
| `lean_internal_get_hardware_concurrency` | 4 | 0 | F | IR |
| `lean_llvm_build_sext` | 4 | 0 |  | IR |
| `lean_llvm_get_undef` | 4 | 0 |  | IR |
| `lean_llvm_set_visibility` | 4 | 0 |  | IR |
| `lean_profileit` | 4 | 0 | F | IR |
| `lean_uv_tcp_accept` | 4 | 0 | F | IR |
| `lean_uv_tcp_getpeername` | 4 | 0 | F | IR |
| `lean_uv_tcp_shutdown` | 4 | 0 |  | IR |
| `lean_uv_udp_recv` | 4 | 0 |  | IR |
| `round` | 4 | 0 |  | IR |
| `fabs` | 3 | 0 |  | IR |
| `lean_dynlib_load` | 3 | 0 | F | IR |
| `lean_dynlib_symbol_run_as_init` | 3 | 0 | F | IR |
| `lean_eval_const` | 3 | 0 | F | IR |
| `lean_get_congr_match_equations_for` | 3 | 0 |  | IR |
| `lean_get_ir_extra_const_names` | 3 | 0 | F | IR |
| `lean_get_num_attributes` | 3 | 0 | F | IR |
| `lean_get_windows_local_timezone_id_at` | 3 | 0 |  | IR |
| `lean_grind_normalize` | 3 | 0 |  | IR |
| `lean_internal_is_stage0` | 3 | 0 |  | IR + header |
| `lean_llvm_build_gep2` | 3 | 0 |  | IR |
| `lean_llvm_build_icmp` | 3 | 0 |  | IR |
| `lean_llvm_build_inbounds_gep2` | 3 | 0 |  | IR |
| `lean_llvm_build_unreachable` | 3 | 0 |  | IR |
| `lean_llvm_get_basic_block_parent` | 3 | 0 |  | IR |
| `lean_llvm_get_named_function` | 3 | 0 |  | IR |
| `lean_llvm_get_named_global` | 3 | 0 |  | IR |
| `lean_llvm_get_value_name2` | 3 | 0 |  | IR |
| `lean_llvm_set_linkage` | 3 | 0 |  | IR |
| `lean_run_init` | 3 | 0 | F | IR |
| `lean_strict_or` | 3 | 0 | F | IR + header |
| `lean_uv_os_getpid` | 3 | 0 |  | IR |
| `lean_uv_signal_cancel` | 3 | 0 |  | IR |
| `lean_uv_signal_next` | 3 | 0 |  | IR |
| `lean_uv_tcp_cancel_recv` | 3 | 0 | F | IR |
| `lean_uv_tcp_connect` | 3 | 0 |  | IR |
| `lean_uv_tcp_try_accept` | 3 | 0 | F | IR |
| `lean_uv_tcp_wait_readable` | 3 | 0 | F | IR |
| `lean_uv_timer_cancel` | 3 | 0 | F | IR |
| `lean_uv_timer_reset` | 3 | 0 |  | IR |
| `lean_uv_timer_stop` | 3 | 0 |  | IR |
| `lean_uv_udp_cancel_recv` | 3 | 0 |  | IR |
| `lean_uv_udp_send` | 3 | 0 |  | IR |
| `lean_uv_udp_set_membership` | 3 | 0 |  | IR |
| `lean_uv_udp_wait_readable` | 3 | 0 |  | IR |
| `lean_void_mk` | 3 | 0 | F | IR + header |
| `lean_windows_get_next_transition` | 3 | 0 | F | IR |
| `pow` | 3 | 0 |  | IR |
| `lean_chmod` | 2 | 0 |  | IR |
| `lean_cutsat_propagate_nonlinear` | 2 | 0 |  | IR |
| `lean_display_cumulative_profiling_times` | 2 | 0 |  | IR |
| `lean_dynlib_get` | 2 | 0 | F | IR |
| `lean_eval_check_meta` | 2 | 0 | F | IR |
| `lean_eval_main` | 2 | 0 |  | IR |
| `lean_get_internal_linker_flags` | 2 | 0 |  | IR |
| `lean_get_leanc_extra_flags` | 2 | 0 |  | IR |
| `lean_get_leanc_internal_flags` | 2 | 0 |  | IR |
| `lean_get_linker_flags` | 2 | 0 |  | IR |
| `lean_get_structural_rec_arg_pos` | 2 | 0 |  | IR |
| `lean_init_llvm` | 2 | 0 |  | IR |
| `lean_internal_enable_debug` | 2 | 0 |  | IR |
| `lean_internal_get_believer_trust_level` | 2 | 0 |  | IR |
| `lean_internal_get_build_type` | 2 | 0 |  | IR |
| `lean_internal_get_default_max_memory` | 2 | 0 |  | IR |
| `lean_internal_get_default_verbose` | 2 | 0 |  | IR |
| `lean_internal_get_option_overrides` | 2 | 0 |  | IR |
| `lean_internal_has_address_sanitizer` | 2 | 0 |  | IR |
| `lean_internal_has_llvm_backend` | 2 | 0 |  | IR |
| `lean_internal_is_debug` | 2 | 0 |  | IR |
| `lean_internal_set_max_memory` | 2 | 0 |  | IR |
| `lean_ir_export_entries` | 2 | 0 | F | IR |
| `lean_libuv_version` | 2 | 0 |  | IR |
| `lean_llvm_add_attribute_at_index` | 2 | 0 |  | IR |
| `lean_llvm_add_case` | 2 | 0 |  | IR |
| `lean_llvm_add_function` | 2 | 0 |  | IR |
| `lean_llvm_add_global` | 2 | 0 |  | IR |
| `lean_llvm_build_add` | 2 | 0 |  | IR |
| `lean_llvm_build_mul` | 2 | 0 |  | IR |
| `lean_llvm_build_not` | 2 | 0 |  | IR |
| `lean_llvm_build_sub` | 2 | 0 |  | IR |
| `lean_llvm_build_switch` | 2 | 0 |  | IR |
| `lean_llvm_build_zext` | 2 | 0 |  | IR |
| `lean_llvm_clear_insertion_position` | 2 | 0 |  | IR |
| `lean_llvm_count_basic_blocks` | 2 | 0 |  | IR |
| `lean_llvm_create_builder_in_context` | 2 | 0 |  | IR |
| `lean_llvm_create_context` | 2 | 0 |  | IR |
| `lean_llvm_create_module` | 2 | 0 |  | IR |
| `lean_llvm_dispose_module` | 2 | 0 |  | IR |
| `lean_llvm_get_entry_basic_block` | 2 | 0 |  | IR |
| `lean_llvm_get_first_function` | 2 | 0 |  | IR |
| `lean_llvm_get_first_global` | 2 | 0 |  | IR |
| `lean_llvm_get_first_instruction` | 2 | 0 |  | IR |
| `lean_llvm_get_next_function` | 2 | 0 |  | IR |
| `lean_llvm_get_next_global` | 2 | 0 |  | IR |
| `lean_llvm_initialize_target_info` | 2 | 0 |  | IR |
| `lean_llvm_link_modules` | 2 | 0 |  | IR |
| `lean_llvm_opaque_pointer_type_in_context` | 2 | 0 |  | IR |
| `lean_llvm_parse_bitcode` | 2 | 0 |  | IR |
| `lean_llvm_position_builder_before` | 2 | 0 |  | IR |
| `lean_llvm_set_tail_call` | 2 | 0 |  | IR |
| `lean_llvm_verify_module` | 2 | 0 |  | IR |
| `lean_llvm_write_bitcode_to_file` | 2 | 0 |  | IR |
| `lean_manual_get_root` | 2 | 0 |  | IR + header |
| `lean_max_small_nat` | 2 | 0 |  | IR |
| `lean_openssl_version` | 2 | 0 |  | IR |
| `lean_option_get_or_block` | 2 | 0 | F | IR |
| `lean_run_init_attrs` | 2 | 0 | F | IR |
| `lean_uv_chdir` | 2 | 0 |  | IR |
| `lean_uv_cpu_info` | 2 | 0 |  | IR |
| `lean_uv_cwd` | 2 | 0 |  | IR |
| `lean_uv_dns_get_info` | 2 | 0 |  | IR |
| `lean_uv_dns_get_name` | 2 | 0 |  | IR |
| `lean_uv_exepath` | 2 | 0 |  | IR |
| `lean_uv_get_available_memory` | 2 | 0 |  | IR |
| `lean_uv_get_constrained_memory` | 2 | 0 |  | IR |
| `lean_uv_get_total_memory` | 2 | 0 |  | IR |
| `lean_uv_hrtime` | 2 | 0 |  | IR |
| `lean_uv_os_environ` | 2 | 0 |  | IR |
| `lean_uv_os_get_group` | 2 | 0 |  | IR |
| `lean_uv_os_get_passwd` | 2 | 0 |  | IR |
| `lean_uv_os_getenv` | 2 | 0 |  | IR |
| `lean_uv_os_gethostname` | 2 | 0 |  | IR |
| `lean_uv_os_getppid` | 2 | 0 |  | IR |
| `lean_uv_os_getpriority` | 2 | 0 |  | IR |
| `lean_uv_os_homedir` | 2 | 0 |  | IR |
| `lean_uv_os_setenv` | 2 | 0 |  | IR |
| `lean_uv_os_setpriority` | 2 | 0 |  | IR |
| `lean_uv_os_tmpdir` | 2 | 0 |  | IR |
| `lean_uv_os_uname` | 2 | 0 |  | IR |
| `lean_uv_os_unsetenv` | 2 | 0 |  | IR |
| `lean_uv_pton_v4` | 2 | 0 | F | IR |
| `lean_uv_pton_v6` | 2 | 0 | F | IR |
| `lean_uv_signal_mk` | 2 | 0 |  | IR |
| `lean_uv_signal_stop` | 2 | 0 |  | IR |
| `lean_uv_tcp_cancel_accept` | 2 | 0 | F | IR |
| `lean_uv_udp_bind` | 2 | 0 |  | IR |
| `lean_uv_udp_connect` | 2 | 0 |  | IR |
| `lean_uv_udp_getpeername` | 2 | 0 |  | IR |
| `lean_uv_udp_getsockname` | 2 | 0 |  | IR |
| `lean_uv_udp_new` | 2 | 0 |  | IR |
| `lean_uv_udp_set_broadcast` | 2 | 0 |  | IR |
| `lean_uv_udp_set_multicast_interface` | 2 | 0 |  | IR |
| `lean_uv_udp_set_multicast_loop` | 2 | 0 |  | IR |
| `lean_uv_udp_set_multicast_ttl` | 2 | 0 |  | IR |
| `lean_uv_udp_set_ttl` | 2 | 0 |  | IR |
| `lean_uv_uptime` | 2 | 0 |  | IR |
| `lean_version_get_is_release` | 2 | 0 |  | IR + header |
| `lean_version_get_major` | 2 | 0 |  | IR + header |
| `lean_version_get_minor` | 2 | 0 |  | IR + header |
| `lean_version_get_patch` | 2 | 0 |  | IR + header |
| `lean_version_get_special_desc` | 2 | 0 |  | IR + header |
| `llvm_count_params` | 2 | 0 |  | IR |
| `llvm_is_declaration` | 2 | 0 |  | IR |
| `log2` | 2 | 0 |  | IR |
| `sqrt` | 2 | 0 |  | IR |
| `acos` | 1 | 0 |  | IR |
| `acosf` | 1 | 0 |  | IR |
| `acosh` | 1 | 0 |  | IR |
| `acoshf` | 1 | 0 |  | IR |
| `asin` | 1 | 0 |  | IR |
| `asinf` | 1 | 0 |  | IR |
| `asinh` | 1 | 0 |  | IR |
| `asinhf` | 1 | 0 |  | IR |
| `atan` | 1 | 0 |  | IR |
| `atan2` | 1 | 0 |  | IR |
| `atan2f` | 1 | 0 |  | IR |
| `atanf` | 1 | 0 |  | IR |
| `atanh` | 1 | 0 |  | IR |
| `atanhf` | 1 | 0 |  | IR |
| `cbrt` | 1 | 0 |  | IR |
| `cbrtf` | 1 | 0 |  | IR |
| `ceil` | 1 | 0 |  | IR |
| `ceilf` | 1 | 0 |  | IR |
| `cos` | 1 | 0 |  | IR |
| `cosf` | 1 | 0 |  | IR |
| `cosh` | 1 | 0 |  | IR |
| `coshf` | 1 | 0 |  | IR |
| `exp` | 1 | 0 |  | IR |
| `exp2` | 1 | 0 |  | IR |
| `exp2f` | 1 | 0 |  | IR |
| `expf` | 1 | 0 |  | IR |
| `fabsf` | 1 | 0 |  | IR |
| `floor` | 1 | 0 |  | IR |
| `floorf` | 1 | 0 |  | IR |
| `fma` | 1 | 0 |  | IR |
| `fmaf` | 1 | 0 |  | IR |
| `lean_bool_to_isize` | 1 | 0 |  | IR + header |
| `lean_bool_to_usize` | 1 | 0 |  | IR + header |
| `lean_emit_llvm` | 1 | 0 |  | IR |
| `lean_llvm_build_ptr_to_int` | 1 | 0 |  | IR |
| `lean_llvm_const_pointer_null` | 1 | 0 |  | IR |
| `lean_llvm_create_target_machine` | 1 | 0 |  | IR |
| `lean_llvm_dispose_target_machine` | 1 | 0 |  | IR |
| `lean_llvm_get_default_target_triple` | 1 | 0 |  | IR |
| `lean_llvm_get_target_from_triple` | 1 | 0 |  | IR |
| `lean_llvm_target_machine_emit_to_file` | 1 | 0 |  | IR |
| `lean_llvm_type_of` | 1 | 0 |  | IR |
| `lean_mk_antiquot_formatter` | 1 | 0 |  | IR |
| `lean_mk_antiquot_parenthesizer` | 1 | 0 |  | IR |
| `lean_pretty_printer_formatter_interpret_parser_descr` | 1 | 0 |  | IR |
| `lean_pretty_printer_parenthesizer_interpret_parser_descr` | 1 | 0 |  | IR |
| `lean_strict_and` | 1 | 0 |  | IR + header |
| `lean_uv_event_loop_alive` | 1 | 0 |  | IR |
| `lean_uv_event_loop_configure` | 1 | 0 |  | IR |
| `lean_uv_getrusage` | 1 | 0 |  | IR |
| `lean_uv_interface_addresses` | 1 | 0 |  | IR |
| `log` | 1 | 0 |  | IR |
| `log10` | 1 | 0 |  | IR |
| `log10f` | 1 | 0 |  | IR |
| `log2f` | 1 | 0 |  | IR |
| `logf` | 1 | 0 |  | IR |
| `powf` | 1 | 0 |  | IR |
| `roundf` | 1 | 0 |  | IR |
| `sin` | 1 | 0 |  | IR |
| `sinf` | 1 | 0 |  | IR |
| `sinh` | 1 | 0 |  | IR |
| `sinhf` | 1 | 0 |  | IR |
| `sqrtf` | 1 | 0 |  | IR |
| `tan` | 1 | 0 |  | IR |
| `tanf` | 1 | 0 |  | IR |
| `tanh` | 1 | 0 |  | IR |
| `tanhf` | 1 | 0 |  | IR |
| `lean_align` | 0 | 0 |  | header |
| `lean_dec` | 0 | 0 |  | header |
| `lean_decode_uv_error` | 0 | 0 |  | header |
| `lean_del_object` | 0 | 0 |  | header |
| `lean_get_external_class` | 0 | 0 |  | header |
| `lean_get_external_data` | 0 | 0 |  | header |
| `lean_get_slot_idx` | 0 | 0 |  | header |
| `lean_has_rc` | 0 | 0 |  | header |
| `lean_inc` | 0 | 0 |  | header |
| `lean_internal_add_rc` | 0 | 0 |  | header |
| `lean_internal_get_rc` | 0 | 0 |  | header |
| `lean_internal_set_rc` | 0 | 0 |  | header |
| `lean_internal_sub_rc` | 0 | 0 |  | header |
| `lean_is_ctor` | 0 | 0 |  | header |
| `lean_is_external` | 0 | 0 |  | header |
| `lean_is_marked_linear_core` | 0 | 0 |  | header |
| `lean_is_mpz` | 0 | 0 |  | header |
| `lean_is_mt` | 0 | 0 |  | header |
| `lean_is_persistent` | 0 | 0 |  | header |
| `lean_is_ref` | 0 | 0 |  | header |
| `lean_is_shared` | 0 | 0 |  | header |
| `lean_is_st` | 0 | 0 |  | header |
| `lean_is_unstuck_mt` | 0 | 0 |  | header |
| `lean_obj_once` | 0 | 0 |  | header |
| `lean_obj_once_cold` | 0 | 0 |  | header |
| `lean_obj_tag` | 0 | 0 |  | header |
| `lean_ptr_other` | 0 | 0 |  | header |
| `lean_ptr_tag` | 0 | 0 |  | header |
| `lean_register_external_class` | 0 | 0 |  | header |
| `lean_run_main` | 0 | 0 |  | header |
| `lean_scalar_to_int` | 0 | 0 |  | header |
| `lean_set_external_data` | 0 | 0 |  | header |
| `lean_set_non_heap_header` | 0 | 0 |  | header |
| `lean_set_non_heap_header_for_big` | 0 | 0 |  | header |
| `lean_set_st_header` | 0 | 0 |  | header |
| `lean_to_ctor` | 0 | 0 |  | header |
| `lean_to_external` | 0 | 0 |  | header |
| `lean_to_ref` | 0 | 0 |  | header |
| `lean_unsigned_to_nat` | 0 | 0 |  | header |

## Strings and UTF-8

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_string_append` | 8386 | 0 | F | IR + header |
| `lean_string_dec_eq` | 4009 | 0 | F | IR + header |
| `lean_string_utf8_byte_size` | 1385 | 0 | F | IR + header |
| `lean_string_utf8_next_fast` | 534 | 0 | F | IR + header |
| `lean_string_utf8_get_fast` | 516 | 0 | F | IR + header |
| `lean_string_push` | 277 | 0 | F | IR + header |
| `lean_string_length` | 268 | 0 | F | IR + header |
| `lean_string_utf8_extract_fast` | 186 | 0 | F | IR |
| `lean_string_utf8_get` | 185 | 0 | F | IR + header |
| `lean_string_utf8_extract` | 143 | 0 | F | IR + header |
| `lean_string_memcmp` | 142 | 0 | F | IR + header |
| `lean_string_to_utf8` | 141 | 0 | F | IR |
| `lean_string_from_utf8_unchecked` | 132 | 0 | F | IR |
| `lean_string_dec_lt` | 130 | 0 | F | IR + header |
| `lean_string_utf8_next` | 126 | 0 | F | IR + header |
| `lean_string_intercalate` | 106 | 0 |  | IR |
| `lean_string_get_byte_fast` | 104 | 0 | F | IR + header |
| `lean_string_utf8_set` | 93 | 0 | F | IR + header |
| `lean_string_utf8_at_end` | 83 | 0 | F | IR + header |
| `lean_string_is_valid_pos` | 62 | 0 | F | IR |
| `lean_string_compare` | 52 | 0 | F | IR + header |
| `lean_string_validate_utf8` | 43 | 0 | F | IR |
| `lean_string_data` | 34 | 0 | F | IR + header |
| `lean_string_utf8_prev` | 25 | 0 | F | IR + header |
| `lean_string_mk` | 23 | 0 | F | IR + header |
| `lean_cutsat_eq_cnstr_to_proof` | 17 | 0 |  | IR |
| `lean_substring_tostring` | 16 | 0 |  | IR |
| `lean_string_pushn` | 11 | 0 | F | IR |
| `lean_substring_drop` | 8 | 0 |  | IR |
| `lean_string_isprefixof` | 7 | 0 |  | IR |
| `lean_string_posof` | 6 | 0 | F | IR |
| `lean_substring_all` | 6 | 0 |  | IR |
| `lean_string_any` | 5 | 0 |  | IR |
| `lean_string_isempty` | 5 | 0 | F | IR |
| `lean_substring_extract` | 4 | 0 |  | IR |
| `lean_substring_takewhile` | 4 | 0 |  | IR |
| `lean_llvm_build_global_string` | 3 | 0 |  | IR |
| `lean_string_of_usize` | 3 | 0 | F | IR + header |
| `lean_string_trim` | 3 | 0 |  | IR |
| `lean_string_uget_byte_fast` | 3 | 0 |  | IR + header |
| `lean_substring_front` | 3 | 0 |  | IR |
| `lean_substring_isempty` | 3 | 0 |  | IR |
| `lean_decode_lossy_utf8` | 2 | 0 |  | IR |
| `lean_llvm_create_string_attribute` | 2 | 0 |  | IR |
| `lean_string_capitalize` | 2 | 0 |  | IR |
| `lean_string_contains` | 2 | 0 | F | IR |
| `lean_string_drop` | 2 | 0 |  | IR |
| `lean_string_dropright` | 2 | 0 |  | IR |
| `lean_string_foldl` | 2 | 0 | F | IR |
| `lean_string_front` | 2 | 0 |  | IR |
| `lean_string_nextwhile` | 2 | 0 |  | IR |
| `lean_string_offsetofpos` | 2 | 0 | F | IR |
| `lean_string_pos_min` | 2 | 0 |  | IR |
| `lean_string_pos_sub` | 2 | 0 |  | IR |
| `lean_string_utf8_get_bang` | 2 | 0 |  | IR |
| `lean_string_utf8_get_opt` | 2 | 0 |  | IR |
| `lean_substring_beq` | 2 | 0 | F | IR |
| `lean_substring_get` | 2 | 0 |  | IR |
| `lean_substring_prev` | 2 | 0 |  | IR |
| `lean_llvm_const_string` | 1 | 0 |  | IR |
| `lean_llvm_module_to_string` | 1 | 0 |  | IR |
| `lean_string_mark_linear` | 1 | 0 |  | IR + header |
| `lean_string_propagate_mark` | 1 | 0 |  | IR + header |
| `lean_alloc_string` | 0 | 0 |  | header |
| `lean_copy_string` | 0 | 0 |  | header |
| `lean_copy_string_nonlinear` | 0 | 0 |  | header |
| `lean_cstr_to_int` | 0 | 0 |  | header |
| `lean_cstr_to_nat` | 0 | 0 |  | header |
| `lean_is_string` | 0 | 0 |  | header |
| `lean_mk_ascii_string_unchecked` | 0 | 0 |  | header |
| `lean_mk_string` | 0 | 0 |  | header |
| `lean_mk_string_from_bytes` | 0 | 0 |  | header |
| `lean_mk_string_from_bytes_unchecked` | 0 | 0 |  | header |
| `lean_mk_string_unchecked` | 0 | 0 |  | header |
| `lean_string_byte_size` | 0 | 0 |  | header |
| `lean_string_capacity` | 0 | 0 |  | header |
| `lean_string_cstr` | 0 | 0 |  | header |
| `lean_string_data_byte_size` | 0 | 0 |  | header |
| `lean_string_ensure_exclusive` | 0 | 0 |  | header |
| `lean_string_eq` | 0 | 0 |  | header |
| `lean_string_eq_cold` | 0 | 0 |  | header |
| `lean_string_is_marked_linear` | 0 | 0 |  | header |
| `lean_string_len` | 0 | 0 |  | header |
| `lean_string_lt` | 0 | 0 |  | header |
| `lean_string_mark_linear_core` | 0 | 0 |  | header |
| `lean_string_ne` | 0 | 0 |  | header |
| `lean_string_size` | 0 | 0 |  | header |
| `lean_string_utf8_get_fast_cold` | 0 | 0 |  | header |
| `lean_string_utf8_next_fast_cold` | 0 | 0 |  | header |
| `lean_to_string` | 0 | 0 |  | header |
| `lean_utf8_n_strlen` | 0 | 0 |  | header |
| `lean_utf8_strlen` | 0 | 0 |  | header |

## Tasks and references

| C symbol | FAP | PAP | Frontend | Source |
|---|---:|---:|:---:|---|
| `lean_st_ref_get` | 10372 | 0 | F | IR + header |
| `lean_st_ref_put` | 5564 | 0 | F | IR + header |
| `lean_st_ref_take` | 5563 | 0 | F | IR + header |
| `lean_st_ref_swap` | 252 | 0 | F | IR + header |
| `lean_task_pure` | 172 | 0 | F | IR + header |
| `lean_task_map` | 169 | 0 | F | IR + header |
| `lean_task_get_own` | 108 | 0 | F | IR + header |
| `lean_mk_thunk` | 90 | 0 | F | IR + header |
| `lean_task_bind` | 90 | 0 | F | IR + header |
| `lean_thunk_get_own` | 86 | 0 | F | IR + header |
| `lean_task_spawn` | 3 | 0 | F | IR + header |
| `lean_thunk_pure` | 3 | 0 |  | IR + header |
| `lean_internal_is_multi_thread` | 2 | 0 |  | IR |
| `lean_internal_set_thread_stack_size` | 2 | 0 |  | IR |
| `lean_st_ref_ptr_eq` | 1 | 0 |  | IR |
| `lean_dec_ref_cold` | 0 | 0 |  | header |
| `lean_dec_ref_known` | 0 | 0 |  | header |
| `lean_finalize_task_manager` | 0 | 0 |  | header |
| `lean_inc_ref_huge_n` | 0 | 0 |  | header |
| `lean_inc_ref_n` | 0 | 0 |  | header |
| `lean_init_task_manager` | 0 | 0 |  | header |
| `lean_init_task_manager_using` | 0 | 0 |  | header |
| `lean_is_promise` | 0 | 0 |  | header |
| `lean_is_task` | 0 | 0 |  | header |
| `lean_is_thunk` | 0 | 0 |  | header |
| `lean_task_bind_core` | 0 | 0 |  | header |
| `lean_task_get` | 0 | 0 |  | header |
| `lean_task_map_core` | 0 | 0 |  | header |
| `lean_task_spawn_core` | 0 | 0 |  | header |
| `lean_thunk_get` | 0 | 0 |  | header |
| `lean_thunk_get_core` | 0 | 0 |  | header |
| `lean_to_promise` | 0 | 0 |  | header |
| `lean_to_task` | 0 | 0 |  | header |
| `lean_to_thunk` | 0 | 0 |  | header |

## Non-symbol extern entries

Inline templates, backend hooks and opaque stubs do not name a C extern. IR function bodies take precedence over opaque stubs.

