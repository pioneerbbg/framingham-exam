"""第 2 題：資料清理。原始檔只讀，輸出到 QC/。
輸出：framingham_clean_v1.csv、逐格修改明細.csv、可疑值判定表.csv
用法：python scripts/02_clean.py"""
import pandas as pd
from common import CLEAN, FIELDS, ROOT, load_raw

QC = ROOT / "QC"


def fill_bpmeds_by_definition(df):
    """唯一的補值規則：由變項定義推得，不是統計推估。
    定義：服用降壓藥者一律歸為高血壓。因此「非高血壓」⇒「未服藥」，BPMeds 應為 0。
    只看同一人的 prevalentHyp，不用其他人的資料，也不用結果變項，所以不會造成資料洩漏。"""
    assert ((df.BPMeds == 1) & (df.prevalentHyp == 0)).sum() == 0, "資料與定義不符，不可套用此規則"
    mask = df.BPMeds.isna() & (df.prevalentHyp == 0)
    out = df.copy()
    out.loc[mask, "BPMeds"] = 0
    return out, mask


def suspicious(df):
    """列出每個可疑值與判定（保留／改為缺值）。列號以第一筆資料為 1。"""
    rules = [
        ("totChol", df.totChol >= 500, "保留", "罕見但可能（如家族性高膽固醇血症）；在官方記載範圍 107–696 內，無證據為輸入錯誤"),
        ("sysBP", df.sysBP >= 250, "保留", "舒張壓同時為 135，方向一致；在官方記載範圍 83.5–295 內"),
        ("BMI", df.BMI >= 50, "保留", "重度肥胖，臨床上可能；在官方記載範圍 14.43–56.8 內"),
        ("heartRate", df.heartRate >= 140, "保留", "心搏過速，臨床上可能；在官方記載範圍 37–220 內"),
        ("glucose", df.glucose >= 300, "保留", "隨機血糖，且該筆皆標為糖尿病，彼此相符；在官方記載範圍 39–478 內"),
        ("diaBP", (df.sysBP - df.diaBP) < 20, "保留", "脈壓差偏小，但收縮壓仍高於舒張壓，無法判定哪一格有誤"),
        ("prevalentHyp", (df.prevalentHyp == 0) & ((df.sysBP >= 140) | (df.diaBP >= 90)), "保留", "高血壓需服藥，或第二次檢查的平均血壓達標；本欄單次偏高不構成矛盾"),
        ("prevalentHyp", (df.prevalentHyp == 1) & (df.BPMeds == 0) & (df.sysBP < 140) & (df.diaBP < 90), "保留", "高血壓需服藥，或第二次檢查的平均血壓達標；本欄單次正常不構成矛盾"),
    ]
    rows = []
    for c, m, act, why in rules:
        for i in df.index[m]:
            rows.append(dict(列號=i + 1, 欄位=c, 數值=df.at[i, c], sysBP=df.at[i, "sysBP"], diaBP=df.at[i, "diaBP"], 判定=act, 理由=why))
    return pd.DataFrame(rows)


def cell_log(raw, clean):
    """直接比對清理前後，列出每一格差異，不依賴清理規則自述。"""
    rows = []
    for c in raw.columns:
        a, b = raw[c], clean[c]
        for i in raw.index[~((a == b) | (a.isna() & b.isna()))]:
            rows.append(dict(列號=i + 1, 欄位=c, 原值="NA" if pd.isna(a[i]) else a[i], 新值=int(b[i]),
                             規則="R1", 理由="prevalentHyp=0，依定義必未服降壓藥"))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    raw = load_raw()
    clean, mask = fill_bpmeds_by_definition(raw)
    log, sus = cell_log(raw, clean), suspicious(raw)
    assert len(log) == int(mask.sum()), "明細筆數與規則命中數不符"
    # 還原整數欄位格式，缺值輸出為空白；換行統一為 LF
    ints = [c for c in clean if (clean[c].dropna() % 1 == 0).all()]
    clean.astype({c: "Int64" for c in ints}).to_csv(CLEAN, index=False, lineterminator="\n")
    log.to_csv(QC / "逐格修改明細.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
    sus.to_csv(QC / "可疑值判定表.csv", index=False, encoding="utf-8-sig", lineterminator="\n")
    back = pd.read_csv(CLEAN)
    assert back.shape == raw.shape and len(cell_log(raw, back)) == len(log), "存檔後內容不一致"
    print(f"逐格修改：{len(log)} 格；可疑值判定：{len(sus)} 筆，全部保留")
    print(sus.groupby(["欄位", "判定"]).size().to_string())
    print(f"遺漏格數：清理前 {int(raw.isna().sum().sum())} → 清理後 {int(back.isna().sum().sum())}")
    print(f"完整列數：清理前 {len(raw.dropna())} → 清理後 {len(back.dropna())}（共 {len(raw)} 列，未刪除任何列）")
    print("清理後各欄遺漏：", {c: int(n) for c, n in back.isna().sum().items() if n})
