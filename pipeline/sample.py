"""Print the random-sample order for registry reviews, so anyone can check or continue it.

    python3 pipeline/sample.py                 # next 50 unreviewed entities in sample order
    python3 pipeline/sample.py --next 100
    python3 pipeline/sample.py --batch s1      # the entities reviewed in batch s1, with verdicts
    python3 pipeline/sample.py --check         # verify that no entity was skipped in the order

Population: active registry entities whose current name has a strong tech keyword (data/generated/registry_tech_named.csv,
keyword=strong, status_class=active). Order: ascending SHA-256 of "cytm-sample-v1:" + registry_no + registry_type.
Needs a build (pipeline/build.py) for the current registry snapshot; no registry download needed.
"""
import argparse, csv, hashlib, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KEY = "cytm-sample-v1:"


def order():
    with open(os.path.join(ROOT, "data", "generated", "registry_tech_named.csv"), encoding="utf-8") as f:
        pop = [u for u in csv.DictReader(f) if u["keyword"] == "strong" and u["status_class"] == "active"]
    pop.sort(key=lambda u: hashlib.sha256((KEY + u["registry_no"] + u["registry_type"]).encode()).hexdigest())
    return pop


def main():
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--next", type=int, default=50)
    g.add_argument("--batch")
    g.add_argument("--check", action="store_true")
    a = ap.parse_args()
    pop = order()
    with open(os.path.join(ROOT, "data", "curated", "registry_reviews.csv"), encoding="utf-8") as f:
        rev = {(r["registry_no"], r["registry_type"]): r for r in csv.DictReader(f)}
    rk = lambda u: rev.get((u["registry_no"], u["registry_type"]), {})
    sampled = [i for i, u in enumerate(pop) if rk(u).get("sample")]
    if a.check:
        # Every entity before the last sampled position must be sampled, unless it was registered after the
        # latest sample review (the registry grows; new entities can hash into earlier positions).
        last_review = max((rk(pop[i])["reviewed"] for i in sampled), default="")
        end = max(sampled, default=-1)
        gaps = [i for i in range(end + 1) if i not in set(sampled) and pop[i]["incorporated"] <= last_review]
        newer = [i for i in range(end + 1) if i not in set(sampled) and pop[i]["incorporated"] > last_review]
        print(f"population {len(pop)}, sampled {len(sampled)}, registered since the last sample review and not yet sampled: {len(newer)}")
        for i in gaps[:10]:
            u = pop[i]; print(f"SKIPPED position {i + 1}: {u['registry_no']}{u['registry_type']} {u['name']}")
        print("OK: no entity was skipped" if not gaps else f"{len(gaps)} skipped")
        sys.exit(1 if gaps else 0)
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["position", "registry_no", "registry_type", "name", "incorporated", "office_district", "verdict", "sample"])
    if a.batch:
        rows = [(i, u) for i, u in enumerate(pop) if rev.get((u["registry_no"], u["registry_type"]), {}).get("sample") == a.batch]
    else:
        rows = [(i, u) for i, u in enumerate(pop) if not rk(u).get("sample")][:a.next]
    for i, u in rows:
        r = rk(u)
        w.writerow([i + 1, u["registry_no"], u["registry_type"], u["name"], u["incorporated"], u["office_district"], r.get("verdict", ""), r.get("sample", "")])


if __name__ == "__main__":
    main()
