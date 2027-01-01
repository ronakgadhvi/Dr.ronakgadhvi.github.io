# V8.5 — Visual review and current-tree containment plan

## Scope

The educational preview is **not** the full Gujarat Carbon Observatory and is not authorized for production deployment. The four educational modules are isolated; district/taluka/village/Group Gram Panchayat drilldown, registry, finance, CRZ, land cover, project geography and other evidence remain subject to source-level approval and scientific verification. No professional subscription or protected data portal is activated.

## Current public exposure

The branch-tip metadata audit records 23 original public branches and 482 distinct GCO path/blob versions across them, of which 161 are changed or new relative to the 330-file V8.4 snapshot. These are observed branch-tip versions, not an exhaustive list of historic commits. The existing main tree contains 306 GCO files. The separately pinned main audit classifies 175 by path as link-only, 16 as held and 9 as aggregate-only; no automatic rights clearance is inferred. Tags, forks, caches, release archives and historical commits have not been exhaustively enumerated.

The main snapshot contains 12 legacy GCO workflows, seven with write capability. Two can write generated material directly to main. Keep activation disabled before any containment cutover; validate old branch-run and workflow-dispatch routes separately. The containment replacement removes these workflows from the *proposed* current tree; it does not disable workflows in other public branches or repository settings.

## Containment candidate

The non-deploying replacement is rooted at the pinned main commit; it replaces only the GCO directory, removes legacy GCO data-ingestion/validation workflows from that candidate tree, and filters the GCO URLs from the sitemap. The personal homepage and personal assets remain byte-identical. Forty-seven legacy HTML paths are bilingual availability notices, not restored data modules. The current tree then contains only the safe educational candidate, unmodified OFL-licensed Gujarati font files, required license notice and held-route notices. Full history remains public until separately handled.

## Restoration order

1. **Official administrative hierarchy and geometry**: complete resource-specific rights evidence, 34 district coverage, LGD Group GP vs revenue-village and taluka reconciliation, official boundary vintage and spatial QA. The existing current-admin audit explicitly sets rights and integration eligibility to false; do not publish raw archives or infer permission.
2. **Land cover, wetlands, forests and coastal/CRZ**: rebuild from versioned approved layers; document mixed-source/derivative rights, coordinate reference, resolution, coastal approval date and uncertainty.
3. **Population, CSR, energy, budgets and schemes**: exact resource and year, definition/unit, district coverage, authoritative citations, differences across sources and permission evidence.
4. **Carbon registry and methodologies**: verify the actual licensed Berkeley workbook hash and attribution, distinguish registry-origin terms, project statuses and location evidence; no raw registry or methodology documents without asset-specific clearance. Missing data are unknown, not zero.
5. **Professional tools**: secure authenticated server, permission checks, privacy and billing review; no client-side concealment or GitHub Pages paywall.

## Required owner decisions before release

- Approve a temporary current-tree containment cutover only if temporary unavailability of the 47 held routes is acceptable. Preserve an authorized backup, verify the Pages publishing source, check branch protection and prevent ingestion workflows from running. Do not merge the full development branch.
- Separately decide how to handle existing public history, branches, tags, forks/cached views and artifacts. No force push, ref deletion, repo visibility change or private transfer is authorized by this plan. If privacy remediation requires history rewriting, coordinate a backup and owner-authorized procedure first.
- Provide a dedicated non-personal corrections/rights contact, or explicitly accept the currently described public issue-reporting route (no confidential records).
- Review source-rights issue #21 before any V9.0 full production release.

Official platform references:
- https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository
- https://docs.github.com/en/actions/how-tos/manage-workflow-runs/disable-and-enable-workflows
- https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site
- https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages

Font evidence: Noto Sans Gujarati v2.001, two unmodified TTFs from the installed Noto font package, each embeds Copyright 2019 Google Inc. and SIL OFL 1.1. The bundled licence is reproduced in full from the installed package's OFL section. Source, version, exact SHA-256s and font licence are independently pinned by the build and static test. No remote font request is made.
