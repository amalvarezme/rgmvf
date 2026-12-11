"""E-A1 (protocol v02, Section 7A): the ablation arms, the sensor-check detector, the logged trainer and the stage."""
import json
import sys

import numpy as np
import pandas as pd
import pytest
import torch
import torch.nn.functional as F

from illus import train_logged
from models import MISSING_PENALTY, MODELS, SensorCheck, agree_reliability, failure_scores
from real import E_A1_ARMS, ablation_job, ablation_lr, ablation_plan
from run import train_torch

VIEWS = [[0, 1, 2], [3, 4], [5, 6, 7, 8]]
MAIN_COLUMNS = "dataset seed fold regime arm condition metric value".split()


def _pair(name, base="rgate10"):
    torch.manual_seed(0)
    ref = MODELS[base](VIEWS, 3, n_train=64)
    var = MODELS[name](VIEWS, 3, n_train=64)
    var.load_state_dict(ref.state_dict())
    ref.eval(), var.eval()
    return ref, var


def _toy(n=240, seed=0):
    rng = np.random.default_rng(seed)
    y = rng.integers(0, 3, n)
    X = (rng.normal(0, 1.5, (3, 9))[y] + rng.normal(0, 1, (n, 9))).astype(np.float32)
    return X, y


def test_e_a1_arm_labels_are_the_protocol_labels_and_trainable_arms_are_registered():
    assert E_A1_ARMS == ["rgate10", "rgate9_vdrop", "agreement-only", "energy-only", "keep-gate-only",
                         "conflict-factor-only", "sensor-check", "poe_agree"]
    assert all(a in MODELS for a in E_A1_ARMS if a != "sensor-check")


def test_keep_gate_only_and_conflict_factor_only_fuse_with_one_component():
    x = torch.randn(32, 9)
    for name, expect in (("keep-gate-only", lambda o, n: o["gate"]),
                         ("conflict-factor-only", lambda o, n: n.conflict_factor(o["conflict_logit"]))):
        ref, var = _pair(name)
        with torch.no_grad():
            o_ref, o_var = ref(x), var(x)
        assert torch.allclose(o_ref["weight"], o_ref["gate"] * ref.conflict_factor(o_ref["conflict_logit"]))
        assert torch.allclose(o_var["weight"], expect(o_var, var))
        assert torch.allclose(o_var["logp"], var.fuse(o_var["lp"], o_var["weight"]))
        assert torch.allclose(o_var["rel"], o_ref["rel"])  # the failure channel is rgate10's


def test_agreement_only_and_energy_only_report_one_term_with_the_same_zero_check():
    x = torch.randn(32, 9)
    x[:8, 3:5] = 0.0
    for name, term in (("agreement-only", lambda o: o["agree"]), ("energy-only", lambda o: -F.relu(o["typ_one"]))):
        ref, var = _pair(name)
        with torch.no_grad():
            o_ref, o_var = ref(x), var(x)
        assert torch.allclose(o_var["logp"], o_ref["logp"])  # the same network: only the reported score differs
        zero = o_var["zero_view"]
        assert zero[:8, 1].all() and (o_var["rel"][zero] == -MISSING_PENALTY).all()
        assert torch.allclose(o_var["rel"][~zero], term(o_var)[~zero])


def test_failure_scores_two_signal_is_the_rgate10_failure_channel():
    ref, _ = _pair("agreement-only")
    x = torch.randn(16, 9)
    x[:4, :3] = 0.0
    with torch.no_grad():
        o = ref(x)
        rel, agree, z, zero = agree_reliability(o["lp_probe"], x, VIEWS, ref.etyp)
    assert torch.allclose(failure_scores(agree, z, zero)["two_signal"], rel)
    assert torch.allclose(o["rel"], rel)


def test_sensor_check_flags_zero_and_high_energy_views_and_fits_on_non_zero_rows():
    rng = np.random.default_rng(0)
    X = rng.normal(0, 1, (400, 9)).astype(np.float32)
    Xz = X.copy()
    Xz[:100, 3:5] = 0.0  # all-zero rows must not enter the statistics
    a, b = SensorCheck(VIEWS).fit(X), SensorCheck(VIEWS).fit(Xz)
    assert abs(float(a.med[1] - b.med[1])) < 0.15
    T = rng.normal(0, 1, (6, 9)).astype(np.float32)
    T[0, 3:5] = 0.0
    T[1, 5:9] *= 10.0  # high energy
    T[2, 0:3] *= 0.01  # low energy: one-sided z ignores it
    s = a.score(T)
    assert s[0, 1] == -MISSING_PENALTY
    assert s[1, 2] < -1.0 and s[2, 0] == 0.0
    assert SensorCheck(VIEWS, two_sided=True).fit(X).score(T)[2, 0] < -1.0


def test_train_logged_in_aug_trains_the_model_train_torch_trains_and_its_terms_sum_to_the_total():
    X, y = _toy()
    tr, va = slice(0, 180), slice(180, 240)
    p_ref, ep_ref = train_torch("rgate10", VIEWS, 3, X[tr], y[tr], X[va], y[va], 7, "aug", lr=3e-3)
    net, hist = train_logged("rgate10", VIEWS, 3, X[tr], y[tr], X[va], y[va], 7, 3e-3, regime="aug")
    with torch.no_grad():
        p_log = net(torch.tensor(X[va]))["logp"].exp().numpy()
    assert len(hist) == ep_ref
    assert np.array_equal(p_log, p_ref(X[va])[0])
    terms = [k for k in hist[0] if k.startswith("train_") and k != "train_total"]
    assert {"train_fused_nll", "train_gate_bce", "train_conflict_kl", "train_vdrop_nll"} <= set(terms)
    for h in hist:
        assert abs(sum(h[k] for k in terms) - h["train_total"]) < 1e-4


def test_derived_scores_equal_the_scores_of_the_standalone_trained_arms():
    X, y = _toy(seed=1)
    tr, va = slice(0, 180), slice(180, 240)
    base, _ = train_torch("rgate10", VIEWS, 3, X[tr], y[tr], X[va], y[va], 3, "aug", lr=3e-3)
    Xt = torch.tensor(X[va])
    Xt[:10, 5:9] = 0.0
    with torch.no_grad():
        o = base.net(Xt)
    for arm, kind in (("agreement-only", "agreement"), ("energy-only", "energy")):
        alone, _ = train_torch(arm, VIEWS, 3, X[tr], y[tr], X[va], y[va], 3, "aug", lr=3e-3)
        with torch.no_grad():
            rel = alone.net(Xt)["rel"]
        assert torch.equal(rel, failure_scores(o["agree"], o["typ_one"], o["zero_view"])[kind])


def test_ablation_plan_trains_rgate10_once_for_the_derived_arms_and_lr_inherits_rgate10():
    plan = ablation_plan(E_A1_ARMS)
    assert plan["rgate10"] == ["rgate10", "agreement-only", "energy-only"]
    assert "agreement-only" not in plan and "energy-only" not in plan
    assert ablation_plan(["energy-only"]) == {"rgate10": ["energy-only"]}
    lrs = {"d": {"rgate10": 1e-3, "poe_agree": 3e-4}}
    assert ablation_lr(lrs, "d", "keep-gate-only") == 1e-3
    assert ablation_lr(lrs, "d", "poe_agree") == 3e-4
    assert ablation_lr(lrs, "d", "sensor-check") is None
    with pytest.raises(SystemExit):
        ablation_lr({}, "d", "rgate10")


def test_ablation_job_rows_follow_the_main_schema_and_derived_arms_write_detection_only(tiny_root):
    rows, timing, hist, ex = ablation_job("tiny-agro", str(tiny_root), "rgate10",
                                          ["rgate10", "agreement-only", "energy-only"], 42, 0, 3e-3, keep_scores=True)
    df = pd.DataFrame(rows, columns=MAIN_COLUMNS)
    assert (df.regime == "aug").all() and timing[4] == "rgate10" and timing[5] == len(hist) > 0
    assert set(df[df.arm != "rgate10"].metric) <= {"detect_auroc", "detect_top1"}
    conds = set(df[(df.arm == "rgate10") & (df.metric == "bacc")].condition)
    assert {"clean", "gauss1", "dropout1", "drift1", "swap1"} <= conds
    for arm in ("agreement-only", "energy-only"):
        assert set(df[(df.arm == arm) & (df.metric == "detect_auroc")].condition) == conds - {"clean"}
    te, rel, pred = ex["rel"]
    assert rel.shape == (len(te), 3) and pred.shape == (len(te),)
    assert {"clean|rgate10", "gauss1|agreement-only", "gauss1|mask"} <= set(ex["scores"])
    rows, timing, hist, ex = ablation_job("tiny-agro", str(tiny_root), "sensor-check", ["sensor-check"], 42, 0, None)
    assert hist == [] and timing[5] == 0 and ex["rel"] is None and ex["scores"] is None
    assert set(pd.DataFrame(rows, columns=MAIN_COLUMNS).metric) <= {"detect_auroc", "detect_top1"}


def test_ablation_stage_writes_its_outputs_and_the_report_reads_them(tiny_root, tmp_path, monkeypatch):
    import e_a1_report
    import real

    lr = tmp_path / "lr.json"
    lr.write_text(json.dumps({"tiny-agro": {"rgate10": 3e-3}}))
    out = tmp_path / "v5"
    monkeypatch.setattr(sys, "argv", ["real.py", "ablation", "--root", str(tiny_root), "--datasets", "tiny-agro",
                                      "--seeds", "42", "--folds", "0", "1", "--jobs", "1", "--out", str(out),
                                      "--lr-file", str(lr)])
    real.cli()
    m = pd.read_csv(out / "ablation_metrics.csv")
    assert list(m.columns) == MAIN_COLUMNS and set(m.arm) == set(E_A1_ARMS)
    assert set(pd.read_csv(out / "ablation_timing.csv").arm) == {"rgate10", "rgate9_vdrop", "keep-gate-only",
                                                                 "conflict-factor-only", "sensor-check", "poe_agree"}
    h = pd.read_csv(out / "ablation_history.csv")
    assert list(h.columns[:5]) == ["dataset", "arm", "seed", "fold", "epoch"] and "val_bacc" in h
    with np.load(out / "ablation_rel.npz") as z:
        assert {"tiny-agro|rgate10|42|0|pred", "tiny-agro|rgate10|42|1|rel"} <= set(z.files)
    assert len(list((out / "ablation_scores").glob("*.npz"))) == 12
    cfg = json.loads((out / "ablation_config.json").read_text())
    assert cfg["lr"]["tiny-agro"]["keep-gate-only"] == 3e-3 and cfg["lr"]["tiny-agro"]["sensor-check"] is None
    monkeypatch.setattr(sys, "argv", ["e_a1_report.py", "--run", str(out)])
    e_a1_report.cli()
    a1 = pd.read_csv(out / "e_a1" / "table_a1.csv")
    assert list(a1.columns) == ["Arm", "Dataset", "Condition", "Detection AUROC mean", "sd", "n"]
    assert list(pd.read_csv(out / "e_a1" / "table_a2.csv").columns) == ["Arm", "Dataset", "Condition",
                                                                        "Balanced accuracy mean", "sd", "NLL", "n"]
    assert set(a1.Arm) == set(e_a1_report.A1_ARMS)
    for f in ("fig_a_b_terms.csv", "fig_a_c_convergence.csv", "fig_a_d_scores.csv", "table_a3.md"):
        assert (out / "e_a1" / f).exists()
    d = pd.read_csv(out / "e_a1" / "fig_a_d_scores.csv")
    assert set(d.view_state) == {"intact", "corrupted"} and set(d.arm) <= set(e_a1_report.FIG_D_ARMS)


def test_e_a1_families_hold_one_comparison_for_a_and_two_for_b_with_holm():
    from e_a1_report import tests

    rng = np.random.default_rng(0)
    rows = []
    for arm, shift in (("rgate10", 2.0), ("energy-only", 0.0), ("keep-gate-only", 1.0), ("conflict-factor-only", 0.5)):
        for seed in range(5):
            for fold in range(5):
                for metric in ("detect_auroc", "bacc"):
                    rows.append(("d", seed, fold, "aug", arm, "gauss1", metric, 70 + shift + rng.normal(0, 0.5)))
    m = pd.DataFrame(rows, columns=MAIN_COLUMNS)
    (ha, ta), (hb, tb) = tests(m)
    assert list(ta.other) == ["energy-only"] and np.allclose(ta.p, ta.p_holm)
    assert sorted(tb.other) == ["conflict-factor-only", "keep-gate-only"]
    assert np.allclose(tb.p_holm.max(), min(1.0, max(tb.p.max(), 2 * tb.p.min())))
    assert (ta.n == 25).all()
