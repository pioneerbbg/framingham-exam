# CLAUDE.md：專案規則

## 專案目的
用 Framingham 教學資料（4,240 筆 × 16 欄）預測 TenYearCHD，流程為：資料檢視 → 清理 → autoresearch 改進模型 → 網頁報告。

## 必守規則
1. **不改原始資料**：`data/framingham.csv` 只讀。任何修改一律另存新檔。每支程式開頭以 SHA-256 核對原始檔。
2. **留紀錄**：每完成一題，在 `logs/執行紀錄.md` 文末「附加」一筆（時間、指令、結果、驗證方式），然後 commit。不可改寫舊紀錄。
3. **不編造**：數字必須來自程式輸出；沒有驗證的事寫「未驗證」。
4. 程式註解與輸出訊息使用**繁體中文**。
5. `.env`、金鑰、密碼不可進版控。

## 建模規則
- test set（`data/split/test.csv`）在 autoresearch 期間不可讀取，選定模型後只跑一次。
- `evaluate.py` 定稿後不可修改（雜湊值在 `evaluate.sha256`）；autoresearch 只能改 `model.py`。
- 缺值推估、標準化等「從資料學參數」的步驟一律放進 Pipeline，只在訓練折上 fit。

## 重跑順序
見 README.md。所有指令都在專案根目錄執行。
