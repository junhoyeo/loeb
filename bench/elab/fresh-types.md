# The wrong types of the second fresh sample, side by side

The 26 declarations of [fresh-2.md](fresh-2.md) whose type Lean's kernel does not find equal to Lean's own, measured again on `f6e29561`. All 26 are still wrong there. Written by `type_diff.py`.

- **Order of universe parameters** (22): the statement is the same expression with the same universe names. Only the list of parameters has another order, so explicit universes `foo.{u, v}` mean something else.
- **Another type** (4): the first subterms that differ are shown, after the universe parameters are matched by position. The three `_simp_1_N` of `LightProfinite.Sequence` look like one cause: Löb's numbers are one too low from `_3` on. Lean's `_4, _5, _6` begin with `GroupWithZero, InvolutiveInv, Add`, and Löb's with `InvolutiveInv, Add, AddMonoidWithOne`. Löb also makes a `_simp_1_3`, which Lean does not have. So in Lean something uses the number 3 and leaves no declaration; what it is has not been traced.

## Init.Data.Iterators.Lemmas.Combinators.FilterMap

### `Std.Iter.foldM_mapWithPostcondition`

Line 565. Difference: **order of universe parameters**.

```text
Lean parameters: w w' w'' w'''
Löb parameters:  w w'' w''' w'
```

### `Std.Iter.forIn_filterM`

Line 512. Difference: **order of universe parameters**.

```text
Lean parameters: w w'' u_1
Löb parameters:  u_1 w w''
```

### `Std.Iter.forIn_filterMapM`

Line 448. Difference: **order of universe parameters**.

```text
Lean parameters: w w'' u_1
Löb parameters:  u_1 w w''
```

### `Std.Iter.forIn_filterMapWithPostcondition`

Line 434. Difference: **order of universe parameters**.

```text
Lean parameters: w w'' u_1
Löb parameters:  u_1 w w''
```

### `Std.Iter.forIn_filterWithPostcondition`

Line 500. Difference: **order of universe parameters**.

```text
Lean parameters: w w'' u_1
Löb parameters:  u_1 w w''
```

### `Std.Iter.forIn_mapM`

Line 483. Difference: **order of universe parameters**.

```text
Lean parameters: w w'' u_1
Löb parameters:  u_1 w w''
```

### `Std.Iter.forIn_mapWithPostcondition`

Line 472. Difference: **order of universe parameters**.

```text
Lean parameters: w w'' u_1
Löb parameters:  u_1 w w''
```

## Init.Data.Slice.Lemmas

### `Std.Slice.Internal.foldlM_iter`

Line 48. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1 u_2
Löb parameters:  u_1 u_2 u v
```

### `Std.Slice.Internal.foldl_iter`

Line 66. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1
Löb parameters:  u_1 u v
```

### `Std.Slice.foldlM_toArray`

Line 60. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1 u_2
Löb parameters:  u_1 u_2 u v
```

### `Std.Slice.foldlM_toList`

Line 54. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1 u_2
Löb parameters:  u_1 u_2 u v
```

### `Std.Slice.foldl_toArray`

Line 78. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1
Löb parameters:  u_1 u v
```

### `Std.Slice.foldl_toList`

Line 72. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1
Löb parameters:  u_1 u v
```

### `Std.Slice.length_toListRev_eq_size`

Line 102. Difference: **order of universe parameters**.

```text
Lean parameters: u v
Löb parameters:  v u
```

### `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toArray._simp_1_1`

Line 60. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1 u_2
Löb parameters:  u_1 u_2 u v
```

### `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldlM_toList._simp_1_1`

Line 54. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1 u_2
Löb parameters:  u_1 u_2 u v
```

### `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toArray._simp_1_1`

Line 78. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1
Löb parameters:  u_1 u v
```

### `_private.Init.Data.Slice.Lemmas.0.Std.Slice.foldl_toList._simp_1_1`

Line 72. Difference: **order of universe parameters**.

```text
Lean parameters: u v u_1
Löb parameters:  u_1 u v
```

## Lean.Meta.Injective

### `_private.Lean.Meta.Injective.0.Lean.Meta.mkHInjectiveTheoremValue?.match_3`

Line 257. Difference: **another type**.

```text
Lean parameters: u_1
Löb parameters:  u_1

Lean: (Prod.{0, 0} (Array.{0} Lean.Expr) (Array.{0} Lean.Expr))

Löb:  Lean.Expr
```

## Mathlib.Computability.TuringMachine.StackTuringMachine

### `Turing.TM2to1.stmtStRec`

Line 427. Difference: **order of universe parameters**.

```text
Lean parameters: u_1 u_2 u_3 u_4 l
Löb parameters:  l u_1 u_2 u_3 u_4
```

### `Turing.TM2to1.stmtStRec._f`

Line 427. Difference: **order of universe parameters**.

```text
Lean parameters: u_1 u_2 u_3 u_4 l
Löb parameters:  l u_1 u_2 u_3 u_4
```

### `Turing.TM2to1.stmtStRec._sunfold`

Line 427. Difference: **order of universe parameters**.

```text
Lean parameters: u_1 u_2 u_3 u_4 l
Löb parameters:  l u_1 u_2 u_3 u_4
```

### `Turing.TM2to1.stmtStRec._unsafe_rec`

Line 427. Difference: **order of universe parameters**.

```text
Lean parameters: u_1 u_2 u_3 u_4 l
Löb parameters:  l u_1 u_2 u_3 u_4
```

## Mathlib.Topology.Category.LightProfinite.Sequence

### `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_4`

Line 32. Difference: **another type**.

```text
Lean parameters: u_2
Löb parameters:  u_3

Lean: (GroupWithZero.{u_2} G₀)

Löb:  (InvolutiveInv.{u_2} G₀)
```

### `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_5`

Line 32. Difference: **another type**.

```text
Lean parameters: u_3
Löb parameters:  u_1

Lean: (InvolutiveInv.{u_3} G)

Löb:  (Add.{u_3} G)
```

### `_private.Mathlib.Topology.Category.LightProfinite.Sequence.0.LightProfinite.isClosedEmbedding_natUnionInftyEmbedding._simp_1_6`

Line 32. Difference: **another type**.

```text
Lean parameters: u_1
Löb parameters:  u_1

Lean: (Add.{u_1} G)

Löb:  (AddMonoidWithOne.{u_1} G)
```
