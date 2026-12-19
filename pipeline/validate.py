"""Check data/curated/ for schema and consistency errors. Exit code 1 if any. Runs in CI on every pull request."""
import csv, os, re, sys, collections

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUR = os.path.join(ROOT, "data", "curated")

SECTORS = {"software", "fintech", "it-services", "gaming", "igaming", "adtech", "ai", "cybersecurity", "telecom", "hardware", "other"}
DISTRICTS = {"", "Nicosia", "Limassol", "Larnaca", "Paphos", "Famagusta"}
COLS = {
    "companies.csv": ["id", "name", "website", "city", "location_basis", "district", "sector", "relevance", "scale", "confidence", "review", "sector_reviewed", "first_seen"],
    "company_entities.csv": ["company_id", "registry_no", "registry_type", "link", "primary", "note"],
    "evidence.csv": ["company_id", "date", "kind", "source", "url", "note"],
    "excluded.csv": ["name", "website", "registry_no", "registry_type", "reason"],
    "registry_reviews.csv": ["registry_no", "registry_type", "reviewed", "verdict", "method", "sample", "url", "note"],
}
ENUM = {
    "location_basis": {"", "directory", "registered_office", "evidence"},
    "relevance": {"core", "adjacent"}, "scale": {"employer", "microentity", "unknown"}, "confidence": {"high", "medium", "low"},
    "review": {"hand", "auto", "needs_check", "needs_review"}, "sector_reviewed": {"yes", "no"},
    "registry_type": {"C", "B", "O"}, "link": {"exact", "close", "related"}, "primary": {"yes", "no"},
    "verdict": {"tech", "tech_microentity", "not_tech", "holding", "no_evidence"},
    "method": {"name", "directory", "web_search", "github", "map_link", "licence", "maintainer"},
    "kind": {"directory", "membership", "registry", "web_search", "hiring", "github", "licence", "press", "note", "unverified", "maintainer"},
}
# Content this project must never publish: third-party directory content and personal data.
FORBIDDEN_COLS = re.compile(r"descr|headcount|employees|director|official|person|email|phone", re.I)

errors = []
err = lambda f, i, m: errors.append(f"{f}:{i}: {m}")


def load(name):
    with open(os.path.join(CUR, name), encoding="utf-8", newline="") as f:
        r = csv.DictReader(f)
        if r.fieldnames != COLS[name]:
            err(name, 1, f"columns must be exactly {COLS[name]}, got {r.fieldnames}")
        for c in r.fieldnames or []:
            if FORBIDDEN_COLS.search(c):
                err(name, 1, f"column '{c}' is not allowed (third-party content or personal data)")
        return list(r)


comp = load("companies.csv")
ids = collections.Counter(c["id"] for c in comp)
for i, c in enumerate(comp, 2):
    f = "companies.csv"
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", c["id"]): err(f, i, f"bad id '{c['id']}' (lowercase, digits, hyphens)")
    if ids[c["id"]] > 1: err(f, i, f"duplicate id '{c['id']}'")
    if not c["name"].strip(): err(f, i, "name is empty")
    if c["website"] and (re.match(r"https?://", c["website"]) or " " in c["website"] or c["website"] != c["website"].lower()):
        err(f, i, f"website '{c['website']}' must be a lowercase domain without http(s)://")
    if c["website"].split("/")[0].removeprefix("www.") in {"tinyurl.com", "bit.ly", "linkedin.com", "facebook.com", "instagram.com", "t.me"}:
        err(f, i, f"website '{c['website']}' is a link shortener or social profile; use the company's own domain or leave it empty")
    if c["sector"] not in SECTORS: err(f, i, f"sector '{c['sector']}' not in {sorted(SECTORS)}")
    if c["district"] not in DISTRICTS: err(f, i, f"district '{c['district']}' not in {sorted(DISTRICTS)}")
    if not re.fullmatch(r"\d{4}-\d{2}", c["first_seen"]): err(f, i, "first_seen must be YYYY-MM")
    for k in ("location_basis", "relevance", "scale", "confidence", "review", "sector_reviewed"):
        if c[k] not in ENUM[k]: err(f, i, f"{k} '{c[k]}' not in {sorted(ENUM[k])}")

webs = collections.Counter(c["website"] for c in comp if c["website"])
for w, n in webs.items():
    if n > 1: print(f"note: website '{w}' is shared by {n} companies (fine for group companies; check it is not a duplicate)")

ent = load("company_entities.csv")
prim = collections.Counter()
seen = collections.Counter()
for i, e in enumerate(ent, 2):
    f = "company_entities.csv"
    if e["company_id"] not in ids: err(f, i, f"unknown company_id '{e['company_id']}'")
    if not e["registry_no"].isdigit(): err(f, i, f"registry_no '{e['registry_no']}' must be digits only (no HE prefix)")
    for k in ("registry_type", "link", "primary"):
        if e[k] not in ENUM[k]: err(f, i, f"{k} '{e[k]}' not in {sorted(ENUM[k])}")
    if e["primary"] == "yes": prim[e["company_id"]] += 1
    seen[(e["registry_no"], e["registry_type"])] += 1
for cid, n in prim.items():
    if n > 1: err("company_entities.csv", "-", f"company '{cid}' has {n} primary entities")
for k, n in seen.items():
    if n > 1: err("company_entities.csv", "-", f"registry entity {k[1]}{k[0]} linked {n} times")

for i, e in enumerate(load("evidence.csv"), 2):
    f = "evidence.csv"
    if e["company_id"] not in ids: err(f, i, f"unknown company_id '{e['company_id']}'")
    if not re.fullmatch(r"\d{4}-\d{2}(-\d{2})?", e["date"]): err(f, i, "date must be YYYY-MM or YYYY-MM-DD")
    if e["kind"] not in ENUM["kind"]: err(f, i, f"kind '{e['kind']}' not in {sorted(ENUM['kind'])}")
    if e["url"] and not re.match(r"https?://\S+$", e["url"]): err(f, i, f"url '{e['url']}' must start with http(s)://")
    if not (e["source"] or e["url"] or e["note"]): err(f, i, "needs at least one of source, url, note")

for i, x in enumerate(load("excluded.csv"), 2):
    f = "excluded.csv"
    if not (x["name"] or x["registry_no"]): err(f, i, "needs a name or a registry_no")
    if not x["reason"].strip(): err(f, i, "reason is empty")
    if x["website"] and x["website"] in webs: err(f, i, f"website '{x['website']}' is both excluded and on the map")
    if x["registry_no"] and (x["registry_no"], x["registry_type"]) in seen: err(f, i, "registry entity is both excluded and linked to a company")

linked_keys = {(e["registry_no"], e["registry_type"]) for e in ent}
link_of = {(e["registry_no"], e["registry_type"]): e["company_id"] for e in ent}
scale_of = {c["id"]: c["scale"] for c in comp}
excl_keys = set()
for x in load("excluded.csv"):
    if x["registry_no"]: excl_keys.add((x["registry_no"], x["registry_type"]))
rk = collections.Counter()
for i, r in enumerate(load("registry_reviews.csv"), 2):
    f = "registry_reviews.csv"; k = (r["registry_no"], r["registry_type"]); rk[k] += 1
    if rk[k] > 1: err(f, i, f"entity {k[1]}{k[0]} reviewed twice; update the existing row")
    if not r["registry_no"].isdigit(): err(f, i, "registry_no must be digits only")
    if r["registry_type"] not in ENUM["registry_type"]: err(f, i, f"registry_type '{r['registry_type']}' not in C/B/O")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", r["reviewed"]): err(f, i, "reviewed must be YYYY-MM-DD")
    for c in ("verdict", "method"):
        if r[c] not in ENUM[c]: err(f, i, f"{c} '{r[c]}' not in {sorted(ENUM[c])}")
    if r["sample"] and not re.fullmatch(r"s\d+", r["sample"]): err(f, i, "sample must be empty or s1, s2, ...")
    if r["url"] and not re.match(r"https?://\S+$", r["url"]): err(f, i, "url must start with http(s)://")
    on_map = r["verdict"] in ("tech", "tech_microentity")
    if on_map and k not in linked_keys: err(f, i, f"verdict '{r['verdict']}' needs a company_entities.csv link to a map company")
    if not on_map and k in linked_keys: err(f, i, f"entity is linked to a map company but verdict is '{r['verdict']}'")
    if r["verdict"] == "tech_microentity" and scale_of.get(link_of.get(k)) != "microentity":
        err(f, i, "verdict 'tech_microentity' needs the linked company to have scale=microentity")
    if not r["note"].strip(): err(f, i, "note is empty: say what was checked")

if errors:
    print(f"{len(errors)} problem(s):"); print("\n".join(errors[:200])); sys.exit(1)
print(f"OK: {len(comp)} companies, {len(ent)} registry links")
