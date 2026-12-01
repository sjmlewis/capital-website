# Capital Services — website

The public website of Capital Offset Services Limited, trading as Capital Services.

- The pages in this folder (`index.html`, `about.html`, …) are the live site, served by GitHub Pages.
- `tools/build.py` holds the wording and layout of every page and writes the pages out. To rebuild after a change:

```
python3 tools/build.py
```

Defence sales alerts (the Home page strip and panel, and `offset-alerts.html`; the file keeps its old address on purpose) come from `tools/alerts.json`. They are a weekly round-up of new defence sales over each country's offset threshold. To add the week's alerts, add items at the top with `added` set to today's date, change `updated` to today's date and rebuild. Each item is a headline and one or two plain factual lines, with a short note on offset only where it is clear (for example, no offset because a purchase is SAFE-funded). Sources are not shown on the site and are not kept in this file: record them in Capital's private list (`Offset_Alerts_Sources.md` in the Claude project). Internal monitor scores, suggested services and verdicts never go in this file.

`alerts.json` is the permanent record: never delete an item. The site shows only items added in the last three weeks (at least eight are always shown), so older alerts fall off the pages but stay in the file. The Home page shows the newest nine as cards and cycles the newest ten in the "Sales wire" strip under the header; the alerts page groups the items by the week they were added.

Content shared with the UK National Offset Council (nationaloffsetcouncil.uk): since 1 December 2026, everything on the Council's site also appears here. The policy summaries (`uk-offset-policy.html`, `uk-offset-green-book.html`, `defence-finance-strategy.html`) and the Policy papers list (`policy-papers.html`, `PAPERS` in `tools/build.py`) are kept in step by hand with the Council's `tools/build_noc.py`. The Official updates page (`official-updates.html`) is built from `tools/gov_updates.json`, which the "Weekly offset alerts" workflow copies every hour from the Council's `data/gov_updates.json`. The defence sales alerts come from the same OneDrive feed for both sites.

Styles live in `styles.css`; the small amount of script (menu, copy buttons, the drawing behind the navy bands) is in `site.js`.
