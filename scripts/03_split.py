"""第 3 題步驟一：先切出 20% test set（依 TenYearCHD 分層），之後 autoresearch 不得讀取。
用法：python scripts/03_split.py"""
import pandas as pd
from sklearn.model_selection import train_test_split
from common import CLEAN, ROOT, TARGET

SEED = 20261230
out = ROOT / "data" / "split"
out.mkdir(exist_ok=True)
df = pd.read_csv(CLEAN)
train, test = train_test_split(df, test_size=0.2, stratify=df[TARGET], random_state=SEED)
train.sort_index().to_csv(out / "train.csv", index=False, lineterminator="\n")
test.sort_index().to_csv(out / "test.csv", index=False, lineterminator="\n")
for name, d in (("train", train), ("test", test)):
    print(f"{name}：{len(d)} 列，冠心病 {int(d[TARGET].sum())} 人（{d[TARGET].mean():.2%}）")
