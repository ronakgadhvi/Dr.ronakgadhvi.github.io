# Official Gujarat data intake — 29 December 2026

**Release remains on hold.** This change records 7 LGD resource links, 26
historical Gujarat Census 2011 district links and the Survey of India product
catalogue. It contains no acquired data files, population records or new geometry.
The catalogue's displayed update date is not the data's reference date.

Official links are in `carbon-observatory/official-data-intake.json`. The OGD
Census resource requires purpose selection and CAPTCHA, and the separately
listed ORGI Ahmedabad workbook did not complete downloading. LGD's sample API
key is limited to ten records per request; use an authorized official export or
registered key for a complete pull. Do not put keys in the repository. Obtain
the exact Survey of India product/version and file-specific terms. A public
catalogue link does not itself confer commercial redistribution permission.

## Private acquisition workflow

1. Save original exports and evidence of their source, version, retrieval date,
   terms, and scope **outside** the Git repository. For Census, preserve 2011
   geography and select village-total rows only; retain the original workbook.
2. Manually inspect each original file/schema and normalize to the canonical
   CSV header tuples in `scripts/gco_validate_official_intake.py`. Document,
   independently review and retain the field mapping, row counts and omissions.
   The script intentionally does not pretend to parse an uninspected workbook
   or automate downloads. Multiple source files of a type are accepted.
   Gujarat must use state code 24. Keep historical Census codes as zero-padded
   strings; the all-zero legacy codes in LGD indicate missing identity.
3. Create a local JSON array manifest with these exact keys for each file:
   `kind` (one of states, districts, subdistricts, villages, local_bodies,
   village_gp, census_villages), `source_url` (official HTTPS reference without
   credentials or query), `retrieved` (ISO date), `source_version`,
   `normalization_notes`, `rights_status` (pending or documented-for-review,
   with `rights_evidence` for the latter), `original_file`,
   `original_sha256`, `normalized_csv`, `normalized_sha256`. Paths must
   be relative to the manifest directory. If unknown, record that explicitly.
4. Run `python scripts/gco_validate_official_intake.py --manifest /private/intake/manifest.json`.
   Exit 0 = supplied canonical structures pass (not complete or cleared);
   1 = missing required kind; 2 = errors. Output is counts and error categories,
   not data rows. Full national-to-Gujarat extraction, original-to-normalized
   reconciliation and exact-file license review remain separate human gates.
5. Do not infer Gram Panchayat from village name or PIN: use an explicit source
   relationship, including the local-body classification. A current village
   must link to a consistent official district and taluka. Candidate precise
   historical joins are counted only if legacy IDs and historical parent IDs
   agree; they are not verified spatial crosswalks. Missing, duplicate or
   reorganized legacy codes require manual historical crosswalk review.
6. Validate complete source coverage, district reorganizations, geometry CRS,
   topology, version, IDs and geographic alignment separately before any atlas
   change. Obtain file-specific reuse clearance and independent approval.
   The validator always reports releaseReady=false and never publishes.

Tests use fabricated canonical rows only. Neither a passing test nor a link
catalogue is evidence that original official data has been imported.
