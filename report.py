"""Build a standalone report. No JavaScript, external fonts or network calls."""
from html import escape


def render(summary, records):
    a, b = summary["baseline"], summary["boosted"]
    gains = sum(r["boosted_rr"] > r["baseline_rr"] for r in records)
    losses = sum(r["boosted_rr"] < r["baseline_rr"] for r in records)
    ties = len(records) - gains - losses
    ordered = sorted(records, key=lambda r: abs(r["boosted_rr"] - r["baseline_rr"]), reverse=True)
    table = []
    for r in ordered:
        if r["baseline_rr"] == r["boosted_rr"]:
            continue
        change = "Earlier" if r["boosted_rr"] > r["baseline_rr"] else "Later"
        if not r["boosted_rank"]:
            change = "Lost hit"
        if not r["baseline_rank"]:
            change = "New hit"
        color = "up" if r["boosted_rr"] > r["baseline_rr"] else "down"
        table.append(f"""<tr><td>#{escape(r['query_id'])}</td><td>{r['baseline_rank'] or '—'}</td>
            <td>{r['boosted_rank'] or '—'}</td><td class="{color}">{change}</td></tr>""")
    metrics = ""
    for k, label, pattern in [("mrr", "MRR @ 10", ".4f"), ("recall", "Recall @ 10", ".2%"),
                              ("misses", "Queries with no hit", "d")]:
        metrics += f"""<section><h2>{label}</h2><strong>{a[k]:{pattern}}</strong>
          <span> → </span><strong>{b[k]:{pattern}}</strong></section>"""
    title = ("Earlier hits, but more misses" if b["mrr"] > a["mrr"] and b["misses"] > a["misses"]
             else "How title weight changes search")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Retrieval Lab · SciFact</title>
<style>
*{{box-sizing:border-box}}body{{background:#f6f5f0;color:#142a36;margin:0;font:16px/1.55 system-ui}}
main{{margin:auto;max-width:1000px;padding:4vw 5vw}}header,footer,.line{{display:flex;justify-content:space-between;
flex-wrap:wrap;gap:8px}}header,footer{{font:600 12px/1.6 monospace;letter-spacing:1px;text-transform:uppercase;
border-top:2px solid;padding:14px 0}}h1{{font:normal clamp(40px,6vw,72px)/1.07 Georgia;letter-spacing:-.04em;
margin:40px 0 16px}}p{{max-width:70ch}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));
gap:1px;background:#d3dcd9;margin:32px 0}}section{{background:#fff;padding:22px}}strong{{font-size:clamp(18px,2.1vw,25px);
font-variant-numeric:tabular-nums}}h2,summary{{font-size:16px;margin:0 0 8px}}section span{{color:#647583}}
.bar{{display:flex;height:18px;border-radius:4px;overflow:hidden;margin:12px 0}}.up{{color:#006958}}.down{{color:#ab422a}}
.line{{font-size:14px;font-weight:650}}details{{margin:32px 0;border-block:1px solid #bec7c9;padding:16px 0}}
summary{{cursor:pointer;font-weight:650}}table{{border-collapse:collapse;width:100%;font-size:14px}}
td,th{{text-align:left;padding:9px 3px;border-bottom:1px solid #ddd;font-variant-numeric:tabular-nums}}
footer{{margin-top:42px;font-size:11px}}a{{color:inherit}}@media print{{details{{display:none}}}}
</style><main><header><span>Retrieval Lab / 01</span><span>BEIR · SciFact / Test split</span></header>
<h1>{title}</h1>
<p>What happens when a title match carries three times the weight of an abstract match?
Compare equal weights (left) with a 3× title weight (right) across 300 queries and 5,183 documents.</p>
<div class="grid">{metrics}</div>
<h2>First relevant result in the top ten</h2>
<div class="bar" aria-hidden="true"><div style="background:#087e70;flex:{gains}"></div>
<div style="background:#d6dedd;flex:{ties}"></div><div style="background:#cf6344;flex:{losses}"></div></div>
<div class="line"><span class="up">{gains} improved</span><span>{ties} unchanged</span>
<span class="down">{losses} worsened</span></div>
<p>A jump from second to first adds 0.5 to a query’s reciprocal rank. Slipping from ninth to tenth costs only
0.011. A few large gains can raise the average even when more queries get worse.</p>
<details><summary>Inspect all {gains + losses} changed first-hit ranks</summary>
<p>Sorted by the size of the reciprocal rank change. A dash means no labeled hit in the top ten.
IDs refer to queries in the original dataset.</p>
<table><thead><tr><th>Query</th><th>Equal</th><th>3× title</th><th>Change</th></tr></thead>
<tbody>{''.join(table)}</tbody></table></details>
<h2>How to read the numbers</h2>
<p>MRR averages the reciprocal rank of the first relevant document, with zero for misses. Recall
averages the fraction of labeled documents recovered per query. A tie in first rank can hide a change
in recall. Both runs use SQLite FTS5 with Porter stemming and BM25.</p>
<p>This comparison measures retrieval on one test set. It cannot establish answer accuracy or
predict the result on a different collection.</p>
<footer><span>5,183 documents / 339 positive judgments</span>
<a href="https://github.com/beir-cellar/beir/wiki/Datasets-available">Dataset source ↗</a></footer>
</main></html>"""
