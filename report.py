"""Build a standalone report. No JavaScript, external fonts or network calls."""
from html import escape


def render(summary, records):
    a, b = summary["baseline"], summary["boosted"]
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
</main></html>"""
