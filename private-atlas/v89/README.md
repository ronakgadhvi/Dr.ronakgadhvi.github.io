# GCO V8.9 — Private administrative atlas integration

This tree is code only. No actual LGD records or polygon data are distributed in Git, CI, or GitHub Pages. Keep private input/output outside the checkout. The loopback/file check in the UI is an additional guard, not a method of protecting assets uploaded to a public server. Do not publish the generated package.

## Build from authorized local inputs
Use previous V8.7 private data and V8.8/V8.8.1/V8.8.2 audit inputs. GDAL Python bindings required.
```sh
/usr/bin/python3 scripts/gco_v89_build_private.py \
  --v87-module scripts/gco_v87_admin_audit.py \
  --previous-data /private/v87/gco-private-data.js \
  --nwdp /private/v88/vb_soi_gj.GeoJSON \
  --gap-review /private/v881/v881-private-gap-review.json \
  --coastal-review /private/v882/candidate-crosswalk.json \
  --out /private/v89/data
python3 scripts/gco_v89_assemble_private.py \
  --preview release/public-candidate-v86 \
  --atlas private-atlas/v89 --data /private/v89/data \
  --out /private/v89/website
python3 -m http.server 8765 --bind 127.0.0.1 --directory /private/v89/website
```
Open http://127.0.0.1:8765/ in local browser. Disconnect from internet if desired. No network or personal information is required. Do not use a public server, GitHub Pages, external tile service, remote test service, or subscription as a substitute for source permissions. The generated review may be opened locally; test the browser and verify opening before relying on map display.

## Interface and safeguards
- Full 19,205 LGD village records, 34 districts, 309 subdistrict records, 14,607 GP records and relationships. Group candidates derive from distinct linked villages (2,400); no legal status or GP polygons inferred.
- Five exclusive evidence statuses: strict historical 17,116, valid review 1,505, invalid exact code 1, candidate only 198, no candidate 385. No current certified boundaries inferred. NCSCM candidate counts refer to 68 records; no NCSCM geometry loaded.
- SOI and NWDP features rendered separately in native projected metre CRSs. Both are generalized for visualization at 55 m; not legal extents, measurement or cadastral information. No cross-source merging or snapping. District filters group by LGD parent, not certified district geometry. 
- Search by code and source name; English full UI and Gujarati full UI, explicit original English fallback where registry lacks Gujarati. No guessed official names.
- GP directory shows all distinct village links and lets users drill into each. Source status and empty result state are explicit. No new exports, forms or external map data requests.
- Home link is present only in generated local review. Public candidate remains unchanged.
- CI uses **fictional data only**. The JavaScript interaction harness can be run privately with real data and stub DOM/canvas; it is not real browser or rendering certification.
