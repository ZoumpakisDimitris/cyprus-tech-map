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

## Employers and one-person companies

Cyprus has many one-person companies that bill for IT work (contractor vehicles). They are real tech businesses, but counting them with employers would turn "tech companies" into "anyone with an IT invoice". So every company has a `scale`:

- `employer`: evidence of a team. That means a company website, job posts, an employer profile on a job portal, an association membership, or a regulatory licence (which requires local staff).
- `microentity`: a one-person tech business. It's on the map, but counted separately and hidden by default on the site.
- `unknown`: not yet classified (for example, known only from a GitHub organisation or a business-directory listing).

Evidence for a one-person company is usually the person's own profile. This project doesn't publish personal data, so the evidence row says what was found ("individual contractor profile, web search, Dec 2026") with no name and no link. That makes these rows weaker than the rest, and the microentity estimate is an undercount by design, because nobody searches by officials' names.

The first `scale` pass (Dec 2026) used a rule: a website, hiring, a membership, a job-portal employer profile or a directory-sourced web research hit means `employer`. A few were marked by hand (licensed firms, studios with known team size). The rest are `unknown`.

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
| `employers_live` / `microentities_live` | Live companies by `scale` | Main count / separate count |
| `registry_tech_named_operating_estimate` | Random-sample share of active strong tech-named entities with verdict `tech` (employers), times the population, with a 95% Wilson interval | Best current estimate of how many tech-named entities are real operating tech employers. `registry_tech_named_microentity_estimate` does the same for one-person companies |
| `registry_review_coverage` | Share of those linked to the map, excluded, or with a review row | How much of the universe has been looked at |

## Reviewing registry candidates

Reviews happen in batches. Each batch has three parts:

1. **Name sweep.** Entities whose only tech keyword is a false positive: initials ("A.I. MOTOKINISI", "G.A.I. PAPANICOLAOU BLINDS") or phrases ("KEEP IT SIMPLE", "FIX-IT-ALL"). Verdict `not_tech`, method `name`. Anything ambiguous stays unreviewed.
2. **Directory matches.** Entities whose name matches a job-portal or directory employer profile with an industry, or a GitHub organisation. Tech ones go on the map with that evidence.
3. **Random sample.** The next 50 entities in a fixed random order: active strong tech-named entities sorted by SHA-256 of `cytm-sample-v1:` + registration number + type code. Each is searched on the web and gets a verdict, including `no_evidence`. Only these rows (`sample` set) feed the estimate, so the estimate isn't biased by the easy finds in parts 1 and 2. Never skip an entity in the sample order because it looks hard.

Batch 1 (Dec 2026): 111 name false positives; 55 directory matches (20 added to the map, 7 not tech); sample s1 of 50, which found 3 tech (2 already on the map, 1 Cyta product name), 2 not tech, and 45 with no findable web presence. (One entity, KubeTEE AI, was first counted as tech on a name match with an open-source project; it was removed from the map and changed to `no_evidence` after batch 4, when the rule became that a matching name alone is not evidence.) The main finding: almost 9 in 10 tech-named registrations have no public footprint at all.

Batch 2 (Dec 2026): sample s2, positions 51–100. 1 tech (DvelopNET, a Nicosia web design studio, added to the map with scale `unknown`), 49 with no findable web presence. One of the 49 (Praesi Technologies) appears only in a directory listing that names it as the parent of a security-systems installer, which isn't enough to classify it. After 100 sampled entities: 5 tech, so the estimate is ~253 operating tech employers among the 5,056 active tech-named entities (95%: 109–565).

Batch 3 (Dec 2026): sample s3, positions 101–150. 3 tech: Owlcat Games (already on the map), DigitalMR (AI social listening, Cypriot parent company) and D24 Fintech (blockchain and digital-finance infrastructure), both added. 8 not tech and 3 foreign fund vehicles, all judged by name; 36 with no findable web presence. After 150: 8 tech, so the estimate is ~270 (95%: 138–514). The point estimate has settled between 250 and 400; more batches mainly narrow the range.

Batch 4 (Dec 2026): sample s4, positions 151–200. 3 tech: EPL Technology Frontiers (already on the map), Atozed Software (developer tools) and Redhill Games (Cyprus studio of a Helsinki game developer), both added. 5 not tech and 1 fund vehicle, judged by name; 41 with no findable web presence. Two of those 41 share their name with real app or game studios (HitApps, Kiss My Apps) but no Cyprus operation was found, so they stay `no_evidence`: a matching name alone is not evidence. After 200: 11 tech, so the estimate is ~278 (95%: 157–484). Applying the same rule to batch 1 removed KubeTEE AI (see above): 10 tech, estimate ~253 (95%: 138–453).

Batch 5 (Dec 2026): sample s5, positions 201–250. 4 tech: Tototheo Digital Solutions, CPBROS Fintech and CBS IT Systems Cyprus (all already on the map) and Whiteski Digital (a small web studio in Deryneia), added. 7 not tech: four shops and arcades judged by name, two already reviewed, and CY.I.T., a non-profit technology association rather than a technology business. 39 with no findable web presence; OpenCV.ai Europe and BlockSafe Technologies share their names with real companies abroad but no Cyprus operation was found. After 250: 14 tech, estimate ~283 (95%: 170–464).

Batch 6 (Dec 2026): sample s6, positions 251–300. 6 tech: Woodlaine Digital Solutions, IT Logicpro Services and Neezy Technologies (already on the map), Y.A.T Eurosoft Business Software (linked to the existing Eurosoft Business Software row), and two small digital agencies, LOOP Digital Marketing (Limassol) and eAdvertise (Paphos), added as adjacent. Two investment vehicles were marked holding and a printing firm not_tech. Four more names matched foreign companies with no Cyprus operation found, and two companies named after a person were not searched by name; all six are no_evidence. After 300: 20 tech, estimate ~337 (95%: 220–509). The estimate has moved between ~250 and ~340 since batch 2, inside each batch's interval.

Batch 7 (Dec 2026): sample s7, positions 301–350. 5 tech: Advent Digital and Limassoft (already on the map), CYTAINTERNET.PLUS (a Cyta business name, reviewed earlier), and two added to the map: Profile Software (Cyprus), the Cyprus arm of a listed Greek financial-software vendor, and Competitive Edge Digital, a Larnaca agency with developer job posts (adjacent). A computer tutoring school and a mental health network were marked not_tech. Three names matched foreign companies with no Cyprus operation found, and one company named after a person was not searched by name; all four are no_evidence. After 350: 25 tech, estimate ~361 (95%: 247–522).

Batch 8 (Dec 2026): sample s8, positions 351–400. 6 tech: Symmetry Cyber Intelligence, C. NET Technologies and Wargaming (already on the map), Liquinix and Technorion (reviewed earlier), and FXPRO FINTECH LTD, linked as a related entity of FxPro Financial Services. That last one rests on the shared, distinctive brand of a Cyprus-headquartered group rather than separate evidence, and its role in the group is unknown. No new companies were found. Marked not_tech: a 1987 video arcade, a drinks-and-games club, a biotech firm, a computer training centre, and the blockchain advisory arm of an accounting network (professional services). After 400: 31 tech, estimate ~392 (95%: 279–546). Without the FxPro entity it would be 30 tech, ~379.

Batch 9 (sample positions 401–450, Dec 2026): five tech. One was already on the map (7rings-gaming). Three companies were added: Neurosoft Cyprus (Nicosia arm of a Greek managed IT and cybersecurity group, with job posts and press), B2Broker (Limassol trading-technology provider; the entity is the registered seller of its app, linked as related) and Cyrrus Cloud (Paphos IT services, partner-directory listing). A 1980s business name of the Demstar IT group was linked as related to demstar-business-solutions; that call rests on the distinctive name and the group's own founding history. Two holdings, five not tech by name (tutoring, retail, a phone shop, market research, solar), two named after people, two that only share a name with foreign firms, and 34 with nothing found. After 450: 36 tech, estimate ~404 (95%: 295–550).

Batch 10 (sample positions 451–500, Dec 2026): seven tech. Four were already on the map (ancle-apps, vd-computerland-centre, h-s-data, made-on-earth-games). Two companies were added: Epicor Software Cyprus (named as a Cyprus affiliate on the US vendor's own affiliate list; local activity unknown, so scale is unknown) and Rabbit Games (game co-development studio whose job-board profile lists a Limassol office; its job posts name only remote and Polish locations). Theova Technologies was linked as related to the Theova software firm already on the map, on the distinctive brand and shared Limassol base alone. Three not tech by name (tutoring, printing, and one already reviewed), two named after people, one that only shares a name with a foreign firm, and 37 with nothing found. After 500: 43 tech, estimate ~435 (95%: 326–576). Without the brand-only links (FxPro, Demstar, Theova) it would be 40 tech, ~404.

Directory-match pass 2 (Dec 2026): instead of starting from tech-named registry entities, this pass started from the other side: every kariera.com.cy and ergodotisi.com employer profile listed under an IT, computing, telecom or technology industry (285 profiles), minus those already on the map or excluded (153 left). About 40 of those were spam or placeholder profiles (game titles, review spam, private individuals), about 20 already on the map under another name, and about 25 clearly not tech (shops, repair counters, printers, marine and engineering firms, brokers). Each of the remaining ~60 was web-searched. 24 were added to the map, each with its own evidence (press, a job post, a company profile or a product); one more (a Cyta subsidiary) was linked to Cyta. Seven profiles whose only support is the job-portal industry plus a tech-sounding registered name went in with confidence `low`. The rest stay off the map: no Cyprus operation found (for example Soft-FX, Wintego, Altoros) or nothing beyond the profile. Directory matches feed the map, not the estimate.

Linking pass 1 (Dec 2026): `reports/registry_suggestions.csv` (registered names that start with a company's name or website stem) was checked by hand. 105 companies were linked: `exact` where the registered name is the brand plus legal or generic words (LTD, CY, GAMES, TECHNOLOGIES), `close` where it is clearly the same business under a longer or different legal name, `related` for a group, holding or sister entity. Matches that were only struck off or being struck off were left unlinked on purpose: linking them would mark a company closed when the business may trade through an entity we haven't found. Generic-word coincidences (for example "Inside", "Spectrum", "Utopia") were rejected. Two duplicate map rows came to light and were merged (E-Soft Business Software and Datatech I.T. Solutions). Confirmed active went from 532 to 609.

Linking pass 2 (Dec 2026): the strike-off matches skipped in pass 1 were searched. Most of those entities were only at the reminder-letter stage (one mass round on 9 Feb 2026), which the pipeline classes `at_risk`, not closed, so linking them does not close the company. 13 companies were linked where the identity was clear, among them Stepico, Zorka.Agency, AD TAG and Obelisk Studio, which are all still trading. Trilt, whose CySEC licence was withdrawn in 2023, is linked and documented as stopped. Tothemoon is linked to its licensed operator, which trades under a different name (`related`). Matches whose entity is already struck off (for example 3snet, PayBoutique) stay unlinked: we found no evidence that the business itself closed, and linking would mark it closed.

Linking pass 3 (Dec 2026): a legal-name search for the 352 unmatched companies. Passes 1–2 only matched registered names that *start* with the brand. Many Cypriot companies put the owners' initials in front of the brand (G. M. POWERSOFT COMPUTER SOLUTIONS, S.S.A.A. METHODOS INFORMATION TECHNOLOGY, PPA SOFTPLUS IT SOLUTIONS), so this pass also matched the brand after a short leading token, plus brand names with generic words removed and legal names mentioned in directory text. Every candidate was checked by hand against the company's town and the distinctiveness of the name. Generic-name collisions (Intelligent Solutions, Smartsoft, Whitebox, Reform Digital with two equal candidates) were left unlinked. 71 companies gained a primary link: initial-prefixed names are `close`, not `exact`, so most of them do not raise *confirmed active*. Five brokers and one security firm were linked to licensed operators with different names (`related`); for each, the evidence item is a document where the brand itself names the operator (for example markets.com → Safecap Investments, Libertex → Indication Investments, Freedom24 → Freedom Finance Europe). Two holding-only links (Tools For Brokers → T4B Holding, AMS → its holdings entity) are noted as such. Eight duplicate rows came to light and were merged: four rows that registry review had added under the legal name of a brand already on the map (AceNetworks, CL Dataflow, S.S. Netshop, Sun Strike Gaming) and four directory duplicates (FXBO, Computer Land Centre, eSafe Solutions, Room 8 Studio). One sampled entity changed verdict: NLIS Next Level International Software (batch 8, no_evidence) is nextlevel.is, so the sample is now 44 tech of 500 (~445, 95%: 335–587). Unmatched went from 352 to 277; confirmed active from 614 to 630.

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

## Reproduce our numbers

Everything except the web-search verdicts can be recomputed from public data with no judgement involved. Python 3.10+, no dependencies.

1. **Registry layer.** `python3 pipeline/build.py --download` downloads the Registrar of Companies open data from data.gov.cy and rebuilds `data/generated/`. With the same registry files you get byte-identical output. The files are replaced over time, so check `registry_data_through` in `metrics.json` against your download. The tech keyword lists and status mapping are in `pipeline/registry.py`.
2. **Headline numbers.** Every value in `metrics.json → headline` comes with its definition. Each one is a count over `data/generated/companies.csv` or `registry_tech_named.csv` that you can redo in a spreadsheet or SQL (the SQLite file in each release has the same tables).
3. **The random sample.** `python3 pipeline/sample.py --batch s1` prints the batch in its fixed order (SHA-256 of `cytm-sample-v1:` + registration number + type code). `--check` confirms that no entity was skipped; CI runs it on every change. The order comes from the registration numbers alone, so nobody can choose which entities get sampled.
4. **The estimate.** Take the sample rows from `registry_reviews.csv` (`sample` set), count verdict `tech`, divide by the sample size, and multiply by `registry_tech_named_active`. The range is a 95% Wilson interval; `wilson()` in `pipeline/build.py` is the whole formula.
5. **The verdicts themselves.** This is the part that needs judgement. Every row in `registry_reviews.csv` and `evidence.csv` records the method, the date and, where there is one, the URL. To audit it, re-review a few sampled entities yourself (`sample.py --batch s1` gives the list) and compare. A `no_evidence` verdict means a web search on the registered name found nothing on the review date; it can only be checked by searching again. If you disagree with a verdict, open an issue or a PR changing the row, with your evidence.

What you can't reproduce: officials' names, which are used only for the `n_directors` and `nominee_board` aggregates, and only appear in the registry's own officials file. Recomputing those aggregates with `build.py` uses that file directly.
