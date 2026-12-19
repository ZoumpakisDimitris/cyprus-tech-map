"""Build every generated file from data/curated/ plus the registry open data.

    python3 pipeline/build.py --download     # fetch the registry (~240 MB) into .registry/, then build
    python3 pipeline/build.py                # build from an existing .registry/

Never writes to data/curated/. Outputs:
    data/generated/companies.csv             curated companies joined with their primary registry entity
    data/generated/registry_tech_named.csv   every registry entity with a tech keyword in its name, any status
    data/generated/metrics.json              headline numbers with definitions, coverage, yearly series
    reports/registry_suggestions.csv         possible registry entities for companies with no link yet
"""
import argparse, collections, csv, datetime, json, os, sys

sys.path.insert(0, os.path.dirname(__file__))
import registry as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CUR, GEN = os.path.join(ROOT, "data", "curated"), os.path.join(ROOT, "data", "generated")


def read(name):
    with open(os.path.join(CUR, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write(path, rows, cols):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, lineterminator="\n", extrasaction="ignore")
        w.writeheader(); w.writerows(rows)
    print(f"{os.path.relpath(path, ROOT)}: {len(rows)} rows")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--download", action="store_true")
    ap.add_argument("--registry", default=os.path.join(ROOT, ".registry"))
    a = ap.parse_args()
    if a.download:
        R.download(a.registry)

    companies, links, evidence, excluded = read("companies.csv"), read("company_entities.csv"), read("evidence.csv"), read("excluded.csv")
    reviews = {(r["registry_no"], r["registry_type"]): r for r in read("registry_reviews.csv")}
    ents, all_by_year, through = R.load(a.registry)
    last_year = int(through[:4])

    # universe: every entity whose current name carries a tech keyword, plus every entity linked from the map
    universe = {k: e for k, e in ents.items() if R.keyword(e["name"])}
    linked = {(l["registry_no"], l["registry_type"]): l for l in links}
    missing = [k for k in linked if k not in ents]
    for k in linked:
        if k in ents:
            universe.setdefault(k, ents[k])
    board = R.boards(a.registry, set(universe))
    excl = {(x["registry_no"], x["registry_type"]): x["reason"] for x in excluded if x["registry_no"]}

    # ---- companies (flat) ----
    primary = {}
    for l in links:
        k = (l["registry_no"], l["registry_type"])
        if k in ents and (l["primary"] == "yes" or l["company_id"] not in primary):
            primary[l["company_id"]] = (k, l["link"])
    nlinks = collections.Counter(l["company_id"] for l in links)
    nevid = collections.Counter(e["company_id"] for e in evidence)
    flat = []
    for c in companies:
        r = dict(c)
        if c["id"] in primary:
            k, link = primary[c["id"]]
            e = ents[k]; nd, nom = board.get(k, (0, False))
            r.update(registry_no=e["registry_no"], registry_type=e["registry_type"], registry_link=link, legal_name=e["name"],
                     incorporated=e["incorporated"], registry_status=e["registry_status"], status_class=e["status_class"],
                     status_date=e["status_date"], closed_year=e["closed_year"], office_district=e["office_district"],
                     n_directors=nd, nominee_board="yes" if nom else "no")
        else:
            r.update(status_class="unmatched")
        r["registry_entities"] = nlinks[c["id"]]
        r["evidence_items"] = nevid[c["id"]]
        flat.append(r)
    cols = list(companies[0].keys()) + ["registry_no", "registry_type", "registry_link", "legal_name", "incorporated", "registry_status",
                                        "status_class", "status_date", "closed_year", "office_district", "n_directors", "nominee_board",
                                        "registry_entities", "evidence_items"]
    write(os.path.join(GEN, "companies.csv"), flat, cols)

    # ---- registry universe ----
    uni = []
    for k, e in sorted(universe.items(), key=lambda kv: (kv[1]["incorporated"], kv[1]["name"])):
        nd, nom = board.get(k, (0, False))
        l = linked.get(k)
        uni.append(dict(e, keyword=R.keyword(e["name"]) or "none", name_family=R.family(e["name"]) if R.STRONG.search(e["name"].upper()) else "",
                        n_directors=nd, nominee_board="yes" if nom else "no",
                        company_id=l["company_id"] if l else "", link=l["link"] if l else "", excluded_reason=excl.get(k, ""),
                        review_verdict=reviews[k]["verdict"] if k in reviews else "", review_sample=reviews[k]["sample"] if k in reviews else ""))
    write(os.path.join(GEN, "registry_tech_named.csv"), uni,
          ["registry_no", "registry_type", "name", "incorporated", "registry_status", "status_class", "status_date", "closed_year",
           "office_district", "keyword", "name_family", "n_directors", "nominee_board", "company_id", "link", "excluded_reason",
           "review_verdict", "review_sample"])

    # ---- suggestions for unlinked companies ----
    # keys: loose company name, and the website's domain stem; matched as a prefix of the registered name
    import bisect
    keyed = sorted((R.norm(e["name"]), k) for k, e in ents.items() if len(R.norm(e["name"])) >= 4)
    names = [n for n, _ in keyed]
    sugg = []
    for c in companies:
        if c["id"] in primary or nlinks[c["id"]]:
            continue
        stem = c["website"].split("/")[0].removeprefix("www.").split(".")[0]
        hits = {}
        for basis, key in (("name", R.norm(c["name"])), ("website", R.norm(stem))):
            if len(key) < 5:
                continue
            i = bisect.bisect_left(names, key)
            while i < len(names) and names[i].startswith(key) and len(hits) < 8:
                hits.setdefault(keyed[i][1], basis); i += 1
        ranked = sorted(hits.items(), key=lambda kv: (ents[kv[0]]["status_class"] != "active", len(ents[kv[0]]["name"])))[:3]
        for k, basis in ranked:
            e = ents[k]
            sugg.append(dict(company_id=c["id"], company=c["name"], website=c["website"], matched_on=basis, registry_no=e["registry_no"],
                             registry_type=e["registry_type"], registry_name=e["name"], incorporated=e["incorporated"], registry_status=e["registry_status"]))
    write(os.path.join(ROOT, "reports", "registry_suggestions.csv"), sugg,
          ["company_id", "company", "website", "matched_on", "registry_no", "registry_type", "registry_name", "incorporated", "registry_status"])

    # ---- metrics ----
    listed = [r for r in flat if r["review"] != "needs_review"]
    live = [r for r in listed if r["status_class"] != "closed"]
    strong = [u for u in uni if u["keyword"] == "strong"]
    strong_active = [u for u in strong if u["status_class"] == "active"]
    reviewed = [u for u in strong_active if u["company_id"] or u["excluded_reason"] or u["review_verdict"]]
    # random-sample estimate: share of active strong tech-named entities that are operating tech companies
    samp = [u for u in strong_active if u["review_sample"]]
    hits = sum(1 for u in samp if u["review_verdict"] == "tech" or (u["company_id"] and not u["review_verdict"]))
    micro_hits = sum(1 for u in samp if u["review_verdict"] == "tech_microentity")

    def wilson(x, n, z=1.96):
        if not n:
            return (0, 0)
        p = x / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5
        return ((c - h) / d, (c + h) / d)
    lo, hi = wilson(hits, len(samp))
    mlo, mhi = wilson(micro_hits, len(samp))
    cnt = lambda rs, f: dict(collections.Counter(f(r) or "unknown" for r in rs).most_common())
    years = list(range(1980, last_year + 1))
    tn = lambda f: collections.Counter(int(u["incorporated"][:4]) for u in strong if u["incorporated"] and f(u))
    tech, act = tn(lambda u: True), tn(lambda u: u["status_class"] == "active")
    closures = collections.Counter(int(u["closed_year"]) for u in strong if u["closed_year"])
    decades = [f"{d}s" for d in range(1980, last_year // 10 * 10 + 1, 10)]
    mix = [[sum(1 for u in strong if u["incorporated"] and f"{int(u['incorporated'][:4])//10*10}s" == d and u["name_family"] == f) for f in R.FAMILY_ORDER] for d in decades]

    M = {
        "generated": datetime.date.today().isoformat(),
        "registry_data_through": through,
        "licence": "CC BY 4.0. Contains data from the Cyprus Registrar of Companies (data.gov.cy dataset 1026, CC BY 4.0).",
        "headline": {
            "companies_listed": {"value": len(listed), "definition": "Companies on the map (one row per brand), excluding rows still awaiting review. All-time: closed entities included."},
            "companies_live": {"value": len(live), "definition": "Listed companies whose primary registry entity is not closed, plus listed companies not yet matched to the registry."},
            "employers_live": {"value": sum(1 for r in live if r["scale"] == "employer"),
                               "definition": "Live companies with evidence of a team: a company website, job posts, an employer profile, an association membership or a licence. The main figure for 'tech companies'."},
            "microentities_live": {"value": sum(1 for r in live if r["scale"] == "microentity"),
                                   "definition": "Live one-person tech businesses (contractor vehicles). Counted separately from employers."},
            "companies_confirmed_active": {"value": sum(1 for r in listed if r.get("registry_link") == "exact" and r["status_class"] == "active"),
                                           "definition": "Listed companies with an exact legal-name match to an active registry entity. Lower bound for active tech companies."},
            "registry_tech_named_active": {"value": len(strong_active), "definition": "Active registry entities whose current name contains a strong tech keyword. Upper-bound style count: many never trade, many are holding vehicles."},
            "registry_tech_named_operating_estimate": {
                "value": round(hits / len(samp) * len(strong_active)) if samp else None,
                "range_95": [round(lo * len(strong_active)), round(hi * len(strong_active))],
                "sample_size": len(samp), "sample_tech": hits,
                "definition": "Estimated number of active strong tech-named registry entities that are operating tech employers, from a random sample "
                              "(entities ordered by SHA-256 of 'cytm-sample-v1:' + registration number + type; batches review the next ones in that order). "
                              "Range is a 95% Wilson interval. 'Operating' means public evidence of a tech business was found."},
            "registry_tech_named_microentity_estimate": {
                "value": round(micro_hits / len(samp) * len(strong_active)) if samp else None,
                "range_95": [round(mlo * len(strong_active)), round(mhi * len(strong_active))],
                "sample_size": len(samp), "sample_microentity": micro_hits,
                "definition": "Same random sample: estimated number of active strong tech-named entities that are one-person tech businesses (contractor vehicles). "
                              "Undercounted by design: the project does not search by officials' names, which is usually the only way to find them."},
            "registry_review_coverage": {"value": round(len(reviewed) / len(strong_active), 4) if strong_active else 0,
                                         "definition": "Share of active strong tech-named registry entities that have been reviewed: linked to a map company, excluded, or given a verdict in registry_reviews.csv."},
        },
        "coverage": {
            "registry_linked_exact": sum(1 for r in listed if r.get("registry_link") == "exact"),
            "registry_linked_any": sum(1 for r in listed if r["status_class"] != "unmatched"),
            "registry_unmatched": sum(1 for r in listed if r["status_class"] == "unmatched"),
            "hand_reviewed": sum(1 for r in listed if r["review"] == "hand"),
            "needs_review": len(flat) - len(listed),
            "links_to_missing_entities": len(missing),
            "registry_reviews_by_verdict": dict(collections.Counter(r["verdict"] for r in reviews.values()).most_common()),
        },
        "breakdowns": {
            "definition": "Counts over live companies (see companies_live).",
            "scale": cnt(live, lambda r: r["scale"]),
            "sector": cnt(live, lambda r: r["sector"]), "district": cnt(live, lambda r: r["district"]),
            "relevance": cnt(live, lambda r: r["relevance"]), "confidence": cnt(live, lambda r: r["confidence"]),
            "status_class_all_listed": cnt(listed, lambda r: r["status_class"]),
        },
        "timeline": {
            "definition": "Registry entities whose current name contains a strong tech keyword, by year of registration. Names, not activity.",
            "years": years, "all": [all_by_year[y] for y in years], "tech": [tech[y] for y in years], "active": [act[y] for y in years],
            "closed": [tech[y] - act[y] for y in years], "closures": [closures[y] for y in years],
            "families": R.FAMILY_ORDER, "decades": decades, "mix": mix,
            "pre1980": sum(1 for u in strong if u["incorporated"] and int(u["incorporated"][:4]) < 1980), "total": len(strong),
        },
    }
    with open(os.path.join(GEN, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(M, f, ensure_ascii=False, indent=1)
    print("data/generated/metrics.json")
    for k, v in M["headline"].items():
        print(f"  {k}: {v['value']}")
    if missing:
        print(f"WARNING: {len(missing)} curated links point at entities not in this registry snapshot", file=sys.stderr)


if __name__ == "__main__":
    main()
