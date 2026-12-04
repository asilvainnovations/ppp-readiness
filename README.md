# BARMM PPP Readiness

Static, build-free Progressive Web App for MTIT–BARMM, Bureau of Investments. Styled after the BARMM Labour Market Readiness dashboard.

## What it contains
Overview (wired KPIs and charts with tooltips) · Survey Findings · Area Profiles · Six-Dimension Readiness Framework · Critical Gates · Policy Roadmap 2027–2035 · Study Documents · Validation Pack · Evidence Register · Data & Sources.

## The study (PPP-Research-01)
`docs/study/` holds both editions of the MTIT-BOI study, each as PDF, DOCX and Markdown:
- **Semi-final** — the PDF is the original as submitted; the DOCX and Markdown are rebuilt from it in the same layout.
- **Remediated (Dec 2026)** — applies *Remediation and Embedded-Verification Options for MTIT-BOI*: valid-n denominators, Sulu as a comparative annex (Region IX since EO 91, s. 2025), corrected geography, small-sample and banding rules, paired LGU-vs-self test, participation cross-tab, renumbering, and replacement of every recommendation that needed new research with an **Embedded Readiness Evidence Register**.

Regenerate with `pip install pymupdf python-docx pillow && python tools/study/build_study.py` (LibreOffice is needed for the remediated PDF). See `docs/study/README.md`.

Every KPI card, chart and dimension/phase tile on the Overview links to its detail section; each figure has an ⓘ tooltip and a plain-language “What this tells us” note.

## Deploy to Netlify
1. Push this folder to a Git repo, then **Add new site → Import from Git**. Build command: *(empty)*; publish directory: `.`
   Or drag the folder onto https://app.netlify.com/drop.
2. The canonical domain is `https://ppp-readiness.mtit-barmm.com/` (set in `index.html`, the `public/` pages, `robots.txt` and `sitemap.xml`).
3. Bump `VERSION` in `sw.js` on each release so installed apps update.

## Updating data
Edit the workbook copy at `tools/source-workbook.xlsx`, then `pip install openpyxl && python tools/build_data.py`. The script recalculates indicators from the 98 raw records (valid-n denominators, current-BARMM subset, readiness means with bands, Ready-or-better shares, Wilson intervals, a seeded paired bootstrap and the heard × participated cross-tab) and fails if they no longer reconcile to the V3 dashboard or to the remediated study (adjust the asserts deliberately if data legitimately changes). Narrative content lives in `assets/content.json`.

## Notes and limits
- Chart.js 4.4.4 is vendored (`assets/vendor`) so the app works offline; only Google Fonts are external (fallbacks defined; CSP allows them).
- The Evidence Register stores records in the browser’s localStorage only. It computes each LGU's maturity level from documents marked “On file (verified)”; fiscal and governance records are context and never raise the level. For multi-user use, add a managed database, authentication, audit logs and privacy controls.
- The logo is shown in a circular crop via CSS (`border-radius:50%`) from `assets/MTIT-logo.webp`.
- The CSP allows no inline scripts. Keep new JavaScript in files.
- Survey data are descriptive of 98 respondent records (91 current-BARMM), not representative of all BARMM LGUs; no LGU score or ranking is derived from the survey.

## Help & policy pages
- `public/contact.html` (Netlify Forms form `ppp-contact`, no-JS success page `public/contact-sent.html`), `public/terms-of-service.html`, `public/privacy-policy.html`, `public/cookie-policy.html` share the dashboard's side panel and `assets/styles.css`.
- `assets/site.js` runs on every page: the side-panel **Policies** dropdown, shell controls on the static pages, the contact form, and the **cookie consent & settings** pop-up, which appears after 2 minutes of visible time on the platform (counted across pages per tab) until a choice is saved. Any element with `data-cookie-settings` reopens it. `window.PPPConsent.allows("preferences"|"analytics")` gates optional storage — check it before adding any analytics.
- If you add a storage item, list it in the cookie policy table and bump `CONSENT_VERSION` in `assets/site.js` when re-consent is needed.
