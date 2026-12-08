# Case law page standard

Write for a student meeting the case for the first time. By the end, they should be able to explain which fact mattered, how the court reasoned from it, what changed, and whether the decision helps with a different dispute. Use this standard for new briefs and when expanding an existing case. The [worked Markdown brief on A.K. Kraipak](../../content/cases/a-k-kraipak-v-union-of-india.md) shows a completed brief.

## Briefs to read by paper

- **Administrative Law.** Compare a person’s right to answer the evidence in [Dr Binapani Dei](../../content/cases/state-of-orissa-v-dr-miss-binapani-dei.md) with the right to an impartial selection in [A.K. Kraipak](../../content/cases/a-k-kraipak-v-union-of-india.md).
- **Property Law.** [Ananda Behera](../../content/cases/ananda-behera-v-state-of-orissa.md) explains why paying for fishing rights differs from buying a catch of fish.
- **Company Law.** [Bacha F. Guzdar](../../content/cases/bacha-f-guzdar-v-cit.md) traces a dividend from a tea plantation to a shareholder.
- **Labour and Industrial Law.** [Sanjit Roy](../../content/cases/sanjit-roy-v-state-of-rajasthan.md) explains why drought-relief workers could claim the full daily minimum wage.
- **Interpretation of Statutes.** [Tirath Singh](../../content/cases/tirath-singh-v-bachittar-singh.md) shows how reading a whole proviso resolves a dispute about who must receive notice.

## Start, build and check a brief

Use the [repository writing skill](../../.agents/skills/write-case-brief/SKILL.md) for the end-to-end workflow. The [Markdown template](../../templates/case-law/brief.md) supplies the prompts. The [HTML section template](../../templates/case-law/section.html) gives every section its place in the shared page.

From the repository root, set up the authoring environment once. Readers only need their browser.

```sh
python3 -m venv build/case-authoring
. build/case-authoring/bin/activate
python -m pip install -r scripts/requirements-case-law.txt
```

Each decision has one Markdown file under [content/cases/](../../content/cases/README.md). The filename is its permanent, readable ID. Use the parties’ names, such as `a-k-kraipak-v-union-of-india`. Add the decision year or issue when the same parties litigated more than once. Check the parties, court, decision date and dispute before merging similar names.

Each paper’s `cases.md` maps its existing local ID to the shared **Case ID** and describes why that paper uses the authority. Use the optional **Other notes** field for a qualification specific to that entry. A second paper can point to the same file. The build derives paper tags from these mappings and topic tags from the paper’s core and additional case lists. The semester case index can be filtered by case, paper or topic.

To add a decision, register its local case record and topic membership, use `python scripts/new_study_entry.py PAPER case-card LOCAL_ID` and fill in its shared ID and paper notes. If the shared file already exists, the mapping completes the link. For a new decision, run `python scripts/case_briefs.py new PAPER LOCAL_ID` and complete the draft. The final **Exam card** supplies the shorter facts, judgment and ratio used in exam answers and flashcards.

Replace the prompts, retain the final **Sources.** paragraph and link to the judgment. Use normal Markdown links. For internal case, provision and topic links, use a relative path to the root `index.html` followed by the app hash. Then run:

```sh
python scripts/case_briefs.py build
python scripts/case_briefs.py check
```

Both commands use the written-content batch so the brief, every linked paper’s exam cards and the HTML agree. The build rejects duplicate court/report pairs and checks identity, the nine sections, unfinished prompts, source-note links and study-link destinations before replacing `assets/case-briefs.js`. The check command repeats validation and reports stale generated output. Compare the prose and pinpoints with the judgments during editorial review. Include both the source and rebuilt asset when publishing a change.

For the standalone HTML edition, run the [written-content batch](../content-build.md). For use of an authority inside a short answer, essay or problem, follow the [in-question case standard](../../content/README.md#how-to-present-a-case-inside-a-question).

## Write the Markdown brief

Use one file per decision, named for its stable case ID, such as `a-k-kraipak-v-union-of-india.md`. Use one `#` heading for the title and `##` headings for the sections below. Put the decision year in the title. On the next lines give the court and seat in the form **Court name [City, Country]**, then the decision date and a verified citation. A report can be published in a different year. For a court with several benches, verify the seat for this decision. If a detail is unknown, identify the gap.

1. **Facts and background.** Begin with the names in the title. Say who each party was in everyday life, what connected them to the dispute and what role they had in this court. Explain terms such as *petitioner* or *appellant* through the action the person took. If the decision turns on someone else’s conduct, name that person when describing it. Use only details the judgment or another reliable source establishes. Tell the events once, including what the party asked the court to do. Include earlier decisions or procedural steps when they explain an issue the court faced. Attribute disputed claims to the party who made them. Give the court’s answer in **Judgment**.
2. **Issues.** Write each question the court had to decide as a question a student could answer. Number multiple issues so the reader can match each to a holding.
3. **Judgment.** Answer the issues in order with holdings that make sense when read on their own. Give the court’s reason and the material fact supporting each answer. End with the operative order, explaining who obtained what relief. Identify a separate opinion and its author when it changes how the result must be understood.
4. **Ratio decidendi.** State the rule the court needed to reach its result. Give its conditions and limits. Keep the rule short enough for the existing recall card. If an observation beyond that rule matters, label it *obiter dictum* and explain that it was unnecessary to the decision.
5. **Why this case matters.** Start with the earlier rule, practice or unresolved question. Say exactly what the decision established, clarified, extended, limited, overruled or illustrated. Describe the practical consequence. What could a court, public authority or litigant do differently afterwards? Where the court applied settled law, explain which facts make the application worth studying. Use “landmark” only when the next sentence can explain why. For a claim of later influence, identify the later decision, the proposition it took up and the passage that supports the connection. Cite any later decision that materially limits the rule as taught here.
6. **Applying the case.** Give the student a short, expressly hypothetical problem and ask them to decide it before giving the model answer. Connect one fact to the legal test and draw a reasoned conclusion. Change one material fact and explain how the argument changes. Keep the author’s example visibly separate from the court’s findings.
7. **Relevant sections.** Give the instrument, article, section or rule and describe its role. Say whether it supplied jurisdiction, was relied on by a party, was interpreted, or governed the remedy. Label a modern equivalent or a syllabus cross-reference as such. If the decision turns entirely on a common-law rule, say so.
8. **Relevant cases.** Give the case name, year, direction of influence and the precise point of connection. “The later court applied this rule to…” tells the student more than a list of names. Label a teaching comparison as a comparison. Use a case link when the app has the record and a direct judgment link for evidence.
9. **Relevant topics.** Use actual syllabus topic names and links. Tell the reader what to revisit in each topic. A case sharing a topic with another case establishes a study connection only.

Finish with a source note linking to the judgment and giving paragraph numbers or printed report pages for the reasoning and order. Use a direct judgment or authoritative report to support legal propositions. State what was checked if coverage is partial. When a relationship has yet to be verified, leave it as an editorial gap instead of guessing. A verified brief may say “No related decision identified” where appropriate.

### Plain English with legal precision

Name the actor and use a concrete verb. “The Court set aside the selection” tells the reader what happened. Introduce a technical term with a short explanation at first use, then use the term consistently. For example, “The member recused himself, meaning he stepped out while the board considered his own name.” Keep terms that carry legal weight, such as *ratio decidendi*, *jurisdiction* and *reasonable likelihood of bias*. Preserve the court’s level of certainty, including distinctions such as *may* and *must*. Paraphrase in your own words. Quote a short passage with a pinpoint only when its wording matters.

## Render the HTML in the existing app

Each case already has its own address, `#/subject/<paper>/case/<case-id>`. The shared shell in `index.html` owns the navigation, breadcrumb, main landmark and `#view`. The `casePage(s,c,from,origin)` function in `assets/app.js` renders the case inside that view. The following fragment shows the target structure. Braces mark content supplied by the renderer. Keep the same order in Markdown and HTML.

```html
<article class="answer-text case-brief" aria-labelledby="case-title">
  <h1 id="case-title">{Case title} ({decision year})</h1>
  <p>{Court name} [{City}, {Country}]</p>
  <p class="muted">{Decision date} · {Report citation}</p>
  <!-- Insert the existing return links and save toolbar here. -->

  <section class="section"><h2>Facts and background</h2><p>{Who the named parties were, what happened and why they came to court}</p></section>
  <section class="section"><h2>Issues</h2><ol><li>{Question for the court}</li></ol></section>
  <section class="section"><h2>Judgment</h2><ol><li>{Answer and reason}</li></ol><p>{Operative order}</p></section>
  <section class="section ratio"><h2>Ratio decidendi</h2><p>{Rule and conditions}</p></section>
  <section class="section"><h2>Why this case matters</h2><p>{Earlier position and contribution}</p><p>{Practical effect or later use}</p></section>
  <section class="section"><h2>Applying the case</h2><p>{Hypothetical and application}</p><p>{Changed fact and its effect}</p></section>
  <section class="section"><h2>Relevant sections</h2><ul><li>{Provision link and role}</li></ul></section>
  <section class="section"><h2>Relevant cases</h2><ul><li>{Case link and relationship}</li></ul></section>
  <section class="section"><h2>Relevant topics</h2><ul><li>{Topic link and study connection}</li></ul></section>
  <p class="notice">{Linked judgment, pinpoints and verification note}</p>
</article>
```

Use the existing single-column reading width, section spacing, ratio highlight and responsive toolbar from `assets/style.css`. Use paragraphs for reasoning, ordered lists for paired issues and holdings, and descriptive link text for authorities. Keep the reasoning visible on a phone and readable in document order by keyboard or screen reader. Use a div for the title block because the stylesheet makes the HTML `header` element sticky throughout the app.

### Connect the brief to the current JavaScript and data

- **Publishing.** The build renders each decision once into a static asset keyed by its shared ID. The global address is `#/case/<shared-id>`. The standalone reading edition serves the same decision at `cases/<shared-id>.html`. Bookmarked paper addresses continue to work in both editions.
- **Case records.** Edit the master brief and its compact **Exam card** in the same Markdown file. Keep the paper’s teaching angle and its local ID in `content/<paper>/cases.md`. The builder checks that every mapped case has one source and every source belongs to a paper.
- **Navigation.** Keep the current paper and case IDs, optional topic and answer origin, `data-save` key and `aria-pressed` state. Use `caseUrl`, `secUrl` and `topicUrl` for internal links and `originBack` for the return path. Resolve IDs before rendering links. Use `foundation` and `foundationSections` for the statutory foundation, identify `relatedSections` as revision links, and derive topic membership with `relatedTopics`. Keep linked exam answers available through `referenceAnswerLinks`.
- **Rendering.** Pass text through `esc` and link labels through `link`. Build lists from individual entries. Use `section` for a single plain-text paragraph. Keep the app’s hash for routing and relative asset paths for GitHub Pages and the Android package.

When changing the renderer, check a single-paper brief and a case used by two papers. Open each from the index and a topic, save and reopen it, then follow a provision, case and topic link. Open one from an exam answer and use its return link. Check the reading order and controls at phone width. Run `python3 scripts/validate_data.py` and `python3 scripts/validate_answers.py` for study-data changes.
