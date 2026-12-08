"""Create, compile and check the site's Markdown case briefs."""
import argparse
from html import escape
import json
from pathlib import Path
import re
from string import Template
import sys
import subprocess
from urllib.parse import urlsplit

from written_sources import CASE_DIRECTORY, case_references, case_source, shared_case_id

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "templates/case-law"
HEADING = re.compile(r"^## (.+)$", re.M)
KINDS = {"case": "cases", "topic": "topics", "section": "sections"}


def load_subjects():
    catalog = json.loads((ROOT / "data/catalog.json").read_text())
    return {p["id"]: json.loads((ROOT / p["file"]).read_text()) for p in catalog["subjects"]}


def lookup(subjects, paper, kind, record_id):
    records = subjects.get(paper, {}).get(KINDS[kind], [])
    for record in records:
        if record["id"] == record_id:
            return record
    raise ValueError(f"Unknown {kind} {paper}/{record_id}")


def create_brief(paper, case_id, subjects):
    record = lookup(subjects, paper, "case", case_id)
    mappings = case_references(paper)
    if case_id not in mappings:
        raise ValueError(f"Add the {case_id} mapping to content/{paper}/cases.md first")
    shared_id = shared_case_id(mappings[case_id][0])
    path = CASE_DIRECTORY / (shared_id + ".md")
    if path.exists():
        raise ValueError(f"Edit the existing shared brief at {path.relative_to(ROOT)}")
    draft = Template((TEMPLATES / "brief.md").read_text()).substitute(
        paper=paper, case_id=case_id, title=record["title"], year=record["year"], court=record["court"]
    )
    path.parent.mkdir(exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(draft)
    print(path.relative_to(ROOT))


def study_url(href, source, subjects):
    url = urlsplit(href)
    if url.scheme in ("https", "http") and url.hostname:
        return href
    if not url.scheme and not url.netloc and not url.query:
        path_ok = not url.path or (source.parent / url.path).resolve() == ROOT / "index.html"
        match = re.fullmatch(r"/subject/([a-z0-9-]+)/(case|topic|section)/([a-z0-9-]+)", url.fragment)
        if path_ok and match:
            lookup(subjects, *match.groups())
            return "#" + url.fragment
    raise ValueError(f"Expected a judgment URL or a case, topic or provision route, got {href!r}")


def compile_brief(source, subjects, markdown, section_template, headings):
    text, meta, _ = case_source(source.stem)
    _, *parts = HEADING.split(text)
    if parts[::2] != headings:
        raise ValueError("Expected these headings in order: " + ", ".join(headings))

    def render(body, require_source=False):
        tokens = markdown.parse(body)
        external = False
        for token in tokens:
            for child in token.children or []:
                if child.type == "image":
                    raise ValueError("Use a text citation or study link in the brief")
                if child.type == "link_open":
                    href = study_url(child.attrGet("href"), source, subjects)
                    child.attrSet("href", href)
                    if href.startswith(("https://", "http://")):
                        external = True
                        child.attrSet("target", "_blank")
                        child.attrSet("rel", "noopener noreferrer")
        if require_source and not external:
            raise ValueError("Link the judgment in the final Sources note")
        return markdown.renderer.render(tokens, markdown.options, {}).strip()

    last, divider, source_note = parts[-1].rpartition("\n**Sources.**")
    if not divider:
        raise ValueError("Expected a final paragraph beginning with **Sources.**")
    parts[-1] = last
    sections = []
    for heading, body in zip(headings, parts[1::2]):
        if not body.strip():
            raise ValueError(f"Empty section: {heading}")
        sections.append(section_template.substitute(
            modifier=" ratio" if heading == "Ratio decidendi" else "",
            heading=escape(heading), body=render(body)
        ))
    note = render("**Sources.**" + source_note, require_source=True)
    html = "\n".join(sections) + f'\n<div class="notice">{note}</div>'
    return {"court": meta[1], "decision": meta[2], "html": html}


def compile_records(subjects):
    try:
        from markdown_it import MarkdownIt
    except ImportError:
        raise ValueError("Install scripts/requirements-case-law.txt in your Python environment") from None
    markdown = MarkdownIt("commonmark", {"html": False})
    template = (TEMPLATES / "brief.md").read_text().split("\n## Exam card\n")[0]
    headings = HEADING.findall(template)
    section_template = Template((TEMPLATES / "section.html").read_text().strip())
    uses = {}
    for paper, subject in subjects.items():
        for record in subject["cases"]:
            case_id = record["caseId"]
            references = uses.setdefault(case_id, {})
            if paper in references:
                raise ValueError(f"Duplicate paper entry for {case_id} in {paper}")
            references[paper] = record["id"]
    briefs = {}
    reports = {}
    for path in sorted(CASE_DIRECTORY.glob("*.md")):
        if path.name == "README.md":
            continue
        try:
            if path.stem not in uses:
                raise ValueError("Case has no paper reference")
            brief = compile_brief(path, subjects, markdown, section_template, headings)
            _, separator, citation = brief["decision"].partition(" · ")
            if separator:
                report = (brief["court"].casefold(), re.sub(r"[^a-z0-9]", "", citation.casefold()))
                if report in reports:
                    raise ValueError(f"Same court and report as {reports[report]}. Reuse its shared ID.")
                reports[report] = path.stem
            brief["papers"] = uses[path.stem]
            brief["topics"] = {paper: [topic["id"] for topic in subjects[paper]["topics"]
                                       if case in topic["coreCases"] + topic["additionalCases"]]
                               for paper, case in brief["papers"].items()}
            briefs[path.stem] = brief
        except ValueError as error:
            raise ValueError(f"{path.relative_to(ROOT)}: {error}") from error
    if set(uses) != set(briefs):
        raise ValueError("Missing case briefs: " + ", ".join(sorted(set(uses) - set(briefs))))
    return briefs


def site_bundle(briefs):
    encoded = json.dumps(briefs, ensure_ascii=False, indent=2)
    return "// Generated by scripts/case_briefs.py build. Edit the Markdown sources.\nconst studyCaseBriefs = " + encoded + ";\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    new = commands.add_parser("new", help="Start a brief for an indexed case")
    new.add_argument("paper")
    new.add_argument("case_id")
    commands.add_parser("build", help="Build shared briefs, exam cards and the reading edition together")
    commands.add_parser("check", help="Validate shared briefs and check the written-content outputs")
    args = parser.parse_args()
    if args.command == "new":
        create_brief(args.paper, args.case_id, load_subjects())
        return
    # A change to a shared decision can also change linked exam cards in several papers.
    result = subprocess.run([sys.executable, ROOT / "scripts/study_content.py", args.command], cwd=ROOT)
    sys.exit(result.returncode)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
