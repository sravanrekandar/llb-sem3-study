"""Read the headed Markdown prose used by the plain-text exam answer blocks."""
from functools import lru_cache
from pathlib import Path
import re

CONTENT = Path(__file__).resolve().parents[1] / "content"
ENTRY = re.compile(r"^## (.+)$", re.M)
FIELD = re.compile(r"^### (.+)$", re.M)


def entries(subject, filename):
    source = CONTENT / subject / filename
    text = source.read_text(encoding="utf-8")
    if "{{" in text:
        raise ValueError(f"{source}: replace unfinished template prompts")
    introduction, *records = ENTRY.split(text)
    if not introduction.strip().startswith("# ") or not records:
        raise ValueError(f"{source}: expected a title and at least one record")
    seen = set()
    for slug, body in zip(records[::2], records[1::2]):
        if not re.fullmatch(r"[a-z0-9-]+", slug) or slug in seen:
            raise ValueError(f"{source}: invalid or repeated record ID {slug!r}")
        seen.add(slug)
        metadata, *sections = FIELD.split(body)
        values = [body.strip() for body in sections[1::2]]
        if not values or not all(values):
            raise ValueError(f"{source} ({slug}): empty or missing section")
        yield slug, metadata.strip(), sections[::2], values


def notes(subject, filename, headings):
    result = {}
    for slug, metadata, labels, values in entries(subject, filename):
        if metadata or labels != headings:
            raise ValueError(f"{subject}/{filename} ({slug}): expected {headings}")
        result[slug] = tuple(values)
    return result


def supplementary(subject):
    filename = "supplementary.md"
    if not (CONTENT / subject / filename).exists():
        return []
    rows = []
    for slug, metadata, labels, values in entries(subject, filename):
        match = re.fullmatch(r"<!-- topic: ([a-z0-9-]+) \| section: ([a-z0-9-]+) \| case: ([a-z0-9-]*) -->", metadata)
        expected = ["Question", "Facts", "Application", "Conclusion"]
        if not match or labels not in (expected, [*expected[:2], "Issue", *expected[2:]]):
            raise ValueError(f"{subject}/{filename} ({slug}): invalid references or headings")
        topic, section, case = match.groups()
        fields = dict(zip(labels, values))
        rows.append((slug, topic, fields["Question"], fields["Facts"], section, case,
                     fields.get("Issue"), fields["Application"], fields["Conclusion"]))
    return rows


def focused_questions():
    result = {}
    for slug, metadata, labels, values in entries("", "focused-questions.md"):
        match = re.fullmatch(r"<!-- cases: ([a-z0-9,-]*) \| sections: ([a-z0-9,-]*) -->", metadata)
        if not match or labels != ["Question", "Answer"] or values[0] in result:
            raise ValueError(f"focused-questions.md ({slug}): invalid or duplicate focused question")
        cases, sections = (ids.split(",") if ids else [] for ids in match.groups())
        result[values[0]] = (values[1], cases, sections)
    return result


CASE_FIELDS = {
    "Case ID": "caseId", "Statutory foundation": "foundation",
    "Exam relevance": "relevance", "Other notes": "otherDescription",
}
CARD_FIELDS = {"Facts": "facts", "Judgment": "judgment", "Ratio": "ratio", "Verification": "verification"}
CASE_DIRECTORY = CONTENT / "cases"


def case_references(paper):
    result = {}
    fields = list(CASE_FIELDS)
    for local_id, metadata, labels, values in entries(paper, "cases.md"):
        if metadata or labels not in (fields, fields[:-1]):
            raise ValueError(f"{paper}/cases.md ({local_id}): expected {fields[:-1]} and optional Other notes")
        if labels == fields[:-1]:
            values.append("See the shared brief for the reasoning and sources.")
        result[local_id] = tuple(values)
    return result


def shared_case_id(value):
    link = re.fullmatch(r"\[[^\]\n]+\]\(\.\./cases/([a-z0-9-]+)\.md\)", value)
    case_id = link[1] if link else value
    if case_id in ("index", "readme") or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", case_id):
        raise ValueError(f"Invalid shared case ID or library link {value!r}")
    return case_id


@lru_cache(maxsize=None)
def case_source(case_id):
    shared_case_id(case_id)
    path = CASE_DIRECTORY / f"{case_id}.md"
    brief, marker, card = path.read_text(encoding="utf-8").partition("\n## Exam card\n")
    if not marker or "{{" in brief + card:
        raise ValueError(f"{path}: missing exam card or unfinished template")
    preamble = brief.split("\n## ", 1)[0]
    lines = [line.strip() for line in preamble.splitlines() if line.strip()]
    title = re.fullmatch(r"# (.+) \(([0-9]{4})\)", lines[0]) if lines else None
    court = re.fullmatch(r"(.+) \[([^\[\]]+)\]", lines[1]) if len(lines) == 3 else None
    if not title or not court:
        raise ValueError(f"{path}: expected title (year), court [location] and decision details")
    lead, *fields = FIELD.split(card)
    if lead.strip() or fields[::2] != list(CARD_FIELDS) or any(not x.strip() for x in fields[1::2]):
        raise ValueError(f"{path}: expected exam card fields {list(CARD_FIELDS)}")
    record = dict(zip(CARD_FIELDS.values(), (v.strip() for v in fields[1::2])))
    record.update(title=title[1], year=int(title[2]), court=court[1])
    return brief, lines, record


PROVISION_FIELDS = {"Act": "act", "Provision": "section", "Title": "title", "Rule": "summary"}
TOPIC_FIELDS = {"Topic": "title", "Overview": "summary"}


def apply_reference_sources(subject):
    """Overlay authored prose on the indexed records and return notes for A/B answers."""
    paper = subject["id"]
    answer_notes = {}
    for collection, filename, fields in [
        ("cases", "cases.md", CASE_FIELDS), ("sections", "provisions.md", PROVISION_FIELDS),
        ("topics", "topics.md", TOPIC_FIELDS),
    ]:
        headings = list(fields)
        if collection == "topics":
            headings += ["Rule", "Scope and application"]
        prose = case_references(paper) if collection == "cases" else notes(paper, filename, headings)
        expected = {r["id"] for r in subject[collection]}
        if set(prose) != expected:
            raise ValueError(f"{paper}/{filename}: unmatched IDs {sorted(set(prose) ^ expected)}")
        for record in subject[collection]:
            values = prose[record["id"]]
            record.update(zip(fields.values(), values))
            if collection == "cases":
                record["caseId"] = shared_case_id(record["caseId"])
                record.update(case_source(record["caseId"])[2])
                record["sourceQuery"] = f"{record['title']} {record['year']} judgment"
            if collection == "topics":
                answer_notes[record["id"]] = values[-2:]
    return answer_notes
