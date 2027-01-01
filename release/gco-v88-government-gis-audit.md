# V8.8 — Government GIS source reconciliation
Audit performed 1 January 2027; administrative baseline: LGD Gujarat export 29 December 2026. Research and development only. No publication/redistribution clearance is implied. Issue #21 remains open.

## Evidence and actual files inspected
- LGD Gujarat original ZIP (29 Dec 2026): 34 districts, 309 LGD subdistrict records (not a claim of 309 revenue talukas), 19,205 unique village records, 14,607 GPs. Use as current directory and code hierarchy, not polygon certification. Preserve Group Gram Panchayat relationships separately.
- [Survey of India village download page](https://surveyofindia.gov.in/pages/village-boundary-data-base-of-entire-india): the Gujarat RAR re-downloaded on 1 Jan 2027 was byte-for-byte identical to the existing 2024 original (SHA-256 69f98d1693dd39393b1b7a5436461b4942f00ce765412ef7daefdef724a02b37), containing 19,824 features; 18,004 exact-code matches. The page update date is not the geometry vintage.
- [National Water Data Portal, Ministry of Jal Shakti](https://nwdp.nwic.gov.in/dataset/village-boundary/resource/4ce4dc83-fe99-4394-b4db-55b51554828c): published 1 May 2025; licence label Other (Open); source attributes identify SOI as agency. Downloaded ZIP: 36,860,678 bytes; SHA-256 4ad8d150df6c7f4671dcae1efadc0a5e94f4a2f1b1383a36398389accb896881; member vb_soi_gj.GeoJSON, timestamp 21 Jan 2025; actual geometry vintage not certified. WGS 84 / India NSF LCC projected CRS; 18,838 features, 33 distinct source district names, 5 invalid/empty geometries. Data not current post-reorganization. Most exact-code matches also equal the LGD 2011 Census code; code semantics must be confirmed. Preserve separate provenance, CRS, attribution and per-source confidence.
- [SOI administrative database and metadata](https://surveyofindia.gov.in/pages/administrative-boundary-data-base-abdb-): downloaded Metadata_ABDB.zip; SHA-256 1a14716b73f00fc8391f2708a7975c2f2c1ad4a4e91aafb6dce6546a039e9514. State/district/subdistrict metadata published 6 May 2026; village 8 May 2026. All four describe 2025 edition and 2022–2025 temporal extent; Gujarat is not listed among explicitly ORGI-harmonized states. Copyright and geospatial guideline constraints are stated. 193.16 MB national state/district/subdistrict archive was linked but download cancelled; actual feature coverage not inspected. [Parliamentary statement 23 Dec 2026](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2353724&lang=2&reg=48) confirms shapefiles offered, not Gujarat-specific recency. Online Maps portal attempt returned a browser protocol error.
- [SOI Gujarat 2026 state map](https://surveyofindia.gov.in/UserFiles/files/GUJARAT_STATE_MAP_ENGLISH.pdf), scale 1:750,000, explicitly cautions that Vav-Tharad district boundary has yet to be verified by state authorities. Map prohibits reproduction without written permission; use as reference, do not digitize or republish.
- [Vav-Tharad district administration](https://vavtharad.nic.in/about-district/) confirms creation 2 Oct 2025. [Taluka directory](https://vavtharad.nic.in/tehsil/) lists eight; [village/panchayat directory](https://vavtharad.nic.in/village-panchayats/) lists 360 villages by its own scope, whereas LGD contains 418 records. Do not assume equal definitions. The 24 Sep 2025 Revenue Department notifications (e.g. [Vav/Dharanidhar](https://revenuedepartment.gujarat.gov.in/downloads/Noti_198_24092025_L1.pdf), [Kankarej/Ogad](https://revenuedepartment.gujarat.gov.in/downloads/Noti_199_24092025_L1.pdf), [Danta/Hadad](https://revenuedepartment.gujarat.gov.in/downloads/Noti_200_24092025_L1.pdf)) provide legal membership, not vector GIS geometry. Crosswalk schedules before constructing any research-only derived unit.
- [BISAG-N](https://bisag-n.gov.in/functional_unit): village-scale official datasets, including administrative and survey maps. [BISAG-N contact](https://bisag-n.gov.in/contact_us). No verified public full-state 2026 polygon export identified.
- [NIC BharatMaps](https://www.nic.gov.in/service/remote-sensing-gis/): citizen visualization; official map services intended for NIC officers and government agencies; exact Gujarat geometry edition/export not verified.
- [ISRO Bhuvan Gujarat](https://bhuvan-app1.nrsc.gov.in/state/GJ), [Bhuvan Panchayat](https://bhuvan-rcc.nrsc.gov.in/sisdpu/): thematic/administrative viewers, not evidence of certified 2026 polygon download.
- [NCSCM coastal GIS](https://gisportal.ncscm.res.in/server/rest/services/CZMP_STATES/CZMP_Gujarat/MapServer): village and taluka polygon layers among CRZ, tidal lines and coastal ecosystem overlays, but current statewide coverage, code definition and rights unverified. Query attempts unsuccessful; do not treat service display as release permission.
- [PM GatiShakti public analytics](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2297818&lang=2&reg=48): query-based reports; no verified public bulk latest-vintage administrative polygons.
- [NWDP copyright policy](https://nwdp.nwic.gov.in/footer/copyrightPolicy): attribution and accurate contextual reproduction required; third-party rights excepted. Source data ownership/export and intended public use must be cleared, particularly where catalogue labels and SOI copyright statements differ. Educational use alone is not redistribution permission.

## Results
Exact-code matches are candidate historical geometry records, not a statement of current certified geometry. NWDP adds 618 previously unmatched codes (all valid geometry; 616 name matches; 508 with strict code/name/parent/geometry concordance). Never silently use a name-only match. Combined: 18,622/19,205 exact-code matched (96.96%); 18,621 have at least one valid geometry; 17,116 have at least one source passing strict checks. Source conflicts and geographic vintage still require review. 583 not matched by exact code, including 570 without a recorded 2011 Census code; this does not determine whether they are newly formed villages. 576 classified Inhabitant and 7 Un-Inhabitant in LGD. Vav-Tharad has 413/418 matches across both older sources and five remaining; none of those old geometries certifies the newly reconstituted district.

No village polygons, private source rows, coordinates, derived boundary datasets or raw downloaded files are included in this project audit. Local script generates aggregate counts only, and raw files remain in private research storage. No production deployment. Existing release blocker #21 remains open.

## District-wise candidate coverage by latest LGD parent

| District | LGD records | SOI prior exact | Newly matched NWDP | Combined exact | Unmatched |
|---|---:|---:|---:|---:|---:|
| Ahmedabad | 559 | 474 | 11 | 485 | 74 |
| Amreli | 630 | 621 | 6 | 627 | 3 |
| Anand | 360 | 355 | 1 | 356 | 4 |
| Arvalli | 689 | 675 | 4 | 679 | 10 |
| Banas Kantha | 848 | 809 | 27 | 836 | 12 |
| Bharuch | 680 | 665 | 3 | 668 | 12 |
| Bhavnagar | 702 | 675 | 9 | 684 | 18 |
| Botad | 190 | 189 | 0 | 189 | 1 |
| Chhotaudepur | 904 | 893 | 4 | 897 | 7 |
| Dahod | 713 | 695 | 3 | 698 | 15 |
| Dangs | 311 | 309 | 2 | 311 | 0 |
| Devbhumi Dwarka | 303 | 245 | 38 | 283 | 20 |
| Gandhinagar | 297 | 267 | 23 | 290 | 7 |
| Gir Somnath | 485 | 344 | 140 | 484 | 1 |
| Jamnagar | 436 | 417 | 8 | 425 | 11 |
| Junagadh | 567 | 512 | 45 | 557 | 10 |
| Kachchh | 1004 | 862 | 84 | 946 | 58 |
| Kheda | 541 | 530 | 2 | 532 | 9 |
| Mahesana | 621 | 612 | 4 | 616 | 5 |
| Mahisagar | 723 | 712 | 7 | 719 | 4 |
| Morbi | 353 | 339 | 9 | 348 | 5 |
| Narmada | 615 | 602 | 10 | 612 | 3 |
| Navsari | 415 | 377 | 8 | 385 | 30 |
| Panch Mahals | 639 | 596 | 11 | 607 | 32 |
| Patan | 531 | 511 | 10 | 521 | 10 |
| Porbandar | 190 | 149 | 37 | 186 | 4 |
| Rajkot | 661 | 596 | 10 | 606 | 55 |
| Sabar Kantha | 723 | 709 | 5 | 714 | 9 |
| Surat | 824 | 697 | 40 | 737 | 87 |
| Surendranagar | 579 | 570 | 8 | 578 | 1 |
| Tapi | 514 | 475 | 18 | 493 | 21 |
| Vadodara | 706 | 654 | 19 | 673 | 33 |
| Valsad | 474 | 462 | 5 | 467 | 7 |
| Vav-Tharad | 418 | 406 | 7 | 413 | 5 |
| **Total** | **19,205** | **18,004** | **618** | **18,622** | **583** |

## Next release gate
1. Request latest LGD-coded state, district, revenue taluka, village and GP jurisdiction GIS from SOI Gujarat (gdd.soi@gov.in), the SOI ABDB owner (ngdc.soi@gov.in), Gujarat Revenue and BISAG-N. Specify effective dates, source lineage, boundary scale/CRS, 2025 reorganization, village renamings/splits/mergers, and written public web display/derived-data permissions.
2. Validate legal notifications against current LGD and actual geometry; isolate unresolved records.
3. Keep current administrative hierarchy and historical geometry editions separate in atlas. Mark unknowns and Group GP membership explicitly.
4. In bilingual atlas, no inferred, incomplete or historic geometries may appear as certified current boundary. Do not merge to main until issue #21 is resolved.
