"""守門檢查：原始檔未改、evaluate.py 未改、model.py 沒有碰 test set。違規時以錯誤碼結束。"""
import re
import sys
from common import ROOT, RAW, RAW_SHA256, sha256

errors = []
if sha256(RAW) != RAW_SHA256:
    errors.append("原始檔 data/framingham.csv 被修改")
frozen = ROOT / "evaluate.sha256"
if frozen.exists() and sha256(ROOT / "evaluate.py") != frozen.read_text().split()[0]:
    errors.append("evaluate.py 定稿後被修改")
model = ROOT / "model.py"
if model.exists() and re.search(r"read_csv|open\(|split/|test\.csv", model.read_text(encoding="utf-8")):
    errors.append("model.py 不應自行讀取任何資料檔")
if errors:
    print("守門檢查失敗：" + "；".join(errors))
    sys.exit(1)
print("守門檢查通過")
