# Maintaining the project site

GitHub Pages serves `docs/` under `/mcpair/`. The checked-in HTML includes the cases, graph and default values. Only the dataset controls need JavaScript. There is no runtime API or analytics service.

Edit the paired fragments in `site/en/` and `site/zh/`. Their first three lines give the page heading, description and section label. Use the existing substitutions for evidence paths. The layout keeps the existing ownership verification on the English homepage. Shared CSS, the explorer and the downloadable case checklist are hand-edited in `docs/`. HTML, `ratios.js`, the icon, the two data citations and the sitemap are generated. The shared preview image is `docs/preview.png` (1280 × 640).

From the repository root with Python 3.10+ run

```sh
python3 -IB site/build.py
python3 -IB site/check.py
python3 -m http.server --bind 127.0.0.1 --directory docs 8000
```

Preview at http://127.0.0.1:8000/. Check mobile layout, language switching and a saved data selection. Commit sources and rendered files together. Run the original offline reproduction separately as described in the [repository guide](../README.md#offline-reproduction).

The site cites an existing public evidence commit. Keep that pin until replacing the cited data intentionally. The build checks the input hashes, reproduces all 400 ratios and pointwise errors from the published yields, and projects the example covariance. The check rejects stale pages, inconsistent alternates and missing local targets. Do not edit the evidence to update the site.

The homepage cites the software using the root CFF and the commit actually used. The BibTeX and RIS downloads cite only the CSV at the pinned evidence revision. The data page links to that revision on GitHub. Keep the two language editions on the same dataset identity. Case metadata follows the visible evidence links.
