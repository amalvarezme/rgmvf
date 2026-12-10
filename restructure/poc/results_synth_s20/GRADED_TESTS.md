# Graded synthetic set: paired Wilcoxon tests

Seeds: 20 (42, 123, 456, 789, 1024, 2001, 2002, 2003, 2004, 2005, 2006, 2007, 2008, 2009, 2010, 2011, 2012, 2013, 2014, 2015). Two-sided Wilcoxon signed-rank of rgate10 vs each arm over seeds; Holm within each metric.

## Mean (sd) over seeds

|                                     |   mean |   std |   count |
|:------------------------------------|-------:|------:|--------:|
| ('bayes', 'auroc_bad')              |  83.56 |  1.45 |      20 |
| ('bayes', 'auroc_mislead')          |  73.24 |  2.78 |      20 |
| ('bayes', 'auroc_noise')            |  94.15 |  0.55 |      20 |
| ('bayes', 'bacc')                   |  74.36 |  2.82 |      20 |
| ('consensus_mreg', 'auroc_bad')     |  63.54 |  2.33 |      20 |
| ('consensus_mreg', 'auroc_mislead') |  61.16 |  3.49 |      20 |
| ('consensus_mreg', 'auroc_noise')   |  75.19 |  1.77 |      20 |
| ('consensus_mreg', 'bacc')          |  71.69 |  2.95 |      20 |
| ('gate', 'auroc_bad')               |  67.99 |  2.34 |      20 |
| ('gate', 'auroc_mislead')           |  50.14 |  0.96 |      20 |
| ('gate', 'auroc_noise')             |  82.31 |  4.05 |      20 |
| ('gate', 'bacc')                    |  71.52 |  2.95 |      20 |
| ('late_avg', 'bacc')                |  71.88 |  3.01 |      20 |
| ('oracle', 'bacc')                  |  85.55 |  3.26 |      20 |
| ('poe_agree', 'auroc_bad')          |  80.5  |  1.19 |      20 |
| ('poe_agree', 'auroc_mislead')      |  64.97 |  2.09 |      20 |
| ('poe_agree', 'auroc_noise')        |  94.34 |  0.59 |      20 |
| ('poe_agree', 'bacc')               |  71.59 |  3.03 |      20 |
| ('qmf', 'auroc_bad')                |  51.08 |  3.52 |      20 |
| ('qmf', 'auroc_mislead')            |  50.27 |  0.97 |      20 |
| ('qmf', 'auroc_noise')              |  57.02 |  6.41 |      20 |
| ('qmf', 'bacc')                     |  69.83 |  2.91 |      20 |
| ('rgate10', 'auroc_bad')            |  78.21 |  0.89 |      20 |
| ('rgate10', 'auroc_mislead')        |  58.8  |  1.46 |      20 |
| ('rgate10', 'auroc_noise')          |  94.59 |  0.59 |      20 |
| ('rgate10', 'bacc')                 |  70.83 |  2.97 |      20 |
| ('rgate9_vdrop', 'auroc_bad')       |  61.98 |  1.77 |      20 |
| ('rgate9_vdrop', 'auroc_mislead')   |  52.32 |  3.5  |      20 |
| ('rgate9_vdrop', 'auroc_noise')     |  75.22 |  1.46 |      20 |
| ('rgate9_vdrop', 'bacc')            |  70.83 |  2.97 |      20 |
| ('tmc', 'auroc_bad')                |  64.32 |  0.78 |      20 |
| ('tmc', 'auroc_mislead')            |  50.25 |  0.68 |      20 |
| ('tmc', 'auroc_noise')              |  82.76 |  1.24 |      20 |
| ('tmc', 'bacc')                     |  71.14 |  3.03 |      20 |

## rgate10 minus arm

| metric        | arm            |   n |   mean_diff |   sd_diff |   wins |      p |   p_holm |
|:--------------|:---------------|----:|------------:|----------:|-------:|-------:|---------:|
| bacc          | bayes          |  20 |     -3.5306 |    1.1394 |      0 | 0      |   0      |
| bacc          | consensus_mreg |  20 |     -0.8626 |    1.0707 |      5 | 0.0027 |   0.014  |
| bacc          | gate           |  20 |     -0.6848 |    1.0538 |      6 | 0.0136 |   0.0545 |
| bacc          | late_avg       |  20 |     -1.0468 |    1.1162 |      4 | 0.0006 |   0.0041 |
| bacc          | oracle         |  20 |    -14.7189 |    1.2486 |      0 | 0      |   0      |
| bacc          | poe_agree      |  20 |     -0.7613 |    1.2724 |      8 | 0.0266 |   0.0799 |
| bacc          | qmf            |  20 |      0.9983 |    1.312  |     16 | 0.0023 |   0.014  |
| bacc          | rgate9_vdrop   |  20 |      0      |    0      |      0 | 1      |   1      |
| bacc          | tmc            |  20 |     -0.3089 |    1.13   |      8 | 0.165  |   0.3299 |
| auroc_bad     | bayes          |  20 |     -5.3493 |    0.8268 |      0 | 0      |   0      |
| auroc_bad     | consensus_mreg |  20 |     14.6744 |    2.0188 |     20 | 0      |   0      |
| auroc_bad     | gate           |  20 |     10.2165 |    2.3171 |     20 | 0      |   0      |
| auroc_bad     | poe_agree      |  20 |     -2.2846 |    0.5582 |      0 | 0      |   0      |
| auroc_bad     | qmf            |  20 |     27.1315 |    3.8144 |     20 | 0      |   0      |
| auroc_bad     | rgate9_vdrop   |  20 |     16.2275 |    1.6846 |     20 | 0      |   0      |
| auroc_bad     | tmc            |  20 |     13.8923 |    1.2862 |     20 | 0      |   0      |
| auroc_noise   | bayes          |  20 |      0.4455 |    0.3978 |     17 | 0.0001 |   0.0001 |
| auroc_noise   | consensus_mreg |  20 |     19.406  |    1.8902 |     20 | 0      |   0      |
| auroc_noise   | gate           |  20 |     12.2838 |    4.1216 |     20 | 0      |   0      |
| auroc_noise   | poe_agree      |  20 |      0.2593 |    0.1696 |     18 | 0      |   0      |
| auroc_noise   | qmf            |  20 |     37.5789 |    6.3573 |     20 | 0      |   0      |
| auroc_noise   | rgate9_vdrop   |  20 |     19.37   |    1.2915 |     20 | 0      |   0      |
| auroc_noise   | tmc            |  20 |     11.8342 |    1.1576 |     20 | 0      |   0      |
| auroc_mislead | bayes          |  20 |    -14.441  |    2.2086 |      0 | 0      |   0      |
| auroc_mislead | consensus_mreg |  20 |     -2.3579 |    3.0788 |      3 | 0.0049 |   0.0049 |
| auroc_mislead | gate           |  20 |      8.6638 |    1.5805 |     20 | 0      |   0      |
| auroc_mislead | poe_agree      |  20 |     -6.1697 |    1.5231 |      0 | 0      |   0      |
| auroc_mislead | qmf            |  20 |      8.5302 |    1.588  |     20 | 0      |   0      |
| auroc_mislead | rgate9_vdrop   |  20 |      6.4866 |    3.0735 |     19 | 0      |   0      |
| auroc_mislead | tmc            |  20 |      8.5503 |    1.7198 |     20 | 0      |   0      |
