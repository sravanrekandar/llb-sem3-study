# Sem3 Study — quick revision library

A mobile-first, dark-mode static study app for Andhra University, 3-year LL.B., Semester III. It uses standard HTML, CSS, JavaScript and JSON, with no package manager, framework, backend, account, external font or CDN. The site is designed for GitHub Pages, including project sites served from a repository subpath.

## Quick start

1. Extract the ZIP. Open the extracted `sem3-study` directory.
2. Create a GitHub repository (for example, `sem3-study`). Upload the **contents** of this directory into the repository root, not the ZIP itself. Keep `index.html`, `assets/`, `data/`, and `.nojekyll` at that root.
3. In GitHub, go to **Settings → Pages → Build and deployment**. Choose **Deploy from a branch**, branch `main`, folder `/ (root)`, and Save.
4. Open the published site URL shown in Settings → Pages. Bookmark it on your phone or add it to your home screen using your browser. The site uses hash URLs, so refreshing a detail page or bookmarking one works without a special rewrite rule.

For an existing repository, use a `docs/` folder instead if preferred; copy all site files there and select `/docs` as the Pages publishing folder. All asset and data URLs are relative. No code changes are required for a repository subpath.

### Local preview

Run from the extracted directory:

```sh
python -m http.server 8000
```

Then visit `http://localhost:8000/`. Do not rely on double-clicking `index.html`: browsers usually block fetching local JSON through `file://`. A connection is required to load the published site; there is no offline service worker in this version.

## What is included

- All five Semester III papers are populated and available from the home screen and menus. This release preserves Administrative Law record IDs and the original browser progress storage format.
- Across the five papers: 194 topics, 330 subject-specific case records, 230 provision entries and 50 Part C problem patterns. A case used across multiple subjects can appear in each relevant subject. Within a subject, shared cases are stored once and cross-linked.

| Subject | Topics | Cases | Provisions | Problems |
|---|---:|---:|---:|---:|
| Property | 39 | 39 | 54 | 9 |
| Labour | 29 | 38 | 48 | 9 |
| Company | 35 | 44 | 55 | 10 |
| Administrative | 54 | 142 | 46 | 12 |
| Interpretation | 37 | 67 | 27 | 10 |
- Priority groups: Must prepare, Important, Backup. Starred cases are the recommended first-round recall set.
- Every topic links to case records, relevant provisions, related problems and topic-specific practice. Cases show facts, statutory foundation, judgment, ratio, exam relevance, related topics and provisions. Provision pages link to related topics and cases. The links between provisions and cases are contextual revision links, not claims that every provision was interpreted in every judgment.
- Global search searches topic titles, case names, years, facts, ratios, statutes, sections, provisions and problem text. Type and press Enter or tap the search button. Case and statutory indexes also have live filters.
- Mobile menu, breadcrumbs, previous/next topic links, browser back/forward, shareable deep links and a resume-study link.
- Mark a topic studied/un-studied; save/unsave a case. Flashcards and fill-in-the-blank prompts are available globally, per subject, per topic and for saved cases. Flashcards ask for a ratio or provision summary; blanks ask for the case name or provision number. Reveal answers and self-rate; the app intentionally does not auto-grade fuzzy legal names. Shuffle, missed-only and all-card controls support recall.
- Local study progress and a JSON export/import backup. No data is sent to a backend. Opening external judgment/bare-act searches uses the selected external site and its normal privacy rules.

## File layout

```text
sem3-study/
  index.html                     Shared HTML shell
  .nojekyll                      Disable Jekyll processing on Pages
  assets/
    style.css                    Responsive dark-mode styles
    app.js                       Generic router, views, search, progress, practice
  data/
    catalog.json                 Subject menu, priority labels, exam pattern, guide
    subjects/
      administrative.json        Administrative Law content
      property.json              Property Law content
      labour.json                Labour Law content
      company.json               Company Law content
      interpretation.json        Interpretation content
  scripts/
    build_data.py                Optional initial Administrative Law data generator
    expand_subjects.py           Optional generator for the other four subjects
    validate_data.py             Data integrity validator
  README.md                      This guide
```

`data/subjects/*.json` is the runtime source of truth. `build_data.py` is provided for the initial dataset only; running it again overwrites `administrative.json` with the original seed, so **do not run it after manually editing that JSON** unless you intend to reset the seed. `expand_subjects.py` similarly overwrites the other four subject JSON files. Back up custom edits before running either generator. GitHub Pages serves the app directly; no Python script runs in the browser or is required for deployment.

## Add or revise content without touching HTML or JavaScript

Edit a subject's JSON file with a text editor. Keep valid JSON (double quotes, no trailing commas). The subject ID must match `catalog.json`. Change `status` from `placeholder` to `ready` once there is study material. The same generic screens handle every paper. The topic arrays determine study ordering inside each priority group.

### Subject schema

```json
{
  "id": "property",
  "status": "ready",
  "note": "Source and verification notes",
  "topics": [],
  "cases": [],
  "sections": [],
  "problems": []
}
```

### Topic record

```json
{
  "id": "sample-topic",
  "title": "Sample topic",
  "priority": "must",
  "summary": "A short exam-oriented explanation.",
  "sections": ["sample-section"],
  "coreCases": ["sample-case"],
  "additionalCases": [],
  "parts": ["A", "B", "C"]
}
```

### Case record

```json
{
  "id": "sample-case",
  "title": "Case name v. Respondent",
  "year": 2020,
  "court": "Court name",
  "facts": "Brief verified facts.",
  "foundation": "Act, section or constitutional article actually relevant to the case.",
  "judgment": "Result of the decision.",
  "ratio": "One sentence explaining the legal principle.",
  "relevance": "Where to use it in an answer.",
  "otherDescription": "Limits, later treatment or other helpful notes.",
  "foundationSections": ["sample-section"],
  "relatedSections": ["sample-section"],
  "verification": "State whether full judgment was checked.",
  "sourceQuery": "Exact case name year judgment"
}
```

### Provision record

```json
{
  "id": "sample-section",
  "act": "Name of Act",
  "section": "Section 1",
  "title": "Provision title",
  "summary": "Accurate paraphrase of the rule and its relevance.",
  "sourceQuery": "Act name Section 1 bare act"
}
```

### Problem record

```json
{
  "id": "sample-problem",
  "title": "Short problem title",
  "facts": "Hypothetical examination facts.",
  "topic": "sample-topic",
  "section": "sample-section",
  "case": "sample-case",
  "analysis": "Apply the rule to the facts and conclude, noting any ambiguity."
}
```

These examples are dummy schema examples, not legal authorities. IDs must be stable, unique within their record type and subject, and consist of lowercase ASCII letters, numbers and hyphens. IDs are used in bookmarks and local-storage progress; changing them will orphan old bookmarks/progress. Add one case once to the `cases` array and reference its ID from several topics. Related topic lists are generated automatically. Use `foundationSections` for directly applicable indexed provisions and `relatedSections` for clickable revision cross-links in the case detail. Keep `coreCases` and `additionalCases` disjoint. A conceptual topic can have an empty `sections` array, and a statute-only topic can have empty case arrays.

The catalog controls the home page, menus, priority groups and study guide. To add another subject, register a new unique `id`, `number`, `title`, `description` and relative `file` path, then create its data file. Use one of the priority IDs defined in the catalog. The practice generator creates cards from the case and provision arrays; no duplicate flashcard content is needed. Every case is included in global and subject practice; topic practice includes its core/additional cases and indexed provisions. There are no cross-subject record IDs; search works across all subjects.

## Validation and update workflow

1. Add or edit JSON records.
2. From the site root run `python scripts/validate_data.py` (optional but recommended before committing). It checks duplicate IDs and broken references.
3. Preview through `python -m http.server 8000`. Check topic → case → provision → topic, global search, mark studied, and practice.
4. Commit and push the files to the published GitHub branch. Refresh the site after Pages rebuilds.

## Navigation URL format

- Home: `#/`
- Subject: `#/subject/administrative`
- Topic: `#/subject/administrative/topic/natural`
- Case: `#/subject/administrative/case/kraipak/natural` (optional trailing topic ID retains breadcrumb context)
- Provision: `#/subject/administrative/section/art14/natural`
- Global case/section indexes: `#/cases`, `#/sections`
- Topic practice: `#/practice/administrative/natural`
- Subject problem index: `#/subject/administrative/problems`
- Search: `#/search/natural%20justice`

## Progress and privacy

Progress is stored in `localStorage` under the key `sem3-study:v1`. It is tied to the browser profile and site origin (scheme, host and port); clearing browser data, using private browsing, changing devices or switching from local preview to GitHub Pages may lose or separate progress. A single origin may host multiple repository paths, which share local storage; change the `KEY` constant in `assets/app.js` if separate installations on the same origin should have separate progress. No authentication, cloud sync or analytics are included. A GitHub Pages public deployment makes the content public; do not add private records, classmate details or copyrighted study PDFs without permission.

Use Study guide → Export progress JSON to download a backup. Import progress replaces current saved state after validating known IDs. Reset progress requires confirmation. If storage is blocked, the app shows a warning and progress lasts only until the session is reloaded.

## Academic source and limitations

Primary topic coverage: Andhra University LL.B. curriculum effective 2024–25, Property Law p. 46, Labour Law pp. 48–50, Company Law pp. 52–53, Administrative Law pp. 55–57, Interpretation pp. 59–60; Arigi Veeru Naidu College of Law Semester III assignments pp. 1–5; mid-semester papers pp. 1–10. Problem patterns include adapted internal-paper questions and additional illustrative practice scenarios. The case summaries supplement the syllabus and the earlier topic-wise case bank; their facts, holdings and years are concise study paraphrases, not full judgment quotations. They have **not all been independently verified against full judgments**. Reported years may differ from judgment dates. The app includes judgment-search links and India Code links to help you verify. Priority rankings reflect scoring potential and internal assessments, not a statistical prediction of final-paper questions. The syllabus includes some historical statutes and bodies, including the ESI Act framework; check current legislation, amendments and transition provisions before treating them as current law. No official university endorsement is implied.

For exam use, memorise the ratio first, then facts, legal foundation and relevance. In a problem use the most relevant authority and apply it directly to the facts. In an essay, choose two to four pertinent cases rather than reproducing a list of all related authorities.

## Updating an existing GitHub Pages deployment

Replace the existing four subject JSON files and `data/catalog.json` with the new versions; optionally replace the README and add `scripts/expand_subjects.py`. Or copy the entire updated folder. The Administrative Law JSON and existing app code remain unchanged. Keep the same site origin and browser to retain local progress; export a progress backup before updating.

## Legal transition notes

- Labour: the legacy syllabus statutes (Trade Unions Act 1926, Industrial Employment (Standing Orders) Act 1946, Industrial Disputes Act 1947) are labelled historical. Industrial Relations Code 2020 took effect 21 November 2025; Gazette S.O. 465(E), 2 February 2026, specifies repeal from that date, subject to savings/transition. See https://egazette.gov.in/WriteReadData/2026/269764.pdf and https://indiacode.gov.in/server/api/core/bitstreams/3445e64d-acb1-432d-9684-028ab37cb788/content . Historical cases illustrate principles; do not automatically carry over statutory tests to the Code.
- Company: old winding-up modes and statement in lieu of prospectus belong to historical syllabus terminology. Current Companies Act winding up by Tribunal is distinguished from IBC insolvency/liquidation and voluntary liquidation (IBC s59). See https://www.indiacode.nic.in/bitstream/123456789/2114/5/A2013-18.pdf .
- Interpretation: the general rules are primarily judge-made; linked statutory provisions are study context and not necessarily the provisions construed by each judgment.
- This is a revision bank, not exhaustive verified legal research. Some minor topics are statute-focused and have no case, rather than attaching irrelevant authority.
