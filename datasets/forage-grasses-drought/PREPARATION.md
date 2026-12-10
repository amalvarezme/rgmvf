# Official preparation of `forage-grasses-drought` (version 2)

The single preparation the proof of concept and the full experiments both read.
Change it here, never in an experiment's own code.

## Source

- File: `datasets/forage-grasses-drought/prepared/forage.csv`
- sha256: `01c74ca0d2fae96abff13d7c34c8fd8ef54f2126d4c5c0a11cbf9fcd490c37d7`
- Rows: 3489; groups (genotype): 390

## Steps

1. Read `datasets/forage-grasses-drought/prepared/forage.csv`; check its sha256 against the value above and refuse on mismatch.
2. For each of 5 repetitions, assign every `genotype` to one of 5 folds by stratified group k-fold on `label3`, taking the groups largest first in size strata of 5 that its seed shuffles; no subject appears in two folds of one repetition.
3. A row's fold in a repetition is its group's fold there, read from `splits.json` (`repetitions[i].assignment`); the first repetition is also `assignment`.

## Parameters

| Parameter | Value |
|---|---|
| label | `label3` |
| group | `genotype` |
| folds | 5 |
| seeds | 42, 123, 456, 789, 1024 |

## Folds, seed 42

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 698 | 78 | {"0": 68, "1": 209, "2": 421} |
| 1 | 698 | 78 | {"0": 69, "1": 208, "2": 421} |
| 2 | 699 | 78 | {"0": 67, "1": 209, "2": 423} |
| 3 | 697 | 78 | {"0": 67, "1": 210, "2": 420} |
| 4 | 697 | 78 | {"0": 68, "1": 210, "2": 419} |

## Folds, seed 123

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 697 | 78 | {"0": 67, "1": 210, "2": 420} |
| 1 | 699 | 78 | {"0": 65, "1": 213, "2": 421} |
| 2 | 698 | 78 | {"0": 68, "1": 208, "2": 422} |
| 3 | 698 | 78 | {"0": 69, "1": 208, "2": 421} |
| 4 | 697 | 78 | {"0": 70, "1": 207, "2": 420} |

## Folds, seed 456

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 695 | 78 | {"0": 67, "1": 207, "2": 421} |
| 1 | 704 | 79 | {"0": 72, "1": 211, "2": 421} |
| 2 | 698 | 78 | {"0": 65, "1": 211, "2": 422} |
| 3 | 699 | 78 | {"0": 68, "1": 209, "2": 422} |
| 4 | 693 | 77 | {"0": 67, "1": 208, "2": 418} |

## Folds, seed 789

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 700 | 79 | {"0": 69, "1": 210, "2": 421} |
| 1 | 693 | 77 | {"0": 65, "1": 209, "2": 419} |
| 2 | 698 | 78 | {"0": 70, "1": 208, "2": 420} |
| 3 | 699 | 78 | {"0": 68, "1": 207, "2": 424} |
| 4 | 699 | 78 | {"0": 67, "1": 212, "2": 420} |

## Folds, seed 1024

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 698 | 78 | {"0": 69, "1": 208, "2": 421} |
| 1 | 697 | 78 | {"0": 66, "1": 211, "2": 420} |
| 2 | 697 | 78 | {"0": 69, "1": 209, "2": 419} |
| 3 | 699 | 78 | {"0": 67, "1": 209, "2": 423} |
| 4 | 698 | 78 | {"0": 68, "1": 209, "2": 421} |
