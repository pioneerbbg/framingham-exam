# autoresearch 設定（執行前寫定）

依 github.com/uditgoenka/autoresearch v2.3.02（commit b12e819）`claude-plugin/commands/autoresearch.md` 的 Classic 迴圈協定。

```
/autoresearch
Goal: 提高預測 TenYearCHD 的 CV AUC
Scope: model.py
Metric: 5-fold CV AUC
Direction: higher_is_better
Verify: python evaluate.py --score
Guard: python scripts/check_rules.py
Iterations: 8
--no-fork
```

- 保留門檻：進步須 ≥ 0.0005（比外掛預設「大於雜訊」嚴格；評分程式固定種子，雜訊為 0）。
- 每輪只改一件事 → commit → Verify → Guard → 保留，或以 `git revert` 放棄。
- test set 不可讀取；`evaluate.py` 為評分程式，不可修改。

**執行方式說明**：本次由 Claude 在雲端環境讀取上述協定後逐步執行，不是在 Claude Code 裡安裝外掛並輸入 `/autoresearch` 啟動。
