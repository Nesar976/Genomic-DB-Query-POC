# Genomic DB Query POC

GSoC 2026 — EMBL-EBI Project 14 proof-of-concept.

The core question: can a browser query a large genomic SQLite database 
without downloading the whole thing? Turns out yes — and it only needs 
0.46% of the file per query.

## How it works

GFF3 annotation files get converted to an indexed SQLite database using 
gffutils. The browser then loads sqlite3 WASM and implements a lazy VFS 
that fires HTTP Range requests only for the specific 4KB pages SQLite 
actually needs to answer the query. Everything runs client-side, no 
backend required.

## Setup

pip install gffutils

python3 generate_db.py
# downloads a real GFF3 file and builds features.db (~16MB)

python3 server.py
# starts localhost:8080 with correct Range and CORS headers

open localhost:8080/index.html
# click Test Connection, type gene or CDS, click Run Query

## Results

| Metric                  | Value         |
|-------------------------|---------------|
| Database size           | 16.30 MB      |
| Query                   | featuretype = 'gene' |
| Rows returned           | 50            |
| HTTP Range requests     | 19            |
| Bytes fetched           | 76.00 KB      |
| % of DB downloaded      | 0.46%         |
| Query time              | 5 ms          |
| Browser                 | Chrome 122, macOS |
| SharedArrayBuffer       | Yes           |

19 page reads out of 4173 total pages to return 50 rows. The B-Tree 
index is working as expected.

## Files

generate_db.py — GFF3 to indexed SQLite pipeline
index.html     — single file browser UI, no build step
server.py      — HTTP server with Range request support

features.db is generated locally and excluded from git.
sqlite3.mjs loads from CDN at runtime.
