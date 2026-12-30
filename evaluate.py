"""評分程式（定稿後不可修改）：只讀 train.csv，以固定的分層 5-fold CV 計算 AUC。
用法：python evaluate.py          顯示各折分數
      python evaluate.py --score  只輸出一個數字（供 autoresearch 的 Verify 使用）"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedKFold

from model import build_model

TARGET = "TenYearCHD"
SEED = 2026


def main():
    train = pd.read_csv(Path(__file__).parent / "data" / "split" / "train.csv")
    X, y = train.drop(columns=TARGET), train[TARGET]
    assert X.shape[1] == 15, "應使用其餘 15 個欄位"
    scores = []
    for tr, va in StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED).split(X, y):
        m = build_model().fit(X.iloc[tr], y.iloc[tr])
        scores.append(roc_auc_score(y.iloc[va], m.predict_proba(X.iloc[va])[:, 1]))
    if "--score" in sys.argv:
        print(f"{np.mean(scores):.6f}")
    else:
        print("各折 AUC：" + "、".join(f"{s:.4f}" for s in scores))
        print(f"平均 CV AUC = {np.mean(scores):.6f}（折間標準差 {np.std(scores, ddof=1):.4f}）")


if __name__ == "__main__":
    main()
