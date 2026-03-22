import sys
import os
import gzip
import urllib.request
import gffutils

def main():
    url = "https://ftp.ebi.ac.uk/pub/databases/ena/sequence/con-std_latest/std/AE000520.gff.gz"
    if len(sys.argv) > 1:
        url = sys.argv[1]
    
    print(f"Downloading {url} ...")
    try:
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, context=ctx) as response:
            compressed_data = response.read()
    except Exception as e:
        print(f"Error downloading file: {e}")
        sys.exit(1)
        
    print("Decompressing in memory...")
    try:
        gff_text = gzip.decompress(compressed_data).decode('utf-8')
    except Exception as e:
        print(f"Error decompressing file: {e}")
        sys.exit(1)
        
    db_name = "features.db"
    if os.path.exists(db_name):
        os.remove(db_name)
        
    print("Creating database with gffutils...")
    db = gffutils.create_db(
        gff_text, 
        dbfn=db_name, 
        force=True, 
        keep_order=True, 
        merge_strategy="merge", 
        from_string=True
    )
    
    conn = db.conn
    conn.execute("CREATE INDEX IF NOT EXISTS idx_featuretype ON features(featuretype);")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_id ON features(id);")
    conn.execute("CREATE VIRTUAL TABLE IF NOT EXISTS features_rtree USING rtree(id, start, end);")
    conn.execute("INSERT INTO features_rtree (id, start, end) SELECT rowid, start, end FROM features;")
    conn.commit()
    
    size_mb = os.path.getsize(db_name) / (1024 * 1024)
    cursor = conn.execute("SELECT count(*) FROM features")
    total_features = cursor.fetchone()[0]
    
    cursor = conn.execute("SELECT featuretype, count(*) FROM features GROUP BY featuretype")
    feature_types = {row[0]: row[1] for row in cursor.fetchall()}
    
    print(f"\nDatabase created: {db_name}")
    print(f"Size: {size_mb:.2f} MB")
    print(f"Total features: {total_features}")
    print(f"Feature types: {feature_types}")
    print("Indexes created: 3")

if __name__ == "__main__":
    main()
