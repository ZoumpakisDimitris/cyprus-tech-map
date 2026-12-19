# Schema

All files are UTF-8 CSV with a header row. Empty string means unknown or not applicable. `pipeline/validate.py` enforces the curated rules below.

## `data/curated/companies.csv`

| Column | Values | Meaning |
|---|---|---|
| `id` | `[a-z0-9-]+`, unique | Stable identifier. Never reuse or rename; if a company is removed, add it to `excluded.csv` |
| `name` | text | Brand or trading name |
| `website` | lowercase domain, no scheme | Company's own site. No link shorteners or social profiles |
| `city` | text | City or municipality of the Cyprus office |
| `location_basis` | `directory`, `registered_office`, `evidence`, empty | Where `city` comes from. `registered_office` is the registry address, which is often an accountant's office, not where people work |
| `district` | `Nicosia`, `Limassol`, `Larnaca`, `Paphos`, `Famagusta`, empty | |
| `sector` | `software`, `fintech`, `it-services`, `gaming`, `igaming`, `adtech`, `ai`, `cybersecurity`, `telecom`, `hardware`, `other` | Primary sector (this project's classification) |
| `relevance` | `core`, `adjacent` | `adjacent` = digital marketing/agency work that sits at the edge of "tech" |
| `scale` | `employer`, `microentity`, `unknown` | `employer`: evidence of a team (company website, job posts, employer profile on a job portal, association membership, licence). `microentity`: a one-person tech business, usually a contractor vehicle. `unknown`: not yet classified. Headline counts use employers |
| `confidence` | `high`, `medium`, `low` | Confidence that this is a real tech company operating in Cyprus |
| `review` | `hand`, `auto`, `needs_check`, `needs_review` | `hand`: a person checked the row. `auto`: added from a directory by rule, not yet checked. `needs_check`: on the map, but something looks off. `needs_review`: not counted until reviewed |
| `sector_reviewed` | `yes`, `no` | Whether a person confirmed the sector |
| `first_seen` | `YYYY-MM` | When the project first recorded the company |

## `data/curated/company_entities.csv`

A company can have several registered entities (group companies, renamed entities). Registry identity is `registry_no` + `registry_type`.

| Column | Values | Meaning |
|---|---|---|
| `company_id` | id from `companies.csv` | |
| `registry_no` | digits | Registration number without the `HE`/`ΗΕ` prefix |
| `registry_type` | `C` company, `B` business name, `O` foreign company branch | |
| `link` | `exact`, `close`, `related` | `exact`: legal name matches the brand. `close`: similar name, unconfirmed. `related`: another group entity, or confirmed by evidence despite a different name |
| `primary` | `yes`, `no` | The entity whose status represents the company (at most one per company) |
| `note` | text | |

## `data/curated/evidence.csv`

| Column | Values | Meaning |
|---|---|---|
| `company_id` | id | |
| `date` | `YYYY-MM` or `YYYY-MM-DD` | When the evidence was observed |
| `kind` | `directory`, `membership`, `registry`, `web_search`, `hiring`, `github`, `licence`, `press`, `note`, `unverified`, `maintainer` | |
| `source` | text | Named source (directory, association, register) |
| `url` | `http(s)://…` | Link to the evidence where one exists |
| `note` | text | Short statement **in your own words**. Don't paste descriptions from other sites |

## `data/curated/excluded.csv`

Rows reviewed and ruled out. Either `name` (+ `website`) for a brand, or `registry_no` + `registry_type` for a registry entity, plus a `reason`.

## `data/curated/registry_reviews.csv`

One row per registry entity that someone reviewed. This is what review coverage and the random-sample estimate are computed from.

| Column | Values | Meaning |
|---|---|---|
| `registry_no`, `registry_type` | | The entity reviewed (unique) |
| `reviewed` | `YYYY-MM-DD` | |
| `verdict` | `tech`, `tech_microentity`, `not_tech`, `holding`, `no_evidence` | `tech`: public evidence of an operating tech employer; the entity must be linked to a map company. `tech_microentity`: a one-person tech business; it goes on the map with `scale=microentity`. `not_tech`: name false positive or non-tech activity (retail, repair, other trades). `holding`: holding/investment vehicle. `no_evidence`: searched, nothing found |
| `method` | `name`, `directory`, `web_search`, `github`, `map_link`, `licence`, `maintainer` | How the verdict was reached. `name` is only for clear false positives (initials like "A.I.", phrases like "keep it simple") |
| `sample` | empty or `s1`, `s2`, … | Set when the entity was reviewed as part of the random sample (see METHOD) |
| `url` | | Main evidence link, if any |
| `note` | text | What was checked, in your own words |

## `data/generated/companies.csv`

Every column of the curated file, plus these from the company's primary registry entity:

| Column | Meaning |
|---|---|
| `registry_no`, `registry_type`, `registry_link` | As in `company_entities.csv` |
| `legal_name` | Registered name |
| `incorporated` | Registration date, `YYYY-MM-DD` |
| `registry_status` | Status in English (e.g. Active, Struck off, Strike-off notice published) |
| `status_class` | `active`, `at_risk` (strike-off letter/notice, administration), `winding_up` (in liquidation), `closed` (struck off or dissolved), `unmatched` (no registry link) |
| `status_date` | Date of the current status, when not active |
| `closed_year` | Year of closure, for `closed` |
| `office_district` | District of the registered office |
| `n_directors` | Number of directors and alternates on record |
| `nominee_board` | `yes` if every director is a corporate nominee firm with 100+ directorships (a shell/holding signal) |
| `registry_entities` | Number of linked entities |
| `evidence_items` | Number of evidence rows |

## `data/generated/registry_tech_named.csv`

Every registry entity (types C, B, O; current name) whose name matches the tech keyword lists in `pipeline/registry.py`, after excluding obvious non-tech words. Also includes any entity linked from the map. Columns match the registry fields above, plus:

| Column | Meaning |
|---|---|
| `keyword` | `strong` (e.g. SOFTWARE, TECHNOLOGY, DIGITAL, ΛΟΓΙΣΜΙΚ), `weak` (e.g. TECH, SYSTEMS, LABS), or `none` (linked from the map only) |
| `name_family` | Name family for strong matches (Software & IT, Games, …) |
| `company_id`, `link` | Link to the map, if any |
| `excluded_reason` | Set if this entity was ruled out in `excluded.csv` |
| `review_verdict`, `review_sample` | From `registry_reviews.csv` |

## `data/generated/metrics.json`

`headline` (value + definition per metric), `coverage`, `breakdowns` (over live companies), and `timeline` (yearly series over strong tech-named registry entities, from 1980).
