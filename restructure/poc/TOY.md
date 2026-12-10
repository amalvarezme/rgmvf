# Toy sets (thesis chapter 9 synthetic data)

Generator: `toy.py` (`make_toy(name, seed)`; same seed, same bytes; pinned by `tests/test_toy.py`).
`datasets synth` has no multi-view kind, so the generator lives here. No rice data is used anywhere.

## `blocks` (thesis 9.1.1)

| Parameter | Value | Source |
|---|---|---|
| N, classes, per class | 3000, 3, 1000 | thesis |
| Views | A, B, C, 6 features each (P = 18) | thesis |
| Class signal | class K only in view K: x = mu_c + z w + eps, c ~ pi, z ~ N(0, 1) | thesis |
| Non-relevant views | N(0, 1); boosted N(0, 1.8^2) in B for class 0, C for class 1, A for class 2 | thesis |
| pi | (0.5, 0.3, 0.2) | assumption |
| mu_c | N(0, 2.0^2) per class, component and feature | assumption, tuned so a concatenation MLP reaches 96.0-96.2 % (thesis: 96.1 %) |
| w | N(0, 1), unit norm | assumption |
| sigma_K | (0.6, 0.8, 1.0) | assumption |

Logistic regression reaches 81 % here against 91.9 % in the thesis: the thesis constants are not recoverable from the text.

## `latent` (thesis 9.1, set-up paragraph)

| Parameter | Value | Source |
|---|---|---|
| N, classes | 6000, 3 | thesis |
| Latent | z \| y ~ N(mu_y, 0.5 I), mu = [-2, 0], [2, 0], [0, 2] | thesis |
| Linear view | z W_A + eps, W_A 2x6, eps sd 2.5 | form: thesis; noise sd: assumption |
| Nonlinear view | [sin u, u^2, tanh u] + eps, u = z U_B, eps sd 1.0 | form: thesis; noise sd: assumption |
| Spurious view | [z W_C + eps (sd 3.0), 1.2 onehot(y) + N(0, 1)], 25 % missing at random (zeros) | form and missing rate: thesis; constants: assumption |

The thesis describes the two generators in different places and with different N (3000 and 6000); both are kept.

## Corruption protocol (`corrupt`)

k views per sample, chosen at random; the returned mask is the ground truth for detection.
`gauss` (+N(0, 3^2), the only corruption seen in augmented training), `dropout` (set to 0, the training mean), `swap` (view copied from a sample of another class), `drift` (0.5 x + 2.5), `spurious_shift` (latent toy: nuisance columns rolled so they point to another class).
