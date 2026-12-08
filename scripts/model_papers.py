"""Import the curated gaps from the Semester III model-paper collection."""
import re
from pathlib import Path
from written_sources import entries
from answer_words import count_blocks

INPUT = Path(__file__).resolve().parent / "past_papers"
PAPERS = ["property", "labour", "interpretation", "company", "administrative"]
YEARS = [2025, 2024, 2023, 2023, 2022, 2021]
SOURCE = "Previous-year paper"
PRIORITIES = ["must", "important", "backup"]
PRIORITY_LABELS = ["Must prepare", "Important", "Backup"]
PRIORITY_RULE = (
    "Must prepare covers questions found on multiple papers and essays from the 2022–23 "
    "admitted batch. Important covers other essays, problems and short questions from that batch. "
    "Backup covers short questions found only once in the older batch."
)
PDF = "assets/3Yrs LLB SEM-3 Model Papers.pdf"


def source_ref(subject, citation):
    page, number = map(int, citation.split("."))
    if page not in range(1, 31) or PAPERS[(page - 1) // 6] != subject:
        raise ValueError(f"{subject}: incorrect PDF page {page}")
    offset = (page - 1) % 6
    newer = offset in (0, 2)
    last_short = 8 if newer else 9
    last_essay = last_short + (5 if page == 26 else 4)
    if not 1 <= number <= last_essay + 4:
        raise ValueError(f"No printed question at {citation}")
    part = "A" if number <= last_short else "B" if number <= last_essay else "C"
    # The Part B headings on pp. 19 and 23 conflict with the marks in the instructions.
    essay_marks = {19: "15 or 18", 23: "10 or 18"}.get(page, "15" if newer and page <= 12 else "18")
    marks = {"A": "4", "B": essay_marks, "C": "10"}[part]
    return dict(page=page, number=number, part=part, marks=marks, year=YEARS[offset],
                batch="2022–23" if newer else "2013–14")


def rank(refs):
    if len({r["page"] for r in refs}) > 1 or any(r["part"] == "B" and r["batch"] == "2022–23" for r in refs):
        return "must"
    if any(r["part"] != "A" or r["batch"] == "2022–23" for r in refs):
        return "important"
    return "backup"


def entries_for(subject, records):
    cases = {c["id"]: c for c in records["cases"]}
    sections = {p["id"]: p for p in records["sections"]}
    sources = [line.split("|") for line in (INPUT / f"{subject}.refs").read_text().splitlines()
               if line.strip() and not line.startswith("#")]
    refs = {slug: [source_ref(subject, ref) for ref in cites.split(",")] for slug, cites in sources}
    questions = list(entries(subject, "past-papers.md"))
    ids = {row[0] for row in questions}
    if ids != set(refs) or len(refs) != len(sources):
        raise ValueError(f"{subject}: question and reference IDs differ: {ids ^ set(refs)}")
    for slug, metadata, headings, values in questions:
        match = re.fullmatch(r"<!-- topic: ([a-z0-9-]+) -->"
                             r"(?:\s*<!-- cases: ([a-z0-9,-]*) \| sections: ([a-z0-9,-]*) -->)?", metadata)
        if not match:
            raise ValueError(f"{subject}/{slug}: expected topic comment")
        topic = match[1]
        prompt, *paragraphs = values
        citations = refs[slug]
        part = max(r["part"] for r in citations)
        body_headings = (["Applicable law", "Application to the facts", "Conclusion"] if part == "C"
                         else ["Answer"] + ["Development"] * (len(paragraphs) - 1))
        issue = None
        if part == "C" and headings[1:2] == ["Issue"]:
            issue, *paragraphs = paragraphs
            body_headings.insert(0, "Issue")
        if headings != ["Question", *body_headings]:
            raise ValueError(f"{subject}/{slug}: expected Question followed by {body_headings}")
        if part == "C":
            if len(paragraphs) != 3 or any(r["part"] != "C" for r in citations):
                raise ValueError(f"{subject}/{slug}: expected one rule, application and conclusion")
            issue = issue or re.split(r"(?<=[.!?])\s+", prompt)[-1]
            blocks = list(zip(["Facts", "Issue", "Applicable law", "Application to the facts", "Conclusion"],
                              [prompt, issue, *paragraphs]))
        else:
            blocks = [("Answer" if i == 0 else "Development", para) for i, para in enumerate(paragraphs)]
        blocks = [dict(heading=h, text=t) for h, t in blocks]
        case_ids = match[2].split(",") if match[2] else []
        section_ids = match[3].split(",") if match[3] else []
        if set(case_ids) - cases.keys() or set(section_ids) - sections.keys():
            raise ValueError(f"{subject}/{slug}: unknown authority ID")
        if section_ids:
            rule = next((b for b in blocks if b["heading"] == "Applicable law"), blocks[0])
            rule["sections"] = section_ids
        if case_ids:
            position = len(blocks) - 2 if part == "C" else len(blocks)
            blocks.insert(position, dict(heading="Case laws", cases=case_ids, detail=part != "A"))
        yield dict(id="pyq-" + slug, part=part, topic=topic, topicIds=[topic], prompt=prompt,
                   blocks=blocks, paperRefs=citations,
                   priority=rank(citations), source=SOURCE,
                   wordCount=count_blocks(blocks, cases, sections),
                   kind="IRAC model answer" if part == "C" else "compact model answer")


def add_paper_questions(subject, bank, clusters):
    for answer in entries_for(subject["id"], subject):
        key, topic = answer["id"], answer["topic"]
        if topic not in bank["topicAnswers"]:
            raise ValueError(f'{subject["id"]}/{key}: unknown topic {topic}')
        if answer["part"] != "C":
            bank["questions"].append(answer)
            continue
        bank["problemAnswers"][key] = answer
        subject["problems"].append(dict(id=key, title=answer["prompt"], facts=answer["prompt"],
                                        topic=topic, case=None, section=None, source=SOURCE,
                                        analysis=" ".join(b["text"] for b in answer["blocks"][-2:])))
        bank["relatedProblems"][topic]["direct"].append(key)
        related_topics = set().union(*(set(c) for c in clusters if topic in c)) - {topic}
        for related in related_topics:
            bank["relatedProblems"][related]["related"].append(key)


def question_list(metadata, banks):
    entries = []
    for meta in metadata:
        bank = banks[meta["id"]]
        answers = [*bank["questions"], *bank["problemAnswers"].values()]
        entries.extend((meta, a) for a in answers if "paperRefs" in a)
    appearances = sum(len(a["paperRefs"]) for _, a in entries)
    lines = ["# Previous-year questions added to the Semester III bank", "",
             f"Of 501 printed questions in the 30 model papers dated 2021–2025, {501 - appearances} are covered "
             f"by existing answers. The {len(entries)} additions below cover the remaining {appearances} appearances. "
             "Variants that test the same answer share an entry. The two 2023 papers for each subject "
             "belong to different admitted batches.", "", PRIORITY_RULE, "",
             "Sources give the printed question number, PDF page, part and marks. "
             "Where a heading and instruction disagree, both marks are shown.", ""]
    for priority, label in zip(PRIORITIES, PRIORITY_LABELS):
        group = [(m, a) for m, a in entries if a["priority"] == priority]
        lines.extend([f"## {label} ({len(group)})", ""])
        for meta in metadata:
            answers = [a for m, a in group if m == meta]
            if not answers:
                continue
            lines.extend([f'### {meta["title"]}', ""])
            for a in sorted(answers, key=lambda a: (-len({r["page"] for r in a["paperRefs"]}), a["paperRefs"][0]["page"], a["paperRefs"][0]["number"])):
                route = "problem" if a["part"] == "C" else "question"
                refs = [f'[{r["year"]} · {r["batch"]} batch · p.{r["page"]} Q{r["number"]} · '
                        f'{r["part"]}, {r["marks"]} marks](<{PDF}#page={r["page"]}>)' for r in a["paperRefs"]]
                lines.append(f'- [{a["prompt"]}](index.html#/subject/{meta["id"]}/{route}/{a["id"]}) — ' + ", ".join(refs))
            lines.append("")
    lines.extend(paper_index(metadata, banks, entries))
    return "\n".join(lines)


def paper_index(metadata, banks, entries):
    """Link every printed question to the written answer or answers that cover it."""
    titles = {m["id"]: m["title"] for m in metadata}
    additions = {}
    for _, a in entries:
        for r in a["paperRefs"]:
            key = r["page"], r["number"]
            if key in additions:
                raise ValueError(f"Duplicate citation {key}")
            additions[key] = a
    lines = ["## Find an answer by paper and question number", "",
             "Open a subject below to look up a printed question. A plus sign links to a second answer "
             "for a question with several parts. Labour Law page 10 ends with a blank Q18.", ""]
    seen = set()
    pages = {}
    for line in (INPUT / "coverage.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        number, tokens = line.split("|")
        pages[int(number)] = tokens.split()
    if set(pages) != set(range(1, 31)):
        raise ValueError("Expected one coverage row for each of the 30 papers")
    for group, subject in enumerate(PAPERS):
        bank = banks[subject]
        questions = {a["id"] for a in bank["questions"]}
        lines.extend([f"<details><summary>{titles[subject]}</summary>", ""])
        for page in range(6 * group + 1, 6 * group + 7):
            expected = 16 if (page - 1) % 6 in (0, 2) else 18 if page == 26 else 17
            if len(pages[page]) != expected:
                raise ValueError(f"Expected {expected} printed questions on page {page}")
            links = []
            for number, match in enumerate(pages[page], 1):
                ref = source_ref(subject, f"{page}.{number}")
                if match == "*":
                    a = additions[page, number]
                    seen.add((page, number))
                    match = ("#" if a["part"] == "C" else "") + a["id"]
                for i, key in enumerate(match.split("+")):
                    if key.startswith("#") and key[1:] in bank["problemAnswers"]:
                        target = f"problem/{key[1:]}"
                    elif key in questions:
                        target = f"question/{key}"
                    elif key in bank["topicAnswers"]:
                        target = f"answer/{key}/" + ("A" if ref["part"] == "A" else "B")
                    else:
                        raise ValueError(f"Unknown answer {subject}/{key} at {page}.{number}")
                    item = f'[{("+" if i else "Q")}{number}](index.html#/subject/{subject}/{target})'
                    if i:
                        links[-1] += " " + item
                    else:
                        links.append(item)
            lines.append(f'- [{ref["year"]} · {ref["batch"]} batch · p.{page}](<{PDF}#page={page}>) — ' + " · ".join(links))
        lines.extend(["", "</details>", ""])
    if seen != set(additions):
        raise ValueError(f"Coverage index omits paper references: {seen ^ set(additions)}")
    return lines
