"""Build the app's written content and a standalone, script-free reading edition."""
import argparse
import filecmp
from html.parser import HTMLParser
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit

from case_briefs import ROOT, compile_records, site_bundle


class PageLinks(HTMLParser):
    def handle_starttag(self, tag, attrs):
        if tag in ("a", "link"):
            href = dict(attrs).get("href")
            if href and not urlsplit(href).scheme:
                self.links.append(href)

    def __init__(self):
        super().__init__()
        self.links = []


def build_stage(stage):
    def run(script, *args):
        subprocess.run([sys.executable, ROOT / "scripts" / script, *args], cwd=ROOT, check=True)

    run("build_answers.py", "--output", stage)
    catalog_file = Path("data/catalog.json")
    shutil.copyfile(ROOT / catalog_file, stage / catalog_file)
    catalog = json.loads((stage / catalog_file).read_text())
    run("validate_data.py", "--root", stage)
    run("validate_answers.py", "--root", stage)
    subjects = {p["id"]: json.loads((stage / p["file"]).read_text()) for p in catalog["subjects"]}
    briefs = compile_records(subjects)
    (stage / "briefs.json").write_text(json.dumps(briefs), encoding="utf-8")
    bundle = Path("assets/case-briefs.js")
    (stage / bundle.parent).mkdir()
    (stage / bundle).write_text(site_bundle(briefs), encoding="utf-8")
    subprocess.run(["node", ROOT / "scripts/render_study_html.cjs", stage], check=True)
    site = stage / "study-html"
    for page in site.rglob("*.html"):
        parser = PageLinks()
        parser.feed(page.read_text(encoding="utf-8"))
        for link in parser.links:
            target = (page.parent / unquote(urlsplit(link).path)).resolve()
            if not target.is_relative_to(site) or not target.is_file():
                raise ValueError(f"{page.relative_to(site)}: broken local link {link}")
    files = [bundle, Path("PREVIOUS_YEAR_QUESTIONS.md")]
    for paper in catalog["subjects"]:
        files.extend([Path(paper["file"]), Path(paper["answersFile"])])
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("build", "check"))
    args = parser.parse_args()
    build = ROOT / "build"
    build.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=build, prefix="written-") as temporary:
        stage = Path(temporary)
        files = build_stage(stage)
        changed = [f for f in files if not (ROOT / f).is_file()
                   or not filecmp.cmp(stage / f, ROOT / f, shallow=False)]
        if args.mode == "check":
            if changed:
                raise ValueError("Rebuild stale content: " + ", ".join(map(str, changed)))
            print("Checked the servable HTML, study links and committed app outputs.")
            return
        destination = build / "study-html"
        previous = stage / "previous-html"
        if destination.exists():
            destination.rename(previous)
        try:
            (stage / "study-html").rename(destination)
        except OSError:
            if previous.exists():
                previous.rename(destination)
            raise
        for f in changed:
            (ROOT / f).parent.mkdir(parents=True, exist_ok=True)
            (stage / f).replace(ROOT / f)
        print(f"Local reading edition: {destination / 'index.html'}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))
