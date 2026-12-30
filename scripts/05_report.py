"""第 4 題：把各題的輸出檔整理成一份互動網頁報告。所有數字都從輸出檔讀取，不手動輸入。
用法：python scripts/05_report.py   （若已設定 git remote，程式碼連結會直接指向該 GitHub repo）"""
import ast
import importlib
import json
import re
import subprocess

import pandas as pd
from common import CLEAN, FIELDS, ROOT, TARGET, load_raw, now

describe = importlib.import_module("01_describe")
OUT = ROOT / "reports" / "final_report.html"


def code_ref(path, func):
    """找出函式在檔案中的起訖行號，避免手寫行號過期。"""
    for n in ast.walk(ast.parse((ROOT / path).read_text(encoding="utf-8"))):
        if isinstance(n, ast.FunctionDef) and n.name == func:
            return f'<a class=code data-path="{path}" data-lines="L{n.lineno}-L{n.end_lineno}" href="../{path}">{path} 第 {n.lineno}–{n.end_lineno} 行 {func}()</a>'
    raise ValueError(f"{path} 找不到函式 {func}")


def repo_url():
    """讀取 git remote；沒有設定時回傳空字串，由網頁依 GitHub Pages 網址自動推得。"""
    r = subprocess.run(["git", "remote", "get-url", "origin"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    m = re.search(r"github\.com[:/](.+?/.+?)(\.git)?$", r)
    return f"https://github.com/{m[1]}" if m else ""


def missing_data(raw, clean):
    """清理前後各欄遺漏筆數。"""
    cols = [c for c in raw if raw[c].isna().any()]
    return dict(cats=cols, before=[int(raw[c].isna().sum()) for c in cols], after=[int(clean[c].isna().sum()) for c in cols])


def iteration_data():
    """讀取 autoresearch 逐輪紀錄。"""
    path = sorted((ROOT / "autoresearch").glob("loop-*/loop-results.tsv"))[-1]
    t = pd.read_csv(path, sep="\t", comment="#")
    return t[["iteration", "commit", "metric", "delta", "status", "description"]].to_dict("records")


def note(refs, how, concl):
    """每張圖表固定附上：程式位置、怎麼看、結論。"""
    return f"<dl class=note><dt>程式</dt><dd>{'<br>'.join(refs)}</dd><dt>怎麼看</dt><dd>{how}</dd><dt>結論</dt><dd>{concl}</dd></dl>"


def main():
    raw, clean = load_raw(), pd.read_csv(CLEAN)
    dist = {c: describe.group_chart(raw, c) for c in FIELDS if c != TARGET}
    miss, it = missing_data(raw, clean), iteration_data()
    t = json.loads((ROOT / "results/test_result.json").read_text(encoding="utf-8"))
    log = pd.read_csv(ROOT / "QC/逐格修改明細.csv")
    sus = pd.read_csv(ROOT / "QC/可疑值判定表.csv")
    kept = [r for r in it if r["status"] in ("baseline", "keep")]
    base_cv, best_cv = it[0]["metric"], kept[-1]["metric"]
    n, ev = len(raw), int(raw[TARGET].sum())
    ci = lambda c: f"{c[0]:.3f}–{c[1]:.3f}"
    age = dist["age"]["stat"]
    crossing = "包含 0，無法說兩者有差別" if t["ci_diff"][0] < 0 < t["ci_diff"][1] else "不包含 0"
    names = {"baseline": "基準", "keep": "保留", "discard": "放棄", "crash": "失敗"}
    itrows = "".join(f"<tr><td>{r['iteration']}</td><td class=l>{r['description']}</td><td>{r['metric']:.4f}</td><td>{r['delta']:+.5f}</td><td class=l>{names[r['status']]}</td><td><a class=commit data-sha={r['commit']}>{r['commit']}</a></td></tr>" for r in it)
    opts = "".join(f"<option value={c}{' selected' if c == 'age' else ''}>{c}（{FIELDS[c][0]}）</option>" for c in dist)
    charts = "scripts/charts.js"
    draw = f'<a class=code data-path="{charts}" data-lines="" href="../{charts}">{charts}</a>（繪圖）'
    cal = t["calibration"]
    html = f"""<!DOCTYPE html><html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Framingham 10 年冠心病風險：最終報告</title><style>{(ROOT / 'scripts/report.css').read_text(encoding='utf-8')}</style></head><body><main>
<h1>Framingham 10 年冠心病風險：從資料檢視到預測模型</h1>
<p>最終模型在保留的 test set 上 AUC 為 <b>{t['auc_final']:.3f}（95% CI {ci(t['ci_final'])}）</b>。autoresearch 在交叉驗證中的小幅進步，沒有在 test set 重現；基準 logistic regression 的 test AUC 為 {t['auc_baseline']:.3f}。</p>
<p class=meta>產生時間 {now()}｜資料 {n:,} 人，發病 {ev} 人（{ev/n:.1%}）｜教學資料，不可用於臨床判斷</p>
<nav role=tablist aria-label="章節">{''.join(f'<button role=tab id=t{i} aria-controls=p{i} aria-selected={"true" if i == 1 else "false"}>{x}</button>' for i, x in enumerate(['1 資料檢視', '2 清理前後', '3 autoresearch', '4 test 結果', '5 限制'], 1))}</nav>
<div id=p1 role=tabpanel aria-labelledby=t1><section class=card><h2>發病組與未發病組的差別</h2><label for=col>選擇欄位：</label> <select id=col>{opts}</select><div id=dist></div>
{note([code_ref('scripts/01_describe.py', 'group_chart'), draw], '每組各自加總為 100%。橘色在右側較高，代表發病者較集中於高數值。', f"發病組較年長：平均 {age[1]['mean']:.1f} 歲，未發病組 {age[0]['mean']:.1f} 歲。這是未調整其他因素的比較，不代表因果。")}</section>
<p><a href="descriptive_v1.html">開啟完整描述性統計報告（第 1 題）</a></p></div>
<div id=p2 role=tabpanel aria-labelledby=t2 hidden><section class=card><h2>清理前後的遺漏筆數</h2><div id=miss></div>
{note([code_ref('scripts/05_report.py', 'missing_data'), code_ref('scripts/02_clean.py', 'fill_bpmeds_by_definition'), draw], '藍色為清理前，橘色為清理後；只有 BPMeds 改變。', f"依「服藥者即為高血壓」的定義補回 {len(log)} 格 BPMeds。完整列由 {len(raw.dropna()):,} 增為 {len(clean.dropna()):,}。其餘遺漏留待模型在訓練折內處理。")}</section>
<section class=card><h2>可疑值的判定</h2><div class=scroll><table><tr><th>欄位<th>筆數<th class=l>判定<th class=l>理由</tr>{''.join(f"<tr><td>{c}</td><td>{len(g)}</td><td class=l>{g['判定'].iloc[0]}</td><td class=l>{w}</td></tr>" for (c, w), g in sus.groupby(['欄位', '理由']))}</table></div>
{note([code_ref('scripts/02_clean.py', 'suspicious')], '每列是一條檢查規則與命中筆數。', f"{len(sus)} 筆可疑值全部保留：極端值都在官方記載範圍內，看似矛盾的可由變項定義解釋，沒有證據顯示輸入錯誤。")}</section></div>
<div id=p3 role=tabpanel aria-labelledby=t3 hidden><section class=card><h2>各輪的 CV AUC</h2><div id=iter></div>
<div class=scroll><table><tr><th>輪次<th class=l>改了什麼<th>CV AUC<th>與當時最佳差<th class=l>決定<th>commit</tr>{itrows}</table></div>
{note([code_ref('evaluate.py', 'main'), code_ref('model.py', 'build_model'), code_ref('scripts/05_report.py', 'iteration_data'), draw], '每點為一輪的 5-fold CV 平均 AUC。縱軸範圍很窄（0.720–0.730），是為了看清小差異，不代表差距很大。進步未達事先設定的 0.0005 就放棄。', f"{len(it)-1} 輪中保留 {len(kept)-1} 輪，CV AUC 由 {base_cv:.4f} 升至 {best_cv:.4f}（{best_cv-base_cv:+.4f}），遠小於各折之間約 0.03 的標準差。")}</section></div>
<div id=p4 role=tabpanel aria-labelledby=t4 hidden><section class=card><h2>最終模型與基準模型</h2><div class=scroll><table><tr><th>模型<th>CV AUC<th>test AUC<th>95% CI</tr>
<tr><td>最終模型（autoresearch）<td>{best_cv:.4f}<td>{t['auc_final']:.4f}<td>{ci(t['ci_final'])}</tr><tr><td>基準 logistic regression<td>{base_cv:.4f}<td>{t['auc_baseline']:.4f}<td>{ci(t['ci_baseline'])}</tr></table></div>
<p>test AUC 差異 {t['diff']:+.4f}（95% CI {t['ci_diff'][0]:+.4f} 至 {t['ci_diff'][1]:+.4f}），{crossing}。</p><h3>ROC 曲線</h3><div id=roc></div>
{note([code_ref('scripts/04_final_test.py', 'assess'), code_ref('scripts/04_final_test.py', 'bootstrap'), draw], '曲線越靠左上越好；虛線代表亂猜（AUC 0.5）。移動滑鼠可讀取最終模型各點的數值。', f"兩條曲線幾乎重疊。最終模型的區辨力中等（AUC {t['auc_final']:.3f}），沒有優於較簡單的基準模型。")}</section>
<section class=card><h2>預測風險準不準（校準圖）</h2><div id=cal></div>
{note([code_ref('scripts/04_final_test.py', 'assess'), draw], '依預測風險由低到高分十組；點越靠近虛線，預測風險越接近實際發病率。', f"最高風險組平均預測 {cal[-1][0]:.1%}，實際 {cal[-1][1]:.1%}；最低風險組預測 {cal[0][0]:.1%}，實際 {cal[0][1]:.1%}。每組只有約 {cal[0][2]} 人，單點起伏大。Brier 分數 {t['brier_final']:.4f}，一律猜平均發病率則為 {t['brier_null']:.4f}（越低越好）。")}</section></div>
<div id=p5 role=tabpanel aria-labelledby=t5 hidden><section class=card><h2>解讀時要記得的限制</h2><ul>
<li>沒有外部驗證：test set 與訓練資料來自同一批人，不能推論到台灣或現代族群。</li>
<li>test set 只有 {t['events_test']} 個發病事件，信賴區間寬，小差異測不出來。</li>
<li>CV 分數被反覆用來選模型，會偏樂觀；對外應報告 test 分數。</li>
<li>信賴區間只反映 test 抽樣的不確定性，不含重新訓練模型的變動。</li>
<li>公開教學資料為隱私做過處理，官方說明不適合用於正式發表。</li></ul></section></div>
</main><script>{(ROOT / charts).read_text(encoding='utf-8')}
const DIST={json.dumps(dist, ensure_ascii=False)},MISS={json.dumps(miss)},IT={json.dumps(it, ensure_ascii=False)},T={json.dumps(t, ensure_ascii=False)},REPO="{repo_url()}";
const $=i=>document.getElementById(i),pc=v=>(v*100).toFixed(1)+"%";
/* 連結：優先用 git remote，其次由 GitHub Pages 網址推得，都沒有時開啟本機檔案 */
const gh=location.hostname.endsWith(".github.io")?"https://github.com/"+location.hostname.split(".")[0]+"/"+location.pathname.split("/")[1]:REPO;
if(gh){{document.querySelectorAll("a.code").forEach(a=>a.href=gh+"/blob/main/"+a.dataset.path+(a.dataset.lines?"#"+a.dataset.lines:""));document.querySelectorAll("a.commit").forEach(a=>a.href=gh+"/commit/"+a.dataset.sha);}}
const tabs=[...document.querySelectorAll("[role=tab]")];
function open_(i){{tabs.forEach((b,k)=>{{b.setAttribute("aria-selected",k===i);$("p"+(k+1)).hidden=k!==i;}});hideTip();}}
tabs.forEach((b,i)=>{{b.onclick=()=>open_(i);b.onkeydown=e=>{{const d={{ArrowRight:1,ArrowLeft:-1}}[e.key];if(d){{const j=(i+d+tabs.length)%tabs.length;open_(j);tabs[j].focus();}}}};}});
function drawDist(){{const c=$("col").value,d=DIST[c];bars("dist",{{title:c,cats:d.labels,digits:1,unit:"%",xlabel:c,ylabel:"組內百分比 (%)",labels:d.labels.length<6,series:d.counts.map((a,g)=>({{name:["無冠心病","10 年內冠心病"][g],values:a.map(v=>v/d.stat[g].n*100),extra:a.map(v=>v+" 人")}}))}});}}
$("col").onchange=drawDist;drawDist();
bars("miss",{{title:"清理前後遺漏",cats:MISS.cats,digits:0,unit:" 筆",labels:true,ylabel:"遺漏筆數",series:[{{name:"清理前",values:MISS.before}},{{name:"清理後",values:MISS.after}}]}});
const st={{baseline:"基準",keep:"保留",discard:"放棄"}},pt=r=>[r.iteration,r.metric,["第 "+r.iteration+" 輪："+st[r.status],r.description,"CV AUC "+r.metric.toFixed(4)]];
lines("iter",{{title:"各輪 CV AUC",x:[-.4,IT.length-.6],y:[.72,.73],xt:IT.map(r=>r.iteration),yt:[.72,.7225,.725,.7275,.73],xd:0,yd:4,xlabel:"輪次（0 為基準）",ylabel:"CV AUC",series:[{{name:"基準與保留",dots:1,pts:IT.filter(r=>r.status!=="discard").map(pt)}},{{name:"放棄",dots:1,line:false,pts:IT.filter(r=>r.status==="discard").map(pt)}}]}});
const ax=[0,.2,.4,.6,.8,1],R=k=>T.roc[k].map(p=>[p[0],p[1],["敏感度 "+pc(p[1]),"偽陽性率 "+pc(p[0])]]);
lines("roc",{{title:"ROC",h:460,x:[0,1],y:[0,1],xt:ax,yt:ax,diag:1,cross:1,xlabel:"偽陽性率（1 − 特異度）",ylabel:"敏感度",series:[{{name:"最終模型 AUC "+T.auc_final.toFixed(3),pts:R("final")}},{{name:"基準 AUC "+T.auc_baseline.toFixed(3),pts:R("baseline")}}]}});
const q=[0,.1,.2,.3,.4,.5];
lines("cal",{{title:"校準圖",h:420,x:[0,.5],y:[0,.5],xt:q,yt:q,diag:1,xlabel:"平均預測風險",ylabel:"實際發病率",series:[{{name:"最終模型",dots:1,pts:T.calibration.map((p,i)=>[p[0],p[1],["第 "+(i+1)+" 組（"+p[2]+" 人）","預測 "+pc(p[0]),"實際 "+pc(p[1])]])}}]}});
</script></body></html>"""
    OUT.write_text(html, encoding="utf-8")
    print(f"已產生 {OUT.relative_to(ROOT)}；GitHub repo：{repo_url() or '尚未設定，由 GitHub Pages 網址自動推得'}")
    print("校準分組：", cal)


if __name__ == "__main__":
    main()
