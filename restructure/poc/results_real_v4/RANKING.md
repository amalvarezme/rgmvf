# Overall ranking across datasets (Friedman, Holm, Nemenyi CD)

Arms: rgate10, concat, late_avg, hgb, tmc, qmf, pdf, gate, mgcecdl, consensus_mreg. Blocks: dataset x test condition (natural excluded); block value = mean over 25 fold x seed pairs. Post-hoc: Wilcoxon signed-rank of rgate10 vs each arm over blocks, Holm-adjusted; CD = Nemenyi critical difference at alpha 0.05 (Demsar 2006).

## bacc, regime aug

Friedman chi2 89.35, p 2.2e-15, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): rgate10 2.33, gate 3.17, late_avg 3.54, consensus_mreg 4.88, qmf 5.71, hgb 6.00, pdf 6.75, concat 7.42, tmc 7.46, mgcecdl 7.75

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |      5.1807 |      5.0833 |       0      |   0      | True        |
| consensus_mreg |      3.391  |      2.5417 |       0.0005 |   0.0015 | False       |
| gate           |      2.0716 |      0.8333 |       0.1688 |   0.1688 | False       |
| hgb            |      3.7151 |      3.6667 |       0      |   0.0001 | True        |
| late_avg       |      1.7581 |      1.2083 |       0.0491 |   0.0981 | False       |
| mgcecdl        |      5.5033 |      5.4167 |       0      |   0      | True        |
| pdf            |      5.4143 |      4.4167 |       0      |   0      | True        |
| qmf            |      3.4584 |      3.375  |       0.0001 |   0.0004 | True        |
| tmc            |      5.5315 |      5.125  |       0      |   0      | True        |

## bacc, regime clean

Friedman chi2 55.30, p 1.07e-08, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): rgate10 2.79, gate 3.71, late_avg 4.17, hgb 4.75, concat 6.04, tmc 6.38, mgcecdl 6.42, consensus_mreg 6.50, qmf 6.96, pdf 7.29

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |      2.9955 |      3.25   |       0.0012 |   0.0062 | True        |
| consensus_mreg |      3.5593 |      3.7083 |       0      |   0      | True        |
| gate           |     -0.1347 |      0.9167 |       0.4389 |   0.8779 | False       |
| hgb            |      0.1593 |      1.9583 |       0.8334 |   0.8779 | False       |
| late_avg       |      1.2708 |      1.375  |       0.0048 |   0.0192 | False       |
| mgcecdl        |      2.3638 |      3.625  |       0.0138 |   0.0413 | True        |
| pdf            |      4.4776 |      4.5    |       0      |   0      | True        |
| qmf            |      3.9519 |      4.1667 |       0      |   0      | True        |
| tmc            |      3.3856 |      3.5833 |       0.0003 |   0.0017 | True        |

## bacc, regime aug_ln20

Friedman chi2 76.08, p 9.66e-13, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): rgate10 2.21, gate 3.17, late_avg 4.12, consensus_mreg 5.54, tmc 5.88, qmf 6.00, mgcecdl 6.08, pdf 7.17, hgb 7.29, concat 7.54

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |      5.362  |      5.3333 |       0      |   0      | True        |
| consensus_mreg |      3.5183 |      3.3333 |       0.0001 |   0.0005 | True        |
| gate           |      2.0212 |      0.9583 |       0.3029 |   0.3029 | False       |
| hgb            |      4.648  |      5.0833 |       0      |   0      | True        |
| late_avg       |      1.9883 |      1.9167 |       0.0002 |   0.0006 | False       |
| mgcecdl        |      3.5867 |      3.875  |       0.0002 |   0.0006 | True        |
| pdf            |      4.9752 |      4.9583 |       0      |   0      | True        |
| qmf            |      3.3452 |      3.7917 |       0      |   0      | True        |
| tmc            |      3.8914 |      3.6667 |       0      |   0      | True        |

## bacc, regime aug_ln40

Friedman chi2 96.11, p 9.61e-17, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): gate 2.83, rgate10 3.00, late_avg 3.92, mgcecdl 4.54, tmc 4.71, qmf 6.25, consensus_mreg 6.46, pdf 6.88, concat 7.42, hgb 9.00

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |      4.8894 |      4.4167 |       0      |   0      | True        |
| consensus_mreg |      4.1082 |      3.4583 |       0.0001 |   0.0004 | True        |
| gate           |      1.106  |     -0.1667 |       0.8553 |   0.8553 | False       |
| hgb            |      7.7996 |      6      |       0      |   0      | True        |
| late_avg       |      1.4804 |      0.9167 |       0.0065 |   0.0195 | False       |
| mgcecdl        |      1.4398 |      1.5417 |       0.2076 |   0.4152 | False       |
| pdf            |      4.2406 |      3.875  |       0      |   0.0001 | True        |
| qmf            |      3.5127 |      3.25   |       0      |   0      | True        |
| tmc            |      2.8128 |      1.7083 |       0.0004 |   0.0015 | False       |

## nll, regime aug

Friedman chi2 134.10, p 1.7e-24, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): gate 2.88, rgate10 3.33, late_avg 3.54, qmf 3.62, consensus_mreg 4.21, pdf 5.54, concat 6.67, hgb 7.33, tmc 7.88, mgcecdl 10.00

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |     -0.0777 |      3.3333 |       0      |   0      | True        |
| consensus_mreg |     -0.0061 |      0.875  |       0.1208 |   0.3625 | False       |
| gate           |     -0.0148 |     -0.4583 |       0.7469 |   0.7469 | False       |
| hgb            |     -0.1356 |      4      |       0      |   0      | True        |
| late_avg       |     -0.0093 |      0.2083 |       0.0604 |   0.2417 | False       |
| mgcecdl        |     -0.7996 |      6.6667 |       0      |   0      | True        |
| pdf            |     -0.0203 |      2.2083 |       0.0035 |   0.0175 | False       |
| qmf            |     -0.002  |      0.2917 |       0.2076 |   0.4152 | False       |
| tmc            |     -0.1003 |      4.5417 |       0.0001 |   0.0004 | True        |

## nll, regime clean

Friedman chi2 70.48, p 1.22e-11, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): rgate10 3.67, late_avg 3.96, consensus_mreg 4.42, pdf 4.88, tmc 4.96, hgb 5.17, concat 5.46, gate 6.12, qmf 6.71, mgcecdl 9.67

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |     -0.081  |      1.7917 |       0.0604 |   0.3021 | False       |
| consensus_mreg |     -0.0917 |      0.75   |       0.1974 |   0.7895 | False       |
| gate           |     -0.3683 |      2.4583 |       0.0006 |   0.0045 | False       |
| hgb            |      0.3742 |      1.5    |       0.7048 |   1      | False       |
| late_avg       |     -0.0118 |      0.2917 |       0.4908 |   1      | False       |
| mgcecdl        |     -1.5676 |      6      |       0      |   0      | True        |
| pdf            |     -0.1025 |      1.2083 |       0.0179 |   0.1072 | False       |
| qmf            |     -1.3319 |      3.0417 |       0      |   0.0004 | True        |
| tmc            |      0.4078 |      1.2917 |       0.5088 |   1      | False       |

## nll, regime aug_ln20

Friedman chi2 53.43, p 2.43e-08, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): rgate10 3.04, late_avg 4.00, gate 4.04, hgb 4.88, qmf 4.92, pdf 6.38, tmc 6.58, consensus_mreg 6.96, concat 6.96, mgcecdl 7.25

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |     -0.0554 |      3.9167 |       0      |   0      | True        |
| consensus_mreg |     -0.0467 |      3.9167 |       0.0001 |   0.0008 | True        |
| gate           |     -0.0066 |      1      |       0.178  |   0.1787 | False       |
| hgb            |     -0.0249 |      1.8333 |       0.0179 |   0.0536 | False       |
| late_avg       |     -0.0095 |      0.9583 |       0.0894 |   0.1787 | False       |
| mgcecdl        |     -0.1489 |      4.2083 |       0.0004 |   0.0022 | True        |
| pdf            |     -0.0472 |      3.3333 |       0      |   0      | True        |
| qmf            |     -0.0179 |      1.875  |       0.0087 |   0.0349 | False       |
| tmc            |     -0.0649 |      3.5417 |       0.001  |   0.0048 | True        |

## nll, regime aug_ln40

Friedman chi2 113.25, p 3.19e-20, blocks 24, arms 10; CD 2.77

Mean rank (1 = best): mgcecdl 1.33, rgate10 3.50, gate 3.92, late_avg 4.12, tmc 6.29, hgb 6.38, concat 6.71, qmf 6.83, pdf 7.33, consensus_mreg 8.58

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| concat         |     -0.0335 |      3.2083 |       0      |   0.0001 | True        |
| consensus_mreg |     -0.0572 |      5.0833 |       0      |   0      | True        |
| gate           |      0.0027 |      0.4167 |       1      |   1      | False       |
| hgb            |     -0.0239 |      2.875  |       0.0008 |   0.0034 | True        |
| late_avg       |     -0.003  |      0.625  |       0.0691 |   0.1382 | False       |
| mgcecdl        |      0.1471 |     -2.1667 |       0      |   0.0001 | False       |
| pdf            |     -0.0435 |      3.8333 |       0      |   0.0001 | True        |
| qmf            |     -0.0342 |      3.3333 |       0.0001 |   0.0006 | True        |
| tmc            |     -0.0643 |      2.7917 |       0.0016 |   0.0047 | True        |

## detect_auroc, regime aug

Friedman chi2 52.16, p 1.73e-09, blocks 21, arms 7; CD 1.97

Mean rank (1 = best): rgate10 1.33, consensus_mreg 3.24, tmc 4.05, gate 4.24, pdf 4.52, mgcecdl 5.05, qmf 5.57

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| consensus_mreg |     11.5194 |      1.9048 |       0.0003 |   0.0006 | False       |
| gate           |     23.0572 |      2.9048 |       0.0003 |   0.0006 | True        |
| mgcecdl        |     25.4548 |      3.7143 |       0      |   0      | True        |
| pdf            |     24.1104 |      3.1905 |       0      |   0      | True        |
| qmf            |     30.9214 |      4.2381 |       0      |   0      | True        |
| tmc            |     21.6194 |      2.7143 |       0      |   0      | True        |

## detect_auroc, regime clean

Friedman chi2 47.14, p 1.75e-08, blocks 21, arms 7; CD 1.97

Mean rank (1 = best): rgate10 1.10, gate 4.05, mgcecdl 4.14, consensus_mreg 4.48, tmc 4.48, qmf 4.81, pdf 4.95

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| consensus_mreg |     44.0447 |      3.381  |            0 |        0 | True        |
| gate           |     35.8738 |      2.9524 |            0 |        0 | True        |
| mgcecdl        |     38.0878 |      3.0476 |            0 |        0 | True        |
| pdf            |     46.1491 |      3.8571 |            0 |        0 | True        |
| qmf            |     46.6004 |      3.7143 |            0 |        0 | True        |
| tmc            |     45.2362 |      3.381  |            0 |        0 | True        |

## detect_auroc, regime aug_ln20

Friedman chi2 52.06, p 1.81e-09, blocks 21, arms 7; CD 1.97

Mean rank (1 = best): rgate10 1.29, consensus_mreg 3.43, gate 4.14, tmc 4.24, mgcecdl 4.43, pdf 4.71, qmf 5.76

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| consensus_mreg |     14.5246 |      2.1429 |            0 |   0.0001 | True        |
| gate           |     24.4488 |      2.8571 |            0 |   0.0001 | True        |
| mgcecdl        |     23.1148 |      3.1429 |            0 |   0      | True        |
| pdf            |     24.5072 |      3.4286 |            0 |   0      | True        |
| qmf            |     34.0947 |      4.4762 |            0 |   0      | True        |
| tmc            |     21.4769 |      2.9524 |            0 |   0      | True        |

## detect_auroc, regime aug_ln40

Friedman chi2 44.96, p 4.77e-08, blocks 21, arms 7; CD 1.97

Mean rank (1 = best): rgate10 1.57, consensus_mreg 3.48, mgcecdl 3.86, tmc 4.19, gate 4.52, pdf 4.62, qmf 5.76

| arm            |   mean_diff |   rank_diff |   p_wilcoxon |   p_holm | beyond_cd   |
|:---------------|------------:|------------:|-------------:|---------:|:------------|
| consensus_mreg |     15.9124 |      1.9048 |            0 |   0.0001 | False       |
| gate           |     26.25   |      2.9524 |            0 |   0.0001 | True        |
| mgcecdl        |     21.3756 |      2.2857 |            0 |   0.0001 | True        |
| pdf            |     26.6543 |      3.0476 |            0 |   0      | True        |
| qmf            |     36.5128 |      4.1905 |            0 |   0      | True        |
| tmc            |     21.8394 |      2.619  |            0 |   0      | True        |
