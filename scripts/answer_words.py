"""Count handwritten answer words, including the authorities shown in each block."""
import re


def wc(text):
    return len(re.findall(r"\S+", text))


def case_cost(record, detail):
    fields = [record["title"], str(record["year"]), record["court"], record["ratio"]]
    if detail:
        fields.extend([record["facts"], record["judgment"]])
    return wc(" ".join(fields)) + 5


def count_blocks(blocks, cases, sections):
    total = 0
    for block in blocks:
        total += wc(block["heading"]) + wc(block.get("text", ""))
        total += sum(case_cost(cases[key], block.get("detail", False)) for key in block.get("cases", []))
        for key in block.get("sections", []):
            provision = sections[key]
            total += wc(provision["section"] + " " + provision["title"])
    return total
