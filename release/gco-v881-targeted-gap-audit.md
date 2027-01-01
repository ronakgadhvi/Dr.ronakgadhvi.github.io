# V8.8.1 — Targeted GIS gap reconciliation / બાકી GIS રેકોર્ડની ચકાસણી

Audit date 2 January 2027. The baseline remains LGD Gujarat 29 December 2026 (34 districts, 309 LGD subdistrict records, 19,205 unique village records, 14,607 GPs). Exact-code candidates from the two historical official sources: 18,622, of which 18,621 have valid geometry and 17,116 meet the prior strict source checks. This is not a claim of certified current boundaries. All 583 previously unmatched records were processed against SOI 2024 (19,824 features) and NWDP 2025 (18,838 features). No raw geometry or private review rows are included or authorized for public distribution.

## Review results (mutually exclusive best-tier categories)

| Candidate tier | Records |
|---|---:|
| Normalized exact name, direct or census-supported administrative parents | 19 |
| Exact name, historical parent supported by at least two exact-code/name matches | 2 |
| District-only exact name | 10 |
| Different or unknown parent | 4 |
| Candidate occupied by another current LGD code | 129 |
| No valid exact-name / unique census-alias candidate | 419 |
| Total | 583 |

164 had at least one valid name/alias candidate, including 46 with at least one unoccupied candidate; these overlap the mutually exclusive best-tier counts. 21 priority candidates still require official parent/code/geometry confirmation. No candidate is promoted to verified automatically. A name match may represent a town polygon, former entity or homonym rather than the current revenue village. 570 of the 583 lack a Census 2011 code; 69 belong to LGD subdistricts whose English name contains “City” (not proof of urban classification). LGD status is 576 Inhabitant, 7 Un-Inhabitant.

## Confirmed administrative change evidence

[LGD Recent Modifications register](https://lgdirectory.gov.in/getLgdRecentModifications.do), Gujarat, live review 2 Jan 2027. The displayed 100 rows across ten pages comprised 64 unique transaction IDs from 23 October to 31 December 2026 (not all transactions in that interval). Transaction type counts: 32 village shifts between subdistricts, 14 urban covered-land changes, 6 village creations, 4 subdistrict creations, 3 PRI covered-land changes, 2 PESA status changes, one each effective-date change, urban local-body invalidation, and subdistrict invalidation. Counts refer only to the displayed transaction IDs, not all statewide changes or numbers of affected villages. All six creation records occur in the 583 unmatched LGD records (four with no exact-name candidate, one with an occupied code, one priority name/parent candidate). Transaction dates are not necessarily legal effective dates. No government order geometry was obtained from these entries.

The [LGD bulk modification download](https://lgdirectory.gov.in/downloadDirectory.do) offers date filters; configured Gujarat village history for 1 Jan 2024–29 Dec 2026, but CAPTCHA verification could not be completed and the export was not obtained. Hence this is not a full historical crosswalk. Vav-Tharad remains 413/418 exact-code candidates; its five missing records have two no-match and three occupied-code conflicts. Recent LGD entries also document shifts into Vav from Suigam, underlining that older source parents cannot define current boundaries.

## Next actions / આગળની કાર્યવાહી

- Obtain current official LGD-coded state/district/subdistrict/revenue village polygons and formal crosswalk (splits/mergers/renamings; urban/revenue distinctions; effective dates), prioritizing the 583 gaps and Vav-Tharad. Request certified boundary edition and asset-level public web display / derivative rights from SOI, Gujarat Revenue, BISAG-N and/or the authorized custodian. No externally sent requests in this stage.
- Validate any newly supplied geometries and current legal jurisdiction before display. A geometry can be present but outdated, incompatible or not cleared for distribution. Never infer current boundaries from names alone; never merge conflicting village records or replace a Group GP with a revenue village.
- Preserve bilingual UI data statuses (administrative record / વહીવટી નોંધ; historic polygon / ઐતિહાસિક સીમા; boundary not verified / સીમા ચકાસેલી નથી). No public geometry export, map rendering changes, main branch merge, or release. The existing [release blocker #21](https://github.com/ronakgadhvi/Dr.ronakgadhvi.github.io/issues/21) remains open.

## Current subdistrict inventory coverage

All 309 LGD subdistrict records were checked. 157 have all recorded villages matched by exact code, 142 have partial exact-code coverage, nine have village records but no exact-code match, and one has zero recorded villages. These are counts of LGD administrative records, not an assertion that there are 309 statutory revenue talukas or that any unit has certified current polygon coverage.
