"""Build the bilingual GitHub Pages site with Python 3.10+ (standard library)."""
import argparse
import ast
import csv
import hashlib
import io
import json
import math
import re
from html import escape
from pathlib import Path
from string import Template

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DOCS = ROOT / "docs"
HOME = "https://chonngyi.github.io/mcpair/"
REPO = "https://github.com/chonngyi/mcpair"
REV = "cceceb2de210704d933d10015a83657559549d2e"
BASE = f"{REPO}/blob/{REV}/evidence"
STUDY = "experiments/lower-half-case"
TABLE = f"{STUDY}/presentation-20261114/four-cells.csv"
DOWNLOAD = f"https://raw.githubusercontent.com/chonngyi/mcpair/{REV}/evidence/{TABLE}"
CC = "https://creativecommons.org/licenses/by/4.0/"
CASES = ("fluka-usryield", "phits-t-cross", "geant4-fluka-comparison",
         "energy-angle-covariance", "llm-input-review")
PAGES = ("index", *CASES, "checklist", "iron-data")
LANGS = ("en", "zh")
AUTHOR = {"@type": "Person", "name": "Shiyang Zhang"}


def read(path):
    return (HERE / path).read_text(encoding="utf-8").strip()


def content(lang, slug):
    # First three lines are also used in the case index and page metadata.
    return read(f"{lang}/{slug}.html").split("\n", 3)


def url(lang, slug):
    return HOME + ("zh/" if lang == "zh" else "") + (slug + ".html" if slug != "index" else "")


def evidence(path):
    body = (ROOT / "evidence" / path).read_bytes()
    digest = json.loads((ROOT / "evidence/MANIFEST.json").read_bytes())["files"][path]
    if hashlib.sha256(body).hexdigest() != digest:
        raise ValueError(f"Evidence digest mismatch: {path}")
    return body.decode()


def load_data():
    # Read constants without importing or executing the archived calculation.
    tree = ast.parse(evidence("experiments/cluster-accounting/common.py"))
    edges = next(ast.literal_eval(n.value) for n in tree.body
                 if isinstance(n, ast.Assign) and n.targets[0].id == "EDGES")
    bands = {"middle": (edges[1], edges[8])}
    bands.update({f"bin{i}": pair for i, pair in enumerate(zip(edges, edges[1:]))})
    regions = ["4pi", "0-45", "45-90", "90-135", "135-180"]
    rows = list(csv.DictReader(io.StringIO(evidence(TABLE))))
    yields = {(r["setting"], r["region"], r["band"], r["metric"]): r for r in
              csv.DictReader(io.StringIO(evidence(f"{STUDY}/presentation-20261114/yields.csv")))}
    groups = {}
    for line, row in enumerate(rows, 2):
        key = (row["region"], row["band"], row["metric"])
        g, f = [yields[(row[side], *key)] for side in ("G4", "FLUKA")]
        a, b = [float(y["yield_per_primary"]) for y in (g, f)]
        se = math.hypot(float(g["empirical_mc_se"]) / b, a * float(f["empirical_mc_se"]) / b**2)
        ratio = a / b
        values = [float(row[k]) for k in ("value", "mc_se", "low2se", "high2se")]
        expected = [ratio, se, ratio - 2 * se, ratio + 2 * se]
        if row["status"] != "computed" or not all(math.isclose(x, y, rel_tol=1e-12)
                                                  for x, y in zip(values, expected)):
            raise ValueError(f"Unverified ratio or uncertainty at CSV line {line}")
        group = groups.setdefault("|".join(key), {})
        group[row["G4"], row["FLUKA"]] = [line, *values]
    series = {}
    for region in regions:
        for band in bands:
            for metric in ("n", "N_total"):
                key = f"{region}|{band}|{metric}"
                series[key] = [groups[key][g, f] for g in ("g4-default", "g4-cluster-off")
                               for f in ("fluka-default", "fluka-coalesce")]
    if len(rows) != 400 or len(series) != 100:
        raise ValueError("Unexpected size of the four-cell comparison")
    return bands, regions, series


def graph(rows, zh, detailed):
    states = ("开 / 关", "开 / 开", "关 / 关", "关 / 开") if zh else (
        "On / Off", "On / On", "Off / Off", "Off / On")
    first = "团簇开关" if zh else "Clustering"
    last = ("比值" if zh else "Ratio") if not detailed else ("比值 ± 2 MCSE" if zh else "Ratio ± 2 MCSE")
    mid = ("产额比 ± 2 MCSE" if zh else "Yield ratio ± 2 MCSE") if not detailed else "Geant4 / FLUKA"
    parts = [f'<div class="graph"><div class="sample labels"><span>{first}</span>'
             f'<span>{mid}</span><span>{last}</span></div>']
    for i, (state, (line, value, se, low, high)) in enumerate(zip(states, rows)):
        label = f'{value:.3f}<span class="{"unc" if detailed else "sr"}"> ± {2 * se:.3f}</span>'
        if detailed:
            label = f'<a href="{BASE}/{TABLE}?plain=1#L{line}">{label}</a>'
        parts.append(f'<div class="sample{" default" if not i else ""}"><span>{state}</span>'
                     f'<span class="scale" aria-hidden="true"><i style="left:{100*(low-.9):.4f}%;'
                     f'width:{100*(high-low):.4f}%"></i></span><span>{label}</span></div>')
    ticks = "".join(f"<span>{x:.1f}</span>" for x in (1, 1.2, 1.4, 1.6, 1.8))
    parts.append(f'<div class="sample" aria-hidden="true"><span></span>'
                 f'<span class="ticks">{ticks}</span><span></span></div></div>')
    return "\n".join(parts)


def covariance_example():
    data = json.loads(evidence(f"{STUDY}/results/g4-default-covariance.json"))
    indices = [i for i, s in enumerate(data["labels"])
               if s.split("|")[1] in {f"bin{j}" for j in range(1, 8)} and s.endswith("|n")]
    if len(indices) != 28:
        raise ValueError("Unexpected covariance projection")
    c = data["covariance"]
    mean = sum(data["mean"][i] for i in indices)
    se = math.sqrt(sum(c[i][j] for i in indices for j in indices))
    rows = csv.DictReader(io.StringIO(evidence(f"{STUDY}/presentation-20261114/yields.csv")))
    row = next(rows)
    if ([row[k] for k in ("setting", "region", "band", "metric")] != ["g4-default", "4pi", "middle", "n"]
            or not math.isclose(mean, float(row["yield_per_primary"]), rel_tol=1e-12)
            or not math.isclose(se, float(row["empirical_mc_se"]), rel_tol=1e-12)):
        raise ValueError("Covariance projection disagrees with yields.csv")
    return dict(mean=f"{mean:.7g}", joint=f"{se:.4g}")


def schema(lang, slug, title, description, body):
    # Only cite the versioned records linked on the current page.
    sources = sorted(set(re.findall(r'href="(' + re.escape(BASE) + r'/[^"]+)"', body)))
    item = {"@context": "https://schema.org", "name": title, "description": description,
            "url": url(lang, slug), "inLanguage": lang, "isAccessibleForFree": True}
    if slug == "index":
        item.update({"@type": "SoftwareSourceCode", "@id": HOME + "#software",
                     "name": "MCPair", "author": AUTHOR,
                     "codeRepository": REPO, "programmingLanguage": "Python",
                     "license": f"{REPO}/blob/main/LICENSE"})
    elif slug == "iron-data":
        item.update({"@type": "Dataset", "@id": url("en", slug) + "#dataset",
                     "identifier": f"{BASE}/{TABLE}", "version": REV, "creator": AUTHOR,
                     "alternateName": "MCPair four-cells.csv", "license": CC,
                     "measurementTechnique": "Monte Carlo particle transport simulation",
                     "isBasedOn": f"{BASE}/{STUDY}/presentation-20261114/yields.csv",
                     "variableMeasured": ["Geant4 / FLUKA neutron yield ratio",
                                                          "Monte Carlo standard error"],
                     "distribution": {"@type": "DataDownload", "name": "four-cells.csv",
                                      "encodingFormat": "text/csv",
                                      "contentUrl": DOWNLOAD}})
    else:
        item.update({"@type": "TechArticle", "headline": title,
                     "isPartOf": {"@type": "WebSite", "name": "MCPair", "url": HOME},
                     "isBasedOn": sources})
    return json.dumps(item, ensure_ascii=False, indent=2)


def render(lang, slug, data):
    bands, regions, series = data
    zh = lang == "zh"
    other = "en" if zh else "zh"
    root = "../" if zh else ""
    title, description, label, source = content(lang, slug)
    name = "MCPair | " + title if slug == "index" else title + " | MCPair"
    entries = []
    for page in CASES:
        heading, _, subject, _ = content(lang, page)
        entries.append(f'<li><a href="{page}.html"><span>{escape(subject)}</span>'
                       f'<strong>{escape(heading)}</strong></a></li>')
    options = "".join(f'<option value="{key}">{lo}–{hi}</option>'
                      for key, (lo, hi) in bands.items())
    where = "".join(f'<option value="{r}">{"4π" if r == "4pi" else r.replace("-", "–")+"°"}</option>'
                    for r in regions)
    graph_html = graph(series["4pi|middle|n"], zh, slug == "iron-data")
    body = Template(source).substitute(
        repo=REPO, base=BASE, study=f"{BASE}/{STUDY}", csv=f"{BASE}/{TABLE}", download=DOWNLOAD,
        version=REV, digest=hashlib.sha256(evidence(TABLE).encode()).hexdigest(), cc=CC, root=root,
        projection=read("projection.html"), graph=graph_html, cases="\n".join(entries),
        bands=options, regions=where, **covariance_example(),
        bandrows="".join(f'<tr><th scope="row">{key}</th><td>{lo}</td><td>{hi}</td></tr>'
                         for key, (lo, hi) in bands.items()))
    if slug != "index":
        next_page, next_label = ("iron-data", "薄铁靶数据" if zh else "Iron dataset") if slug == "checklist" else (
            "checklist", "对照案例核查清单" if zh else "Case checklist")
        body = f"""<article class="article{' data' if slug == 'iron-data' else ''}">
<p class="label">{escape(label)}</p>
<h1>{escape(title)}</h1>
{body}
<div class="related"><a href="./#cases">{'案例目录' if zh else 'All cases'}</a>
<a href="{next_page}.html">{next_label}</a></div>
</article>"""
    return Template(read("layout.html")).substitute(
        lang=lang, root=root, title=escape(name), description=escape(description), url=url(lang, slug),
        en=url("en", slug), zh=url("zh", slug), repo=REPO, cc=CC, body=body, brand=read("brand.html"),
        schema=schema(lang, slug, title, description, body), home_url=HOME,
        skip="跳至正文" if zh else "Skip to content",
        image_alt="MCPair · 蒙卡输入核查与计分" if zh else "MCPair · Monte Carlo input verification and scoring",
        other=other, switch="English" if zh else "中文",
        alt=("../" if zh else "zh/") + (slug + ".html" if slug != "index" else ""),
        verification=read("verification.html") if slug == "index" and not zh else "",
        scripts=(f'<script defer src="{root}ratios.js"></script>\n<script defer src="{root}explore.js"></script>'
                 if slug == "iron-data" else ""), cases="案例" if zh else "Cases", data="数据" if zh else "Data",
        guide="核查清单" if zh else "Checklist", home="首页" if zh else "Home",
        license="许可与第三方材料" if zh else "Licenses and exclusions",
        credit="输运程序与文献" if zh else "Transport codes and references",
        materials="原创图文和数据" if zh else "Original text, figures and data",
        nav="主导航" if zh else "Main", cite="引用" if zh else "Cite")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    data = load_data()
    files = {}
    locations = []
    for lang in LANGS:
        for slug in PAGES:
            path = (DOCS / "zh" if lang == "zh" else DOCS) / f"{slug}.html"
            files[path] = render(lang, slug, data)
            locations.append(f"  <url><loc>{url(lang, slug)}</loc></url>")
    files[DOCS / "sitemap.xml"] = "\n".join(['<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', *locations, '</urlset>'])
    lines = [f'  "{k}": {json.dumps(v)}' for k, v in data[2].items()]
    # One bibliographic record for the data, distinct from the software CFF.
    title = "MCPair: " + content("en", "iron-data")[0]
    identifier = f"{BASE}/{TABLE}"
    note = f"Simulation dataset four-cells.csv, Git revision {REV}. CC BY 4.0."
    files[DOCS / "four-cells.bib"] = "\n".join([
        "@misc{MCPairIron" + REV[:7] + ",",
        "  author = {Zhang, Shiyang},", "  title = {{" + title + "}},",
        "  url = {" + identifier + "},",
        "  note = {" + note + "}", "}"])
    files[DOCS / "four-cells.ris"] = "\n".join([
        "TY  - DATA", "TI  - " + title, "AU  - Zhang, Shiyang", "UR  - " + identifier,
        "N1  - " + note, "ER  -"])
    files[DOCS / "mark.svg"] = read("brand.html").replace(
        '<svg aria-hidden="true" viewBox="0 0 45 30"',
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-3 -10 51 51"').replace(
        '<path', '<rect x="-3" y="-10" width="51" height="51" rx="9" fill="#f8faf8"/><path', 1)
    files[DOCS / "ratios.js"] = "// CSV line, ratio, MCSE, lower, upper\nconst ratios = {\n" + ",\n".join(lines) + "\n}"
    for path, body in files.items():
        expected = (body + "\n").encode()
        if check:
            if not path.exists() or path.read_bytes() != expected:
                raise SystemExit(f"Stale or missing {path.name}")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(expected)
    print(f"{len(locations)} pages, 400 verified ratios, sitemap")


if __name__ == "__main__":
    main()
