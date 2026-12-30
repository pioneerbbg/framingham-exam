"""第 1 題：由原始檔產生互動式描述性統計報告（單一 HTML，可離線開啟）。
用法：python scripts/01_describe.py v1   （改版時換 v2，不覆蓋舊檔）"""
import json
import sys

import numpy as np
import pandas as pd
from common import CODES, FIELDS, RAW_SHA256, RAW_URL, ROOT, TARGET, load_raw, now


# 連續欄位的分組切點：用整數寬度，避免整數資料被切成寬窄不一的組
CUTS = {"age": range(35, 70, 5), "cigsPerDay": [1, 10, 20, 30, 40], "totChol": range(160, 341, 20),
        "sysBP": range(100, 191, 10), "diaBP": range(60, 116, 5), "BMI": range(18, 41, 2),
        "heartRate": range(50, 111, 5), "glucose": [60, 70, 80, 90, 100, 110, 126, 200]}


def summary_rows(df):
    """各欄摘要統計。"""
    rows = []
    for c, (zh, unit, rng) in FIELDS.items():
        s = df[c].dropna()
        rows.append(dict(col=c, zh=zh, unit=unit, n=len(s), miss=int(df[c].isna().sum()),
                         miss_pct=round(df[c].isna().mean() * 100, 2), mean=round(s.mean(), 2), sd=round(s.std(), 2),
                         min=float(s.min()), q1=float(s.quantile(.25)), med=float(s.median()),
                         q3=float(s.quantile(.75)), max=float(s.max()), cat=rng is None))
    return rows


def quality_checks(df):
    """逐條規則檢查，回傳（類別, 規則, 筆數, 判讀）。"""
    out = []
    neg = int((df.select_dtypes("number") < 0).sum().sum())
    code_bad = sum(int((~df[c].dropna().isin(v)).sum()) for c, v in CODES.items())
    zero = int((df[["totChol", "sysBP", "diaBP", "BMI", "heartRate", "glucose", "age"]] == 0).sum().sum())
    sentinel = int(df.isin([99, 999, 9999, -9, -99]).drop(columns=["heartRate", "glucose", "totChol", "sysBP", "diaBP"]).sum().sum())
    rng_bad = sum(int(((df[c] < r[0]) | (df[c] > r[1])).sum()) for c, (_, _, r) in FIELDS.items() if r)
    hyp, bp = df.prevalentHyp, (df.sysBP >= 140) | (df.diaBP >= 90)
    out += [
        ("特殊代碼", "負值", neg, "沒有用負數代表遺漏"),
        ("特殊代碼", "生理測量值為 0", zero, "沒有用 0 代表遺漏"),
        ("特殊代碼", "以 99、999 等代碼代表遺漏（非測量欄）", sentinel, "未發現；遺漏一律寫成文字 NA"),
        ("編碼", "類別欄出現未定義代碼", code_bad, "編碼皆符合定義"),
        ("範圍", "超出官方文件記載範圍", rng_bad, "沒有超出者，但部分極端值剛好在上限"),
        ("重複", "整列完全重複", int(df.duplicated().sum()), "無"),
        ("極端值", "總膽固醇 ≥ 500 mg/dL", int((df.totChol >= 500).sum()), "600 與 696；罕見但可能，696 為官方上限"),
        ("極端值", "收縮壓 ≥ 250 mmHg", int((df.sysBP >= 250).sum()), "295/135，為官方上限"),
        ("極端值", "BMI ≥ 50", int((df.BMI >= 50).sum()), "51.28 與 56.80，後者為官方上限"),
        ("極端值", "血糖 ≥ 300 mg/dL", int((df.glucose >= 300).sum()), f"其中 {int(((df.glucose >= 300) & (df.diabetes == 1)).sum())} 筆為糖尿病，彼此相符"),
        ("矛盾", "舒張壓 ≥ 收縮壓", int((df.diaBP >= df.sysBP).sum()), "無"),
        ("矛盾", "脈壓差（收縮壓−舒張壓）< 20", int((df.sysBP - df.diaBP < 20).sum()), "偏小但可能，標記"),
        ("矛盾", "不吸菸但菸量 > 0", int(((df.currentSmoker == 0) & (df.cigsPerDay > 0)).sum()), "無"),
        ("矛盾", "吸菸但菸量為 0", int(((df.currentSmoker == 1) & (df.cigsPerDay == 0)).sum()), "無"),
        ("矛盾", "吸菸但菸量遺漏", int(((df.currentSmoker == 1) & df.cigsPerDay.isna()).sum()), "菸量遺漏全部發生在吸菸者"),
        ("矛盾", "服降壓藥但非高血壓", int(((df.BPMeds == 1) & (hyp == 0)).sum()), "無，符合「服藥者即為高血壓」定義"),
        ("矛盾", "非高血壓但降壓藥遺漏", int((df.BPMeds.isna() & (hyp == 0)).sum()), "可由定義推得未服藥"),
        ("矛盾", "非高血壓但血壓 ≥ 140/90", int((bp & (hyp == 0)).sum()), "定義依兩次檢查，單次偏高不算矛盾"),
        ("矛盾", "高血壓、未服藥，且血壓 < 140/90", int((~bp & (hyp == 1) & (df.BPMeds == 0)).sum()), "同上，標記不修改"),
        ("矛盾", "非糖尿病但血糖 ≥ 200", int(((df.diabetes == 0) & (df.glucose >= 200)).sum()), "無"),
    ]
    return out


def group_chart(df, c):
    """依 TenYearCHD 分組的分布（各組內百分比）。"""
    s, y, rng = df[c], df[TARGET], FIELDS[c][2]
    if rng is None:
        cats = sorted(s.dropna().unique())
        lab = [str(int(v)) for v in cats]
        cnt = [[int(((s == v) & (y == g)).sum()) for v in cats] for g in (0, 1)]
    else:
        e = list(CUTS[c])
        lab = [f"<{e[0]}"] + [f"{a}–<{b}" for a, b in zip(e[:-1], e[1:])] + [f"≥{e[-1]}"]
        cut = np.r_[-np.inf, e, np.inf]
        cnt = [[int(((s >= a) & (s < b) & (y == g)).sum()) for a, b in zip(cut[:-1], cut[1:])] for g in (0, 1)]
    stat = []
    for g in (0, 1):
        t = s[y == g].dropna()
        stat.append(dict(n=len(t), miss=int(s[y == g].isna().sum()), mean=round(t.mean(), 2), sd=round(t.std(), 2), med=float(t.median())))
    return dict(labels=lab, counts=cnt, stat=stat)


def build(df, version):
    rows, checks = summary_rows(df), quality_checks(df)
    charts = {c: group_chart(df, c) for c in FIELDS if c != TARGET}
    css = (ROOT / "scripts/report.css").read_text(encoding="utf-8")
    js = (ROOT / "scripts/charts.js").read_text(encoding="utf-8")
    trs = "".join(f"<tr><td>{r['col']}<br><span class=meta>{r['zh']}</span></td><td class=l>{r['unit']}</td><td>{r['n']:,}</td><td>{r['miss']}</td>"
                  f"<td>{r['miss_pct']:.2f}</td><td>{r['mean']:.2f}</td><td>{r['sd']:.2f}</td><td>{r['min']:g}</td><td>{r['q1']:g}</td><td>{r['med']:g}</td><td>{r['q3']:g}</td><td>{r['max']:g}</td></tr>" for r in rows)
    cks = "".join(f"<tr><td>{a}</td><td class=l>{b}</td><td>{n}</td><td class=l>{t}</td></tr>" for a, b, n, t in checks)
    opts = "".join(f"<option value={c}{' selected' if c == 'age' else ''}>{c}（{FIELDS[c][0]}）</option>" for c in charts)
    n1 = int(df[TARGET].sum())
    complete = len(df.dropna())
    return f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Framingham 描述性統計報告 {version}</title><style>{css}</style></head><body><main>
<h1>Framingham 描述性統計報告（原始資料）</h1>
<p class=meta>報告版本 {version}｜產生時間 {now()}<br>資料：<a href="{RAW_URL}">framingham.csv</a>，commit 43cda49，SHA-256 {RAW_SHA256[:16]}…<br>產生程式：scripts/01_describe.py</p>
<div class="stats"><div><b>{len(df):,}</b>列</div><div><b>{n1} ({n1/len(df):.1%})</b>10 年內冠心病</div><div><b>{int(df.isna().sum().sum())}</b>遺漏格數</div><div><b>{complete:,}</b>完整列（{complete/len(df):.1%}）</div></div>
<section class=card><h2>依 TenYearCHD 分組的分布</h2><label for=col>選擇欄位：</label> <select id=col>{opts}</select> <select id=mode aria-label="顯示方式"><option value=pct>各組內百分比</option><option value=cnt>人數</option></select>
<div id=dist></div><div class=scroll><table id=gst></table></div><p class=meta>頭尾兩組合併了極端值；血糖與菸量的組距不等寬。滑鼠移到長條（手機輕點）可看人數。</p></section>
<section class=card><h2>各欄遺漏值筆數</h2><div id=miss></div></section>
<section class=card><h2>各欄摘要統計</h2><div class=scroll><table><thead><tr><th>欄位<th class=l>單位／編碼<th>有效 n<th>遺漏<th>遺漏%<th>平均<th>標準差<th>最小<th>Q1<th>中位<th>Q3<th>最大</tr></thead><tbody>{trs}</tbody></table></div><p class=meta>0/1 欄位的平均即為比例。</p></section>
<section class=card><h2>不合理值與矛盾檢查</h2><div class=scroll><table><thead><tr><th>類別<th class=l>規則<th>筆數<th class=l>判讀</tr></thead><tbody>{cks}</tbody></table></div>
<p class=meta>範圍依據：NHLBI BioLINCC《FHS Teaching Longitudinal Data Documentation》。課程指定的欄位定義檔沒有列出範圍。</p></section>
</main><script>{js}
const C={json.dumps(charts, ensure_ascii=False)},M={json.dumps([[r['col'], r['miss']] for r in rows if r['miss']], ensure_ascii=False)};
const $=i=>document.getElementById(i),G=["無冠心病","10 年內冠心病"];
function draw(){{const c=$("col").value,p=$("mode").value==="pct",d=C[c];
bars("dist",{{title:c+" 分組分布",cats:d.labels,digits:p?1:0,unit:p?"%":" 人",xlabel:c,ylabel:p?"組內百分比 (%)":"人數",labels:d.labels.length<6,
series:d.counts.map((a,g)=>({{name:G[g],values:a.map(v=>p?v/d.stat[g].n*100:v),extra:a.map(v=>v+" 人 / 該組有效 "+d.stat[g].n+" 人")}}))}});
$("gst").innerHTML="<tr><th>組別<th>有效 n<th>遺漏<th>平均<th>標準差<th>中位數</tr>"+d.stat.map((s,g)=>`<tr><td>${{G[g]}}<td>${{s.n}}<td>${{s.miss}}<td>${{s.mean.toFixed(2)}}<td>${{s.sd.toFixed(2)}}<td>${{s.med}}</tr>`).join("");}}
$("col").onchange=$("mode").onchange=draw;draw();
bars("miss",{{title:"遺漏值",cats:M.map(m=>m[0]),digits:0,unit:" 筆",labels:true,ylabel:"遺漏筆數",series:[{{name:"遺漏",values:M.map(m=>m[1])}}]}});
</script></body></html>"""


if __name__ == "__main__":
    version = sys.argv[1] if len(sys.argv) > 1 else "v1"
    out = ROOT / "reports" / f"descriptive_{version}.html"
    if out.exists():
        raise SystemExit(f"{out.name} 已存在；改版請換版本號，不覆蓋舊檔。")
    df = load_raw()
    out.write_text(build(df, version), encoding="utf-8")
    for c in quality_checks(df):
        print(f"[{c[0]}] {c[1]}：{c[2]} 筆｜{c[3]}")
    print(f"遺漏格數 {int(df.isna().sum().sum())}；完整列 {len(df.dropna())}")
    print(f"已產生 {out.relative_to(ROOT)}")
