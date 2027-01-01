# V8.4.3–V8.4.6: isolated educational candidate

- **V8.4.3**: All 122 original-review baseline paths were fetched and scanned, with exact blob hashes verified. Ten pinned source inputs are selected for transformed isolated preview use; other source assets remain held. This is a conservative disposition, not a full legal/editorial clearance.
- **V8.4.4**: Nine pages, 17 files. The original Academy (12 lessons), roadmap (13 activities, nine stages), toolkit (eight worksheets, 51 prompts), and seven calculations are preserved as isolated derivatives. No raw data, registry project records, GIS, location code table, external runtime resources, payments, accounts, or uploads. Retired links route to a bilingual availability notice. This build has no production deployment instructions.
- **V8.4.5**: Public preview only; professional tier and private import disabled. GitHub Pages is not a secure subscription system. Noindex is not security; existing public branch/history requires audit and authorized handling.
- **V8.4.6**: Local static/Node checks passed, including every academy lesson and activity-stage combination, all seven calculator reference outputs, export attribution and local static dependencies. Chromium was unavailable in the local executor (the installed wrapper points to an absent binary); a GitHub workflow performs live browser checks before uploading a non-deploying preview artifact. Do not claim browser/visual QA passed until the corresponding run passes.
- **Next gate**: browser and bilingual visual review, verified source-to-claim and licence decisions for held modules, history/privacy remediation, non-personal corrections channel, then explicit clearance of issue #21. No merge to main or publication before clearance.

To reproduce locally with pinned inputs:
```sh
python scripts/gco_build_public_candidate.py --output build/gco-public-candidate
python tests/test_gco_candidate_static.py --output build/gco-public-candidate
python -m pip install playwright
python -m playwright install chromium
python tests/test_gco_public_candidate.py --output build/gco-public-candidate
```
