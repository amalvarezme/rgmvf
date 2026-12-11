# Table D1, detection on conditions with no zero-valued view (E-D1)

Arms with no per-view score (late_avg, concat) have n = 0. Mean rank: rank among the arms with a score within each fold x seed pair (1 = highest AUROC), averaged over the pairs.

| Arm                     | Dataset                         | Regime   | Condition   |   Detection AUROC mean |    sd |   Mean rank |   n |
|:------------------------|:--------------------------------|:---------|:------------|-----------------------:|------:|------------:|----:|
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  89.25 |  0.17 |        1.32 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  61.51 |  5.87 |        4.56 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  40.06 |  3.11 |        6.96 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  53.02 |  5.9  |        5.76 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  77    |  6.14 |        2.92 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  85.81 |  6.12 |        1.8  |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug      | drift1      |                  59.77 |  5    |        4.68 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  88.56 |  0.32 |        1.4  |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  61.26 |  6.02 |        4.48 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  39.67 |  2.96 |        6.96 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  52.29 |  5.8  |        5.8  |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  76.75 |  6    |        2.96 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  86.08 |  6.14 |        1.68 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug      | drift3      |                  58.28 |  5.78 |        4.72 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  87.63 |  0.23 |        1.36 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  82.6  |  3.58 |        3    |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  39.57 |  1.91 |        7    |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  72.69 |  3.64 |        5.72 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  82.89 |  4.8  |        3    |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  84.09 |  3.88 |        2.8  |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug      | gauss1      |                  74.35 |  2.07 |        5.12 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  87.5  |  0.26 |        1.36 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  82.58 |  3.51 |        3.08 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  39.65 |  1.75 |        7    |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  72.71 |  3.59 |        5.8  |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  82.57 |  4.84 |        3.16 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  84.3  |  4.01 |        2.68 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug      | gauss3      |                  76.51 |  2.45 |        4.92 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  56.17 |  0.83 |        1.96 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  50.1  |  0.55 |        5.6  |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  50.13 |  0.63 |        5.2  |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  51.03 |  0.57 |        3.08 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  50.07 |  0.55 |        5.44 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  49.97 |  0.55 |        5.68 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug      | swap1       |                  58.15 |  0.76 |        1.04 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  89.32 |  0.17 |        1.4  |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  62.25 | 17.24 |        4.52 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  38.19 |  4.13 |        6.92 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  51.88 |  5.71 |        5.6  |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  81.33 |  4.29 |        2.84 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  86.95 |  4    |        1.84 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift1      |                  57.57 |  7    |        4.88 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  89.07 |  0.21 |        1.52 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  62.13 | 17.16 |        4.44 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  37.91 |  4.18 |        6.8  |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  50.99 |  6.17 |        5.68 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  81.22 |  4.48 |        2.84 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  87.8  |  3.59 |        1.72 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln20 | drift3      |                  56.15 |  8.47 |        5    |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  87.54 |  0.25 |        1.4  |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  78.36 | 16.57 |        3.44 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  37.41 |  2.22 |        6.96 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  69.38 |  4.07 |        5.68 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  86.1  |  3.31 |        2.4  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  83.27 |  2.48 |        3.08 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss1      |                  73.36 |  2.46 |        5.04 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  87.52 |  0.25 |        1.36 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  78.25 | 16.48 |        3.6  |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  37.47 |  2.16 |        6.96 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  69.2  |  4.23 |        5.84 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  85.74 |  3.37 |        2.52 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  83.6  |  2.39 |        2.96 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln20 | gauss3      |                  75.21 |  3.28 |        4.76 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  53.68 |  0.65 |        1.96 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  50.11 |  0.46 |        5.2  |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  50.14 |  0.64 |        4.96 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  50.83 |  0.65 |        3.36 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  49.98 |  0.47 |        5.8  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  49.98 |  0.56 |        5.68 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln20 | swap1       |                  56.58 |  1.15 |        1.04 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  89.24 |  0.16 |        1.48 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  75.4  | 18.04 |        2.96 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  36.59 |  7.13 |        6.84 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  46.63 |  7.34 |        5.76 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  83.56 |  5.18 |        2.56 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  78.04 |  5.01 |        3.2  |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift1      |                  53.28 |  7.45 |        5.2  |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  89.1  |  0.21 |        1.44 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  75.31 | 18.22 |        3    |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  36.5  |  7.33 |        6.8  |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  44.86 |  8.65 |        5.76 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  83.22 |  5.25 |        2.72 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  80    |  4.96 |        3.04 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln40 | drift3      |                  51.52 |  8.2  |        5.24 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  87.44 |  0.22 |        1.8  |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  76.58 |  7.23 |        3.56 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  37.7  |  5.48 |        6.92 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  58.81 |  8.46 |        6.08 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  89.59 |  3.75 |        1.36 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  77.64 |  2.72 |        3.44 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss1      |                  67.65 |  5.44 |        4.84 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  87.47 |  0.21 |        1.8  |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  76.47 |  7.32 |        3.6  |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  37.76 |  5.31 |        6.92 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  58.13 |  9.08 |        6.04 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  89.22 |  3.87 |        1.4  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  78.55 |  2.69 |        3.4  |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln40 | gauss3      |                  67.64 |  6.38 |        4.84 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  52.54 |  0.6  |        1.92 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  49.97 |  0.49 |        5.68 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  50.16 |  0.57 |        5    |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  50.8  |  0.61 |        3.44 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  49.9  |  0.46 |        5.8  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  50.22 |  0.56 |        5.08 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | aug_ln40 | swap1       |                  56.17 |  2.04 |        1.08 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  88.59 |  0.3  |        1    |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  32.16 | 13.37 |        3.56 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  12.6  |  4.71 |        5.88 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  12.19 |  4.01 |        5.88 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  36.75 | 16.91 |        3.24 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  50.89 | 13.4  |        2.52 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | clean    | drift1      |                  11.63 |  3.64 |        5.92 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  87.9  |  0.71 |        1    |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  31.85 | 13.26 |        3.64 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  12.4  |  4.82 |        6.04 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  11.46 |  3.29 |        6.08 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  38    | 15.76 |        3.24 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  52.06 | 12.72 |        2.44 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | clean    | drift3      |                  13.77 |  3.92 |        5.56 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  86.91 |  0.28 |        1    |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  43.91 | 12.25 |        2.92 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  12.39 |  1.66 |        6.68 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  21.14 |  3.66 |        4.96 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  45.65 | 11.67 |        2.96 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  41.28 |  6.59 |        3.24 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | clean    | gauss1      |                  13.82 |  1.71 |        6.24 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  85.88 |  0.42 |        1    |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  43.94 | 12.26 |        2.96 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  12.45 |  1.58 |        6.8  |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  18.26 |  2.31 |        4.96 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  47.97 |  8.95 |        2.92 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  44.17 |  5.13 |        3.24 |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | clean    | gauss3      |                  14.82 |  1.37 |        6.12 |  25 |
| rgate10 failure channel | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  58.04 |  0.7  |        1.12 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  50.15 |  0.48 |        5.16 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  50.19 |  0.57 |        5    |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  51.03 |  0.53 |        3.04 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  50.06 |  0.5  |        5.4  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  49.77 |  0.61 |        6.4  |  25 |
| late_avg                | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                        |       |             |   0 |
| concat                  | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                        |       |             |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | clean    | swap1       |                  56.88 |  0.96 |        1.88 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug      | drift1      |                  97.39 |  0.35 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug      | drift1      |                  70.21 |  5.63 |        5.44 |  25 |
| QMF                     | forage-grasses-drought          | aug      | drift1      |                  69.84 |  4.61 |        5.52 |  25 |
| PDF                     | forage-grasses-drought          | aug      | drift1      |                  71.15 |  4.11 |        5.48 |  25 |
| gate                    | forage-grasses-drought          | aug      | drift1      |                  90.7  |  2.92 |        2.04 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug      | drift1      |                  70.03 | 13.7  |        5.44 |  25 |
| late_avg                | forage-grasses-drought          | aug      | drift1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug      | drift1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug      | drift1      |                  85.16 |  2.59 |        3.08 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug      | drift5      |                  95.58 |  0.9  |        1.04 |  25 |
| TMC                     | forage-grasses-drought          | aug      | drift5      |                  70.14 |  5.54 |        5.48 |  25 |
| QMF                     | forage-grasses-drought          | aug      | drift5      |                  70.1  |  4.39 |        5.44 |  25 |
| PDF                     | forage-grasses-drought          | aug      | drift5      |                  70.84 |  3.22 |        5.44 |  25 |
| gate                    | forage-grasses-drought          | aug      | drift5      |                  90.89 |  2.9  |        2    |  25 |
| mgcecdl                 | forage-grasses-drought          | aug      | drift5      |                  67.74 | 15.45 |        5.24 |  25 |
| late_avg                | forage-grasses-drought          | aug      | drift5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug      | drift5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug      | drift5      |                  81.54 |  3.98 |        3.36 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug      | gauss1      |                  95.1  |  0.56 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug      | gauss1      |                  80.78 |  4.87 |        5.12 |  25 |
| QMF                     | forage-grasses-drought          | aug      | gauss1      |                  75.51 |  5.46 |        6.4  |  25 |
| PDF                     | forage-grasses-drought          | aug      | gauss1      |                  82.13 |  3.19 |        4.92 |  25 |
| gate                    | forage-grasses-drought          | aug      | gauss1      |                  88.72 |  2.53 |        3.08 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug      | gauss1      |                  75.2  | 12.58 |        5.4  |  25 |
| late_avg                | forage-grasses-drought          | aug      | gauss1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug      | gauss1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug      | gauss1      |                  91.78 |  1.52 |        2.08 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug      | gauss5      |                  94.57 |  0.4  |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug      | gauss5      |                  80.53 |  5.18 |        5.16 |  25 |
| QMF                     | forage-grasses-drought          | aug      | gauss5      |                  75.59 |  5.09 |        6.32 |  25 |
| PDF                     | forage-grasses-drought          | aug      | gauss5      |                  81.12 |  2.63 |        5    |  25 |
| gate                    | forage-grasses-drought          | aug      | gauss5      |                  88.87 |  2.43 |        2.92 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug      | gauss5      |                  74.19 | 13.48 |        5.44 |  25 |
| late_avg                | forage-grasses-drought          | aug      | gauss5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug      | gauss5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug      | gauss5      |                  91.48 |  1.74 |        2.16 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug      | swap1       |                  66.79 |  4.42 |        2.2  |  25 |
| TMC                     | forage-grasses-drought          | aug      | swap1       |                  57.07 |  0.98 |        3.92 |  25 |
| QMF                     | forage-grasses-drought          | aug      | swap1       |                  49.2  |  2.17 |        6.28 |  25 |
| PDF                     | forage-grasses-drought          | aug      | swap1       |                  59.95 |  1    |        2.88 |  25 |
| gate                    | forage-grasses-drought          | aug      | swap1       |                  48.26 |  1.84 |        6.56 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug      | swap1       |                  51.62 |  1.15 |        5.16 |  25 |
| late_avg                | forage-grasses-drought          | aug      | swap1       |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug      | swap1       |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug      | swap1       |                  83.54 |  2.8  |        1    |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln20 | drift1      |                  97.38 |  0.35 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln20 | drift1      |                  74.69 |  4.65 |        5.12 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln20 | drift1      |                  66.62 |  5.29 |        6.56 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln20 | drift1      |                  69.25 |  4.84 |        6.08 |  25 |
| gate                    | forage-grasses-drought          | aug_ln20 | drift1      |                  83.79 |  4.7  |        2.96 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln20 | drift1      |                  83.33 |  3.99 |        3.32 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln20 | drift1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln20 | drift1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln20 | drift1      |                  85.06 |  5.45 |        2.96 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln20 | drift5      |                  96.41 |  0.5  |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln20 | drift5      |                  74.52 |  3.92 |        5    |  25 |
| QMF                     | forage-grasses-drought          | aug_ln20 | drift5      |                  66.8  |  5.16 |        6.56 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln20 | drift5      |                  68.74 |  4.64 |        6.08 |  25 |
| gate                    | forage-grasses-drought          | aug_ln20 | drift5      |                  84.19 |  4.73 |        2.72 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln20 | drift5      |                  83.5  |  4.33 |        3.12 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln20 | drift5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln20 | drift5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln20 | drift5      |                  81.39 |  6.39 |        3.52 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln20 | gauss1      |                  94.98 |  0.56 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln20 | gauss1      |                  83.93 |  2.68 |        4.28 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln20 | gauss1      |                  67.69 |  3.53 |        6.96 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln20 | gauss1      |                  78.05 |  3.06 |        5.84 |  25 |
| gate                    | forage-grasses-drought          | aug_ln20 | gauss1      |                  85.06 |  3.51 |        3.88 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln20 | gauss1      |                  85.46 |  3.5  |        3.84 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln20 | gauss1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln20 | gauss1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln20 | gauss1      |                  90.66 |  1.94 |        2.2  |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln20 | gauss5      |                  94.65 |  0.41 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln20 | gauss5      |                  84.02 |  2.12 |        4.24 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln20 | gauss5      |                  67.69 |  3.23 |        7    |  25 |
| PDF                     | forage-grasses-drought          | aug_ln20 | gauss5      |                  77.16 |  2.83 |        5.96 |  25 |
| gate                    | forage-grasses-drought          | aug_ln20 | gauss5      |                  85.26 |  3.45 |        3.72 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln20 | gauss5      |                  85.45 |  3.75 |        3.76 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln20 | gauss5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln20 | gauss5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln20 | gauss5      |                  89.75 |  2.26 |        2.32 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln20 | swap1       |                  64.05 |  1.84 |        2    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln20 | swap1       |                  56.99 |  1.36 |        4    |  25 |
| QMF                     | forage-grasses-drought          | aug_ln20 | swap1       |                  47.33 |  1.7  |        6.76 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln20 | swap1       |                  60.16 |  1.16 |        3    |  25 |
| gate                    | forage-grasses-drought          | aug_ln20 | swap1       |                  50.5  |  1.47 |        5.52 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln20 | swap1       |                  50.17 |  1.28 |        5.72 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln20 | swap1       |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln20 | swap1       |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln20 | swap1       |                  75.22 |  3.54 |        1    |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln40 | drift1      |                  97.68 |  0.28 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln40 | drift1      |                  80.47 | 17.91 |        3.64 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln40 | drift1      |                  56.75 |  8.92 |        6.64 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln40 | drift1      |                  64.06 |  8.45 |        6.12 |  25 |
| gate                    | forage-grasses-drought          | aug_ln40 | drift1      |                  79.22 |  6.73 |        4.52 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln40 | drift1      |                  89.51 |  2.89 |        2.56 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln40 | drift1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln40 | drift1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln40 | drift1      |                  84.36 |  6.84 |        3.52 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln40 | drift5      |                  97.45 |  0.42 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln40 | drift5      |                  80.47 | 17.86 |        3.68 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln40 | drift5      |                  56.81 |  8.53 |        6.64 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln40 | drift5      |                  63.78 | 10.29 |        6.12 |  25 |
| gate                    | forage-grasses-drought          | aug_ln40 | drift5      |                  79.4  |  6.42 |        4.36 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln40 | drift5      |                  89.51 |  3.15 |        2.52 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln40 | drift5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln40 | drift5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln40 | drift5      |                  82.09 |  7.51 |        3.68 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln40 | gauss1      |                  95.05 |  0.53 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln40 | gauss1      |                  82.79 | 16.3  |        3.92 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln40 | gauss1      |                  57.65 |  6.62 |        6.96 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln40 | gauss1      |                  73.65 |  8.86 |        5.72 |  25 |
| gate                    | forage-grasses-drought          | aug_ln40 | gauss1      |                  82.57 |  3.59 |        4.8  |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln40 | gauss1      |                  90.57 |  2.01 |        2.48 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln40 | gauss1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln40 | gauss1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln40 | gauss1      |                  88.24 |  4.67 |        3.12 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln40 | gauss5      |                  94.97 |  0.36 |        1    |  25 |
| TMC                     | forage-grasses-drought          | aug_ln40 | gauss5      |                  82.85 | 16.16 |        3.84 |  25 |
| QMF                     | forage-grasses-drought          | aug_ln40 | gauss5      |                  57.72 |  6.17 |        6.92 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln40 | gauss5      |                  73.36 | 10.33 |        5.84 |  25 |
| gate                    | forage-grasses-drought          | aug_ln40 | gauss5      |                  82.69 |  2.97 |        4.84 |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln40 | gauss5      |                  90.8  |  1.8  |        2.44 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln40 | gauss5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln40 | gauss5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln40 | gauss5      |                  87.43 |  5.29 |        3.12 |  25 |
| rgate10 failure channel | forage-grasses-drought          | aug_ln40 | swap1       |                  59.12 |  2.13 |        2.6  |  25 |
| TMC                     | forage-grasses-drought          | aug_ln40 | swap1       |                  55.19 |  2.08 |        4    |  25 |
| QMF                     | forage-grasses-drought          | aug_ln40 | swap1       |                  49.89 |  2.7  |        6.08 |  25 |
| PDF                     | forage-grasses-drought          | aug_ln40 | swap1       |                  59.94 |  1.22 |        2.36 |  25 |
| gate                    | forage-grasses-drought          | aug_ln40 | swap1       |                  51.09 |  1.73 |        5.4  |  25 |
| mgcecdl                 | forage-grasses-drought          | aug_ln40 | swap1       |                  49.88 |  1.44 |        6.28 |  25 |
| late_avg                | forage-grasses-drought          | aug_ln40 | swap1       |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | aug_ln40 | swap1       |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | aug_ln40 | swap1       |                  67.63 |  5.39 |        1.28 |  25 |
| rgate10 failure channel | forage-grasses-drought          | clean    | drift1      |                  97.61 |  0.32 |        1    |  25 |
| TMC                     | forage-grasses-drought          | clean    | drift1      |                  40.94 |  5.87 |        3.4  |  25 |
| QMF                     | forage-grasses-drought          | clean    | drift1      |                  36.05 | 12.29 |        4.2  |  25 |
| PDF                     | forage-grasses-drought          | clean    | drift1      |                  24.25 |  4.38 |        6.16 |  25 |
| gate                    | forage-grasses-drought          | clean    | drift1      |                  52.18 |  7.95 |        2.4  |  25 |
| mgcecdl                 | forage-grasses-drought          | clean    | drift1      |                  25.11 |  7.3  |        6.04 |  25 |
| late_avg                | forage-grasses-drought          | clean    | drift1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | clean    | drift1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | clean    | drift1      |                  32.02 | 11.05 |        4.8  |  25 |
| rgate10 failure channel | forage-grasses-drought          | clean    | drift5      |                  92.94 |  2.26 |        1    |  25 |
| TMC                     | forage-grasses-drought          | clean    | drift5      |                  40.65 |  5.27 |        3.6  |  25 |
| QMF                     | forage-grasses-drought          | clean    | drift5      |                  36.33 | 12.03 |        4.16 |  25 |
| PDF                     | forage-grasses-drought          | clean    | drift5      |                  23.15 |  4.2  |        6.28 |  25 |
| gate                    | forage-grasses-drought          | clean    | drift5      |                  53.49 |  7.08 |        2.24 |  25 |
| mgcecdl                 | forage-grasses-drought          | clean    | drift5      |                  30.52 |  7.12 |        5    |  25 |
| late_avg                | forage-grasses-drought          | clean    | drift5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | clean    | drift5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | clean    | drift5      |                  26.3  |  8.85 |        5.72 |  25 |
| rgate10 failure channel | forage-grasses-drought          | clean    | gauss1      |                  94.35 |  0.6  |        1    |  25 |
| TMC                     | forage-grasses-drought          | clean    | gauss1      |                  36.91 |  3.95 |        3.04 |  25 |
| QMF                     | forage-grasses-drought          | clean    | gauss1      |                  26.94 |  7.45 |        5.12 |  25 |
| PDF                     | forage-grasses-drought          | clean    | gauss1      |                  20.21 |  2.31 |        6.6  |  25 |
| gate                    | forage-grasses-drought          | clean    | gauss1      |                  47.66 |  7.33 |        2.2  |  25 |
| mgcecdl                 | forage-grasses-drought          | clean    | gauss1      |                  26.77 |  5.69 |        5.16 |  25 |
| late_avg                | forage-grasses-drought          | clean    | gauss1      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | clean    | gauss1      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | clean    | gauss1      |                  30.3  | 10.89 |        4.88 |  25 |
| rgate10 failure channel | forage-grasses-drought          | clean    | gauss5      |                  90.78 |  1.49 |        1    |  25 |
| TMC                     | forage-grasses-drought          | clean    | gauss5      |                  37    |  3.81 |        3.68 |  25 |
| QMF                     | forage-grasses-drought          | clean    | gauss5      |                  26.9  |  7.44 |        5.36 |  25 |
| PDF                     | forage-grasses-drought          | clean    | gauss5      |                  18.96 |  2.79 |        6.64 |  25 |
| gate                    | forage-grasses-drought          | clean    | gauss5      |                  49.65 |  4.84 |        2.12 |  25 |
| mgcecdl                 | forage-grasses-drought          | clean    | gauss5      |                  39.01 |  3.09 |        3.4  |  25 |
| late_avg                | forage-grasses-drought          | clean    | gauss5      |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | clean    | gauss5      |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | clean    | gauss5      |                  23.45 |  8.09 |        5.8  |  25 |
| rgate10 failure channel | forage-grasses-drought          | clean    | swap1       |                  75.14 |  4.65 |        1.48 |  25 |
| TMC                     | forage-grasses-drought          | clean    | swap1       |                  57.29 |  1.4  |        4.08 |  25 |
| QMF                     | forage-grasses-drought          | clean    | swap1       |                  50.23 |  3.32 |        6.2  |  25 |
| PDF                     | forage-grasses-drought          | clean    | swap1       |                  60.26 |  1.09 |        2.96 |  25 |
| gate                    | forage-grasses-drought          | clean    | swap1       |                  48.58 |  2.41 |        6.4  |  25 |
| mgcecdl                 | forage-grasses-drought          | clean    | swap1       |                  52.88 |  3.62 |        5.32 |  25 |
| late_avg                | forage-grasses-drought          | clean    | swap1       |                        |       |             |   0 |
| concat                  | forage-grasses-drought          | clean    | swap1       |                        |       |             |   0 |
| consensus_mreg          | forage-grasses-drought          | clean    | swap1       |                  75.81 |  5.25 |        1.56 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug      | drift1      |                  84.45 |  0.47 |        1.32 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug      | drift1      |                  62.1  |  5.32 |        4    |  25 |
| QMF                     | wheat-breeding-multimodal       | aug      | drift1      |                  57.22 |  2.46 |        5.28 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug      | drift1      |                  54.35 |  4.41 |        6.16 |  25 |
| gate                    | wheat-breeding-multimodal       | aug      | drift1      |                  80.01 |  6.09 |        1.96 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug      | drift1      |                  61.08 | 13.37 |        4.88 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug      | drift1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug      | drift1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug      | drift1      |                  59.75 |  4.15 |        4.4  |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug      | drift3      |                  79    |  1.02 |        1.68 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug      | drift3      |                  62.23 |  5.36 |        4.12 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug      | drift3      |                  57.2  |  2.64 |        5.56 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug      | drift3      |                  54.68 |  4.61 |        6.12 |  25 |
| gate                    | wheat-breeding-multimodal       | aug      | drift3      |                  79.91 |  6.4  |        1.6  |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug      | drift3      |                  61.13 | 14.8  |        4.96 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug      | drift3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug      | drift3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug      | drift3      |                  63.59 |  5.26 |        3.96 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug      | gauss1      |                  84.11 |  0.59 |        2.92 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug      | gauss1      |                  87.07 |  3.17 |        2.12 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug      | gauss1      |                  60.63 |  1.44 |        6.92 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug      | gauss1      |                  71.86 |  2.2  |        5.48 |  25 |
| gate                    | wheat-breeding-multimodal       | aug      | gauss1      |                  89.97 |  3.19 |        1.24 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug      | gauss1      |                  75.57 |  8.25 |        4.56 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug      | gauss1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug      | gauss1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug      | gauss1      |                  73.8  |  2.33 |        4.76 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug      | gauss3      |                  80.75 |  1.24 |        3.52 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug      | gauss3      |                  87.19 |  2.8  |        2.04 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug      | gauss3      |                  60.85 |  1.58 |        6.88 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug      | gauss3      |                  72.02 |  2.06 |        5.56 |  25 |
| gate                    | wheat-breeding-multimodal       | aug      | gauss3      |                  90.36 |  3.37 |        1.2  |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug      | gauss3      |                  75.4  |  9.76 |        4.48 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug      | gauss3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug      | gauss3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug      | gauss3      |                  78.14 |  2.9  |        4.32 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug      | swap1       |                  63.01 |  1.16 |        1    |  25 |
| TMC                     | wheat-breeding-multimodal       | aug      | swap1       |                  51.9  |  0.95 |        3.28 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug      | swap1       |                  50.81 |  1    |        4.44 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug      | swap1       |                  54.16 |  1.07 |        2.04 |  25 |
| gate                    | wheat-breeding-multimodal       | aug      | swap1       |                  48.25 |  1.37 |        6.2  |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug      | swap1       |                  50.06 |  2.61 |        4.68 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug      | swap1       |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug      | swap1       |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug      | swap1       |                  47.2  |  3.08 |        6.36 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  86.73 |  0.44 |        1.24 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  71.65 |  7.71 |        3.24 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  48.91 |  4.51 |        6.84 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  55.71 |  4.58 |        5.4  |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  76.46 |  7.07 |        2.6  |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  70.23 | 15.56 |        3.72 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln20 | drift1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln20 | drift1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln20 | drift1      |                  59    |  4.99 |        4.96 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  83.13 |  1.18 |        1.72 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  71.67 |  7.68 |        3.16 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  48.9  |  4.7  |        6.84 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  55.7  |  4.68 |        5.64 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  76.72 |  7.2  |        2.68 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  71.87 | 17.5  |        3.52 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln20 | drift3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln20 | drift3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln20 | drift3      |                  64.48 |  5.88 |        4.44 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  85.57 |  0.49 |        3.24 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  88.5  |  2.19 |        1.88 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  53.18 |  2.45 |        7    |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  72.62 |  2.79 |        5.16 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  91.51 |  3.59 |        1.4  |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  79.99 |  6.44 |        3.8  |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln20 | gauss1      |                  72.12 |  2.7  |        5.52 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  84.45 |  0.72 |        3.32 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  88.62 |  2.19 |        1.84 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  53.5  |  2.49 |        7    |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  73.26 |  2.43 |        5.72 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  91.9  |  3.61 |        1.48 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  80.86 |  6.86 |        3.8  |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln20 | gauss3      |                  76.76 |  3.19 |        4.84 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  60.5  |  1.22 |        1    |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  50.94 |  1    |        3.72 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  50.65 |  1    |        4.16 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  54.08 |  1.09 |        2.04 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  49.56 |  1.63 |        5.08 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  47.82 |  3.28 |        5.44 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln20 | swap1       |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln20 | swap1       |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln20 | swap1       |                  43.92 |  4.39 |        6.56 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  87.77 |  0.3  |        1.52 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  77.65 | 10.26 |        3.16 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  43.88 |  4.57 |        7    |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  57.23 |  5.25 |        5.56 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  77.83 |  7.71 |        3.36 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  84.33 |  4.97 |        2.16 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln40 | drift1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln40 | drift1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln40 | drift1      |                  58.8  |  7.09 |        5.24 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  86.58 |  0.75 |        1.88 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  77.74 | 10.23 |        3.2  |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  43.88 |  4.69 |        7    |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  57.8  |  5.59 |        5.72 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  77.77 |  8.02 |        3.32 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  87.46 |  5.23 |        1.84 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln40 | drift3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln40 | drift3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln40 | drift3      |                  61.55 |  8.37 |        5.04 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  85.89 |  0.45 |        2.84 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  87.26 |  3.49 |        2.32 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  50.43 |  3.18 |        7    |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  72.46 |  3.42 |        5.48 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  87.38 |  3.44 |        2.28 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  87.12 |  2.43 |        2.56 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln40 | gauss1      |                  71.42 |  4.26 |        5.52 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  85.58 |  0.52 |        3.12 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  87.46 |  3.4  |        2.4  |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  50.79 |  2.69 |        7    |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  73.89 |  3.08 |        5.56 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  86.99 |  3.4  |        2.6  |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  88.71 |  2.69 |        1.88 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln40 | gauss3      |                  74.47 |  4.2  |        5.44 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  56.7  |  1.1  |        1.16 |  25 |
| TMC                     | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  50.06 |  1.25 |        4.68 |  25 |
| QMF                     | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  50.83 |  1.07 |        3.88 |  25 |
| PDF                     | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  53.12 |  1.23 |        2.24 |  25 |
| gate                    | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  49.83 |  1.43 |        4.92 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  44.78 |  1.58 |        6.72 |  25 |
| late_avg                | wheat-breeding-multimodal       | aug_ln40 | swap1       |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | aug_ln40 | swap1       |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | aug_ln40 | swap1       |                  49.38 |  6.88 |        4.4  |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | clean    | drift1      |                  79.56 |  0.59 |        1.04 |  25 |
| TMC                     | wheat-breeding-multimodal       | clean    | drift1      |                  23.13 |  6.1  |        5.24 |  25 |
| QMF                     | wheat-breeding-multimodal       | clean    | drift1      |                  22.19 |  6.77 |        5.36 |  25 |
| PDF                     | wheat-breeding-multimodal       | clean    | drift1      |                  18.91 |  5.06 |        6.28 |  25 |
| gate                    | wheat-breeding-multimodal       | clean    | drift1      |                  66.76 |  9.59 |        2.04 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | clean    | drift1      |                  51.56 | 10.94 |        3.04 |  25 |
| late_avg                | wheat-breeding-multimodal       | clean    | drift1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | clean    | drift1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | clean    | drift1      |                  23.89 |  6.66 |        5    |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | clean    | drift3      |                  75.47 |  0.94 |        1.2  |  25 |
| TMC                     | wheat-breeding-multimodal       | clean    | drift3      |                  23.22 |  6.01 |        5.08 |  25 |
| QMF                     | wheat-breeding-multimodal       | clean    | drift3      |                  22.18 |  6.81 |        5.08 |  25 |
| PDF                     | wheat-breeding-multimodal       | clean    | drift3      |                  18.06 |  4.65 |        5.96 |  25 |
| gate                    | wheat-breeding-multimodal       | clean    | drift3      |                  66.67 |  9.69 |        1.84 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | clean    | drift3      |                  52.27 |  9.9  |        2.96 |  25 |
| late_avg                | wheat-breeding-multimodal       | clean    | drift3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | clean    | drift3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | clean    | drift3      |                  19.02 |  5.09 |        5.88 |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | clean    | gauss1      |                  79.44 |  0.58 |        1    |  25 |
| TMC                     | wheat-breeding-multimodal       | clean    | gauss1      |                  29.85 |  2.49 |        3.84 |  25 |
| QMF                     | wheat-breeding-multimodal       | clean    | gauss1      |                  21.22 |  3.17 |        6.2  |  25 |
| PDF                     | wheat-breeding-multimodal       | clean    | gauss1      |                  21.93 |  1.94 |        5.92 |  25 |
| gate                    | wheat-breeding-multimodal       | clean    | gauss1      |                  55.18 |  9.17 |        2.12 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | clean    | gauss1      |                  43.21 | 10.76 |        3.32 |  25 |
| late_avg                | wheat-breeding-multimodal       | clean    | gauss1      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | clean    | gauss1      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | clean    | gauss1      |                  22.15 |  4.02 |        5.6  |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | clean    | gauss3      |                  76.04 |  0.67 |        1    |  25 |
| TMC                     | wheat-breeding-multimodal       | clean    | gauss3      |                  30.14 |  2.41 |        3.92 |  25 |
| QMF                     | wheat-breeding-multimodal       | clean    | gauss3      |                  21.4  |  3.18 |        5.68 |  25 |
| PDF                     | wheat-breeding-multimodal       | clean    | gauss3      |                  21.2  |  1.86 |        5.72 |  25 |
| gate                    | wheat-breeding-multimodal       | clean    | gauss3      |                  55.81 |  8    |        2.12 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | clean    | gauss3      |                  44.87 |  7.31 |        2.96 |  25 |
| late_avg                | wheat-breeding-multimodal       | clean    | gauss3      |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | clean    | gauss3      |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | clean    | gauss3      |                  19.03 |  2.64 |        6.6  |  25 |
| rgate10 failure channel | wheat-breeding-multimodal       | clean    | swap1       |                  64.52 |  0.94 |        1.12 |  25 |
| TMC                     | wheat-breeding-multimodal       | clean    | swap1       |                  52.3  |  1.04 |        4.16 |  25 |
| QMF                     | wheat-breeding-multimodal       | clean    | swap1       |                  50.52 |  1.03 |        5.4  |  25 |
| PDF                     | wheat-breeding-multimodal       | clean    | swap1       |                  54.28 |  1.26 |        2.96 |  25 |
| gate                    | wheat-breeding-multimodal       | clean    | swap1       |                  48.29 |  1.13 |        6.84 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | clean    | swap1       |                  50.21 |  1.6  |        5.6  |  25 |
| late_avg                | wheat-breeding-multimodal       | clean    | swap1       |                        |       |             |   0 |
| concat                  | wheat-breeding-multimodal       | clean    | swap1       |                        |       |             |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | clean    | swap1       |                  60.68 |  3.86 |        1.92 |  25 |
