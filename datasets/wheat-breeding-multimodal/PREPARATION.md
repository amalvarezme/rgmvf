# Official preparation of `wheat-breeding-multimodal` (version 2)

The single preparation the proof of concept and the full experiments both read.
Change it here, never in an experiment's own code.

## Source

- File: `datasets/wheat-breeding-multimodal/prepared/wbmd.csv`
- sha256: `52fd054474f1f8a7b5a1e80095433c99a8805cf7df4d63a74130e7256d82c50c`
- Rows: 4989; groups (plot): 351

## Steps

1. Read `datasets/wheat-breeding-multimodal/prepared/wbmd.csv`; check its sha256 against the value above and refuse on mismatch.
2. For each of 5 repetitions, assign every `plot` to one of 5 folds by stratified group k-fold on `weed_level`, taking the groups largest first in size strata of 5 that its seed shuffles; no subject appears in two folds of one repetition.
3. A row's fold in a repetition is its group's fold there, read from `splits.json` (`repetitions[i].assignment`); the first repetition is also `assignment`.

## Parameters

| Parameter | Value |
|---|---|
| label | `weed_level` |
| group | `plot` |
| folds | 5 |
| seeds | 42, 123, 456, 789, 1024 |

## Folds, seed 42

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 996 | 70 | {"0": 203, "1": 67, "2": 189, "3": 537} |
| 1 | 996 | 70 | {"0": 207, "1": 62, "2": 192, "3": 535} |
| 2 | 996 | 70 | {"0": 206, "1": 62, "2": 193, "3": 535} |
| 3 | 996 | 70 | {"0": 203, "1": 65, "2": 192, "3": 536} |
| 4 | 1005 | 71 | {"0": 208, "1": 61, "2": 197, "3": 539} |

## Folds, seed 123

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 996 | 70 | {"0": 205, "1": 64, "2": 193, "3": 534} |
| 1 | 996 | 70 | {"0": 206, "1": 63, "2": 190, "3": 537} |
| 2 | 996 | 70 | {"0": 206, "1": 61, "2": 192, "3": 537} |
| 3 | 1005 | 71 | {"0": 204, "1": 66, "2": 195, "3": 540} |
| 4 | 996 | 70 | {"0": 206, "1": 63, "2": 193, "3": 534} |

## Folds, seed 456

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 996 | 70 | {"0": 203, "1": 60, "2": 194, "3": 539} |
| 1 | 1005 | 71 | {"0": 206, "1": 66, "2": 194, "3": 539} |
| 2 | 996 | 70 | {"0": 204, "1": 67, "2": 192, "3": 533} |
| 3 | 996 | 70 | {"0": 209, "1": 62, "2": 191, "3": 534} |
| 4 | 996 | 70 | {"0": 205, "1": 62, "2": 192, "3": 537} |

## Folds, seed 789

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 1005 | 71 | {"0": 208, "1": 67, "2": 194, "3": 536} |
| 1 | 996 | 70 | {"0": 205, "1": 61, "2": 192, "3": 538} |
| 2 | 996 | 70 | {"0": 204, "1": 60, "2": 194, "3": 538} |
| 3 | 996 | 70 | {"0": 205, "1": 67, "2": 191, "3": 533} |
| 4 | 996 | 70 | {"0": 205, "1": 62, "2": 192, "3": 537} |

## Folds, seed 1024

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 1005 | 71 | {"0": 207, "1": 64, "2": 194, "3": 540} |
| 1 | 996 | 70 | {"0": 206, "1": 64, "2": 192, "3": 534} |
| 2 | 996 | 70 | {"0": 205, "1": 65, "2": 191, "3": 535} |
| 3 | 996 | 70 | {"0": 206, "1": 65, "2": 191, "3": 534} |
| 4 | 996 | 70 | {"0": 203, "1": 59, "2": 195, "3": 539} |
