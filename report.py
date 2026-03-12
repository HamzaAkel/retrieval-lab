"""Build a standalone report. No JavaScript, external fonts or network calls."""
from html import escape


def render(summary, records):
    a, b = summary["baseline"], summary["boosted"]
    metrics = ""
    for k, label, pattern in [("mrr", "MRR @ 10", ".4f"), ("recall", "Recall @ 10", ".2%"),
                              ("misses", "Queries with no hit", "d")]:
        metrics += f"""<section><h2>{label}</h2><strong>{a[k]:{pattern}}</strong>
          <span> → </span><strong>{b[k]:{pattern}}</strong></section>"""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Retrieval Lab · SciFact</title>
</style><main><header><span>Retrieval Lab / 01</span><span>BEIR · SciFact / Test split</span></header>
<div class="grid">{metrics}</div>
</main></html>"""
