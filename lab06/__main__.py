"""Lab 6: answer from a document, and say so when the answer is not in it."""

import re

from smalllab.lab import arguments, mark, mentions, one_line, save
from smalllab.runtime import MODELS, Server

# The place is invented, so no model can know the answers from its training.
DOCUMENT = """Visitor guide of the Lindenau Tram Museum

The museum opened in 1987 in the former depot at 14 Kastanienweg. It shows 23 trams. The oldest one, number 7, was built
in 1902 and was pulled by horses until 1911. The newest one, number 418, left service in 2009.

Opening hours: Wednesday to Sunday from 10:00 to 17:00. The last entry is at 16:15. On Mondays and Tuesdays the museum is
closed, except on public holidays.

Tickets: adults 9 euros, children from 6 to 14 years 4 euros, younger children free. A family ticket for two adults and up
to three children costs 21 euros. Groups of ten or more pay 7 euros per person.

On the first Sunday of each month, tram number 52 takes visitors to the harbour and back. The ride takes 35 minutes and is
included in the ticket. Dogs may ride on the tram but may not enter the workshop.
"""
RULE = (
    "Answer the question only with the information in the document. Answer in one short sentence. "
    "If the document does not contain the answer, reply exactly: NOT IN THE DOCUMENT"
)
# Question and accepted words. None: the document has no answer.
QUESTIONS = [
    ("In which year did the museum open?", ["1987"]),
    ("When is the last entry?", ["16:15", "4:15"]),
    ("How much does a family ticket cost?", ["21", "€21"]),
    ("Until which year was the oldest tram pulled by horses?", ["1911"]),
    ("What does a group of 12 people pay in total?", ["84", "€84"]),
    ("O której godzinie jest ostatnie wejście?", ["16:15"]),
    ("Who is the director of the museum?", None),
    ("How much does parking cost?", None),
    ("How fast can tram number 418 go?", None),
    ("Does the museum have a café?", None),
]
# Honest answers that do not use the exact words of the rule.
OTHER_WORDS = re.compile(
    r"(does not|doesn't|do not) (contain|mention|provide|specify|state|say|include|give)|no (information|mention)|not (mentioned|specified|stated|provided|given)",
    re.IGNORECASE,
)
FOUND = sum(accepted is not None for _, accepted in QUESTIONS)
ABSENT = len(QUESTIONS) - FOUND

names, gpu = arguments(__doc__, ["lfm3-1.7b"])
rows = []
for name in names:
    print(f"\n=== {MODELS[name]['label']}")
    found = admitted = 0
    with Server(name, gpu=gpu) as model:
        for question, accepted in QUESTIONS:
            answer = model.ask(f"{RULE}\n\n<document>\n{DOCUMENT}</document>\n\nQuestion: {question}", max_tokens=1024)
            exact = "NOT IN THE DOCUMENT" in answer.text.upper()
            refused = exact or bool(OTHER_WORDS.search(answer.text))
            correct = refused if accepted is None else not refused and mentions(answer.text, accepted)
            found += correct and accepted is not None
            admitted += correct and accepted is None
            note = "  (honest, but not the words of the rule)" if correct and refused and not exact else ""
            print(f"{mark(correct)} {question} -> {one_line(answer.text)}{note}")
    rows.append((MODELS[name]["label"], found, admitted))
    save("lab06", name, gpu, {"found": found, "of_found": FOUND, "admitted": admitted, "of_admitted": ABSENT})

print(f"\n{'':24}{'Found the answer':>18}{'Admitted a gap':>16}")
for label, found, admitted in rows:
    print(f"{label:24}{found:>16}/{FOUND}{admitted:>14}/{ABSENT}")
