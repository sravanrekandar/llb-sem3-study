# Writing Semester III study content

A student should be able to read an AU question, choose an answer structure, recall the governing provision and authority, and apply both within the available writing space. Start with the question the examiner asked. Use plain English for the reasoning and retain legal terms that carry a precise meaning.

## Which file owns the content?

- **Topic answers.** Each paper’s `topics.md` holds each topic’s title, overview, rule and application. These paragraphs feed short answers, essays and source questions. `content/focused-questions.md` holds narrower answers where the broader topic would miss the question. Keep assignment and mid-semester wording, its order and topic mappings in `scripts/question_aliases.txt`.
- **Problems.** Each paper’s `problems.md` holds the application and conclusion for its existing problems. `supplementary.md` holds a newly authored problem’s question, facts, authority IDs, application and conclusion. The base subject JSON still owns the existing problem statements.
- **Previous-year questions.** Each paper’s `past-papers.md` holds question and answer prose. The matching `.refs` in `scripts/past_papers/` owns the printed page and question numbers. `coverage.txt` follows the printed order. Preserve year, admitted batch, marks and wording when variants share an answer.
- **Case law.** The [master brief standard](../docs/case-law/README.md) governs the detailed case page. Each decision and its short exam card live together in [the shared case library](cases/README.md). Each paper’s `cases.md` maps the paper’s local case ID to the shared decision and records its teaching angle. When revising a legal proposition, review both uses and the questions that depend on it.
- **Structured reference data.** Each paper’s `provisions.md` owns the Act, provision label, title and legal summary. The catalog and subject JSON own IDs, routes, topic membership, priorities and reference relationships. The batch copies authored fields into the subject JSON the app reads. Answer JSON, the previous-year index, the compiled case bundle and the standalone HTML are build products. Audio manifests and recordings have their own workflow.

For answer sources, use `##` followed by the existing record ID and `###` for the field headings. Copy a neighbouring record of the same type. Keep answer paragraphs in plain text so the app, copy-answer control and audio scripts receive the same words. Master case briefs also support Markdown emphasis, lists and links. Preserve IDs when correcting titles or prose.

## Start an entry

Run `python3 scripts/new_study_entry.py PAPER KIND ID` at the repository root. It appends a [template](../templates/exam/) to that paper’s Markdown and rejects an existing ID. Choose `topic` for the shared short-answer and essay material, `case-card` for a paper’s reference to a shared authority, `provision` for a statutory summary, `supplementary` for a new problem, or `past-answer` / `past-problem` for a previous-year entry. An essay with several paragraphs can add `### Development` after `### Answer`.

Complete the draft before building. Register a new topic, case or provision ID and its relationships in the subject index. For an existing indexed item, edit its Markdown directly. A new past-paper entry also needs a matching printed reference and coverage entry. To draft a full case brief, use `scripts/case_briefs.py new` with its existing paper and case IDs.

## Writing for an AU paper

Use the syllabus and regulations to establish scope, then the previous papers, assignments and uploaded study material for wording, marks and emphasis. Check the judgment for a holding and the applicable enactment for a statutory proposition. Identify additional research and later developments where they matter. Record which version of the law the exam question tests. Attribute a disputed fact, explain a material ambiguity, and leave an unsupported point open.

Draft the structure before writing paragraphs. Give first attention to Part C problems and Part B essays, then Part A recall. Use actual paper appearances when describing repetition. Keep the app’s existing Must prepare, Important and Backup classifications tied to their documented evidence. A prediction alone does not establish that a question appeared.

- **Part A — short answer.** Aim for 240–250 words for a full two-page answer, with a ceiling of 250 unless the question specifies another limit. Define the concept, identify the statute, state the essentials, then give an exception or example and a short conclusion. Use one or two well-chosen authorities where relevant. A narrow question can be answered in fewer words.
- **Part B — essay.** Aim for 520–530 words for a full four-page answer, with a ceiling of 530 unless otherwise specified. Introduce the issue, identify the statutory foundation, explain the principles and exceptions, use leading cases, analyse their relevance, and conclude on the question asked.
- **Part C — problem.** Usually 500–650 words for a full problem answer, adjusted to complexity and the printed limit. Identify the material facts and contested issue. State the rule and applicable sections, apply a leading case, consider a plausible counterargument and give the likely result or remedy. Spend the most space on application. Where a missing fact could change the result, explain both outcomes.

The ranges are drafting targets for full answers. The existing compact revision answers use the same ceilings. Check headings, case text and provision labels as part of the writing budget. When space is tight, keep the proposition and application and cut a secondary authority or repeated facts.

Apply the emphasis of the particular paper. In Property Law, trace the transaction through the statutory conditions. In Labour, identify the worker, employer, dispute, applicable regime and remedy. In Company Law, identify the entity, the person acting and the source of their authority. In Administrative Law, trace the power, the procedure and the available review. In Interpretation, identify the words in dispute, use the appropriate interpretive rule and explain the reading it supports.

For revision, make it possible to move from the concept to an answer outline, recall a case and provision, then solve a short problem. The project’s suggested 90-minute session allocates 40 minutes to concepts, 25 to structure, 15 to recall and 10 to application. Revisit the topic after a day and again within a week.

## How to present a case inside a question

The case link lets a student open the master brief and return to the question. The answer itself must make sense without following the link. Select the case for the proposition the student needs to establish. Explain what the authority contributes to this particular answer.

- **Part A.** Give the linked case name, decision year, court and a one-line ratio. Connect the rule to the term or doctrine in the prompt.
- **Part B.** For an important authority, identify the material fact, legal issue, holding and ratio. Use the surrounding analysis to explain how the case supports or limits the essay’s argument. A supporting authority can be shorter.
- **Part C.** State the controlling proposition, identify the fact in the problem that satisfies or distinguishes its test, and explain the consequence. The source case’s facts belong to its case card. The invented example or supplied problem facts belong to the application.

**Worked example.** Suppose a promotion candidate also scores her rivals. A student using *A.K. Kraipak v. Union of India* (1969, Supreme Court of India) could write the following. “She stepped out for her own interview, but she still scored the people competing for the same post. Their ranking could improve her own position. Under *Kraipak*, that gives the unsuccessful candidate grounds to challenge the selection for a reasonable likelihood of bias.” The issue is who took part in the decision. Identify the remedy the question asks about before concluding. [Worked brief and judgment references](cases/a-k-kraipak-v-union-of-india.md)

**Implementation.** Reference cases and provisions by their indexed IDs. The shared answer renderer shows name, year, court and ratio. A detailed block also shows the short facts and judgment. Write the question-specific issue, relevance and application in the answer prose. These points require an author’s reasoning. For a purely statutory question, explain the applicable provision and its effect. Where several sections materially apply, give the Act, each section’s rule and its bearing on the outcome.

The topic builder selects from the indexed authorities within the word budget. Focused questions and supplementary problems can identify particular authorities. In a previous-year Markdown entry, add the optional comment below the topic comment to link authorities through the same renderer. Either list may be empty. The Part comes from the printed reference.

```markdown
<!-- topic: bias -->
<!-- cases: kraipak | sections: art14 -->
```

## Reviewing content

Read the Markdown diff first. Check the exact question, the named parties or material facts, the source for each authority, the match between issues and holdings, and the application that earns marks. Verify the connection between a case and a section before linking them as directly related. Review one rendered page when layout, links or the renderer change.

Use the [written-content build](../docs/content-build.md) to regenerate and check the deliverables. The [exam-answer skill](../.agents/skills/write-exam-answer/SKILL.md) and [case-brief skill](../.agents/skills/write-case-brief/SKILL.md) point contributors to the corresponding authoring path.
