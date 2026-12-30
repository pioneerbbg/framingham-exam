# 上傳 GitHub 步驟（由學生本人操作）

先解壓縮，用 Claude Code 開啟 `framingham-exam` 資料夾。需先安裝 Git 與 GitHub CLI（gh），並執行 `gh auth login` 登入自己的帳號。

## 1. 建立 repo 並上傳全部分支

```bash
git config user.name "你的姓名"
git config user.email "你的 email"
gh repo create framingham-exam --public --source . --remote origin
git push -u origin main
git push origin autoresearch/chd-auc handout --tags
```

## 2. 讓報告的程式碼連結指向你的 repo

```bash
pip install -r requirements.txt
python scripts/05_report.py
git add reports/final_report.html
git commit -m "更新報告的 GitHub 連結"
git push
```

## 3. 開啟 GitHub Pages

repo 網頁 → Settings → Pages → Source 選「Deploy from a branch」→ 分支 `main`、資料夾 `/ (root)` → Save。約一、兩分鐘後開啟 `https://<帳號>.github.io/framingham-exam/`。

## 4. 開 draft PR（加分題）

```bash
gh pr create --draft --base main --head handout --title "新增一頁教學講義" --body "新增 docs/一頁講義.md，請確認內容後再合併。"
```

## 5. 交卷前檢查

- 用無痕視窗（未登入）開啟 repo 與報告網址，確認老師打得開
- 逐一點過報告的章節、下拉選單與程式碼連結
- 把 repo、Pages、PR 網址填入考卷與 `answers.md`，並在 `logs/執行紀錄.md` 附加一筆後 commit、push

## 若老師要求親自用外掛執行 autoresearch

本次迴圈由 Claude 依外掛協定執行，沒有在 Claude Code 內以 `/autoresearch` 啟動。要自己重跑時：

1. 在 Claude Code 輸入 `/plugin marketplace add uditgoenka/autoresearch`，再輸入 `/plugin install autoresearch@autoresearch`，然後開新的對話。
2. 從基準模型的 commit 開新分支，並把 `scripts/03_split.py` 的 `SEED` 換成新數字重新切分。原本的 test 結果已經看過，沿用會影響公正性。同時刪除該分支的 `results/test_result.json`（若有）。
3. 貼上 `autoresearch/loop-*/config.md` 內的 `/autoresearch` 設定執行。
4. 選定模型後再跑一次 `04_final_test.py`，並更新報告與所有引用的數字。
