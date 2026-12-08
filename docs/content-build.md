# Building the written study library

Authors review Markdown in [content/](../content/README.md), including the [shared case library](../content/cases/README.md). One batch builds the app’s derived files and a standalone HTML reading edition. The static edition opens with JavaScript disabled. Its case, provision and topic links resolve within the edition. The interactive app continues to provide bookmarks, progress, practice, audio and return-to-answer navigation through its existing hash routes.

## When to generate HTML

1. **While drafting**, edit the Markdown and review its diff. Run a local build when you want to read the updated pages. Several edits can go into one batch.
2. **Before committing a content change**, run `build` and inspect representative pages. Include changed app JSON, the previous-year index and the case bundle alongside their sources. The standalone HTML directory can be regenerated for any revision.
3. **On a pull request or push that changes the build inputs**, the written-content workflow regenerates all five papers in a temporary directory, validates references and word ceilings, checks local HTML links, and compares app products with the committed versions. Its `check` command is read-only with respect to those products. A stale result calls for a local rebuild.
4. **For a release**, use the checked revision. The existing branch deployment serves the interactive app from the repository root. To distribute the reading edition, run `build` on that revision and serve or archive the entire `build/study-html/` directory. Open `index.html` at its root. Publication stays a separate action.

Generation runs on content changes and for releases. Opening a page, being offline or reaching a time of day does not trigger a rebuild. An audio refresh is a separate editorial decision when its written answer changes.

## Commands

Use Python 3.9 or newer, Node.js with CommonJS support and the repository’s Markdown dependency. From the repository root:

```sh
python3 -m venv build/case-authoring
. build/case-authoring/bin/activate
python -m pip install -r scripts/requirements-case-law.txt
python scripts/study_content.py build
python scripts/study_content.py check
python -m http.server 8000 --directory build/study-html
```

The batch stages answer banks, subject data, the previous-year index and verified case HTML. Both editions use the same answer-block renderer for case display. The standalone edition wraps those blocks in the [reading-page template](../templates/exam/reading-page.html). It generates an HTML file for every topic, model answer, source question, problem, distinct decision and provision, plus indexes and a local copy of the stylesheet. The central case index opens one HTML page per judgment. Previous paper-specific case addresses redirect to that page and also provide an ordinary link. A validation failure during generation leaves the earlier edition available. `build` replaces the generated reading directory, so keep author edits in the source tree.

To preview the interactive app, serve the repository root instead. The [case scaffolding command](case-law/README.md#start-build-and-check-a-brief) starts a brief from its paper mapping. The case build and check commands call this same batch.
