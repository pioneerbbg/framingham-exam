"""第 3 題最後一步：最終模型在 test set 上只評估一次。
用法：python scripts/04_final_test.py --dry-run  只用 train 內部切分試跑程式，不讀 test
      python scripts/04_final_test.py            正式執行；結果已存在就拒絕再跑
      python scripts/04_final_test.py --recheck  供評分者核對重現性：重算並與已存結果比對，不覆寫"""
import json
import sys

import numpy as np
import pandas as pd
from common import ROOT, TARGET, now
from sklearn.metrics import brier_score_loss, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split

sys.path.insert(0, str(ROOT))
import baseline
import model

OUT = ROOT / "results" / "test_result.json"
N_BOOT, SEED = 2000, 2026


def bootstrap(y, p_final, p_base):
    """分層 bootstrap：發病與未發病分開重抽，兩個模型用同一批樣本，才能比較差異。"""
    rng = np.random.default_rng(SEED)
    pos, neg = np.flatnonzero(y == 1), np.flatnonzero(y == 0)
    res = []
    for _ in range(N_BOOT):
        i = np.r_[rng.choice(pos, len(pos)), rng.choice(neg, len(neg))]
        a, b = roc_auc_score(y[i], p_final[i]), roc_auc_score(y[i], p_base[i])
        res.append((a, b, a - b))
    return np.percentile(res, [2.5, 97.5], axis=0).T


def assess(train, test):
    X, y = train.drop(columns=TARGET), train[TARGET]
    Xt, yt = test.drop(columns=TARGET), test[TARGET].to_numpy()
    p = {k: m.build_model().fit(X, y).predict_proba(Xt)[:, 1] for k, m in (("final", model), ("baseline", baseline))}
    ci = bootstrap(yt, p["final"], p["baseline"])
    auc = {k: roc_auc_score(yt, v) for k, v in p.items()}
    roc = {}
    for k, v in p.items():
        f, t, _ = roc_curve(yt, v)
        roc[k] = [[round(a, 4), round(b, 4)] for a, b in zip(f, t)]
    # 校準：依預測風險由低到高分十組，比較平均預測風險與實際發病率
    g = pd.qcut(pd.Series(p["final"]).rank(method="first"), 10, labels=False)
    cal = [[round(float(p["final"][g == k].mean()), 4), round(float(yt[g == k].mean()), 4), int((g == k).sum())] for k in range(10)]
    r = lambda v: round(float(v), 4)
    return dict(n_train=len(train), n_test=len(test), events_test=int(yt.sum()),
                auc_final=r(auc["final"]), ci_final=[r(v) for v in ci[0]],
                auc_baseline=r(auc["baseline"]), ci_baseline=[r(v) for v in ci[1]],
                diff=r(auc["final"] - auc["baseline"]), ci_diff=[r(v) for v in ci[2]],
                brier_final=r(brier_score_loss(yt, p["final"])), brier_null=r(yt.mean() * (1 - yt.mean())),
                ci_method=f"分層 bootstrap 百分位法，{N_BOOT} 次，種子 {SEED}", roc=roc, calibration=cal)


def show(r):
    print(f"test：{r['n_test']} 人，發病 {r['events_test']} 人")
    print(f"最終模型 AUC = {r['auc_final']:.4f}（95% CI {r['ci_final'][0]:.4f}–{r['ci_final'][1]:.4f}）")
    print(f"基準模型 AUC = {r['auc_baseline']:.4f}（95% CI {r['ci_baseline'][0]:.4f}–{r['ci_baseline'][1]:.4f}）")
    print(f"差異 = {r['diff']:+.4f}（95% CI {r['ci_diff'][0]:+.4f} 至 {r['ci_diff'][1]:+.4f}）")
    print(f"Brier 分數 = {r['brier_final']:.4f}（一律猜平均發病率為 {r['brier_null']:.4f}）")


if __name__ == "__main__":
    split = ROOT / "data" / "split"
    train = pd.read_csv(split / "train.csv")
    if "--dry-run" in sys.argv:
        a, b = train_test_split(train, test_size=0.2, stratify=train[TARGET], random_state=1)
        print("【試跑】只用 train 內部切分，以下數字不可引用")
        show(assess(a, b))
        raise SystemExit
    if "--recheck" not in sys.argv and OUT.exists():
        raise SystemExit("test set 已評估過，拒絕重跑（見 results/test_result.json）。核對重現性請加 --recheck。")
    r = assess(train, pd.read_csv(split / "test.csv"))
    if "--recheck" in sys.argv:
        old = json.loads(OUT.read_text(encoding="utf-8"))
        same = all(old[k] == r[k] for k in r)
        print("重現性核對：" + ("與已存結果完全相同" if same else "與已存結果不同，請檢查套件版本"))
        raise SystemExit(0 if same else 1)
    r["run_at"] = now()
    OUT.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    show(r)
