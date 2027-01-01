# GCO V8.9.1 — Private administrative atlas integration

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

## V8.9.1 — display geometry and navigation QA

Use the V8.9.1 separate private-output validation and assembly scripts with the previous private files and original authorized SOI shapefile. The district-label input is a **private** JSON object keyed by the exact LGD English district name, each value `{"gu": "...", "source": "https://..."}`. Verify against the Gujarat government district portal directory and separate Bharuch and Vav-Tharad portals. Keep original LGD fields unchanged. The new Gujarati district labels are display labels, not edits of LGD. Other Gujarati names keep the original fallback.

```sh
/usr/bin/python3 scripts/gco_v891_validate_display_geometry.py --data /private/v89/data --soi-shp /private/SOI/GUJARAT.shp --v87-module scripts/gco_v87_admin_audit.py --district-labels /private/district-labels.json --out /private/v891/data
python3 scripts/gco_v891_assemble_private.py --previous-website /private/v89/website --atlas private-atlas/v891 --data /private/v891/data --out /private/v891/website
python3 -m http.server 8765 --bind 127.0.0.1 --directory /private/v891/website
```

Eight simplified SOI display features failed GEOS validation in the previous ready-to-display representation. Using original source order, exact IDs, source parents and equality with the prior generated rings, all eight were regenerated at the same 55 m simplification tolerance but without tenth-metre rounding. All 19,007 SOI and 18,465 NWDP display features passed per-feature GEOS validity afterward. Overlapping/gapped historical coverage is not globally certified as a topology partition. No jurisdiction, code or evidence category changes. No current legal extent or rights are certified. Native projection map view supports fit, selected-village focus, zoom, pan and keyboard access. World-coordinate containment checks reject shared edges or multi-ID overlaps rather than selecting a blended pixel color. Directory is still usable for any record lacking a polygon.

Note: genuine real-data browser rendering is still pending. Independent private raster geometry QA (not browser screenshots), JavaScript directory-stub and GDAL/GEOS containment comparisons are separate from fictional-data responsive browser CI. Never upload private records to CI.
