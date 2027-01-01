# GCO V8.7 private offline atlas / ખાનગી ઑફલાઇન એટલસ

This folder is **template code only**. Never publish or deploy generated source-derived files. A visitor to this template does not have any data. The viewer accepts a local file or loopback address only; that check does not protect material someone has already uploaded to a public server.

## Local workflow

1. Obtain the original authorized LGD SpreadsheetML ZIP and extracted SOI 2024 shapefile (all shapefile sidecars intact). Keep inputs outside Git and on approved storage.
2. Run with Python 3.11+ and GDAL Python bindings. Set the output to a private directory **outside the checkout**:
   ```sh
   python scripts/gco_v87_admin_audit.py --lgd-zip /private/LGD.zip --soi-shp /private/SOI/GUJARAT.shp --soi-archive /private/SOI.rar --out /private/review --private-atlas
   python scripts/gco_v87_verify_private.py /private/review
   ```
   The SOI RAR is optional for identity hashing; the shapefile and sidecars are mandatory.
3. Copy this folder's `index.html`, `atlas.js`, `atlas.css` and the unmodified `release/gco-v85-fonts/{NotoSansGujarati-Regular.ttf,NotoSansGujarati-Bold.ttf,OFL.txt}` into the private output directory. Open the private HTML locally, or serve the directory **on loopback only** (`python -m http.server 8765 --bind 127.0.0.1 --directory /private/review`) and visit `http://127.0.0.1:8765/`. Never bind to a public interface. No external runtime maps, tracking, forms or requests.
4. Filter by district/subdistrict or search village name and LGD code. The map groups historical polygons by the current administrative directory for review; it does **not** establish current legal geometry, Gram Panchayat extent, area or land title. Strict, review and no-exact-code statuses remain distinct. Unverified local Gujarati names retain the English source value. Group candidates are calculated from distinct LGD pairs; formal notification status is not asserted.
5. No public publication, professional service, redistribution or cloud deployment before documented source and geospatial clearance. Do not treat a login or paid subscription as permission.

Source: Local Government Directory, Government of India; Source: Survey of India, Government of India. See `release/gco-v87-admin-review.md` for the aggregate audit. CI is synthetic only.
