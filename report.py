"""Build a standalone report. No JavaScript, external fonts or network calls."""
from html import escape


def render(summary, records):
    a, b = summary["baseline"], summary["boosted"]
    gains = sum(r["boosted_rr"] > r["baseline_rr"] for r in records)
    losses = sum(r["boosted_rr"] < r["baseline_rr"] for r in records)
    ties = len(records) - gains - losses
    metrics = ""
    for k, label, pattern in [("mrr", "MRR @ 10", ".4f"), ("recall", "Recall @ 10", ".2%"),
                              ("misses", "Queries with no hit", "d")]:
        metrics += f"""<section><h2>{label}</h2><strong>{a[k]:{pattern}}</strong>
          <span> → </span><strong>{b[k]:{pattern}}</strong></section>"""
    title = ("Earlier hits, but more misses" if b["mrr"] > a["mrr"] and b["misses"] > a["misses"]
             else "How title weight changes search")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Retrieval Lab · SciFact</title>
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
</main></html>"""
