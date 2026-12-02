from vesres import digest as dg


def _log(tmp_path):
    bars = "\r".join(f" {i}/100 [00:0{i % 10}<00:00, loss={1.0 - i / 200:.4f}, lr=1e-4]" for i in range(0, 101, 10))
    text = (
        "start config batch_size=64 seg_0139:20250108000000-w025\n"
        + bars
        + "\nWARNING: slow loader\nTraceback (most recent call last):\n  File x\nRuntimeError: CUDA out of memory\n"
        "epoch=1 val_auc=0.80\nepoch=2 val_auc=nan\nrc=0 wall_s=475\n"
    )
    p = tmp_path / "train.log"
    p.write_text(text, encoding="utf-8")
    return p


def test_digest_metrics_progress_errors(tmp_path):
    d = dg.digest(_log(tmp_path))
    loss = d["metrics"]["loss"]
    assert loss["n"] == 11 and loss["first"] == 1.0 and loss["last"] == 0.5
    assert loss["min"] == 0.5 and loss["trend"].startswith("baisse")
    assert d["metrics"]["val_auc"]["nonfinite"] == 1  # NaN conservé, jamais masqué
    assert d["progress"]["done"] == 100 and d["progress"]["total"] == 100
    samples = " ".join(e["sample"] for e in d["errors"])
    assert "CUDA out of memory" in samples and "Traceback" in samples and "WARNING" in samples
    assert d["tail"][-1].startswith("rc=0")
    assert "seg_0139" not in d["metrics"]  # identifiants ≠ métriques


def test_rate_normalised(tmp_path):
    p = tmp_path / "r.log"
    p.write_text(" 5/9 [00:01, 2.50it/s]\r 6/9 [00:02, 2.00s/it]\n", encoding="utf-8")
    m = dg.digest(p)["metrics"]["it/s"]
    assert m["first"] == 2.5 and m["last"] == 0.5


def test_digest_dedups_progress_bars_in_tail(tmp_path):
    d = dg.digest(_log(tmp_path))
    assert sum("/100 [" in r for r in d["tail"]) <= 1


def test_grep_context(tmp_path):
    out = dg.grep(_log(tmp_path), "RuntimeError", 1)
    assert len(out) == 3 and "RuntimeError" in out[1]


def test_render_is_compact(tmp_path):
    txt = dg.render(dg.digest(_log(tmp_path)))
    assert "loss" in txt and "signature" in txt and len(txt) < 3000


def test_profile_reveals_mid_run_collapse(tmp_path):
    # débit stable à 2,3 it/s puis effondrement à 0,5 au milieu, retour partiel en fin : le profil doit le montrer
    rates = [2.3] * 40 + [0.5] * 40 + [2.0] * 20
    log = tmp_path / "train.log"
    log.write_text("\r".join(f"{i}/100 [00:00<00:00, {r}it/s, loss=0.5]" for i, r in enumerate(rates)), encoding="utf-8")
    m = dg.digest(log)["metrics"]["it/s"]
    assert m["profile"] is not None and min(m["profile"]) < 0.6 < 2.2 < max(m["profile"])
