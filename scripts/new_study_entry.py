"""Append an exam-writing template to the chosen paper's Markdown source."""
import argparse
import json
import re
from string import Template
import sys

from written_sources import CONTENT, ENTRY

ROOT = CONTENT.parent
FORMS = {
    "topic": "topics", "case-card": "cases", "provision": "provisions",
    "supplementary": "supplementary", "past-answer": "past-papers", "past-problem": "past-papers",
}


def main():
    papers = {p["id"]: p for p in json.loads((ROOT / "data/catalog.json").read_text())["subjects"]}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", choices=papers)
    parser.add_argument("kind", choices=FORMS)
    parser.add_argument("id", help="Stable lowercase record ID")
    args = parser.parse_args()
    if not re.fullmatch("[a-z0-9-]+", args.id):
        parser.error("Use lowercase letters, digits and hyphens for the record ID")
    paper = papers[args.paper]
    path = CONTENT / args.paper / (FORMS[args.kind] + ".md")
    template = (ROOT / "templates/exam" / (args.kind + ".md")).read_text(encoding="utf-8")
    if args.kind == "supplementary":
        subject = json.loads((ROOT / paper["file"]).read_text())
        if any(p["id"] == args.id for p in subject["problems"]):
            parser.error("This problem ID is already in the paper. Edit its existing source.")
    with path.open("a+", encoding="utf-8") as stream:
        stream.seek(0)
        existing = stream.read()
        if args.id in ENTRY.findall(existing):
            parser.error(f"Record already exists in {path.relative_to(ROOT)}")
        if not existing:
            stream.write(f"# {paper['title']} — {FORMS[args.kind]}\n")
        elif not existing.endswith("\n"):
            stream.write("\n")
        stream.write("\n" + Template(template).substitute(id=args.id))
    print(f"Drafted {args.id} in {path.relative_to(ROOT)}")


if __name__ == "__main__":
    try:
        main()
    except OSError as error:
        sys.exit(str(error))
