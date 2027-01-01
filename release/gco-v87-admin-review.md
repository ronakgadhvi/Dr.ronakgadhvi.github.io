# V8.7 — Administrative and GIS crosswalk, 1 January 2027

**State: private engineering/QA, release held.** User-supplied source archives were materialized and processed in scratch; neither archive, polygon coordinates, record names/codes, private crosswalk tables nor derived map assets have been committed or uploaded to CI. The repo contains the audit code, private-only viewer template and fictional tests. The V8.6 website candidate and live main remain unchanged.

## Exact source identity and directory

The input SHA-256 values match the previous GCO archive audit:
- LGD 29 December 2026 ZIP: `05311f36b35de03404d21d79a434f05728ff850966f9ee975b407f3984ffad45`, 8 SpreadsheetML reports.
- SOI Gujarat RAR, 2024 edition: `69f98d1693dd39393b1b7a5436461b4942f00ce765412ef7daefdef724a02b37`. Shapefile DBF header 11 December 2024; EPSG:3395. Historical only.

Independent parsing preserves SpreadsheetML sparse cell positions and all distinct code pairs.
- 34 districts; 309 LGD subdistricts (not an assertion of revenue taluka count); 267 development blocks; 169 urban local bodies.
- 19,205 village rows and 19,205 distinct village LGD codes, no duplicates, null IDs or parent master integrity failures. Status counts: 18,822 inhabited, 87 uninhabited, 296 forest. The reported 19,201 earlier private-directory count is not the original archive count; its record-level version was not accessible, so the identities of its four missing records are unverified. Do not infer deletion or addition on the basis of a count difference.
- A separate older public screening extract in `carbon-observatory/lgd-screening.json` (May 2026 source snapshot) records 19,105 input rows and 18,479 distinct index keys. Of those keys, 18,474 overlap the new archival master, 5 are old-only and 731 current-only. This is a different source and does not resolve the 19,201 discrepancy.
- Only 260 village rows, 45 subdistricts, 2 district rows and 14,283 of 14,607 GP entries contain Gujarati-script LGD names. English fallback is explicit; no fabricated official translations. Full verified Gujarati place names remain a separate task.

## Group Gram Panchayat / સમૂહ ગ્રામ પંચાયત

14,607 GPs, 20,027 mapping rows, 19,018 distinct nonblank valid village–GP links, 18,196 distinct linked villages, 1,009 villages without a recorded GP link, 679 villages with multiple GP links. All GP links passed the cited village and mapping district/subdistrict code consistency check; formal jurisdiction and legal group status not established. The OGD Local Bodies documentation explicitly notes that some villages map partially to more than one GP.

12,207 GPs have one linked village; 1,413 have two, 503 have three, 239 have four and 245 have five or more. 2,400 multi-village GP candidates cover 6,699 distinct village codes through 6,811 distinct relationships. Largest candidate: 20 village codes. Count the relationship once per pair; do not add linked populations repeatedly or infer GP extent. No missing GP link implies a specific urban status. Government notifications still required for formally declared group status.

Development block mapping: 19,059 input links; 19,041 context-consistent accepted links; 18 district-context conflicts are held. Blocks and subdistricts are distinct units.

## SOI historical crosswalk

19,824 polygon features. Three are invalid or empty. 705 features carry the repeated non-master placeholder `999999999`; 90 lack a usable numeric village code, and 19 remaining features have non-placeholder codes absent from the current LGD master. Exclude these from the map; do not snap them to a guessed village. Repeated feature IDs may represent multipart or other data issues and are not automatically dissolved.

- 18,004 distinct current LGD village codes have exact SOI village-code matches (19,010 features); 1,201 have no exact code match.
- SOI district attributes mix code systems. Parent reconciliation accepts direct LGD equality or unique explicit Census 2011 correspondence only when it does not conflict with another current LGD code. This resolves 13,238 feature-level comparisons in addition to 2,994 directly agreeing features. 15,470 distinct matched village codes have all features with reconciled district/taluka codes; 2,534 exact IDs still have a parent conflict, change or unresolved parent. 
- Strict **historical** crosswalk: 15,030 distinct village codes (one valid feature, all parents reconciled, normalized name matches). 2,974 other exact-code villages remain in review, including overlap among parent, name and multipart/validity flags. 1,201 have no exact match. Totals sum to 19,205; this is not a legal boundary validation.
- Vav-Tharad: 418 directory village codes, 406 exact historical code hits; zero strict current-parent matches because the historical layer precedes the new district. Do not present a current legal boundary from the 2024 file.
- 19,007 valid historical features representing 18,001 distinct village codes were prepared as a local-only generalized geometry dataset (55 m simplification tolerance in EPSG:3395, for viewing only). No area measurement, current legal district/taluka/GP union, ownership or spatial project attribution. Private consistency verification passed 134,409 invariant assertions; unit/fixture tests separately check parser, many-to-many mappings and GIS code rules.

## Release gate and references

- LGD directory: https://lgdirectory.gov.in/downloadDirectory.do
- OGD local bodies (partial multi-GP mapping explanation): https://data.gov.in/resource/local-government-directory-lgd-local-bodies
- SOI village boundary listing: https://surveyofindia.gov.in/pages/village-boundary-data-base-of-entire-india
- SOI copyright policy: https://surveyofindia.gov.in/pages/copyright-policy (general written-permission and source acknowledgment wording)
- Geospatial guidelines, 15 February 2021: https://onlinemaps.surveyofindia.gov.in/GeospatialGuidelines.aspx (digital display provisions and other requirements)
- SOI portal terms: https://onlinemaps.surveyofindia.gov.in/addtocart.aspx (attribution, foreign sharing and lawful use)
- Government of Gujarat Revenue Department maps: https://revenuedepartment.gujarat.gov.in/maps

Direct availability or educational intent is not treated as proof of asset-specific public redistribution rights. Reconcile the general copyright language with the applicable digital-boundary guidelines and the exact acquisition conditions; review hosting/entity, negative list, accuracy, current gazettes and permitted outputs. Keep source rights/issues #21 open. Current-data acquisition; written confirmation or documented applicable permission; historical remediation; final bilingual GIS, scientific and production QA remain.
