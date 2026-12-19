# Contributing

Corrections and additions are welcome. Everything goes through pull requests (or an issue, if you'd rather not edit CSVs).

## Ground rules

1. **Evidence or it doesn't go in.** Every new company needs at least one row in `data/curated/evidence.csv`: a licence register entry, an association membership, job posts, a product page, press coverage, a GitHub organisation. "I know them" is fine as `kind=maintainer` only for maintainers.
2. **Write in your own words.** Don't paste descriptions from company sites, directories or LinkedIn. A short factual note plus a URL is ideal.
3. **No personal data.** Don't add people's names, emails or phone numbers.
4. **Edit only `data/curated/`.** Files in `data/generated/` and `reports/` are rebuilt by the pipeline.
5. **Never change an `id`.** To remove a company, delete its rows and add it to `excluded.csv` with a reason.

## Common changes

**Add a company:** append to `companies.csv` (pick a new `id`: lowercase name, hyphens), add evidence rows, and, if you know the registered entity, a row in `company_entities.csv`. You can find the registration number in the Registrar of Companies online search (efiling.drcor.mcit.gov.cy) or in `data/generated/registry_tech_named.csv`.

**Link a company to the registry:** add a `company_entities.csv` row. Use `exact` only when the legal name is clearly the brand. Use `related` with a note when it's a group entity or a different legal name confirmed by evidence (an imprint on the company's site, a licence register).

**Review registry candidates:** filter `data/generated/registry_tech_named.csv` to `keyword=strong`, `status_class=active`, empty `company_id`, `excluded_reason` and `review_verdict`. For each one you check, add a row to `registry_reviews.csv` with a verdict, even if you found nothing (`no_evidence`). If it's an operating tech company, also add it to `companies.csv` with a link and evidence. To help the estimate, review the next entities in the random-sample order and set `sample` to the current batch (see `docs/METHOD.md`).

**Fix a sector, city or status:** edit the row, set `sector_reviewed=yes` / `review=hand` as appropriate, and add an evidence row if the change needs one.

## Before opening a PR

```bash
python3 pipeline/validate.py
```

CI runs the same check. If you have the registry downloaded, `python3 pipeline/build.py` shows the effect on the numbers. You don't need to commit the generated files: the monthly refresh does that.
