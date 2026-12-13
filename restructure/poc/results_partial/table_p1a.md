# Table P1a, detection of a partially missing view

AUROC over the views present in the row; mean and sd over the 25 fold x seed pairs, regime aug.

| Score                   | Dataset                         | Condition       |   Detection AUROC mean |    sd |   n |
|:------------------------|:--------------------------------|:----------------|-----------------------:|------:|----:|
| published score         | cimmyt-wheat-genomics-phenomics | attenuation1    |                  29.39 |  1.22 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | attenuation1    |                  50.93 |  0.74 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | attenuation1    |                  26.88 |  0.69 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | attenuation1    |                  75.62 |  0.73 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | attenuation1    |                  26.99 |  0.61 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | attenuation1    |                  76.35 |  0.7  |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | attenuation1    |                  33.06 |  1.46 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | attenuation1    |                  35.01 |  3.02 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | attenuation1    |                  55.9  |  5.19 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | attenuation1    |                  56.36 |  1.46 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | attenuation1    |                  58.07 |  1.41 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | attenuation1    |                  44.21 |  1.86 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | attenuation1    |                  63.94 |  1.14 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | attenuation1    |                  50    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | drift1          |                  99.08 |  0.13 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | drift1          |                  64.51 |  1.24 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | drift1          |                  98.98 |  0.11 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | drift1          |                  95.36 |  0.34 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | drift1          |                  98.98 |  0.09 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | drift1          |                  95.05 |  0.31 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | drift1          |                  99.11 |  0.18 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | drift1          |                  79.39 |  5.01 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | drift1          |                  64.07 |  6.05 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | drift1          |                  43.4  |  3.33 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | drift1          |                  57.53 |  6.24 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | drift1          |                  86.71 |  5.78 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | drift1          |                  62.89 |  5.15 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | drift1          |                  50    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | drift3          |                  98.45 |  0.34 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | drift3          |                  59.41 |  4.06 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | drift3          |                  98.98 |  0.11 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | drift3          |                  94.73 |  0.6  |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | drift3          |                  98.98 |  0.09 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | drift3          |                  95.1  |  0.36 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | drift3          |                  98.36 |  0.45 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | drift3          |                  78.94 |  4.79 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | drift3          |                  63.85 |  6.19 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | drift3          |                  43.03 |  3.2  |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | drift3          |                  56.82 |  6.16 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | drift3          |                  86.95 |  5.81 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | drift3          |                  61.51 |  6.02 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | drift3          |                  50    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| gate                    | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| TMC                     | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| QMF                     | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| PDF                     | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | dropout1        |                        |       |   0 |
| published score         | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| gate                    | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| TMC                     | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| QMF                     | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| PDF                     | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | dropout3        |                        |       |   0 |
| published score         | cimmyt-wheat-genomics-phenomics | gauss1          |                  97.3  |  0.17 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | gauss1          |                  59.8  |  0.68 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | gauss1          |                  96.97 |  0.18 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | gauss1          |                  93.44 |  0.31 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | gauss1          |                  96.96 |  0.17 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | gauss1          |                  93.03 |  0.29 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | gauss1          |                  97.47 |  0.17 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | gauss1          |                  84.58 |  4.29 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | gauss1          |                  84.57 |  3.22 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | gauss1          |                  42.69 |  2.05 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | gauss1          |                  78.44 |  3.64 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | gauss1          |                  84.98 |  3.84 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | gauss1          |                  77.97 |  2.05 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | gauss1          |                  50    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | gauss3          |                  97.1  |  0.14 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | gauss3          |                  56.87 |  0.52 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | gauss3          |                  96.97 |  0.13 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | gauss3          |                  93.17 |  0.31 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | gauss3          |                  96.96 |  0.12 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | gauss3          |                  93.02 |  0.3  |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | gauss3          |                  97.17 |  0.15 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | gauss3          |                  84.03 |  4.38 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | gauss3          |                  84.53 |  3.16 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | gauss3          |                  42.77 |  1.86 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | gauss3          |                  78.6  |  3.63 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | gauss3          |                  85.14 |  3.98 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | gauss3          |                  80.41 |  2.42 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | gauss3          |                  50    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | partial25_1     |                  42.55 |  0.8  |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | partial25_1     |                  53.1  |  0.69 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | partial25_1     |                  40.41 |  0.42 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | partial25_1     |                  55.12 |  0.91 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | partial25_1     |                  40.42 |  0.42 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | partial25_1     |                  54.55 |  0.9  |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | partial25_1     |                  45.59 |  0.89 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | partial25_1     |                  47.71 |  1.59 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | partial25_1     |                  50.81 |  1.49 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | partial25_1     |                  53.82 |  0.68 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | partial25_1     |                  60.86 |  1.51 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | partial25_1     |                  50.44 |  1.4  |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | partial25_1     |                  60.9  |  1.13 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | partial25_1     |                 100    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | partial25_3     |                  42.09 |  0.54 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | partial25_3     |                  52.21 |  0.49 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | partial25_3     |                  40.44 |  0.26 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | partial25_3     |                  54.83 |  0.75 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | partial25_3     |                  40.44 |  0.26 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | partial25_3     |                  54.5  |  0.73 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | partial25_3     |                  44.52 |  0.76 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | partial25_3     |                  47.56 |  1.44 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | partial25_3     |                  50.45 |  1.15 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | partial25_3     |                  53.51 |  0.67 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | partial25_3     |                  60.31 |  1.2  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | partial25_3     |                  50.21 |  1.28 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | partial25_3     |                  60.62 |  0.91 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | partial25_3     |                 100    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | partial50_1     |                  37.53 |  1.22 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | partial50_1     |                  54.84 |  0.89 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | partial50_1     |                  33.75 |  0.64 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | partial50_1     |                  63.19 |  0.87 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | partial50_1     |                  33.8  |  0.63 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | partial50_1     |                  62.57 |  0.79 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | partial50_1     |                  42.38 |  1.51 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | partial50_1     |                  45.48 |  2.15 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | partial50_1     |                  51.12 |  2.16 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | partial50_1     |                  56.19 |  1.02 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | partial50_1     |                  65.61 |  1.55 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | partial50_1     |                  49.94 |  1.93 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | partial50_1     |                  66.9  |  1.31 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | partial50_1     |                 100    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | partial50_3     |                  36.24 |  1.02 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | partial50_3     |                  52.55 |  0.7  |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | partial50_3     |                  33.64 |  0.58 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | partial50_3     |                  62.83 |  0.84 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | partial50_3     |                  33.68 |  0.55 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | partial50_3     |                  62.77 |  0.78 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | partial50_3     |                  39.57 |  1.19 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | partial50_3     |                  45.25 |  2.33 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | partial50_3     |                  51.08 |  1.84 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | partial50_3     |                  56.08 |  1.08 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | partial50_3     |                  65.27 |  1.52 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | partial50_3     |                  49.73 |  1.93 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | partial50_3     |                  67.15 |  1.18 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | partial50_3     |                 100    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | partial75_1     |                  35.15 |  1.38 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | partial75_1     |                  57.37 |  0.67 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | partial75_1     |                  29.28 |  0.74 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | partial75_1     |                  76.47 |  0.77 |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | partial75_1     |                  29.36 |  0.68 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | partial75_1     |                  75.98 |  0.73 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | partial75_1     |                  40.95 |  1.77 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | partial75_1     |                  39.79 |  3.06 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | partial75_1     |                  53.49 |  4.02 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | partial75_1     |                  58.29 |  1.61 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | partial75_1     |                  67.76 |  1.5  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | partial75_1     |                  47.43 |  2.31 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | partial75_1     |                  71.93 |  1.29 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | partial75_1     |                 100    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | partial75_3     |                  32.98 |  1.22 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | partial75_3     |                  53.18 |  0.87 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | partial75_3     |                  29.34 |  0.77 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | partial75_3     |                  75.9  |  0.7  |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | partial75_3     |                  29.41 |  0.73 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | partial75_3     |                  76.09 |  0.68 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | partial75_3     |                  36.43 |  1.48 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | partial75_3     |                  39.95 |  3.56 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | partial75_3     |                  52.99 |  4.1  |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | partial75_3     |                  57.62 |  1.56 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | partial75_3     |                  66.57 |  1.5  |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | partial75_3     |                  46.83 |  2.32 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | partial75_3     |                  72.67 |  1.43 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | partial75_3     |                 100    |  0    |  25 |
| published score         | cimmyt-wheat-genomics-phenomics | swap1           |                  57.61 |  0.97 |  25 |
| agreement term alone    | cimmyt-wheat-genomics-phenomics | swap1           |                  65.9  |  0.67 |  25 |
| energy term alone       | cimmyt-wheat-genomics-phenomics | swap1           |                  50.08 |  0.52 |  25 |
| two-sided score         | cimmyt-wheat-genomics-phenomics | swap1           |                  56.48 |  0.9  |  25 |
| sensor check, one-sided | cimmyt-wheat-genomics-phenomics | swap1           |                  50.08 |  0.52 |  25 |
| sensor check, two-sided | cimmyt-wheat-genomics-phenomics | swap1           |                  50    |  0.52 |  25 |
| poe_agree               | cimmyt-wheat-genomics-phenomics | swap1           |                  62.06 |  1.09 |  25 |
| gate                    | cimmyt-wheat-genomics-phenomics | swap1           |                  50.14 |  0.58 |  25 |
| TMC                     | cimmyt-wheat-genomics-phenomics | swap1           |                  50.12 |  0.48 |  25 |
| QMF                     | cimmyt-wheat-genomics-phenomics | swap1           |                  50.14 |  0.52 |  25 |
| PDF                     | cimmyt-wheat-genomics-phenomics | swap1           |                  51.14 |  0.49 |  25 |
| mgcecdl                 | cimmyt-wheat-genomics-phenomics | swap1           |                  50.1  |  0.53 |  25 |
| consensus_mreg          | cimmyt-wheat-genomics-phenomics | swap1           |                  58.65 |  0.84 |  25 |
| zero-share reference    | cimmyt-wheat-genomics-phenomics | swap1           |                  50    |  0    |  25 |
| published score         | forage-grasses-drought          | attenuation1    |                  35.42 |  1.56 |  25 |
| agreement term alone    | forage-grasses-drought          | attenuation1    |                  54.56 |  2.72 |  25 |
| energy term alone       | forage-grasses-drought          | attenuation1    |                  26.9  |  0.9  |  25 |
| two-sided score         | forage-grasses-drought          | attenuation1    |                  74.97 |  0.92 |  25 |
| sensor check, one-sided | forage-grasses-drought          | attenuation1    |                  27.16 |  0.87 |  25 |
| sensor check, two-sided | forage-grasses-drought          | attenuation1    |                  75.03 |  1.04 |  25 |
| poe_agree               | forage-grasses-drought          | attenuation1    |                  39.92 |  1.31 |  25 |
| gate                    | forage-grasses-drought          | attenuation1    |                  30.81 |  2.09 |  25 |
| TMC                     | forage-grasses-drought          | attenuation1    |                  50.8  |  2.88 |  25 |
| QMF                     | forage-grasses-drought          | attenuation1    |                  54.23 |  1.51 |  25 |
| PDF                     | forage-grasses-drought          | attenuation1    |                  52.77 |  2.41 |  25 |
| mgcecdl                 | forage-grasses-drought          | attenuation1    |                  39.85 |  7.97 |  25 |
| consensus_mreg          | forage-grasses-drought          | attenuation1    |                  74.12 |  4.81 |  25 |
| zero-share reference    | forage-grasses-drought          | attenuation1    |                  50    |  0    |  25 |
| published score         | forage-grasses-drought          | drift1          |                  98.27 |  0.32 |  25 |
| agreement term alone    | forage-grasses-drought          | drift1          |                  50.92 |  7.61 |  25 |
| energy term alone       | forage-grasses-drought          | drift1          |                  98.8  |  0.19 |  25 |
| two-sided score         | forage-grasses-drought          | drift1          |                  93.96 |  0.75 |  25 |
| sensor check, one-sided | forage-grasses-drought          | drift1          |                  98.79 |  0.18 |  25 |
| sensor check, two-sided | forage-grasses-drought          | drift1          |                  94.45 |  0.46 |  25 |
| poe_agree               | forage-grasses-drought          | drift1          |                  99.26 |  0.1  |  25 |
| gate                    | forage-grasses-drought          | drift1          |                  90.61 |  2.94 |  25 |
| TMC                     | forage-grasses-drought          | drift1          |                  70.25 |  5.63 |  25 |
| QMF                     | forage-grasses-drought          | drift1          |                  70.12 |  4.57 |  25 |
| PDF                     | forage-grasses-drought          | drift1          |                  71.54 |  4.15 |  25 |
| mgcecdl                 | forage-grasses-drought          | drift1          |                  70.23 | 13.71 |  25 |
| consensus_mreg          | forage-grasses-drought          | drift1          |                  85.74 |  2.64 |  25 |
| zero-share reference    | forage-grasses-drought          | drift1          |                  50    |  0    |  25 |
| published score         | forage-grasses-drought          | drift5          |                  96.42 |  0.88 |  25 |
| agreement term alone    | forage-grasses-drought          | drift5          |                  40.52 |  6.38 |  25 |
| energy term alone       | forage-grasses-drought          | drift5          |                  98.78 |  0.22 |  25 |
| two-sided score         | forage-grasses-drought          | drift5          |                  91.52 |  0.92 |  25 |
| sensor check, one-sided | forage-grasses-drought          | drift5          |                  98.77 |  0.21 |  25 |
| sensor check, two-sided | forage-grasses-drought          | drift5          |                  94.37 |  0.53 |  25 |
| poe_agree               | forage-grasses-drought          | drift5          |                  97.88 |  0.54 |  25 |
| gate                    | forage-grasses-drought          | drift5          |                  90.82 |  2.92 |  25 |
| TMC                     | forage-grasses-drought          | drift5          |                  70.18 |  5.54 |  25 |
| QMF                     | forage-grasses-drought          | drift5          |                  70.35 |  4.33 |  25 |
| PDF                     | forage-grasses-drought          | drift5          |                  71.15 |  3.24 |  25 |
| mgcecdl                 | forage-grasses-drought          | drift5          |                  67.91 | 15.5  |  25 |
| consensus_mreg          | forage-grasses-drought          | drift5          |                  82.1  |  4.01 |  25 |
| zero-share reference    | forage-grasses-drought          | drift5          |                  50    |  0    |  25 |
| published score         | forage-grasses-drought          | dropout1        |                        |       |   0 |
| agreement term alone    | forage-grasses-drought          | dropout1        |                        |       |   0 |
| energy term alone       | forage-grasses-drought          | dropout1        |                        |       |   0 |
| two-sided score         | forage-grasses-drought          | dropout1        |                        |       |   0 |
| sensor check, one-sided | forage-grasses-drought          | dropout1        |                        |       |   0 |
| sensor check, two-sided | forage-grasses-drought          | dropout1        |                        |       |   0 |
| poe_agree               | forage-grasses-drought          | dropout1        |                        |       |   0 |
| gate                    | forage-grasses-drought          | dropout1        |                        |       |   0 |
| TMC                     | forage-grasses-drought          | dropout1        |                        |       |   0 |
| QMF                     | forage-grasses-drought          | dropout1        |                        |       |   0 |
| PDF                     | forage-grasses-drought          | dropout1        |                        |       |   0 |
| mgcecdl                 | forage-grasses-drought          | dropout1        |                        |       |   0 |
| consensus_mreg          | forage-grasses-drought          | dropout1        |                        |       |   0 |
| zero-share reference    | forage-grasses-drought          | dropout1        |                        |       |   0 |
| published score         | forage-grasses-drought          | dropout5        |                        |       |   0 |
| agreement term alone    | forage-grasses-drought          | dropout5        |                        |       |   0 |
| energy term alone       | forage-grasses-drought          | dropout5        |                        |       |   0 |
| two-sided score         | forage-grasses-drought          | dropout5        |                        |       |   0 |
| sensor check, one-sided | forage-grasses-drought          | dropout5        |                        |       |   0 |
| sensor check, two-sided | forage-grasses-drought          | dropout5        |                        |       |   0 |
| poe_agree               | forage-grasses-drought          | dropout5        |                        |       |   0 |
| gate                    | forage-grasses-drought          | dropout5        |                        |       |   0 |
| TMC                     | forage-grasses-drought          | dropout5        |                        |       |   0 |
| QMF                     | forage-grasses-drought          | dropout5        |                        |       |   0 |
| PDF                     | forage-grasses-drought          | dropout5        |                        |       |   0 |
| mgcecdl                 | forage-grasses-drought          | dropout5        |                        |       |   0 |
| consensus_mreg          | forage-grasses-drought          | dropout5        |                        |       |   0 |
| zero-share reference    | forage-grasses-drought          | dropout5        |                        |       |   0 |
| published score         | forage-grasses-drought          | gauss1          |                  95.96 |  0.54 |  25 |
| agreement term alone    | forage-grasses-drought          | gauss1          |                  53.8  |  8.07 |  25 |
| energy term alone       | forage-grasses-drought          | gauss1          |                  95.95 |  0.56 |  25 |
| two-sided score         | forage-grasses-drought          | gauss1          |                  91.21 |  0.75 |  25 |
| sensor check, one-sided | forage-grasses-drought          | gauss1          |                  95.94 |  0.56 |  25 |
| sensor check, two-sided | forage-grasses-drought          | gauss1          |                  90.99 |  0.78 |  25 |
| poe_agree               | forage-grasses-drought          | gauss1          |                  97.45 |  0.45 |  25 |
| gate                    | forage-grasses-drought          | gauss1          |                  88.62 |  2.55 |  25 |
| TMC                     | forage-grasses-drought          | gauss1          |                  80.83 |  4.89 |  25 |
| QMF                     | forage-grasses-drought          | gauss1          |                  75.82 |  5.42 |  25 |
| PDF                     | forage-grasses-drought          | gauss1          |                  82.58 |  3.22 |  25 |
| mgcecdl                 | forage-grasses-drought          | gauss1          |                  75.39 | 12.58 |  25 |
| consensus_mreg          | forage-grasses-drought          | gauss1          |                  92.43 |  1.56 |  25 |
| zero-share reference    | forage-grasses-drought          | gauss1          |                  50    |  0    |  25 |
| published score         | forage-grasses-drought          | gauss5          |                  95.41 |  0.35 |  25 |
| agreement term alone    | forage-grasses-drought          | gauss5          |                  50.54 |  8.45 |  25 |
| energy term alone       | forage-grasses-drought          | gauss5          |                  95.91 |  0.28 |  25 |
| two-sided score         | forage-grasses-drought          | gauss5          |                  90.51 |  0.7  |  25 |
| sensor check, one-sided | forage-grasses-drought          | gauss5          |                  95.91 |  0.28 |  25 |
| sensor check, two-sided | forage-grasses-drought          | gauss5          |                  90.94 |  0.45 |  25 |
| poe_agree               | forage-grasses-drought          | gauss5          |                  96.72 |  0.31 |  25 |
| gate                    | forage-grasses-drought          | gauss5          |                  88.78 |  2.45 |  25 |
| TMC                     | forage-grasses-drought          | gauss5          |                  80.58 |  5.2  |  25 |
| QMF                     | forage-grasses-drought          | gauss5          |                  75.89 |  5.04 |  25 |
| PDF                     | forage-grasses-drought          | gauss5          |                  81.5  |  2.65 |  25 |
| mgcecdl                 | forage-grasses-drought          | gauss5          |                  74.36 | 13.5  |  25 |
| consensus_mreg          | forage-grasses-drought          | gauss5          |                  92.16 |  1.74 |  25 |
| zero-share reference    | forage-grasses-drought          | gauss5          |                  50    |  0    |  25 |
| published score         | forage-grasses-drought          | partial25_1     |                  45.45 |  0.99 |  25 |
| agreement term alone    | forage-grasses-drought          | partial25_1     |                  54.41 |  0.81 |  25 |
| energy term alone       | forage-grasses-drought          | partial25_1     |                  40.67 |  0.83 |  25 |
| two-sided score         | forage-grasses-drought          | partial25_1     |                  56.44 |  0.89 |  25 |
| sensor check, one-sided | forage-grasses-drought          | partial25_1     |                  40.77 |  0.84 |  25 |
| sensor check, two-sided | forage-grasses-drought          | partial25_1     |                  55.25 |  0.95 |  25 |
| poe_agree               | forage-grasses-drought          | partial25_1     |                  51.64 |  1.1  |  25 |
| gate                    | forage-grasses-drought          | partial25_1     |                  45.26 |  1.94 |  25 |
| TMC                     | forage-grasses-drought          | partial25_1     |                  57.83 |  2.19 |  25 |
| QMF                     | forage-grasses-drought          | partial25_1     |                  59.36 |  1.74 |  25 |
| PDF                     | forage-grasses-drought          | partial25_1     |                  66.1  |  2.09 |  25 |
| mgcecdl                 | forage-grasses-drought          | partial25_1     |                  49.92 |  1.69 |  25 |
| consensus_mreg          | forage-grasses-drought          | partial25_1     |                  71.44 |  1.98 |  25 |
| zero-share reference    | forage-grasses-drought          | partial25_1     |                 100    |  0    |  25 |
| published score         | forage-grasses-drought          | partial25_5     |                  44.82 |  0.88 |  25 |
| agreement term alone    | forage-grasses-drought          | partial25_5     |                  53.39 |  0.88 |  25 |
| energy term alone       | forage-grasses-drought          | partial25_5     |                  40.54 |  0.63 |  25 |
| two-sided score         | forage-grasses-drought          | partial25_5     |                  55.82 |  0.62 |  25 |
| sensor check, one-sided | forage-grasses-drought          | partial25_5     |                  40.62 |  0.61 |  25 |
| sensor check, two-sided | forage-grasses-drought          | partial25_5     |                  55.1  |  0.78 |  25 |
| poe_agree               | forage-grasses-drought          | partial25_5     |                  50.47 |  1.02 |  25 |
| gate                    | forage-grasses-drought          | partial25_5     |                  45.64 |  1.8  |  25 |
| TMC                     | forage-grasses-drought          | partial25_5     |                  57.77 |  2.12 |  25 |
| QMF                     | forage-grasses-drought          | partial25_5     |                  59.33 |  1.45 |  25 |
| PDF                     | forage-grasses-drought          | partial25_5     |                  65.25 |  1.74 |  25 |
| mgcecdl                 | forage-grasses-drought          | partial25_5     |                  49.93 |  1.58 |  25 |
| consensus_mreg          | forage-grasses-drought          | partial25_5     |                  69.9  |  1.95 |  25 |
| zero-share reference    | forage-grasses-drought          | partial25_5     |                 100    |  0    |  25 |
| published score         | forage-grasses-drought          | partial50_1     |                  42.21 |  1.57 |  25 |
| agreement term alone    | forage-grasses-drought          | partial50_1     |                  58.07 |  1.45 |  25 |
| energy term alone       | forage-grasses-drought          | partial50_1     |                  32.44 |  0.78 |  25 |
| two-sided score         | forage-grasses-drought          | partial50_1     |                  67.47 |  1.31 |  25 |
| sensor check, one-sided | forage-grasses-drought          | partial50_1     |                  32.63 |  0.81 |  25 |
| sensor check, two-sided | forage-grasses-drought          | partial50_1     |                  65.68 |  1.4  |  25 |
| poe_agree               | forage-grasses-drought          | partial50_1     |                  51.52 |  1.47 |  25 |
| gate                    | forage-grasses-drought          | partial50_1     |                  39.45 |  2.73 |  25 |
| TMC                     | forage-grasses-drought          | partial50_1     |                  59.09 |  2.8  |  25 |
| QMF                     | forage-grasses-drought          | partial50_1     |                  61.43 |  1.94 |  25 |
| PDF                     | forage-grasses-drought          | partial50_1     |                  66.68 |  2.27 |  25 |
| mgcecdl                 | forage-grasses-drought          | partial50_1     |                  47.21 |  2.68 |  25 |
| consensus_mreg          | forage-grasses-drought          | partial50_1     |                  80.52 |  3.52 |  25 |
| zero-share reference    | forage-grasses-drought          | partial50_1     |                 100    |  0    |  25 |
| published score         | forage-grasses-drought          | partial50_5     |                  40.75 |  1.56 |  25 |
| agreement term alone    | forage-grasses-drought          | partial50_5     |                  55.29 |  2.27 |  25 |
| energy term alone       | forage-grasses-drought          | partial50_5     |                  32.53 |  0.72 |  25 |
| two-sided score         | forage-grasses-drought          | partial50_5     |                  66.17 |  0.97 |  25 |
| sensor check, one-sided | forage-grasses-drought          | partial50_5     |                  32.72 |  0.69 |  25 |
| sensor check, two-sided | forage-grasses-drought          | partial50_5     |                  65.62 |  1.03 |  25 |
| poe_agree               | forage-grasses-drought          | partial50_5     |                  48.39 |  1.28 |  25 |
| gate                    | forage-grasses-drought          | partial50_5     |                  38.98 |  2.36 |  25 |
| TMC                     | forage-grasses-drought          | partial50_5     |                  59.02 |  2.58 |  25 |
| QMF                     | forage-grasses-drought          | partial50_5     |                  61.31 |  1.88 |  25 |
| PDF                     | forage-grasses-drought          | partial50_5     |                  65.29 |  1.89 |  25 |
| mgcecdl                 | forage-grasses-drought          | partial50_5     |                  46.7  |  3.04 |  25 |
| consensus_mreg          | forage-grasses-drought          | partial50_5     |                  77.2  |  3.57 |  25 |
| zero-share reference    | forage-grasses-drought          | partial50_5     |                 100    |  0    |  25 |
| published score         | forage-grasses-drought          | partial75_1     |                  42.16 |  2.24 |  25 |
| agreement term alone    | forage-grasses-drought          | partial75_1     |                  60.29 |  1.77 |  25 |
| energy term alone       | forage-grasses-drought          | partial75_1     |                  29.54 |  0.92 |  25 |
| two-sided score         | forage-grasses-drought          | partial75_1     |                  76.24 |  1.08 |  25 |
| sensor check, one-sided | forage-grasses-drought          | partial75_1     |                  29.77 |  0.94 |  25 |
| sensor check, two-sided | forage-grasses-drought          | partial75_1     |                  74.01 |  1.28 |  25 |
| poe_agree               | forage-grasses-drought          | partial75_1     |                  52.18 |  1.56 |  25 |
| gate                    | forage-grasses-drought          | partial75_1     |                  33.99 |  2.96 |  25 |
| TMC                     | forage-grasses-drought          | partial75_1     |                  58.37 |  2.57 |  25 |
| QMF                     | forage-grasses-drought          | partial75_1     |                  59.97 |  2.44 |  25 |
| PDF                     | forage-grasses-drought          | partial75_1     |                  62.63 |  2.24 |  25 |
| mgcecdl                 | forage-grasses-drought          | partial75_1     |                  43.99 |  5.19 |  25 |
| consensus_mreg          | forage-grasses-drought          | partial75_1     |                  83.22 |  5.29 |  25 |
| zero-share reference    | forage-grasses-drought          | partial75_1     |                 100    |  0    |  25 |
| published score         | forage-grasses-drought          | partial75_5     |                  39.46 |  2.49 |  25 |
| agreement term alone    | forage-grasses-drought          | partial75_5     |                  55.9  |  3.25 |  25 |
| energy term alone       | forage-grasses-drought          | partial75_5     |                  29.61 |  0.77 |  25 |
| two-sided score         | forage-grasses-drought          | partial75_5     |                  74.47 |  0.79 |  25 |
| sensor check, one-sided | forage-grasses-drought          | partial75_5     |                  29.84 |  0.74 |  25 |
| sensor check, two-sided | forage-grasses-drought          | partial75_5     |                  74.13 |  0.76 |  25 |
| poe_agree               | forage-grasses-drought          | partial75_5     |                  46.92 |  1.31 |  25 |
| gate                    | forage-grasses-drought          | partial75_5     |                  34.32 |  2.5  |  25 |
| TMC                     | forage-grasses-drought          | partial75_5     |                  58.01 |  2.47 |  25 |
| QMF                     | forage-grasses-drought          | partial75_5     |                  60.11 |  2.71 |  25 |
| PDF                     | forage-grasses-drought          | partial75_5     |                  61.65 |  2.52 |  25 |
| mgcecdl                 | forage-grasses-drought          | partial75_5     |                  43.85 |  4.9  |  25 |
| consensus_mreg          | forage-grasses-drought          | partial75_5     |                  79.35 |  5.36 |  25 |
| zero-share reference    | forage-grasses-drought          | partial75_5     |                 100    |  0    |  25 |
| published score         | forage-grasses-drought          | swap1           |                  67.17 |  4.47 |  25 |
| agreement term alone    | forage-grasses-drought          | swap1           |                  74.84 |  6.04 |  25 |
| energy term alone       | forage-grasses-drought          | swap1           |                  52.38 |  1.29 |  25 |
| two-sided score         | forage-grasses-drought          | swap1           |                  65.13 |  4.98 |  25 |
| sensor check, one-sided | forage-grasses-drought          | swap1           |                  52.32 |  1.31 |  25 |
| sensor check, two-sided | forage-grasses-drought          | swap1           |                  51.29 |  1.41 |  25 |
| poe_agree               | forage-grasses-drought          | swap1           |                  80.86 |  1.62 |  25 |
| gate                    | forage-grasses-drought          | swap1           |                  48.15 |  1.88 |  25 |
| TMC                     | forage-grasses-drought          | swap1           |                  57.14 |  0.97 |  25 |
| QMF                     | forage-grasses-drought          | swap1           |                  49.27 |  2.13 |  25 |
| PDF                     | forage-grasses-drought          | swap1           |                  60.15 |  1.01 |  25 |
| mgcecdl                 | forage-grasses-drought          | swap1           |                  51.75 |  1.17 |  25 |
| consensus_mreg          | forage-grasses-drought          | swap1           |                  83.93 |  2.85 |  25 |
| zero-share reference    | forage-grasses-drought          | swap1           |                  50    |  0    |  25 |
| published score         | wheat-breeding-multimodal       | attenuation1    |                  36.71 |  1.09 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | attenuation1    |                  56.04 |  1.23 |  25 |
| energy term alone       | wheat-breeding-multimodal       | attenuation1    |                  26.88 |  0.88 |  25 |
| two-sided score         | wheat-breeding-multimodal       | attenuation1    |                  66.82 |  1.21 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | attenuation1    |                  27.54 |  0.71 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | attenuation1    |                  68.88 |  0.99 |  25 |
| poe_agree               | wheat-breeding-multimodal       | attenuation1    |                  39.68 |  1.38 |  25 |
| gate                    | wheat-breeding-multimodal       | attenuation1    |                  36.78 |  2.91 |  25 |
| TMC                     | wheat-breeding-multimodal       | attenuation1    |                  53.65 |  2.67 |  25 |
| QMF                     | wheat-breeding-multimodal       | attenuation1    |                  55.63 |  1.24 |  25 |
| PDF                     | wheat-breeding-multimodal       | attenuation1    |                  58.5  |  1.94 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | attenuation1    |                  46.01 |  2.51 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | attenuation1    |                  63.13 |  2.2  |  25 |
| zero-share reference    | wheat-breeding-multimodal       | attenuation1    |                  50.85 |  0.41 |  25 |
| published score         | wheat-breeding-multimodal       | drift1          |                  95.31 |  0.46 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | drift1          |                  52.78 |  4.76 |  25 |
| energy term alone       | wheat-breeding-multimodal       | drift1          |                  99.44 |  0.13 |  25 |
| two-sided score         | wheat-breeding-multimodal       | drift1          |                  87.89 |  0.64 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | drift1          |                  99.45 |  0.11 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | drift1          |                  92.85 |  0.29 |  25 |
| poe_agree               | wheat-breeding-multimodal       | drift1          |                  95.57 |  0.34 |  25 |
| gate                    | wheat-breeding-multimodal       | drift1          |                  80.86 |  5.68 |  25 |
| TMC                     | wheat-breeding-multimodal       | drift1          |                  65.58 |  4.85 |  25 |
| QMF                     | wheat-breeding-multimodal       | drift1          |                  61.86 |  2.1  |  25 |
| PDF                     | wheat-breeding-multimodal       | drift1          |                  59.5  |  4.55 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | drift1          |                  62.28 | 13.18 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | drift1          |                  65.47 |  4.31 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | drift1          |                  45.87 |  0.07 |  25 |
| published score         | wheat-breeding-multimodal       | drift3          |                  88.94 |  1.05 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | drift3          |                  40.71 |  7.87 |  25 |
| energy term alone       | wheat-breeding-multimodal       | drift3          |                  99.46 |  0.14 |  25 |
| two-sided score         | wheat-breeding-multimodal       | drift3          |                  80.5  |  1.09 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | drift3          |                  99.47 |  0.12 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | drift3          |                  92.84 |  0.55 |  25 |
| poe_agree               | wheat-breeding-multimodal       | drift3          |                  89.12 |  0.76 |  25 |
| gate                    | wheat-breeding-multimodal       | drift3          |                  80.72 |  6.01 |  25 |
| TMC                     | wheat-breeding-multimodal       | drift3          |                  65.67 |  4.98 |  25 |
| QMF                     | wheat-breeding-multimodal       | drift3          |                  61.75 |  2.23 |  25 |
| PDF                     | wheat-breeding-multimodal       | drift3          |                  60.04 |  4.73 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | drift3          |                  62.12 | 14.48 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | drift3          |                  69.54 |  5.38 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | drift3          |                  45.81 |  0.29 |  25 |
| published score         | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| agreement term alone    | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| energy term alone       | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| two-sided score         | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| sensor check, one-sided | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| sensor check, two-sided | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| poe_agree               | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| gate                    | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| TMC                     | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| QMF                     | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| PDF                     | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| mgcecdl                 | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| zero-share reference    | wheat-breeding-multimodal       | dropout1        |                        |       |   0 |
| published score         | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| agreement term alone    | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| energy term alone       | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| two-sided score         | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| sensor check, one-sided | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| sensor check, two-sided | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| poe_agree               | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| gate                    | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| TMC                     | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| QMF                     | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| PDF                     | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| mgcecdl                 | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| consensus_mreg          | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| zero-share reference    | wheat-breeding-multimodal       | dropout3        |                        |       |   0 |
| published score         | wheat-breeding-multimodal       | gauss1          |                  94.85 |  0.64 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | gauss1          |                  61.04 |  2.67 |  25 |
| energy term alone       | wheat-breeding-multimodal       | gauss1          |                  96.88 |  0.46 |  25 |
| two-sided score         | wheat-breeding-multimodal       | gauss1          |                  88.15 |  0.56 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | gauss1          |                  96.82 |  0.47 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | gauss1          |                  90.48 |  0.47 |  25 |
| poe_agree               | wheat-breeding-multimodal       | gauss1          |                  95.36 |  0.4  |  25 |
| gate                    | wheat-breeding-multimodal       | gauss1          |                  90.57 |  2.79 |  25 |
| TMC                     | wheat-breeding-multimodal       | gauss1          |                  88.6  |  2.57 |  25 |
| QMF                     | wheat-breeding-multimodal       | gauss1          |                  65.37 |  1.25 |  25 |
| PDF                     | wheat-breeding-multimodal       | gauss1          |                  77.12 |  2.11 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | gauss1          |                  76.58 |  8.22 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | gauss1          |                  79.81 |  2.13 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | gauss1          |                  45.85 |  0.09 |  25 |
| published score         | wheat-breeding-multimodal       | gauss3          |                  90.99 |  1.45 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | gauss3          |                  56.63 |  1.82 |  25 |
| energy term alone       | wheat-breeding-multimodal       | gauss3          |                  96.9  |  0.26 |  25 |
| two-sided score         | wheat-breeding-multimodal       | gauss3          |                  84.11 |  1.36 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | gauss3          |                  96.83 |  0.24 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | gauss3          |                  90.4  |  0.43 |  25 |
| poe_agree               | wheat-breeding-multimodal       | gauss3          |                  89.43 |  0.59 |  25 |
| gate                    | wheat-breeding-multimodal       | gauss3          |                  90.8  |  3.03 |  25 |
| TMC                     | wheat-breeding-multimodal       | gauss3          |                  88.72 |  2.27 |  25 |
| QMF                     | wheat-breeding-multimodal       | gauss3          |                  65.58 |  1.45 |  25 |
| PDF                     | wheat-breeding-multimodal       | gauss3          |                  77.46 |  2.01 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | gauss3          |                  76.3  |  9.6  |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | gauss3          |                  84.24 |  2.6  |  25 |
| zero-share reference    | wheat-breeding-multimodal       | gauss3          |                  45.82 |  0.22 |  25 |
| published score         | wheat-breeding-multimodal       | partial25_1     |                  47.73 |  1.06 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial25_1     |                  54.78 |  1.23 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial25_1     |                  44.04 |  0.81 |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial25_1     |                  52.37 |  1.06 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial25_1     |                  44.39 |  0.73 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial25_1     |                  50.64 |  0.91 |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial25_1     |                  50.69 |  0.98 |  25 |
| gate                    | wheat-breeding-multimodal       | partial25_1     |                  46.96 |  2.76 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial25_1     |                  59.12 |  1.15 |  25 |
| QMF                     | wheat-breeding-multimodal       | partial25_1     |                  52.34 |  1.15 |  25 |
| PDF                     | wheat-breeding-multimodal       | partial25_1     |                  61.36 |  1.89 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial25_1     |                  46.83 |  1.71 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial25_1     |                  64.07 |  1.39 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial25_1     |                  91.05 |  0.08 |  25 |
| published score         | wheat-breeding-multimodal       | partial25_3     |                  51    |  0.95 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial25_3     |                  54.96 |  1.23 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial25_3     |                  46.91 |  0.6  |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial25_3     |                  52.11 |  0.95 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial25_3     |                  47.49 |  0.55 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial25_3     |                  50.86 |  0.89 |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial25_3     |                  52.38 |  0.69 |  25 |
| gate                    | wheat-breeding-multimodal       | partial25_3     |                  39.97 |  3.22 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial25_3     |                  54.95 |  1.83 |  25 |
| QMF                     | wheat-breeding-multimodal       | partial25_3     |                  43.75 |  1.27 |  25 |
| PDF                     | wheat-breeding-multimodal       | partial25_3     |                  53.54 |  2.28 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial25_3     |                  40.02 |  2.81 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial25_3     |                  56.91 |  1.73 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial25_3     |                  79.93 |  0.09 |  25 |
| published score         | wheat-breeding-multimodal       | partial50_1     |                  45.51 |  1.53 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial50_1     |                  60.55 |  1.19 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial50_1     |                  33.62 |  0.8  |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial50_1     |                  62.26 |  1.18 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial50_1     |                  34.12 |  0.7  |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial50_1     |                  58.78 |  1.13 |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial50_1     |                  50.62 |  1.12 |  25 |
| gate                    | wheat-breeding-multimodal       | partial50_1     |                  42.78 |  3.97 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial50_1     |                  63.39 |  1.2  |  25 |
| QMF                     | wheat-breeding-multimodal       | partial50_1     |                  55.71 |  1.38 |  25 |
| PDF                     | wheat-breeding-multimodal       | partial50_1     |                  68.62 |  1.78 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial50_1     |                  46.62 |  1.58 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial50_1     |                  69.63 |  1.32 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial50_1     |                  98.5  |  0.08 |  25 |
| published score         | wheat-breeding-multimodal       | partial50_3     |                  48.19 |  1.39 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial50_3     |                  59.29 |  1.81 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial50_3     |                  36.01 |  0.9  |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial50_3     |                  60.43 |  1.28 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial50_3     |                  36.72 |  0.8  |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial50_3     |                  58.27 |  0.9  |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial50_3     |                  50.45 |  1.31 |  25 |
| gate                    | wheat-breeding-multimodal       | partial50_3     |                  35.75 |  3.96 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial50_3     |                  59.16 |  1.55 |  25 |
| QMF                     | wheat-breeding-multimodal       | partial50_3     |                  46.54 |  1.54 |  25 |
| PDF                     | wheat-breeding-multimodal       | partial50_3     |                  61.6  |  2.22 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial50_3     |                  38.73 |  2.02 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial50_3     |                  63.52 |  1.48 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial50_3     |                  96.44 |  0.06 |  25 |
| published score         | wheat-breeding-multimodal       | partial75_1     |                  45.47 |  1.7  |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial75_1     |                  62.85 |  1.21 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial75_1     |                  28.57 |  0.81 |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial75_1     |                  74.14 |  0.87 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial75_1     |                  29.15 |  0.75 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial75_1     |                  72.43 |  1    |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial75_1     |                  50.73 |  1.42 |  25 |
| gate                    | wheat-breeding-multimodal       | partial75_1     |                  37.62 |  4.44 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial75_1     |                  62.14 |  1.85 |  25 |
| QMF                     | wheat-breeding-multimodal       | partial75_1     |                  56.02 |  1.87 |  25 |
| PDF                     | wheat-breeding-multimodal       | partial75_1     |                  68.4  |  1.84 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial75_1     |                  45.27 |  2.15 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial75_1     |                  70.73 |  1.92 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial75_1     |                  99.55 |  0.05 |  25 |
| published score         | wheat-breeding-multimodal       | partial75_3     |                  47.43 |  1.71 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial75_3     |                  61.44 |  1.66 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial75_3     |                  30.53 |  0.79 |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial75_3     |                  71.87 |  1.17 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial75_3     |                  31.35 |  0.6  |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial75_3     |                  71.47 |  0.74 |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial75_3     |                  49.85 |  1.89 |  25 |
| gate                    | wheat-breeding-multimodal       | partial75_3     |                  30.52 |  4.05 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial75_3     |                  57.61 |  2.05 |  25 |
| QMF                     | wheat-breeding-multimodal       | partial75_3     |                  46.37 |  1.9  |  25 |
| PDF                     | wheat-breeding-multimodal       | partial75_3     |                  62.02 |  2.28 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial75_3     |                  36.65 |  2.89 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial75_3     |                  65.94 |  2.18 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial75_3     |                  98.94 |  0.04 |  25 |
| published score         | wheat-breeding-multimodal       | partial_natural |                  53.05 |  4.23 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | partial_natural |                  58.92 |  3.45 |  25 |
| energy term alone       | wheat-breeding-multimodal       | partial_natural |                  46.3  |  1.26 |  25 |
| two-sided score         | wheat-breeding-multimodal       | partial_natural |                  62.72 |  1.68 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | partial_natural |                  45.57 |  1.09 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | partial_natural |                  58.35 |  1.31 |  25 |
| poe_agree               | wheat-breeding-multimodal       | partial_natural |                  58.65 |  2.33 |  25 |
| gate                    | wheat-breeding-multimodal       | partial_natural |                  84.89 |  6.26 |  25 |
| TMC                     | wheat-breeding-multimodal       | partial_natural |                  68.97 |  5.26 |  25 |
| QMF                     | wheat-breeding-multimodal       | partial_natural |                  85.49 |  1.15 |  25 |
| PDF                     | wheat-breeding-multimodal       | partial_natural |                  74.11 |  3.24 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | partial_natural |                  78.71 | 10.84 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | partial_natural |                  67.99 |  4.11 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | partial_natural |                 100    |  0    |  25 |
| published score         | wheat-breeding-multimodal       | swap1           |                  65.74 |  1.51 |  25 |
| agreement term alone    | wheat-breeding-multimodal       | swap1           |                  70.22 |  1.29 |  25 |
| energy term alone       | wheat-breeding-multimodal       | swap1           |                  50.34 |  0.94 |  25 |
| two-sided score         | wheat-breeding-multimodal       | swap1           |                  66.09 |  1.83 |  25 |
| sensor check, one-sided | wheat-breeding-multimodal       | swap1           |                  50.49 |  0.93 |  25 |
| sensor check, two-sided | wheat-breeding-multimodal       | swap1           |                  50.51 |  1.08 |  25 |
| poe_agree               | wheat-breeding-multimodal       | swap1           |                  70.37 |  1.13 |  25 |
| gate                    | wheat-breeding-multimodal       | swap1           |                  48.35 |  1.33 |  25 |
| TMC                     | wheat-breeding-multimodal       | swap1           |                  51.44 |  0.91 |  25 |
| QMF                     | wheat-breeding-multimodal       | swap1           |                  50.12 |  0.96 |  25 |
| PDF                     | wheat-breeding-multimodal       | swap1           |                  53.7  |  1.02 |  25 |
| mgcecdl                 | wheat-breeding-multimodal       | swap1           |                  49.78 |  1.88 |  25 |
| consensus_mreg          | wheat-breeding-multimodal       | swap1           |                  45.78 |  3.61 |  25 |
| zero-share reference    | wheat-breeding-multimodal       | swap1           |                  50.92 |  0.46 |  25 |
