"""Check the rendered site and links against the checkout, without network access."""
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
HOME = "https://chonngyi.github.io/mcpair/"
REPO = "https://github.com/chonngyi/mcpair/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.links = []
        self.alternates = {}
        self.h1 = 0
        source = path.read_text(encoding="utf-8")
        self.feed(source)
        self.close()
        self.schema = json.loads(re.search(
            r'<script type="application/ld\+json">(.*?)</script>', source, re.S)[1])

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            assert attrs["id"] not in self.ids, attrs
            self.ids.add(attrs["id"])
        if tag == "h1":
            self.h1 += 1
        if tag == "meta" and attrs.get("property") == "og:image":
            self.links.append(attrs["content"])
        if tag == "link" and attrs["rel"] == "alternate":
            self.alternates[attrs["hreflang"]] = attrs["href"]
        if tag == "link" and attrs["rel"] == "canonical":
            self.canonical = attrs["href"]
        if tag == "html":
            self.lang = attrs["lang"]
        for key in ("href", "src"):
            if key in attrs:
                self.links.append(attrs[key])


def main():
    subprocess.run([sys.executable, "-IB", "site/build.py", "--check"], cwd=ROOT, check=True)
    pages = {}
    for path in DOCS.rglob("*.html"):
        url = HOME + path.relative_to(DOCS).as_posix().removesuffix("index.html")
        page = Page(path)
        assert page.h1 == 1 and page.canonical == url == page.schema["url"], url
        assert page.schema["inLanguage"] == page.lang, url
        assert page.alternates[page.lang] == url, url
        assert page.alternates["x-default"] == page.alternates["en"], url
        pages[url] = page
    assert {"case", "check", "kyoto", "replay", "zh", "cite", "chart"} <= pages[HOME].ids
    for url, page in pages.items():
        item = page.schema
        if item["@type"] == "TechArticle":
            assert item["isBasedOn"] and set(item["isBasedOn"]) <= set(page.links), url
        else:
            identity = urlsplit(item["@id"])
            assert identity.fragment in pages[identity._replace(fragment="").geturl()].ids, url
    sitemap = ET.parse(DOCS / "sitemap.xml").findall(".//{*}loc")
    assert sorted(loc.text for loc in sitemap) == sorted(pages)
    assert len({p.schema["description"] for p in pages.values()}) == len(pages)
    links = set()
    for url, page in pages.items():
        for target in page.alternates.values():
            assert pages[target].alternates == page.alternates, target
        for link in page.links:
            links.add(urljoin(url, link))
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for path, text in (("README.md", readme), ("docs/checklist.md", (DOCS / "checklist.md").read_text(encoding="utf-8"))):
        for target in re.findall(r'\]\(([^)]+)\)', text):
            links.add(urljoin(REPO + "blob/main/" + path, target))
    headers = re.findall(r'^#+ (.+)$', readme, re.M)
    anchors = {re.sub(r'[^\w -]', '', h.lower()).replace(" ", "-") for h in headers}
    dataset = pages[HOME + "iron-data.html"].schema
    assert dataset["@type"] == "Dataset" and dataset["version"] == pages[HOME + "zh/iron-data.html"].schema["version"]
    for key in ("@id", "license", "creator", "identifier", "version", "distribution"):
        assert dataset[key] == pages[HOME + "zh/iron-data.html"].schema[key], key
    assert dataset["distribution"]["contentUrl"] in links
    for suffix in ("bib", "ris"):
        citation = (DOCS / ("four-cells." + suffix)).read_text(encoding="utf-8")
        assert dataset["identifier"] in citation and dataset["version"] in citation
        assert dataset["name"] in citation and "Zhang, Shiyang" in citation
    for link in sorted(links):
        target = link.split("#")[0].split("?")[0]
        anchor = urlsplit(link).fragment
        if target.startswith(HOME):
            if target in pages:
                if anchor and anchor not in pages[target].ids:
                    assert target.endswith("iron-data.html") and (
                        '"' + anchor.replace("/", "|") + '"') in (DOCS / "ratios.js").read_text(), link
            else:
                assert (DOCS / target[len(HOME):]).is_file(), link
        elif target.rstrip("/") == REPO.rstrip("/") and anchor:
            assert anchor in anchors, link
        elif target.startswith((REPO + "blob/", REPO + "tree/")):
            kind, rev, *suffix = target[len(REPO):].split("/", 2)
            assert rev in {"main", dataset["version"]}, link
            if not suffix:
                assert kind == "tree", link
                continue
            path = ROOT / suffix[0]
            assert path.exists(), link
            if anchor and path == ROOT / "README.md":
                assert anchor in anchors, link
            elif anchor:
                count = len(path.read_bytes().splitlines())
                assert all(1 <= int(n) <= count for n in re.findall(r'L(\d+)', anchor)), link
    print(f"{len(links)} unique targets, local paths and fragments OK")


if __name__ == "__main__":
    main()
