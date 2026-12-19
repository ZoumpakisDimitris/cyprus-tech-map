"""Pack the curated and generated CSVs into one SQLite file: dist/cyprus_tech_map.sqlite (attached to releases)."""
import csv, os, sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TABLES = {"companies": "data/generated/companies.csv", "company_entities": "data/curated/company_entities.csv",
          "evidence": "data/curated/evidence.csv", "excluded": "data/curated/excluded.csv", "registry_reviews": "data/curated/registry_reviews.csv",
          "registry_tech_named": "data/generated/registry_tech_named.csv"}
INTS = {"n_directors", "registry_entities", "evidence_items", "closed_year"}
os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
path = os.path.join(ROOT, "dist", "cyprus_tech_map.sqlite")
if os.path.exists(path):
    os.remove(path)
db = sqlite3.connect(path)
for t, f in TABLES.items():
    with open(os.path.join(ROOT, f), encoding="utf-8") as fh:
        r = csv.reader(fh); cols = next(r)
        db.execute(f"CREATE TABLE {t} ({', '.join('"' + c + '"' + (' INTEGER' if c in INTS else ' TEXT') for c in cols)})")
        db.executemany(f"INSERT INTO {t} VALUES ({','.join('?' * len(cols))})",
                       ([None if v == "" else int(v) if c in INTS else v for c, v in zip(cols, row)] for row in r))
db.execute("CREATE INDEX ix_ent ON company_entities(registry_no, registry_type)")
db.execute("CREATE INDEX ix_ev ON evidence(company_id)")
db.execute("CREATE INDEX ix_reg ON registry_tech_named(registry_no, registry_type)")
db.commit()
for t in TABLES:
    print(t, db.execute(f"SELECT count(*) FROM {t}").fetchone()[0])
db.close()
print(os.path.relpath(path, ROOT), os.path.getsize(path) // 1024, "KB")
