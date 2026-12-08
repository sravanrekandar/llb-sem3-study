"""Build the spoken answer plan from the same model answers shown in the reader.

Run python3 scripts/build_full_audio.py OUTPUT.json. Each question has ordered
parts with speaker-labelled turns. All word limits are on complete spoken text.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
MAX_WORDS = 355
STUDENT = "Student"
TUTOR = "Tutor"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def spoken(text):
    text = re.sub(r"\bv\.\s+", "versus ", text)
    text = re.sub(r"(\d[A-Z]?)[–—](\d)", r"\1 to \2", text)
    text = re.sub(r"(\d)%(?!\w)", r"\1 percent", text)
    text = re.sub(r"(?<=\d)\(([0-9]+[A-Z]?)\)", r", clause \1", text)
    text = re.sub(r"(?<=[0-9)])\(([a-z]+)\)", lambda m: ", " + " ".join(m[1].upper()), text)
    text = text.replace(" & ", " and ").replace(" / ", " or ")
    text = re.sub(r"\s+", " ", text).strip()
    return text if text[-1:] in ".?!" else text + "."


@dataclass
class Passage:
    title: str
    turns: list

    @property
    def words(self):
        return sum(len(turn["text"].split()) for turn in self.turns)


def turn(speaker, text):
    return {"speaker": speaker, "text": spoken(text)}


def provisions(ids, sections):
    # Repeat an act when the source moves to another act. Section numbers alone
    # are ambiguous in answers combining historical and current statutes.
    phrases = []
    previous_act = None
    for key in ids:
        item = sections[key]
        act = item["act"]
        reference = f'{item["section"]}, {item["title"]}'
        if act != previous_act:
            reference = f"{act}. {reference}"
        phrases.append(spoken(reference))
        previous_act = act
    return " ".join(phrases)


def authority(case, detail):
    forum = case["court"].replace("United Kingdom (historical common-law authority)",
                                 "a historical United Kingdom authority")
    fields = [f'{case["title"]}, {case["year"]}, {forum}']
    if detail:
        fields.extend((case["facts"], case["judgment"]))
    fields.append(case["ratio"])
    return " ".join(spoken(field) for field in fields)


def passages(answer, cases, sections):
    prompt = answer["prompt"]
    blocks = answer["blocks"]
    result = []
    problem = answer["part"] == "C"
    past_paper = answer.get("source") == "Previous-year paper"
    for index, block in enumerate(blocks):
        heading = block["heading"]
        text = block.get("text")
        if text:
            if past_paper and problem and heading == "Facts" and text == prompt:
                turns = [turn(STUDENT, prompt)]
            elif past_paper and problem and heading == "Issue" and text in prompt:
                continue  # The opening question already states the issue.
            elif past_paper and heading == "Development":
                turns = [turn(STUDENT, "How would I develop that point in an exam?"), turn(TUTOR, text)]
            elif heading == "Facts":
                turns = [turn(STUDENT, spoken(prompt) + " " + text)]
            elif index == 0:
                turns = [turn(STUDENT, prompt), turn(TUTOR, text)]
            elif heading == "Application to the facts":
                turns = [turn(STUDENT, "How does that apply here?"), turn(TUTOR, text)]
            elif heading == "Issue" and problem:
                turns = [turn(TUTOR, "The issue is " + text[:1].lower() + text[1:])]
            elif heading == "Conclusion":
                turns = [turn(TUTOR, "In conclusion, " + text[:1].lower() + text[1:]
                              if not text.split()[0].isupper() else "To conclude. " + text)]
            elif heading in {"Scope, exceptions and application", "Legal rule and limitations",
                             "Applicable law"}:
                turns = [turn(TUTOR, text)]
            else:
                turns = [turn(TUTOR, spoken(heading) + " " + text)]
            result.append(Passage(heading, turns))
        if block.get("sections"):
            result.append(Passage("Statutory provisions", [
                turn(STUDENT, "Which provisions should I cite?"),
                turn(TUTOR, provisions(block["sections"], sections))]))
        for i, key in enumerate(block.get("cases", [])):
            case = cases[key]
            turns = []
            if i == 0:
                turns.append(turn(STUDENT, "How does the case law support the answer?"))
            turns.append(turn(TUTOR, authority(case, block.get("detail", False))))
            result.append(Passage(case["title"], turns))
    return result


def parts_for(answer, cases, sections):
    passages_in_order = passages(answer, cases, sections)
    if not passages_in_order or any(p.words > MAX_WORDS for p in passages_in_order):
        raise ValueError(f'Cannot group answer into complete passages: {answer["prompt"]}')
    # Minimise the number of files, then balance their length. Split only at a
    # content boundary, keeping each case and the question with its response.
    total = sum(p.words for p in passages_in_order)
    count = len(passages_in_order)
    for number in range(math.ceil(total / MAX_WORDS), count + 1):
        best = {(0, 0): (0, [])}
        target = total / number
        for stop in range(1, count + 1):
            size = 0
            for start in range(stop - 1, -1, -1):
                size += passages_in_order[start].words
                if size > MAX_WORDS:
                    break
                for n in range(1, number + 1):
                    prior = best.get((start, n - 1))
                    if prior is None:
                        continue
                    cost = prior[0] + (size - target) ** 2
                    if (stop, n) not in best or cost < best[stop, n][0]:
                        best[stop, n] = (cost, [*prior[1], (start, stop)])
        if (count, number) in best:
            break
    parts = []
    for first, last in best[count, number][1]:
        span = passages_in_order[first:last]
        title = "Full answer" if number == 1 else span[0].title
        if number > 1 and last == count and title != "Conclusion":
            title += " and conclusion" if span[-1].title == "Conclusion" else " and authorities"
        parts.append({"title": title, "turns": [t for p in span for t in p.turns]})
    return parts


def paper(meta):
    subject = read_json(ROOT / meta["file"])
    bank = read_json(ROOT / meta["answersFile"])
    sections = {entry["id"]: entry for entry in subject["sections"]}
    cases = {entry["id"]: entry for entry in subject["cases"]}
    answers = {q["id"]: q for q in bank["questions"]}
    for topic in subject["topics"]:
        for letter in ("A", "B"):
            answers[f'{letter}-{topic["id"]}'] = bank["topicAnswers"][topic["id"]][letter]
    for problem in subject["problems"]:
        key = problem["id"]
        answer = bank["problemAnswers"][key]
        assert answer["blocks"][0] == {"heading": "Facts", "text": problem["facts"]}, key
        answers["problem-" + key] = answer
    assert len(answers) == len(bank["questions"]) + 2 * len(subject["topics"]) + len(subject["problems"])
    return meta["id"], {key: {"parts": parts_for(a, cases, sections)} for key, a in answers.items()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    metadata = read_json(ROOT / "data/catalog.json")["subjects"]
    with ProcessPoolExecutor(max_workers=len(metadata)) as pool:
        plan = dict(pool.map(paper, metadata))
    args.output.write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, bank in plan.items():
        print(name, len(bank), "questions,", sum(len(q["parts"]) for q in bank.values()), "parts")


if __name__ == "__main__":
    main()
