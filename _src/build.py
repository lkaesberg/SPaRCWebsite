"""Build the static pages from leaderboard/results.json and the texts in _src/.

    python3 _src/build.py

Run it after every change to leaderboard/results.json. It writes the leaderboard page, the crawlable table on the
homepage, the test page, the two overview pages and sitemap.xml. GitHub Pages does not publish folders starting with "_".
"""
import datetime as dt, html, json, pathlib, re

import tables

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "_src"
SITE = "https://sparc.gipplab.org"
ROWS = json.loads((ROOT / "leaderboard" / "results.json").read_text())
LEVELS = "12345"
FULL = 450  # rows on fewer puzzles are shown but never called best, as on the homepage

MAKERS = [(r"^human", "", "human.svg"), (r"claude", "Anthropic", "anthropic.svg"), (r"gemini", "Google", "gemini.svg"),
          (r"gemma", "Google", "gemma.svg"), (r"gpt|^o[34]-mini", "OpenAI", "openai.png"), (r"deepseek|^r1 ", "DeepSeek", "deepseek.svg"),
          (r"qwen|qwq", "Alibaba", "qwen.svg"), (r"llama", "Meta", "llama.svg"), (r"mistral|magistral", "Mistral AI", "mistral.png"),
          (r"nemotron", "NVIDIA", "nvidia.png"), (r"olmo", "Ai2", "olmo.png"), (r"glm", "Z.ai", "glm.png")]

e = html.escape
pct = lambda v: "–" if v is None else f"{v:.1f}%"
nice = lambda iso: (lambda d: f"{d.day} {d:%B %Y}")(dt.date.fromisoformat(iso))
is_model = lambda r: r.get("type") not in ("human", "baseline")


def maker(name):
    return next(((m, l) for rx, m, l in MAKERS if re.search(rx, name, re.I)), ("", None))


def rows(setting):
    return sorted((r for r in ROWS if r["setting"] == setting), key=lambda r: -r["accuracy_all"])


def best_row(setting, key="accuracy_all"):
    return max((r for r in rows(setting) if is_model(r) and r.get("n", 0) >= FULL), key=lambda r: r[key])


HUMAN = next(r for r in ROWS if r.get("type") == "human")
BEST = best_row("single-shot")
PAPER = next(r for r in ROWS if r["model"] == "o4-mini")
UPDATED = max(r["date"] for r in ROWS)
FACTS = {
    "best": BEST["model"], "best_all": pct(BEST["accuracy_all"]), "best_hard": pct(BEST["accuracy_hard"]),
    "best_invalid": pct(BEST["invalid_path_rate"]), "human_all": pct(HUMAN["accuracy_all"]), "human_hard": pct(HUMAN["accuracy_hard"]),
    "updated": nice(UPDATED), "models": str(len({r["model"] for r in ROWS if is_model(r)})),
}


def source(r):
    ref = r.get("reference") or ""
    if r["source"] == "paper":
        gym = ref.startswith("Spatial-Gym")
        return f'<a href="{"https://arxiv.org/abs/2604.09338" if gym else "https://aclanthology.org/2025.emnlp-main.526/"}">{"Spatial-Gym paper" if gym else "SPaRC paper"}</a>'
    if r["source"] == "lab":
        return "GippLab run"
    return f'<a href="https://github.com/lkaesberg/SPaRC/tree/main/leaderboard">Rerun, {nice(r["date"])}</a>'


def model_cell(r):
    m, logo = maker(r["model"])
    img = f'<img src="/graphics/images/logos/models/{logo}" alt="" width="20" height="20" loading="lazy">' if logo else ""
    tag = f'<span class="tag">{r["n"]} puzzles</span>' if r.get("n", 500) < 500 and is_model(r) else ""
    return f'<th scope="row">{img}{e(r["model"])}{tag}</th><td>{m}</td>'


def table(setting):
    rs = rows(setting)
    full = [r for r in rs if is_model(r) and r.get("n", 0) >= FULL]
    top = {"all": max(r["accuracy_all"] for r in full), **{l: max(r["accuracy_by_level"][l] for r in full if r.get("accuracy_by_level")) for l in LEVELS}}
    inv = [r["invalid_path_rate"] for r in full if r.get("invalid_path_rate") is not None]
    out = []
    for r in rs:
        counts = r in full
        lv = r.get("accuracy_by_level") or {}
        cells = [("all", r["accuracy_all"])] + [(l, lv.get(l)) for l in LEVELS]
        tds = "".join(f'<td class="num{" best" if counts and v and v == top[k] else ""}">{pct(v)}</td>' for k, v in cells)
        if inv:
            v = r.get("invalid_path_rate")
            tds += f'<td class="num{" best" if counts and v == min(inv) else ""}">{pct(v)}</td>'
        out.append(f'<tr{" class=human" if r.get("type") == "human" else ""}>{model_cell(r)}{tds}<td>{source(r)}</td></tr>')
    head = "".join(f'<th scope="col" class="num">{h}</th>' for h in ["All levels"] + [f"Level {l}" for l in LEVELS] + (["Invalid path"] if inv else []))
    return (f'<div class="table" tabindex="0" role="region" aria-label="Results, {e(setting)}"><table class="scores"><thead><tr><th scope="col">Model</th><th scope="col">Maker</th>{head}'
            f'<th scope="col">Source</th></tr></thead><tbody>\n' + "\n".join(out) + "\n</tbody></table></div>")


def home_table():
    """The rows crawlers see on the homepage, before the live table replaces them."""
    out = []
    for r in rows("single-shot"):
        logo = maker(r["model"])[1]
        lv = r.get("accuracy_by_level") or {}
        name = f'<strong>{e(r["model"])}</strong>' if r.get("type") == "human" else e(r["model"])
        if is_model(r) and r.get("n", 500) < 500:
            name += f' ({r["n"]} puzzles)'
        img = f'<img class="lb-logo" src="graphics/images/logos/models/{logo}" alt="" width="20" height="20">' if logo else ""
        out.append(f'                <tr{" class=" + chr(34) + "human-row" + chr(34) if r.get("type") == "human" else ""}><td>{img}{name}</td>'
                   + "".join(f'<td class="num">{pct(v)}</td>' for v in [r["accuracy_all"]] + [lv.get(l) for l in LEVELS]) + "</tr>")
    return "\n".join(out[:10])


NAV = [("/leaderboard/", "Leaderboard"), ("/spatial-reasoning-test/", "Take the test"), ("/llm-benchmarks/", "LLM benchmarks"),
       ("/spatial-reasoning-benchmarks/", "Spatial benchmarks"), ("/#evaluate", "Evaluate a model")]


def page(path, title, desc, h1, body, modified, extra="", kind="WebPage"):
    assert len(title) <= 65, (len(title), title)
    assert 70 <= len(desc) <= 160, (len(desc), desc)
    url = SITE + path
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": kind, "@id": url, "url": url, "name": h1, "headline": h1, "description": desc, "dateModified": modified, "inLanguage": "en",
         "author": {"@type": "Person", "name": "Lars Benedikt Kaesberg", "url": "https://github.com/lkaesberg"},
         "publisher": {"@type": "ResearchOrganization", "name": "GippLab, University of Göttingen", "url": "https://gipplab.org/"},
         "about": {"@type": "Dataset", "name": "SPaRC: A Spatial Pathfinding Reasoning Challenge", "url": SITE + "/",
                   "description": "1,000 grid pathfinding puzzles that test spatial reasoning in language models.",
                   "license": "https://creativecommons.org/licenses/by-sa/4.0/", "creator": {"@type": "Person", "name": "Lars Benedikt Kaesberg"}}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "SPaRC", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": h1, "item": url}]}]}
    nav = "".join(f'<li><a href="{h}"{" aria-current=page" if h == path else ""}>{t}</a></li>' for h, t in NAV)
    out = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" type="image/png" href="/favicon/favicon-96x96.png" sizes="96x96">
<link rel="icon" type="image/svg+xml" href="/favicon/favicon.svg">
<link rel="apple-touch-icon" sizes="180x180" href="/favicon/apple-touch-icon.png">
<meta name="theme-color" content="#00a07a">
<meta property="og:site_name" content="SPaRC">
<meta property="og:type" content="{"article" if kind == "Article" else "website"}">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/graphics/og-card.png?v=6">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/pages.css">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
<!-- Built by _src/build.py. Edit the text there, not here. -->
<nav class="nav" aria-label="Main"><div class="wrap"><a class="brand" href="/" aria-label="SPaRC home"><img src="/favicon/favicon.svg" alt="" width="26" height="26"><span>SPaRC</span></a><ul>{nav}</ul></div></nav>
<main class="wrap">
<h1>{e(h1)}</h1>
{body.strip()}
</main>
<footer><div class="wrap"><ul><li><a href="/">SPaRC benchmark</a></li>{"".join(f'<li><a href="{h}">{t}</a></li>' for h, t in NAV)}<li><a href="https://huggingface.co/datasets/lkaesberg/SPaRC">Dataset</a></li><li><a href="https://github.com/lkaesberg/SPaRC">Code</a></li></ul>
<p>SPaRC was published at <a href="https://aclanthology.org/2025.emnlp-main.526/">EMNLP 2025</a> by Lars Benedikt Kaesberg, Jan Philip Wahle, Terry Ruas and Bela Gipp, University of Göttingen.</p></div></footer>
{extra}</body>
</html>
"""
    f = ROOT / path.strip("/") / "index.html"
    f.parent.mkdir(exist_ok=True)
    f.write_text(out)
    print(f"{path}  title {len(title)}, description {len(desc)}, {len(re.sub(r'<[^>]+>', ' ', body).split())} words")


def text(name, **more):
    """A text from _src/. The first lines are 'key: value', then a blank line, then HTML with {{placeholders}}."""
    head, body = (SRC / name).read_text().split("\n\n", 1)
    meta = dict(l.split(": ", 1) for l in head.splitlines())
    fill = lambda s: re.sub(r"\{\{(\w+)\}\}", lambda m: {**FACTS, **more}[m[1]], s)
    return {k: fill(v) for k, v in meta.items()}, fill(body)


def build():
    dates = {}
    level = lambda r: {l: r["accuracy_by_level"][l] for l in LEVELS}
    of_five = lambda r: f"{sum(level(r).values()) / 100:.1f}"
    gpt_oss = {s: pct(next(r for r in rows(s) if r["model"] == "GPT-OSS 120B")["accuracy_all"]) for s in ("single-shot", "step-by-step", "step-by-step + backtracking")}
    rates = {"human": level(HUMAN), "best": level(BEST), "paper": level(PAPER), "bestName": BEST["model"], "bestOfFive": of_five(BEST)}
    jobs = [
        ("/leaderboard/", "leaderboard.html", "WebPage", "", dict(
            single=table("single-shot"), step=table("step-by-step"), back=table("step-by-step + backtracking"),
            paper_invalid=pct(PAPER["invalid_path_rate"]), oss1=gpt_oss["single-shot"], oss2=gpt_oss["step-by-step"], oss3=gpt_oss["step-by-step + backtracking"],
            **{f"b{l}": pct(BEST["accuracy_by_level"][l]) for l in LEVELS})),
        ("/spatial-reasoning-test/", "test.html", "WebPage",
         f'<script>window.SPARC_RATES={json.dumps(rates)};</script>\n<script src="/spatial-reasoning-test/test.js"></script>\n',
         dict(human5=of_five(HUMAN), best5=of_five(BEST), paper5=of_five(PAPER))),
        ("/llm-benchmarks/", "llm-benchmarks.html", "Article", "", {g: tables.llm(g) for g in ("knowledge", "reasoning", "maths", "coding", "general")}),
        ("/spatial-reasoning-benchmarks/", "spatial-reasoning-benchmarks.html", "Article", "", {g: tables.spatial(g) for g in ("text", "vision")}),
    ]
    for path, name, kind, extra, more in jobs:
        if not (SRC / name).exists():
            print("missing", name)
            continue
        meta, body = text(name, **more)
        dates[path] = max(meta["modified"], UPDATED)
        page(path, meta["title"], meta["description"], meta["h1"], body, dates[path], extra, kind)

    f = ROOT / "index.html"
    s = f.read_text()
    s, n = re.subn(r"(<!-- leaderboard:start[^>]*-->\n).*?(\n\s*<!-- leaderboard:end -->)", lambda m: m[1] + home_table() + m[2], s, flags=re.S)
    assert n == 1, "leaderboard markers missing in index.html"
    f.write_text(s)
    dates["/"] = max(dates.values())
    dates["/visualizer.html"] = dates["/annotate.html"] = None
    urls = "".join(f"  <url><loc>{SITE}{p}</loc>{f'<lastmod>{d}</lastmod>' if d else ''}</url>\n" for p, d in sorted(dates.items()))
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n')


if __name__ == "__main__":
    build()
