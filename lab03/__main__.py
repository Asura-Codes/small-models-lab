"""Lab 3: switch reasoning on and off, and compare the right answers with the time they cost."""

import re

from smalllab.lab import arguments, mark, save
from smalllab.runtime import MODELS, Server

PUZZLES = [
    ("A bat and a ball cost 110 cents together. The bat costs 100 cents more than the ball. How many cents does the ball cost?", 5),
    ("5 machines make 5 parts in 5 minutes. How many minutes do 100 machines need for 100 parts?", 5),
    ("A snail climbs 3 metres each day and slides back 2 metres each night. The wall is 10 metres high. On which day does it reach the top?", 8),
    ("A farmer has 17 sheep. All but 9 run away. How many sheep are left?", 9),
    ("Anna has 3 brothers. Each brother has 2 sisters. How many sisters does Anna have?", 1),
    ("A train leaves at 09:47 and arrives at 13:12. How many minutes does the journey take?", 205),
    ("A shirt costs 80 euros. The price goes up by 25 percent and then down by 25 percent. What does it cost now, in euros?", 75),
    ("What is 47 * 36 - 58 * 19?", 590),
    ("Today is Wednesday. Which day of the month is the third Friday if today is the 4th?", 20),
    ("How many times does the digit 7 appear when you write all numbers from 1 to 100?", 20),
]
INSTRUCTION = "End with one line in this form: Answer: <number>"
LIMIT = 4096


def number(text: str) -> float | None:
    """The number after the last `Answer:`."""
    found = re.findall(r"answer\W*?(-?\d+(?:[.,]\d+)?)", text.replace("\\boxed{", ""), re.IGNORECASE)
    return float(found[-1].replace(",", ".")) if found else None


names, gpu = arguments(__doc__, ["nemotron-3-nano-4b"])
rows = []
for name in names:
    if not MODELS[name]["reasoning"]:
        print(f"\n{MODELS[name]['label']} has no reasoning mode and is left out.")
        continue
    result = {}
    with Server(name, gpu=gpu) as model:
        for think in (False, True):
            print(f"\n=== {MODELS[name]['label']}, reasoning {'on' if think else 'off'}")
            right, seconds, tokens, cut = 0, 0.0, 0, 0
            for puzzle, solution in PUZZLES:
                answer = model.ask(f"{puzzle}\n{INSTRUCTION}", think=think, max_tokens=LIMIT)
                value = number(answer.text)
                correct = value == solution
                right += correct
                cut += answer.finish == "length"
                seconds += answer.seconds
                tokens += answer.tokens
                given = "no answer" if value is None else f"{value:g}"
                note = ", cut off at the limit" if answer.finish == "length" else ""
                print(f"{mark(correct)} {puzzle} -> {given}, expected {solution} ({answer.tokens} tokens{note})")
            result["on" if think else "off"] = {"right": right, "seconds": seconds, "tokens": tokens, "cut_off": cut}
    rows.append((MODELS[name]["label"], result))
    save("lab03", name, gpu, {**result, "of": len(PUZZLES)})

if rows:
    print(f"\n{'':24}{'Reasoning off':>26}{'Reasoning on':>26}")
for label, result in rows:
    cells = [f"{r['right']}/{len(PUZZLES)}, {r['seconds']:.0f} s, {r['tokens']} tok" for r in (result["off"], result["on"])]
    print(f"{label:24}{cells[0]:>26}{cells[1]:>26}")
