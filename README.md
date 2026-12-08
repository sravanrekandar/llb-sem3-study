# Sem3 Study v3.0 — quick revision and exam answer library

A mobile-first, dark-mode static study app for Andhra University, 3-year LL.B., Semester III. It uses standard HTML, CSS, JavaScript and JSON, with no package manager, framework, backend, account, external font or CDN. The site is designed for GitHub Pages, including project sites served from a repository subpath.

**Study:** [Listen to the full model answers](#listen-to-the-full-model-answers) · [Listen offline](#listen-offline-on-your-phone) · [Browse the answer bank](#version-3-exam-answer-bank) · [Previous-year priority list and paper index](PREVIOUS_YEAR_QUESTIONS.md)

**Run and maintain:** [Local preview](#local-preview) · [Android build](#build-the-offline-android-app) · [Google Vids pacing](#control-generation-pace) · [Contributor instructions](AGENTS.md)

## Author and build written content

Use the [exam content standard](content/README.md) for source ownership, Part A/B/C answers and in-question case law. Review the Markdown, then run the [written-content batch](docs/content-build.md) for a standalone HTML reading edition and the app’s generated data. For a full judgment page, use the [case brief workflow](docs/case-law/README.md).

## Build the offline Android app

From the project folder, run:

```sh
python3 scripts/build_apk.py
```

The signed installer is `build/android/Sem3-Study.apk`. Transfer it to an Android 8.0 or newer phone with an up-to-date Android System WebView, open it in Files and allow that app to install it if Android asks. Open **Sem3 Study → Question audio** to play the bundled recordings. The written library and audio work on the first launch in airplane mode.

Run the same command after generating more audio, then open the new APK on the phone and choose **Update**. Each build reads the current audio manifests, includes each referenced MP3 once, and prints the number of recordings per paper. Papers awaiting audio still appear in the written library. A missing file referenced by a published manifest stops the build and leaves the previous APK in place. The build does not start audio generation.

The build requires Python 3.9+, JDK 17, Android SDK Platform 35, and Android SDK Build Tools 35.0.0 on macOS or Linux. For an Android Studio installation, install the platform and build tools in SDK Manager, set `ANDROID_HOME` to the SDK directory and set `JAVA_HOME` to the JDK. The builder also recognizes the toolchain under `~/.local/share/sem3-android/` on the development Mac.

Keep a private backup of `~/.local/share/sem3-android/signing/sem3-study.p12`. Personal builds use this key and the same app ID so Android can install updates over the existing app and preserve study progress. The APK and the website keep separate progress. Use **Study guide → Export progress JSON** in one and **Import progress** in the other to transfer it.

## Listen to the full model answers

From Home, choose **Listen to full answers**, or open **Question audio** in the menu. Choose a paper, then select previous-year additions, internal questions, short answers, essays or problems. All 725 question entries across the five papers have a recording of the full current written answer and a transcript. Fourteen longer answers run across two parts, giving 739 playable parts. The next part starts automatically. Playback starts at 1× and remembers your choice from 0.75× to 2×.

The student asks the exam question and prompts for provisions, cases or application. The tutor works through the printed model answer in order. For a problem, the recording includes the full fact pattern and the application to those facts. Administrative Law also offers a separate short discussion for each of its original 156 questions.

The Principles of Natural Justice topic essay also has a 524-word expanded model answer recorded in two parts by Fola and Holt in Google Vids. Together they run 3 minutes 54 seconds at 1×. Open the expanded player for its written answer, sources, transcript and voiceover scripts. The compact answer is on the same page for comparison.

The 131 previous-year recordings run for 2 hours 10 minutes in total. Heart and George voice 472 student and tutor turns with local Kokoro. The 92 problems reuse Fola’s recorded Google Vids follow-up asking how the law applies. In the original collection, Property Law uses Google Vids voices throughout and the other papers include Kokoro for scenes that Vids could not generate. The paper manifests record these scene numbers in `localTurns` for each affected part. Both sets of voices speak at their original pace.

Google describes NotebookLM Audio Overviews as two hosts discussing the supplied sources and making connections. These scripts adapt that idea to an exam rehearsal. The student brings up a concrete difficulty, the tutor works it through, and a follow-up changes a fact or tests the limit. Short answers rehearse a distinction, essays develop an argument, and problems connect the facts to the rule and remedy. The written answer on the same page supplies the fuller case and provision references. [Google’s Audio Overview introduction](https://blog.google/innovation-and-ai/products/notebooklm-audio-overviews/)

To try the same question in NotebookLM, supply its prompt, model answer and linked case extracts. Choose a two-host Audio Overview and customise the focus with the instruction below. The short Administrative Law discussions use authored dialogue and Google Vids voices. [Google’s Audio Overview customisation guide](https://blog.google/innovation-and-ai/products/notebooklm-update-october-2024/)

> Rehearse this one Andhra University exam question with a student and a tutor. Open with the student's difficulty about a specific fact. Let the tutor use one rule or authority from the supplied material to work through it. Have the student change one fact or ask the obvious follow-up. Pause briefly and finish with the conclusion the student could write. Aim for about forty seconds, use short turns, and begin directly with the question.

### Listen offline on your phone

1. On Wi-Fi, open the published HTTPS site in the browser you use for study. Go to **Question audio**, choose a paper and tap **Save paper offline**. Keep the tab open until it says **Ready offline**. You can pause or resume a download. Completed recordings stay on the device.
2. If you already have MP3s from that paper in Downloads or Files, tap **Choose MP3s** instead. Select the files with their original filenames. The site copies matching recordings into its browser storage and shows how many are saved.
3. Bookmark the study site. Switch on airplane mode, reopen the bookmark in the same browser, open a saved question and press Play. The question player uses the saved copy automatically. Repeat setup for each paper you want to hear offline.

**Remove saved audio** frees space for that paper. Clearing the site's browser data also clears offline recordings and study progress. Use a regular browser tab for exam preparation.

### Reuse the narration in Google Vids

Each paper’s audio library links to a full-answer script ZIP. Open the question’s folder and follow the numbered parts. Each part contains a Google Vids script with one scene per turn and a corresponding SSML file for each scene. Select Fola for student turns and Holt for tutor turns. The student scenes include the workshop’s `[natural pace]` cue. Completed MP3s and transcripts are under `assets/audio/<paper>/full/` and `data/audio/<paper>-full.json`. [Google Vids voiceover controls](https://support.google.com/docs/answer/15070345?hl=en)

To rebuild the narration plan after editing the written bank, run `python3 scripts/build_full_audio.py plan.json`. Use the Google Vids workshop to generate the corresponding scenes. With the exported scene WAVs in a directory, `python3 scripts/pack_full_audio.py plan.json SCENES` joins each part, records its duration and builds the five script ZIPs. The packer’s help describes the WAV format and naming. Add `--scripts-only` to export scripts independently of audio generation.

#### Control generation pace

The queue groups turns by voice and records each submitted batch and verified scene in a local SQLite ledger. Use the same work directory for every run against the same Google account. Start with a dry run to see the number, voice and size of the proposed batches.

```sh
python3 scripts/vids_queue.py plan.json --dry-run
python3 scripts/vids_queue.py plan.json --output ./voices --max-scenes 3 --max-words 260 --interval-seconds 60 --max-requests-per-hour 24
python3 scripts/vids_queue.py --status
```

The defaults use one signed-in browser at a time. `--once` runs one batch, and `--max-requests 5` limits an invocation to five. To slow an active queue without opening Chrome, run `python3 scripts/vids_queue.py --set-rate --interval-seconds 90 --max-requests-per-hour 12` in the same work directory. A partial rejection starts a 120-second cooldown, and a full rejection starts at 240 seconds. Repeated rejections increase the wait. By default, a scene gets at most two submitted attempts. Rerunning the same command resumes its ledger and checks an outstanding project before sending another request. These settings control the local queue. Google can still reject a request.

The queue uses the Chrome profile authenticated for the Google Vids workshop, its installed Playwright dependencies, Python, Node, FFmpeg and FFprobe. Set `--workshop` and `--profile` when those locations differ from the defaults. `--work-dir` controls where the ledger and private project receipts are kept. To generate only the longer Natural Justice essay, use `data/audio/administrative-natural-expanded.json` as the plan. Pass the same manifest and the resulting WAV directory to `scripts/pack_full_audio.py` to refresh its two MP3s, playback metadata and script pack.

For previous-year additions, `scripts/render_kokoro_scenes.py --help` describes how to synthesize missing turns with the local model and voice file. Run `python3 scripts/pack_full_audio.py plan.json SCENES --append` to package them alongside the existing recordings.

The short Administrative Law discussions have their own script download. Their source is `data/audio/administrative.json`. Run `python3 scripts/build_audio_scripts.py` to rebuild that ZIP.

## Version 3: exam answer bank

Every existing topic has an authored compact Part A short answer and Part B essay draft, not just a case list. Start from a subject's topic card, tap **Part A · Short**, **Part B · Essay** or **Part C · Problems**. The topic overview links to relevant exam questions. Open **Home → Previous-year additions** for a priority-ordered list from the 30 model papers. Each entry names the year, admitted batch, PDF page, question number and printed marks. Search by subject or topic and filter by priority or part. The answer bank also has tabs for internal questions, topic short answers, essays and problems.

The previous-year answers use the law and facts specified in the question. For example, the union-law reform essay explains the transition to the Industrial Relations Code, and the RTI problem on employee records distinguishes the 2023 examination rule from the later personal-information amendment. [Labour Ministry commencement notice](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2194018&lang=1&reg=3) · [Digital Personal Data Protection Act commencement notification](https://www.meity.gov.in/static/uploads/2025/11/c56ceae6c383460ca69577428d36828b.pdf)

- 194 topic-based short-answer drafts and 194 essay drafts (388 total).
- 130 internal-question entries: 90 short and 40 essay prompts from both assignments and both mid-semester papers, lightly edited for readability; several repeat a topic and several combine topics.
- 131 previous-year additions cover 161 appearances across the papers. These include 24 short answers, 15 essays and 92 worked problems. The remaining 340 appearances link to existing answers in the [complete paper index](PREVIOUS_YEAR_QUESTIONS.md#find-an-answer-by-paper-and-question-number).
- 168 worked IRAC problems in total, including the 92 previous-year additions, 20 mid-semester problems and 56 supplementary practice questions.
- 185 topics link to at least one direct or related problem. Nine mainly conceptual or institutional topics currently have no indexed related hypothetical; the screen explicitly says so and links to the subject problem index. Direct and related problem links are distinguished rather than implying every question tests the same doctrine.
- In an answer, tap any indexed case or provision to open its detail and use **Return to the answer you were reading**. Related case/provision pages link to A/B/C topic answers. Use breadcrumbs and browser back/forward. A copy button copies the rendered answer, and a topic-level studied toggle retains the same progress key as earlier releases. Resume study also opens the last answer or problem viewed.
- Part A drafts are within the 250-word maximum and Part B drafts within 530 words, using approximate word counts. These are intentionally compact revision drafts, not padded four-page essays. Part C answers use facts, issue, law, applicable cases where available, specific application and conclusion. Expand concise model drafts in handwriting where an examiner requires more detail. Historical statutory treatments remain distinguished in the subject notes. The answer text is supplementary study material, not an official university answer key; individual judgments and every statutory proposition have not been independently full-text verified.

### Upgrading an existing v2 deployment

Back up progress via **Study guide → Export progress JSON**. Extract the v3 ZIP and replace the repository's site files with the contents of `sem3-study/`, including `index.html`, `sw.js`, `.nojekyll` and the complete `assets/` and `data/` directories. Commit and allow GitHub Pages to deploy. Keep the existing published origin and browser profile. Topic, case and statutory identifiers and the `sem3-study:v1` localStorage key are unchanged; only new supplementary problem IDs have been added. Do not clear browser data. If you deploy to a different origin, use the exported progress JSON to restore study status.

## Quick start

1. Extract the ZIP. Open the extracted `sem3-study` directory.
2. Create a GitHub repository (for example, `sem3-study`). Upload the **contents** of this directory into the repository root, not the ZIP itself. Keep `index.html`, `sw.js`, `assets/`, `data/`, and `.nojekyll` at that root.
3. In GitHub, go to **Settings → Pages → Build and deployment**. Choose **Deploy from a branch**, branch `main`, folder `/ (root)`, and Save.
4. Open the published site URL shown in Settings → Pages. Bookmark it on your phone or add it to your home screen using your browser. The site uses hash URLs, so refreshing a detail page or bookmarking one works without a special rewrite rule.

For an existing repository, use a `docs/` folder instead if preferred; copy all site files there and select `/docs` as the Pages publishing folder. All asset and data URLs are relative. No code changes are required for a repository subpath.

### Local preview

Run from the extracted directory:

```sh
python -m http.server 8000
```

Then visit `http://localhost:8000/`. Do not rely on double-clicking `index.html`: browsers usually block fetching local JSON through `file://`. Offline setup works on localhost or the published HTTPS site. Open the site online once to prepare your paper.

## What is included

- All five Semester III papers are populated and available from the home screen and menus. This release preserves Administrative Law record IDs and the original browser progress storage format.
- Across the five papers: 194 topics, 322 distinct decisions linked from 330 paper entries, 230 provision entries and 76 worked Part C problems. The [case library](content/cases/README.md) stores one brief per decision. The global index lists each judgment once, and each paper links to it with its own syllabus context.

| Subject | Topics | Cases | Provisions | Problems | Questions with full audio |
|---|---:|---:|---:|---:|---:|
| Property | 39 | 39 | 54 | 15 | 119 |
| Labour | 29 | 38 | 48 | 9 | 93 |
| Company | 35 | 44 | 55 | 17 | 113 |
| Administrative | 54 | 142 | 46 | 22 | 156 |
| Interpretation | 37 | 67 | 27 | 13 | 113 |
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
  sw.js                          Offline study files and audio playback
  AGENTS.md                      Instructions for working in this repository
  .nojekyll                      Disable Jekyll processing on Pages
  assets/
    style.css                    Responsive dark-mode styles
    app.js                       Generic router, views, search, progress, practice
    answers.js                   Answer pages, question index and return links
    audio.js                     Audio index, transcripts, speed and playlists
    offline.js                   Browser storage for downloaded papers
    audio/                       MP3s organized by paper
  data/
    catalog.json                 Subject menu, priority labels, exam pattern, guide
    subjects/
      administrative.json        Administrative Law content
      property.json              Property Law content
      labour.json                Labour Law content
      company.json               Company Law content
      interpretation.json        Interpretation content
  data/answers/                  One answer-bank JSON per subject
  data/audio/                    Audio manifests, transcripts and script ZIPs
  content/                       Per-paper exam prose and focused answers in Markdown
  docs/case-law/                 Authored master briefs
  scripts/
    study_content.py             Build/check derived data and standalone reading HTML
    question_aliases.txt         Internal questions and topic mappings
    build_answers.py             Regenerate answer banks and append new problems
    validate_answers.py          Answer coverage and reference/word-budget validation
    build_data.py                Optional initial Administrative Law data generator
    expand_subjects.py           Optional generator for the other four subjects
    validate_data.py             Data integrity validator
  README.md                      This guide
```

`data/subjects/*.json` combines the structured index with prose compiled from Markdown. Edit the Markdown for prose and the index for relationships. `build_data.py` is provided for the initial dataset only; running it again overwrites `administrative.json` with the original seed, so **do not run it after manually editing that JSON** unless you intend to reset the seed. `expand_subjects.py` similarly overwrites the other four subject JSON files. Back up custom edits before running either generator. GitHub Pages serves the app directly; no Python script runs in the browser or is required for deployment.

## Answer data schema and maintenance

Each catalog subject has `answersFile`, such as `data/answers/property.json`. A subject answer-bank file contains:

```json
{
  "schemaVersion": 1,
  "subject": "property",
  "topicAnswers": {
    "election": {
      "A": {
        "part": "A",
        "prompt": "Write a short note on Doctrine of election.",
        "topicIds": ["election"],
        "source": "Generated revision question",
        "kind": "compact model answer",
        "wordCount": 175,
        "blocks": [
          {"heading": "Meaning and essentials", "text": "Answer prose goes here."},
          {"heading": "Statutory foundation", "sections": ["s35"]},
          {"heading": "Case laws", "cases": ["codrington"], "detail": false}
        ]
      },
      "B": {"part": "B", "prompt": "Explain Doctrine of election.", "topicIds": ["election"], "source": "Generated revision question", "kind": "compact model answer", "wordCount": 300, "blocks": [{"heading": "Introduction", "text": "Essay prose goes here."}]}
    }
  },
  "questions": [],
  "problemAnswers": {},
  "relatedProblems": {"election": {"direct": ["elect"], "related": ["accepted-gift"]}}
}
```

The example is abbreviated; real records are complete. `blocks` are ordered reading sections. `text` is plain prose, `sections` references provision IDs, `cases` references case IDs and `detail` determines whether facts and judgment are displayed in addition to ratio. `questions` contains the same answer fields plus a stable `id` and primary `topic`; `problemAnswers` uses the problem ID as key. `relatedProblems` holds explicit direct and related IDs. Problem `case` may be null for purely statutory scenarios; do not invent an authority. Add both A/B entries when adding a topic; maintain all reference IDs. Edit the [Markdown sources](content/README.md) and regenerate with `python scripts/study_content.py build`. For new topic answers, add the topic to the subject data and its matching notes to `content/<paper>/topics.md`. The legacy seed generators reset the original subject datasets.

Validate changes locally:

```sh
python scripts/validate_data.py
python scripts/validate_answers.py
node --check assets/app.js
node --check assets/answers.js
```

The application has no runtime build requirement. The validators check record coverage, case/section/topic references, duplicate identifiers and approximate A/B length ceilings. They do not certify the legal accuracy of the content.

## Add or revise content without touching HTML or JavaScript

Edit prose in the [Markdown sources](content/README.md). For IDs, priorities and reference relationships, edit the subject JSON. Keep valid JSON (double quotes, no trailing commas). The subject ID must match `catalog.json`. Change `status` from `placeholder` to `ready` once there is study material. The same generic screens handle every paper. The topic arrays determine study ordering inside each priority group.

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

The [case-writing workflow](docs/case-law/README.md#start-build-and-check-a-brief) includes the repository skill, reusable Markdown and HTML templates, and commands to start, build and validate a case page. The [worked Kraipak brief](content/cases/a-k-kraipak-v-union-of-india.md) shows how to explain a judgment, its significance and its application in plain English. The JSON below describes the runtime format. Author the judgment and compact exam card together in [the shared case library](content/cases/README.md). Each paper’s `cases.md` maps its existing local IDs to those shared files.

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
- Previous-year additions in priority order: `#/answers/past`
- Question audio for all five papers: `#/audio`
- Administrative Law essay recordings: `#/subject/administrative/audio/B`
- Compact and expanded Natural Justice essay: `#/subject/administrative/answer/natural/B`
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

Publish `index.html`, `sw.js`, `.nojekyll`, `assets/` and `data/` together so that each paper’s audio manifest points to the matching MP3s and script ZIP. Export a progress backup before updating. Keep the same site origin and browser profile to retain local progress.

## Legal transition notes

- Labour: the legacy syllabus statutes (Trade Unions Act 1926, Industrial Employment (Standing Orders) Act 1946, Industrial Disputes Act 1947) are labelled historical. Industrial Relations Code 2020 took effect 21 November 2025; Gazette S.O. 465(E), 2 February 2026, specifies repeal from that date, subject to savings/transition. See https://egazette.gov.in/WriteReadData/2026/269764.pdf and https://indiacode.gov.in/server/api/core/bitstreams/3445e64d-acb1-432d-9684-028ab37cb788/content . Historical cases illustrate principles; do not automatically carry over statutory tests to the Code.
- Company: old winding-up modes and statement in lieu of prospectus belong to historical syllabus terminology. Current Companies Act winding up by Tribunal is distinguished from IBC insolvency/liquidation and voluntary liquidation (IBC s59). See https://www.indiacode.nic.in/bitstream/123456789/2114/5/A2013-18.pdf .
- Interpretation: the general rules are primarily judge-made; linked statutory provisions are study context and not necessarily the provisions construed by each judgment.
- This is a revision bank, not exhaustive verified legal research. Some minor topics are statute-focused and have no case, rather than attaching irrelevant authority.


## v3 validation record

- Data integrity and all answer references passed; all 194 topics have both answer types, all 130 internal question entries and all 76 problem records have answer content. Approximate A and B word counts satisfy the maximum budgets.
- JavaScript syntax checks passed. A 390px Chromium test verified answer navigation, explicit return-to-answer links from cases and sections, filtering, global search, both topic and worked problem views, all five subject indexes, flashcard interactions, and serialization of the original local-storage progress key using mocked fetch and local storage. Screens were inspected at mobile width.
- Actual HTTP navigation was blocked in the test environment (ERR_BLOCKED_BY_ADMINISTRATOR), even with intercepted routing. Therefore a real published GitHub Pages load and persistence across a real browser reload were not tested. Deployment should be smoke-tested on your actual device.
