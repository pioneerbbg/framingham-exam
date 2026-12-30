# Framingham 心臟研究：10 年冠心病風險分析

用公開教學資料（4,240 人 × 16 欄）預測 10 年內是否發生冠心病（`TenYearCHD`）。教學練習，不可用於臨床判斷。

## 主要結果

| 模型 | 5-fold CV AUC | test AUC（95% CI） |
|---|---|---|
| 基準 logistic regression | 0.7237 | 0.7235（0.6764–0.7697） |
| 最終模型（autoresearch 第 5 輪） | 0.7278 | **0.7174（0.6692–0.7642）** |

autoresearch 在 CV 上小幅進步 0.0041，但 test set 沒有重現（差異 −0.0061，95% CI −0.0169 至 +0.0052）。

## 報告位置

- 最終互動報告：`reports/final_report.html`（開啟 GitHub Pages 後，網址為 `https://<帳號>.github.io/<repo 名稱>/`）
- 描述性統計報告：`reports/descriptive_v1.html`
- 文字回答：`answers.md`；執行紀錄：`logs/執行紀錄.md`；資料修改：`QC/資料修改紀錄.md`
- autoresearch 各輪紀錄：`autoresearch/`（分支 `autoresearch/chd-auc` 保留完整 commit）

## 資料來源

- 原始檔：[GauravPadawe/Framingham-Heart-Study，commit 43cda49](https://raw.githubusercontent.com/GauravPadawe/Framingham-Heart-Study/43cda49873de043c4f155e7cde17d6be9a196d0a/framingham.csv)，SHA-256 `2c0e57dc0361b420becf1facec0a054af06c420eae0ae2faf0fdc8591fadb018`
- 欄位定義：[課程指定說明](https://pengdsci.github.io/datasets/FraminghamHeartStudy/FraminghamHeartStudy-description.pdf)；範圍依據 [NHLBI BioLINCC 文件](https://biolincc.nhlbi.nih.gov/media/teachingstudies/FHS_Teaching_Longitudinal_Data_Documentation_2021a.pdf)

## 重跑指令

Python 3.13，在專案根目錄執行：

```bash
pip install -r requirements.txt
python scripts/check_rules.py              # 確認原始檔與評分程式未被修改
python scripts/01_describe.py v2           # 描述性統計（改版另存，不覆蓋 v1）
python scripts/02_clean.py                 # 資料清理
python scripts/03_split.py                 # 切 train / test
python evaluate.py                         # 最終模型 CV AUC = 0.727846
python scripts/04_final_test.py --recheck  # 核對 test 結果，不覆寫
python scripts/05_report.py                # 重新產生最終報告
```

若系統找不到 `python`，請改用 `python3`（Mac）或 `py`（Windows）。
