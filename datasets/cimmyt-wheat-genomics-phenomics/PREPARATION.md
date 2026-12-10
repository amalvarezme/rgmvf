# Official preparation of `cimmyt-wheat-genomics-phenomics` (version 1)

The single preparation the proof of concept and the full experiments both read.
Change it here, never in an experiment's own code.

## Source

- File: `datasets/cimmyt-wheat-genomics-phenomics/prepared/cimmyt_yt.csv`
- sha256: `886be4e7e9afa806364d5ab434a07b84d05694826e5e7471b4a3935e48c737fd`
- Rows: 19379; groups (gid): 9017

## Steps

1. Read `datasets/cimmyt-wheat-genomics-phenomics/prepared/cimmyt_yt.csv`; check its sha256 against the value above and refuse on mismatch.
2. For each of 5 repetitions, assign every `gid` to one of 5 folds by stratified group k-fold on `yield3`, taking the groups largest first in size strata of 5 that its seed shuffles; no subject appears in two folds of one repetition.
3. A row's fold in a repetition is its group's fold there, read from `splits.json` (`repetitions[i].assignment`); the first repetition is also `assignment`.

## Parameters

| Parameter | Value |
|---|---|
| label | `yield3` |
| group | `gid` |
| folds | 5 |
| seeds | 42, 123, 456, 789, 1024 |

## Folds, seed 42

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 3877 | 1617 | {"0": 1291, "1": 1292, "2": 1294} |
| 1 | 3876 | 1616 | {"0": 1292, "1": 1291, "2": 1293} |
| 2 | 3876 | 1928 | {"0": 1291, "1": 1292, "2": 1293} |
| 3 | 3874 | 1928 | {"0": 1290, "1": 1291, "2": 1293} |
| 4 | 3876 | 1928 | {"0": 1291, "1": 1291, "2": 1294} |

## Folds, seed 123

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 3876 | 1928 | {"0": 1291, "1": 1292, "2": 1293} |
| 1 | 3876 | 1616 | {"0": 1292, "1": 1291, "2": 1293} |
| 2 | 3876 | 1928 | {"0": 1291, "1": 1291, "2": 1294} |
| 3 | 3875 | 1616 | {"0": 1290, "1": 1291, "2": 1294} |
| 4 | 3876 | 1929 | {"0": 1291, "1": 1292, "2": 1293} |

## Folds, seed 456

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 3874 | 1927 | {"0": 1291, "1": 1290, "2": 1293} |
| 1 | 3876 | 1928 | {"0": 1290, "1": 1292, "2": 1294} |
| 2 | 3877 | 1617 | {"0": 1291, "1": 1292, "2": 1294} |
| 3 | 3876 | 1929 | {"0": 1292, "1": 1291, "2": 1293} |
| 4 | 3876 | 1616 | {"0": 1291, "1": 1292, "2": 1293} |

## Folds, seed 789

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 3877 | 1616 | {"0": 1292, "1": 1291, "2": 1294} |
| 1 | 3876 | 1929 | {"0": 1291, "1": 1292, "2": 1293} |
| 2 | 3876 | 1616 | {"0": 1291, "1": 1291, "2": 1294} |
| 3 | 3876 | 1928 | {"0": 1291, "1": 1292, "2": 1293} |
| 4 | 3874 | 1928 | {"0": 1290, "1": 1291, "2": 1293} |

## Folds, seed 1024

| Fold | Rows | Groups | Classes |
|---|---|---|---|
| 0 | 3875 | 1928 | {"0": 1291, "1": 1291, "2": 1293} |
| 1 | 3874 | 1928 | {"0": 1290, "1": 1291, "2": 1293} |
| 2 | 3878 | 1617 | {"0": 1291, "1": 1293, "2": 1294} |
| 3 | 3876 | 1928 | {"0": 1292, "1": 1291, "2": 1293} |
| 4 | 3876 | 1616 | {"0": 1291, "1": 1291, "2": 1294} |
