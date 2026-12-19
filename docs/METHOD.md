# Method

## Two layers

1. **The map** (`data/curated/`) is curated by hand: one row per company, each with evidence. It changes through pull requests.
2. **The registry layer** (`data/generated/`) is rebuilt from the Cyprus Registrar of Companies open data (data.gov.cy dataset 1026, CC BY 4.0). It provides the legal facts for each mapped company (legal name, incorporation, status, closure). It also provides the full set of tech-named entities, which is what coverage is measured against.

The registry is the only complete, open and refreshable source. Directories were used to find companies, but they define neither the universe nor the facts.

## How the first release was built (Sep–Nov 2026)

| Source | Role | What was kept |
|---|---|---|
| RevenueBase public company lists (Cyprus pages) | Discovery of ~1,000 candidates | Name, website, city. Not their descriptions, headcount or categories |
| CITEA member directory, RIPE NCC member list | Membership evidence | Membership as evidence |
| SFC Cyprus, cypinfo.com, alpha.jobs, ergodotisi.com directories | Discovery, hiring evidence | Listing/hiring as evidence (counts, dates, URLs) |
| GitHub organisations located in Cyprus | Evidence for registry candidates | Org URL |
| Web research, one company at a time | Evidence for registry candidates | Our own summary of the finding |
| Registrar of Companies open data | Legal facts, universe | Everything except officials' names |

Crawlers respected robots.txt and identified themselves. Sites that opt out of AI crawlers or block bots were not used.

**Bias to keep in mind:** most rows came from a single commercial directory. That favours companies with an English web presence and an international profile (gaming, fintech, iGaming, adtech in Limassol). Local SMEs, government IT suppliers, and firms trading under a non-tech legal name are under-represented. Treat sector and district shares as shares *of the map*, not of the industry, until registry review coverage is much higher.

## Classification

- **Is it tech?** A company is on the map if its main business is building or operating technology: software, IT services and infrastructure, fintech/crypto platforms, games, iGaming platforms, AI, cybersecurity, telecom, hardware. Digital-marketing agencies and adtech are kept but marked `relevance=adjacent`. Pure resellers, retail shops, repair shops and alarm installers are excluded.
- **Sector** is a single primary label. Rows with `sector_reviewed=no` came from a rule (mapping directory categories to sectors) and are a starting point only.
- **Review state:** see `review` in [SCHEMA.md](SCHEMA.md). Rows with `review=needs_review` are excluded from every headline number.

## Registry matching

- Names are normalised (case, punctuation, LTD/LIMITED/CYPRUS/GROUP/HOLDINGS…) and matched to the current registered names. `exact` means the stricter normalisation matches too. Everything else is `close` until a person confirms it.
- When several entities share a normalised name, the active company-type entity is preferred.
- Brands that trade under an unrelated legal name don't match automatically. They need a hand link, with evidence (`link=related`).
- `nominee_board=yes` when every director is a corporate nominee firm holding 100+ directorships. It's a strong signal of a holding/shell vehicle, not proof.

## Definitions behind the headline numbers

| Metric | Definition | Reads as |
|---|---|---|
| `companies_listed` | Map rows, excluding `needs_review` | All-time count |
| `companies_live` | Listed, primary entity not `closed`, or not matched | Generous current count |
| `companies_confirmed_active` | Listed, `link=exact`, entity `active` | Lower bound |
| `registry_tech_named_active` | Active entities with a strong tech keyword in the name | Upper-bound style: many never trade or are holding vehicles, and some real tech firms have no tech word in the name |
| `registry_tech_named_operating_estimate` | Random-sample share of active strong tech-named entities with verdict `tech`, times the population, with a 95% Wilson interval | Best current estimate of how many tech-named entities are real operating tech companies |
| `registry_review_coverage` | Share of those linked to the map, excluded, or with a review row | How much of the universe has been looked at |

## Reviewing registry candidates

Reviews happen in batches. Each batch has three parts:

1. **Name sweep.** Entities whose only tech keyword is a false positive: initials ("A.I. MOTOKINISI", "G.A.I. PAPANICOLAOU BLINDS") or phrases ("KEEP IT SIMPLE", "FIX-IT-ALL"). Verdict `not_tech`, method `name`. Anything ambiguous stays unreviewed.
2. **Directory matches.** Entities whose name matches a job-portal or directory employer profile with an industry, or a GitHub organisation. Tech ones go on the map with that evidence.
3. **Random sample.** The next 50 entities in a fixed random order: active strong tech-named entities sorted by SHA-256 of `cytm-sample-v1:` + registration number + type code. Each is searched on the web and gets a verdict, including `no_evidence`. Only these rows (`sample` set) feed the estimate, so the estimate isn't biased by the easy finds in parts 1 and 2. Never skip an entity in the sample order because it looks hard.

Batch 1 (Dec 2026): 111 name false positives; 55 directory matches (20 added to the map, 7 not tech); sample s1 of 50, which found 4 tech (2 already on the map, 1 Cyta product name, 1 new), 2 not tech, and 44 with no findable web presence. The main finding: almost 9 in 10 tech-named registrations have no public footprint at all.

The registry timeline (site charts, `metrics.json → timeline`) counts names, not activity. Naming fashions change: 1980s "electronics" firms were often shops. Recent cohorts look healthier partly because they have had less time to close. Closure spikes follow registry strike-off rounds, not market events.

## Known limitations

- Review coverage of the registry is low (see `metrics.json`). This is the biggest gap.
- No employment figures. Public headcount figures for Cyprus companies are usually global group numbers. Cyprus-only employment would need official statistics (CYSTAT structural business statistics, NACE section J) or company disclosures.
- Registry statuses lag reality: an active entity may have stopped trading, and a closed entity's brand may trade through another entity.
- `city` with `location_basis=registered_office` is often an accountant's or lawyer's address.

## Privacy and rights

- Officials' names are read only to compute counts and are never written out. `pipeline/validate.py` rejects curated columns that suggest personal data or copied descriptions.
- Some registered names contain a person's name (sole-trader businesses). These are republished as the registry publishes them, under its CC BY 4.0 licence.
- To have a row corrected or removed, open an issue.
