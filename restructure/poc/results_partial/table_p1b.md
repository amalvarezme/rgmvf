# Table P1b, significance

corrected repeated k-fold t-test (Nadeau and Bengio 2003), n_test/n_train = 1/4; Holm over the datasets within each condition; alpha 0.05.

| comparison                                                                             |    mean |   ci_lo |   ci_hi |       t |        p |   p_holm |   n |
|:---------------------------------------------------------------------------------------|--------:|--------:|--------:|--------:|---------:|---------:|----:|
| published score against chance, partial25_1, forage-grasses-drought                    |  -4.554 |  -5.654 |  -3.453 |  -8.537 | 9.8e-09  | 1.96e-08 |  25 |
| published score against chance, partial25_1, wheat-breeding-multimodal                 |  -2.275 |  -3.454 |  -1.095 |  -3.981 | 0.000553 | 0.000553 |  25 |
| published score against chance, partial25_1, cimmyt-wheat-genomics-phenomics           |  -7.451 |  -8.336 |  -6.567 | -17.394 | 4.15e-15 | 1.24e-14 |  25 |
| rgate10 balanced accuracy against clean, partial25_1, forage-grasses-drought           |  -0.467 |  -1.273 |   0.34  |  -1.195 | 0.244    | 0.244    |  25 |
| rgate10 balanced accuracy against clean, partial25_1, wheat-breeding-multimodal        |  -1.362 |  -2.766 |   0.042 |  -2.002 | 0.057    | 0.113    |  25 |
| rgate10 balanced accuracy against clean, partial25_1, cimmyt-wheat-genomics-phenomics  |  -0.585 |  -1.048 |  -0.122 |  -2.607 | 0.015    | 0.046    |  25 |
| published score against chance, partial50_1, forage-grasses-drought                    |  -7.79  |  -9.536 |  -6.043 |  -9.204 | 2.42e-09 | 4.84e-09 |  25 |
| published score against chance, partial50_1, wheat-breeding-multimodal                 |  -4.49  |  -6.189 |  -2.79  |  -5.453 | 1.33e-05 | 1.33e-05 |  25 |
| published score against chance, partial50_1, cimmyt-wheat-genomics-phenomics           | -12.465 | -13.826 | -11.105 | -18.913 | 6.34e-16 | 1.9e-15  |  25 |
| rgate10 balanced accuracy against clean, partial50_1, forage-grasses-drought           |  -0.718 |  -1.73  |   0.294 |  -1.464 | 0.156    | 0.156    |  25 |
| rgate10 balanced accuracy against clean, partial50_1, wheat-breeding-multimodal        |  -2.123 |  -3.844 |  -0.401 |  -2.544 | 0.018    | 0.036    |  25 |
| rgate10 balanced accuracy against clean, partial50_1, cimmyt-wheat-genomics-phenomics  |  -0.852 |  -1.274 |  -0.43  |  -4.168 | 0.000344 | 0.001    |  25 |
| published score against chance, partial75_1, forage-grasses-drought                    |  -7.838 | -10.332 |  -5.345 |  -6.487 | 1.04e-06 | 2.08e-06 |  25 |
| published score against chance, partial75_1, wheat-breeding-multimodal                 |  -4.534 |  -6.425 |  -2.644 |  -4.951 | 4.71e-05 | 4.71e-05 |  25 |
| published score against chance, partial75_1, cimmyt-wheat-genomics-phenomics           | -14.847 | -16.383 | -13.311 | -19.948 | 1.9e-16  | 5.7e-16  |  25 |
| rgate10 balanced accuracy against clean, partial75_1, forage-grasses-drought           |  -0.672 |  -1.735 |   0.391 |  -1.305 | 0.204    | 0.204    |  25 |
| rgate10 balanced accuracy against clean, partial75_1, wheat-breeding-multimodal        |  -2.851 |  -4.579 |  -1.122 |  -3.404 | 0.002    | 0.005    |  25 |
| rgate10 balanced accuracy against clean, partial75_1, cimmyt-wheat-genomics-phenomics  |  -1.298 |  -2.019 |  -0.578 |  -3.718 | 0.001    | 0.003    |  25 |
| published score against chance, partial25_h, forage-grasses-drought                    |  -5.179 |  -6.153 |  -4.205 | -10.974 | 7.76e-11 | 1.55e-10 |  25 |
| published score against chance, partial25_h, wheat-breeding-multimodal                 |   1.003 |  -0.048 |   2.053 |   1.969 | 0.061    | 0.061    |  25 |
| published score against chance, partial25_h, cimmyt-wheat-genomics-phenomics           |  -7.91  |  -8.507 |  -7.314 | -27.364 | 1.32e-19 | 3.95e-19 |  25 |
| rgate10 balanced accuracy against clean, partial25_h, forage-grasses-drought           |  -2.026 |  -4.007 |  -0.045 |  -2.11  | 0.045    | 0.045    |  25 |
| rgate10 balanced accuracy against clean, partial25_h, wheat-breeding-multimodal        |  -4.787 |  -6.522 |  -3.053 |  -5.698 | 7.2e-06  | 2.16e-05 |  25 |
| rgate10 balanced accuracy against clean, partial25_h, cimmyt-wheat-genomics-phenomics  |  -1.884 |  -2.582 |  -1.187 |  -5.574 | 9.8e-06  | 2.16e-05 |  25 |
| published score against chance, partial50_h, forage-grasses-drought                    |  -9.253 | -10.983 |  -7.523 | -11.039 | 6.89e-11 | 1.38e-10 |  25 |
| published score against chance, partial50_h, wheat-breeding-multimodal                 |  -1.808 |  -3.357 |  -0.259 |  -2.41  | 0.024    | 0.024    |  25 |
| published score against chance, partial50_h, cimmyt-wheat-genomics-phenomics           | -13.757 | -14.886 | -12.629 | -25.156 | 9.29e-19 | 2.79e-18 |  25 |
| rgate10 balanced accuracy against clean, partial50_h, forage-grasses-drought           |  -5.483 |  -8.008 |  -2.957 |  -4.481 | 0.000156 | 0.000156 |  25 |
| rgate10 balanced accuracy against clean, partial50_h, wheat-breeding-multimodal        |  -9.864 | -13.413 |  -6.315 |  -5.736 | 6.54e-06 | 1.31e-05 |  25 |
| rgate10 balanced accuracy against clean, partial50_h, cimmyt-wheat-genomics-phenomics  |  -3.367 |  -4.51  |  -2.225 |  -6.083 | 2.78e-06 | 8.35e-06 |  25 |
| published score against chance, partial75_h, forage-grasses-drought                    | -10.536 | -13.308 |  -7.764 |  -7.844 | 4.47e-08 | 8.94e-08 |  25 |
| published score against chance, partial75_h, wheat-breeding-multimodal                 |  -2.568 |  -4.469 |  -0.667 |  -2.788 | 0.01     | 0.01     |  25 |
| published score against chance, partial75_h, cimmyt-wheat-genomics-phenomics           | -17.016 | -18.372 | -15.66  | -25.897 | 4.74e-19 | 1.42e-18 |  25 |
| rgate10 balanced accuracy against clean, partial75_h, forage-grasses-drought           |  -7.529 | -10.737 |  -4.32  |  -4.843 | 6.2e-05  | 6.2e-05  |  25 |
| rgate10 balanced accuracy against clean, partial75_h, wheat-breeding-multimodal        | -14.96  | -17.552 | -12.368 | -11.913 | 1.45e-11 | 4.36e-11 |  25 |
| rgate10 balanced accuracy against clean, partial75_h, cimmyt-wheat-genomics-phenomics  |  -4.913 |  -6.056 |  -3.77  |  -8.868 | 4.86e-09 | 9.72e-09 |  25 |
| published score against chance, attenuation1, forage-grasses-drought                   | -14.578 | -16.315 | -12.842 | -17.328 | 4.52e-15 | 4.52e-15 |  25 |
| published score against chance, attenuation1, wheat-breeding-multimodal                | -13.289 | -14.505 | -12.072 | -22.552 | 1.15e-17 | 2.31e-17 |  25 |
| published score against chance, attenuation1, cimmyt-wheat-genomics-phenomics          | -20.611 | -21.965 | -19.256 | -31.407 | 5.26e-21 | 1.58e-20 |  25 |
| rgate10 balanced accuracy against clean, attenuation1, forage-grasses-drought          |  -0.56  |  -1.479 |   0.359 |  -1.257 | 0.221    | 0.221    |  25 |
| rgate10 balanced accuracy against clean, attenuation1, wheat-breeding-multimodal       |  -1.773 |  -3.23  |  -0.316 |  -2.511 | 0.019    | 0.051    |  25 |
| rgate10 balanced accuracy against clean, attenuation1, cimmyt-wheat-genomics-phenomics |  -0.576 |  -1.04  |  -0.112 |  -2.563 | 0.017    | 0.051    |  25 |
| two-sided against published score, partial25_1, forage-grasses-drought                 |  10.994 |   9.779 |  12.209 |  18.673 | 8.46e-16 | 1.69e-15 |  25 |
| two-sided against published score, partial25_1, wheat-breeding-multimodal              |   4.648 |   3.676 |   5.62  |   9.871 | 6.33e-10 | 6.33e-10 |  25 |
| two-sided against published score, partial25_1, cimmyt-wheat-genomics-phenomics        |  12.572 |  11.574 |  13.57  |  25.998 | 4.33e-19 | 1.3e-18  |  25 |
| two-sided against published score, partial50_1, forage-grasses-drought                 |  25.261 |  23.543 |  26.979 |  30.351 | 1.17e-20 | 2.34e-20 |  25 |
| two-sided against published score, partial50_1, wheat-breeding-multimodal              |  16.753 |  15.346 |  18.16  |  24.581 | 1.59e-18 | 1.59e-18 |  25 |
| two-sided against published score, partial50_1, cimmyt-wheat-genomics-phenomics        |  25.651 |  24.564 |  26.739 |  48.672 | 1.68e-25 | 5.03e-25 |  25 |
| two-sided against published score, partial75_1, forage-grasses-drought                 |  34.077 |  31.73  |  36.424 |  29.965 | 1.58e-20 | 3.16e-20 |  25 |
| two-sided against published score, partial75_1, wheat-breeding-multimodal              |  28.675 |  26.453 |  30.896 |  26.639 | 2.46e-19 | 2.46e-19 |  25 |
| two-sided against published score, partial75_1, cimmyt-wheat-genomics-phenomics        |  41.319 |  40.005 |  42.633 |  64.907 | 1.76e-28 | 5.29e-28 |  25 |
| two-sided against published score, partial25_h, forage-grasses-drought                 |  11.002 |  10.042 |  11.963 |  23.642 | 3.9e-18  | 7.79e-18 |  25 |
| two-sided against published score, partial25_h, wheat-breeding-multimodal              |   1.103 |   0.15  |   2.056 |   2.389 | 0.025    | 0.025    |  25 |
| two-sided against published score, partial25_h, cimmyt-wheat-genomics-phenomics        |  12.739 |  12.167 |  13.311 |  45.976 | 6.49e-25 | 1.95e-24 |  25 |
| two-sided against published score, partial50_h, forage-grasses-drought                 |  25.424 |  23.866 |  26.983 |  33.667 | 1.03e-21 | 2.06e-21 |  25 |
| two-sided against published score, partial50_h, wheat-breeding-multimodal              |  12.237 |  11.129 |  13.344 |  22.803 | 8.95e-18 | 8.95e-18 |  25 |
| two-sided against published score, partial50_h, cimmyt-wheat-genomics-phenomics        |  26.591 |  25.733 |  27.45  |  63.911 | 2.55e-28 | 7.65e-28 |  25 |
| two-sided against published score, partial75_h, forage-grasses-drought                 |  35.009 |  32.456 |  37.561 |  28.306 | 5.98e-20 | 1.2e-19  |  25 |
| two-sided against published score, partial75_h, wheat-breeding-multimodal              |  24.443 |  22.425 |  26.46  |  25.005 | 1.07e-18 | 1.07e-18 |  25 |
| two-sided against published score, partial75_h, cimmyt-wheat-genomics-phenomics        |  42.914 |  41.852 |  43.976 |  83.401 | 4.41e-31 | 1.32e-30 |  25 |
| two-sided against published score, attenuation1, forage-grasses-drought                |  39.552 |  37.718 |  41.386 |  44.511 | 1.4e-24  | 2.8e-24  |  25 |
| two-sided against published score, attenuation1, wheat-breeding-multimodal             |  30.107 |  28.377 |  31.837 |  35.916 | 2.24e-22 | 2.24e-22 |  25 |
| two-sided against published score, attenuation1, cimmyt-wheat-genomics-phenomics       |  46.231 |  44.99  |  47.471 |  76.917 | 3.05e-30 | 9.16e-30 |  25 |
| two-sided against published score, gauss1, forage-grasses-drought                      |  -4.752 |  -5.338 |  -4.167 | -16.742 | 9.69e-15 | 9.69e-15 |  25 |
| two-sided against published score, gauss1, wheat-breeding-multimodal                   |  -6.704 |  -7.101 |  -6.308 | -34.906 | 4.39e-22 | 1.32e-21 |  25 |
| two-sided against published score, gauss1, cimmyt-wheat-genomics-phenomics             |  -3.853 |  -4.101 |  -3.606 | -32.102 | 3.14e-21 | 6.29e-21 |  25 |
| two-sided against published score, gauss_h, forage-grasses-drought                     |  -4.902 |  -5.534 |  -4.27  | -16.013 | 2.59e-14 | 2.59e-14 |  25 |
| two-sided against published score, gauss_h, wheat-breeding-multimodal                  |  -6.886 |  -7.444 |  -6.328 | -25.482 | 6.89e-19 | 1.38e-18 |  25 |
| two-sided against published score, gauss_h, cimmyt-wheat-genomics-phenomics            |  -3.926 |  -4.176 |  -3.677 | -32.527 | 2.31e-21 | 6.93e-21 |  25 |
| two-sided against published score, swap1, forage-grasses-drought                       |  -2.045 |  -3.411 |  -0.678 |  -3.088 | 0.005    | 0.01     |  25 |
| two-sided against published score, swap1, wheat-breeding-multimodal                    |   0.347 |  -0.498 |   1.192 |   0.849 | 0.404    | 0.404    |  25 |
| two-sided against published score, swap1, cimmyt-wheat-genomics-phenomics              |  -1.127 |  -1.727 |  -0.527 |  -3.877 | 0.000718 | 0.002    |  25 |
| two-sided against published score, drift1, forage-grasses-drought                      |  -4.314 |  -4.989 |  -3.638 | -13.18  | 1.75e-12 | 1.75e-12 |  25 |
| two-sided against published score, drift1, wheat-breeding-multimodal                   |  -7.421 |  -8.038 |  -6.804 | -24.82  | 1.27e-18 | 3.8e-18  |  25 |
| two-sided against published score, drift1, cimmyt-wheat-genomics-phenomics             |  -3.719 |  -4.055 |  -3.384 | -22.875 | 8.32e-18 | 1.66e-17 |  25 |
| two-sided against published score, drift_h, forage-grasses-drought                     |  -4.895 |  -5.644 |  -4.146 | -13.49  | 1.07e-12 | 1.07e-12 |  25 |
| two-sided against published score, drift_h, wheat-breeding-multimodal                  |  -8.443 |  -9.522 |  -7.363 | -16.138 | 2.19e-14 | 4.37e-14 |  25 |
| two-sided against published score, drift_h, cimmyt-wheat-genomics-phenomics            |  -3.714 |  -4.141 |  -3.287 | -17.965 | 2.01e-15 | 6.04e-15 |  25 |
