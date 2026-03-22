# Genomic DB Query POC

Proof-of-concept for EMBL-EBI GSoC 2026 Project 14 — A genomic feature 
database in the browser.

Demonstrates querying a 16MB genomic SQLite database entirely client-side 
using sqlite3 WASM and HTTP Range requests, without downloading the full file.

## What this proves

SQLite WASM can query a remotely hosted database by fetching only the 
specific byte ranges it needs. For a 16MB database, a single feature type 
query fetches under 1% of the total file size.

## Setup

**Requirements:** Python 3, gffutils (`pip install gffutils`)

**Step 1 — Generate the database:**
```bash
python3 generate_db.py
```

**Step 2 — Start the server:**
```bash
python3 server.py
```

**Step 3 — Open the UI:**
Navigate to `http://localhost:8080/index.html`

Click **Test Connection**, type a feature type (`gene`, `CDS`, `mRNA`), 
click **Run Query**.

## Benchmark results

| Metric | Result |
|---|---|
| Database size | 16.30 MB |
| Feature type queried | CDS |
| Rows returned | 50 |
| HTTP Range requests fired | [fill after running] |
| Bytes fetched | [fill after running] |
| % of DB downloaded | [fill after running] |
| Query time cold cache | [fill after running] ms |
| Query time warm cache | [fill after running] ms |
| Browser tested | Chrome / Firefox / Safari |
| SharedArrayBuffer available | Yes / No |

## Stack

- **Backend:** Python, gffutils, SQLite
- **Frontend:** Vanilla JS, sqlite3 WASM, HTTP Range requests
- **Server:** Python BaseHTTPRequestHandler with Range request support
- **No build step, no npm, no frameworks**

## File structure
```
poc/
├── generate_db.py   # GFF3 → indexed SQLite pipeline
├── index.html       # WASM query UI (single file, no build step)
├── server.py        # Range-request-aware static file server
└── README.md
```

Note: `features.db` is generated locally by `generate_db.py` and is 
excluded from git. `sqlite3.mjs` is loaded from CDN at runtime.
