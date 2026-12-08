# Working on Sem3 Study

This repository serves the Andhra University Semester III LL.B. study guide as a static site. Run commands from the repository root. For a local preview, run `python3 -m http.server 8000` and open `http://localhost:8000/`.

## Navigation and study content

- `index.html` loads the shared shell. The home view and hash router live in `assets/app.js`. Edit `data/catalog.json` for paper names, menus and file paths. Use relative asset paths so the site works under a GitHub Pages project path and in the Android app.
- Written prose lives in `content/`. Keep one case brief and its exam card in `content/cases/<shared-id>.md`. Reuse it through each paper’s `cases.md` and preserve the local route IDs. The app reads `data/subjects/`, `data/answers/` and the generated case bundle. Preserve record IDs and hash routes when revising an existing entry. Bookmarks, study progress and audio manifests refer to those IDs.
- For new or expanded case briefs, use the [write-case-brief skill](.agents/skills/write-case-brief/SKILL.md) and [case law page standard](docs/case-law/README.md). Edit the Markdown, then run `python3 scripts/case_briefs.py build` and `python3 scripts/case_briefs.py check` in the case-authoring environment.
- For exam answers, use the [write-exam-answer skill](.agents/skills/write-exam-answer/SKILL.md) and [content standard](content/README.md). Edit the paper’s Markdown in `content/`. Use the [written-content batch](docs/content-build.md) to build the static reading edition and check generated app data. The older `build_data.py` and `expand_subjects.py` scripts overwrite subject data with seed content.

- Previous-year answer text lives in `content/<paper>/past-papers.md`. Keep its page/question references in `scripts/past_papers/<paper>.refs` and `coverage.txt` in printed question order. Rebuilding the answer bank also regenerates the priority list and complete paper index in `PREVIOUS_YEAR_QUESTIONS.md`.

## Audio

- Use the question’s current written answer as the basis for the student–tutor dialogue. Keep the facts, authorities, application and conclusion. Split longer recordings at a change of topic. Encode at the original pace and let the player control speed.
- `assets/audio.js` renders the library and players. Each paper’s `fullAudioFile` in the catalog points to its transcript and part metadata. The MP3s live under `assets/audio/<paper>/full/`. Administrative Law also has short discussions and a separate expanded Natural Justice essay.
- After changing a written answer, build the narration plan with `scripts/build_full_audio.py`. For Google Vids synthesis, use `scripts/vids_queue.py` and reuse the account’s queue ledger so pacing, retries and verified scenes carry across runs. Package the resulting audio, transcripts and script ZIPs together with `scripts/pack_full_audio.py`. Keep per-turn voice credits and media revisions accurate for downloads and offline playback. [Narration workflow and queue commands](README.md#reuse-the-narration-in-google-vids)

## Checks

- For study data, run `python3 scripts/validate_data.py` and `python3 scripts/validate_answers.py`.
- For recordings, run `python3 scripts/validate_full_audio.py --paper administrative`, substituting the affected paper ID. Omit `--paper` to check all five. The validator uses FFmpeg to decode the MP3s. For queue changes, run `python3 scripts/test_vids_queue.py`.
- For navigation or playback changes, follow **Home → Listen to full answers → paper → question** in a browser. Check the transcript, speed control, MP3 download and transition between parts when applicable. Open the Natural Justice essay for an example with both compact and expanded players.
