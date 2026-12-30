"""共用設定：路徑、原始檔核對、附加執行紀錄。"""
import hashlib
from datetime import datetime, timezone, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "framingham.csv"
CLEAN = ROOT / "QC" / "framingham_clean_v1.csv"
RAW_SHA256 = "02c0e57dc0361b420becf1facec0a054af06c420eae0ae2faf0fdc8591fadb018"
RAW_URL = ("https://raw.githubusercontent.com/GauravPadawe/Framingham-Heart-Study/"
           "43cda49873de043c4f155e7cde17d6be9a196d0a/framingham.csv")
TARGET = "TenYearCHD"
TAIPEI = timezone(timedelta(hours=8))

# 欄位：(中文名, 單位或編碼, 官方文件記載範圍；類別欄位為 None)
# 範圍來源：NHLBI BioLINCC《FHS Teaching Longitudinal Data Documentation》
FIELDS = {
    "male": ("性別", "1=男, 0=女", None),
    "age": ("年齡", "歲", (32, 81)),
    "education": ("教育程度", "1=高中肄業, 2=高中/GED, 3=大學肄業/職校, 4=大學", None),
    "currentSmoker": ("目前吸菸", "1=是, 0=否", None),
    "cigsPerDay": ("每日菸量", "支/日", (0, 90)),
    "BPMeds": ("服用降壓藥", "1=是, 0=否", None),
    "prevalentStroke": ("曾中風", "1=是, 0=否", None),
    "prevalentHyp": ("盛行高血壓", "1=是, 0=否", None),
    "diabetes": ("糖尿病", "1=是, 0=否", None),
    "totChol": ("總膽固醇", "mg/dL", (107, 696)),
    "sysBP": ("收縮壓", "mmHg", (83.5, 295)),
    "diaBP": ("舒張壓", "mmHg", (30, 150)),
    "BMI": ("身體質量指數", "kg/m²", (14.43, 56.8)),
    "heartRate": ("心率", "次/分", (37, 220)),
    "glucose": ("血糖（隨機）", "mg/dL", (39, 478)),
    "TenYearCHD": ("10 年冠心病", "1=是, 0=否", None),
}
CODES = {"male": {0, 1}, "education": {1, 2, 3, 4}, "currentSmoker": {0, 1}, "BPMeds": {0, 1},
         "prevalentStroke": {0, 1}, "prevalentHyp": {0, 1}, "diabetes": {0, 1}, "TenYearCHD": {0, 1}}


def sha256(path):
    """計算檔案雜湊值，用來確認檔案沒有被改過。"""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_raw():
    """讀原始檔；雜湊值不符就停止。原始檔的缺值寫成字串 NA。"""
    if sha256(RAW) != RAW_SHA256:
        raise SystemExit("錯誤：data/framingham.csv 與原始版本不符，停止執行。")
    df = pd.read_csv(RAW)
    assert df.shape == (4240, 16), f"列數或欄數不符：{df.shape}"
    return df


def now():
    return datetime.now(TAIPEI).strftime("%Y-%m-%d %H:%M (UTC+8)")
