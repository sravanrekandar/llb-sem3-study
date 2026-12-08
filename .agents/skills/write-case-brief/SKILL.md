---
name: write-case-brief
description: Write, revise or review a Semester III case-law brief and build its existing study page from Markdown. Use for case facts, holdings, legal significance, student application and linked authorities.
---

# Write a case brief

Work from the repository root. Follow the [case page standard](../../../docs/case-law/README.md). Use the [Kraipak brief](../../../content/cases/a-k-kraipak-v-union-of-india.md) to judge the level of detail.

1. Look up the paper’s local ID in `content/<paper>/cases.md` and follow its **Case ID** to `content/cases/<shared-id>.md`. Search the shared folder by both parties before adding a decision. Check the date, court and issue. For another paper using the same judgment, add a mapping to the existing file. For a new judgment, register a readable shared ID and run `python3 scripts/case_briefs.py new PAPER LOCAL_ID`. Keep the compact exam card in the shared file in step with the full brief.
2. Read the judgment. Record the named parties, their roles, the material facts, the issues, the reasons and the order with pinpoints. Introduce the people behind the case title in **Facts and background**. Attribute an allegation to the party who made it. If a party’s precise rank or biography is unverified, use the role the source establishes.
3. Write one plain-English narrative and match each issue to a holding the student can understand on its own. Explain what changed or why the application mattered. Support a later-treatment claim with the later judgment. In the hypothetical, ask the student to apply the rule before giving the model answer.
4. Verify the source passages and each study link. Check that the hypothetical is visibly separate from the original events. Review existing subject summaries if the edit changes a proposition used in the index or flashcards.
5. Run `python3 scripts/case_briefs.py build`, then `python3 scripts/case_briefs.py check`. The standard includes the Python setup and browser checks. Open the case through its subject route and follow a related authority. Include the Markdown and generated site asset together in the change.
