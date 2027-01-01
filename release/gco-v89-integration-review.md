# GCO V8.9 — Private administrative directory integration, 2 January 2027

Development only. Do not publish. No data/geometry files committed. [Release blocker #21](https://github.com/ronakgadhvi/Dr.ronakgadhvi.github.io/issues/21) open.

## Actual private analysis & code integration
- 34 districts; 309 LGD subdistricts; 19,205 villages; 14,607 GPs; 19,018 distinct accepted GP–village links; 2,400 multi-village GP candidates. Counts are December 2026 source snapshot, not statutory taluka count or formal group status.
- One historical strict source: 17,116. Historical exact code with valid geometry but further review: 1,505. Exact code invalid only: 1. Name/alias candidate only: 198. No candidate in tested sources: 385. Sum 19,205. Candidate-only records include 68 with NCSCM district/name matches, including 34 newly identified compared with V8.8.1. 6 have source subdistrict-name agreement. No current authorized boundaries inferred.
- Two independent historical layers: SOI 19,007 renderable features for 18,001 exact codes; NWDP 18,465 renderable features for 18,465 distinct exact codes. No merge, no NCSCM geometry rendered, no legal district/subdistrict/GP boundary or parcel area.
- Local integration of existing educational preview with private atlas, complete linked directory/GP search, evidence filters, source selector, bilingual context/status, home navigation, no network requests in atlas source.
- Data build invariant checks passed. Local JavaScript stub-DOM interaction checks passed 378 assertions against real data, including all 34 districts and all 309 subdistricts. This is not browser validation or screenshot inspection. Local Chromium executable unavailable; actual real-data browser UI/visual/pixel/CSP regression and performance remain pending. A fictional-data browser CI workflow is included; it must not consume private records or geometry.
- GUI labels are bilingual; source Gujarati names remain sparse (260 villages), English name fallback disclosed. No unauthorized polygon or cadastral export, no fabricated current geography, no public deployment.
- Next: verify real-data private preview in a working local browser; resolve explicit source reuse/hosting and current-boundary evidence; inspect eventual production release. 
