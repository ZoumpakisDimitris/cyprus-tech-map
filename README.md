# Cyprus Tech Map

An open dataset of technology companies in Cyprus, linked to the official Registrar of Companies. One row per company (brand). For each one: where it is, what sector it is in, which registered entity it trades through, whether that entity is still active, and the evidence that it is a tech company.

The aim is a base layer for the Cypriot tech industry with numbers you can check and build on: research, journalism, policy work, job hunting, market sizing. Every number comes with its definition and coverage.

**Browse it:** https://zoumpakisdimitris.github.io/cyprus-tech-map/ (search, filters, registry timeline; live once GitHub Pages is enabled).
**Use it:** the CSVs in `data/`, or the SQLite file attached to each [release](../../releases).

## What's in it

| File | What it is | Edited by |
|---|---|---|
| `data/curated/companies.csv` | The map: one row per company. Name, website, city, district, sector, review state | People, through pull requests |
| `data/curated/company_entities.csv` | Links from companies to registry entities (exact, close, related) | People |
| `data/curated/evidence.csv` | Why each company is listed: directory listings, memberships, licences, hiring, web research | People |
| `data/curated/registry_reviews.csv` | One row per reviewed registry entity: verdict, method, random-sample batch | People |
| `data/curated/excluded.csv` | Companies and registry entities reviewed and ruled out, with the reason (stops them being re-added) | People |
| `data/generated/companies.csv` | Curated companies joined with their registry entity: legal name, incorporation date, status, closure year, board size | `pipeline/build.py` |
| `data/generated/registry_tech_named.csv` | Every registry entity with a tech keyword in its current name, any status (~19.7k) | `pipeline/build.py` |
| `data/generated/metrics.json` | Headline numbers with definitions, coverage, breakdowns and yearly series | `pipeline/build.py` |
| `reports/registry_suggestions.csv` | Possible registry entities for companies that have no link yet (work queue) | `pipeline/build.py` |

Column definitions: [`docs/SCHEMA.md`](docs/SCHEMA.md). How it was built and what it can't tell you: [`docs/METHOD.md`](docs/METHOD.md). To check our numbers yourself, see [Reproduce our numbers](docs/METHOD.md#reproduce-our-numbers).

## Headline numbers

See `data/generated/metrics.json` for the current values. As of review batch 10, directory-match pass 2 and linking passes 1–3 (Dec 2026; registry data to 28 Oct 2026):

| Metric | Value | Meaning |
|---|---|---|
| Companies listed | 1,190 | All-time, excluding rows awaiting review |
| Listed and not closed | 1,172 | Includes 277 not yet matched to the registry |
| Of those, tech employers | 1,085 | Evidence of a team; the main figure. One-person companies are counted separately |
| Confirmed active | 630 | Exact legal-name match to an active entity: a **lower bound** |
| Active tech-named registry entities | 5,056 | Strong tech keyword in the name: an **upper-bound style** count (many never trade) |
| Of those, operating tech employers (estimate) | ~445 (95%: 335–587) | Random sample of 500 reviewed so far. 407 of the 500 had no findable public presence at all |
| Of those, reviewed | 16.8% | See "Help wanted" |

The real number of operating tech companies is somewhere between those bounds. Narrowing that range is the main job of this project.

## Quick start

```python
import pandas as pd
c = pd.read_csv("data/generated/companies.csv", dtype=str)
c[c.status_class == "active"].groupby("sector").size()
```

```sql
-- dist/cyprus_tech_map.sqlite from a release
SELECT district, count(*) FROM companies WHERE status_class = 'active' GROUP BY 1;
```

## Rebuild

Python 3.10+, no dependencies.

```bash
python3 pipeline/validate.py
```

```bash
python3 pipeline/build.py --download
```

```bash
python3 pipeline/site.py && python3 pipeline/sqlite.py
```

```bash
python3 pipeline/sample.py --next 50
```

The last command prints the next registry entities to review in the random-sample order.

`--download` fetches the registry open data (~240 MB) into `.registry/` (git-ignored). A GitHub Action refreshes the generated files monthly.

## Help wanted

1. **Review registry candidates.** 92% of active tech-named entities haven't been reviewed. Reviewing the next ones in the random-sample order narrows the estimate fastest. How to do it: [`CONTRIBUTING.md`](CONTRIBUTING.md).
2. **Link unmatched companies.** 277 companies have no registry link. `reports/registry_suggestions.csv` has candidates.
3. **Add missing companies**, with evidence. See [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Licence

- Data (`data/`, `reports/`): [CC BY 4.0](data/LICENSE.md). Contains data from the Cyprus Registrar of Companies (data.gov.cy dataset 1026, CC BY 4.0).
- Code (`pipeline/`, site): [MIT](LICENSE).

## What this dataset deliberately leaves out

- **Third-party directory content** (company descriptions, headcount bands, directory categories). Directories were used to *discover* companies; their content is not republished. Evidence rows name the source.
- **Names of company officials.** The registry publishes them, but this dataset doesn't need them. Only aggregates are published: the number of directors, and whether every director is a mass-nominee firm.
- **Headcount.** No reliable public source for Cyprus-only headcount exists. Directory figures are usually global group headcount, which overstates Cyprus employment badly.
