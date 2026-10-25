"""Lab 5: turn a text into JSON, first by asking for it and then with a schema that the server enforces."""

import json

from smalllab.lab import arguments, mark, one_line, save
from smalllab.runtime import MODELS, Server

SCHEMA = {
    "type": "object",
    "properties": {
        "customer": {"type": "string"},
        "product": {"type": "string"},
        "quantity": {"type": "integer"},
        "delivery_date": {"type": ["string", "null"]},
        "express": {"type": "boolean"},
    },
    "required": ["customer", "product", "quantity", "delivery_date", "express"],
    "additionalProperties": False,
}
PROMPT = """Read the message and return one JSON object with these fields:
customer (string), product (string, singular), quantity (integer), delivery_date (YYYY-MM-DD, or null if the message
names no date), express (true or false). Return only the JSON object.

Message: """
MESSAGES = [
    ("Hello, this is Anna Kowalska. I would like to order 3 desk lamps, please deliver them on 14 March 2027.",
     {"customer": "Anna Kowalska", "product": "desk lamp", "quantity": 3, "delivery_date": "2027-03-14", "express": False}),
    ("Tom Becker here. One office chair, as fast as possible, express please!",
     {"customer": "Tom Becker", "product": "office chair", "quantity": 1, "delivery_date": None, "express": True}),
    ("We need two dozen notebooks by 1 June 2027. No express needed. Best regards, Maria Silva",
     {"customer": "Maria Silva", "product": "notebook", "quantity": 24, "delivery_date": "2027-06-01", "express": False}),
    ("Yesterday I ordered 5 monitors, but please make it 7. There is no hurry. Jan Nowak",
     {"customer": "Jan Nowak", "product": "monitor", "quantity": 7, "delivery_date": None, "express": False}),
    ("Dzień dobry, proszę o 4 kable HDMI ekspresem na 20 stycznia 2027. Ewa Zielińska",
     {"customer": "Ewa Zielińska", "product": None, "quantity": 4, "delivery_date": "2027-01-20", "express": True}),
]  # fmt: skip
FIELDS = len(MESSAGES) * len(SCHEMA["properties"])


def read(text: str) -> dict | None:
    """The answer as an object. A Markdown fence around it is not valid JSON, so it counts as an error."""
    try:
        value = json.loads(text)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def right_fields(given: dict, expected: dict) -> list[str]:
    """Names of the wrong fields."""
    wrong = []
    for key, value in expected.items():
        answer = given.get(key, "missing")
        if key == "product":  # the wording may differ, and the Polish order has no fixed translation
            good = isinstance(answer, str) and (value or "hdmi").casefold() in answer.casefold()
        elif isinstance(value, str):
            good = isinstance(answer, str) and answer.casefold() == value.casefold()
        else:
            good = type(answer) is type(value) and answer == value
        if not good:
            wrong.append(f"{key}={answer!r}")
    return wrong


names, gpu = arguments(__doc__, ["minicpm5-2b"])
rows = []
for name in names:
    result = {}
    with Server(name, gpu=gpu) as model:
        for way, options in (
            ("asked", {}),
            ("schema", {"response_format": {"type": "json_schema", "json_schema": {"name": "order", "strict": True, "schema": SCHEMA}}}),
        ):
            print(f"\n=== {MODELS[name]['label']}, {'only asked for JSON' if way == 'asked' else 'with a schema'}")
            valid = fields = 0
            for message, expected in MESSAGES:
                answer = model.ask(PROMPT + message, max_tokens=1024, **options)
                given = read(answer.text)
                valid += given is not None
                wrong = ["not valid JSON"] if given is None else right_fields(given, expected)
                fields += 0 if given is None else len(expected) - len(wrong)
                print(f"{mark(not wrong)} {one_line(answer.text)}" + (f"\n      wrong: {', '.join(wrong)}" if wrong else ""))
            result[way] = {"valid": valid, "right_fields": fields}
    rows.append((MODELS[name]["label"], result))
    save("lab05", name, gpu, {**result, "of": len(MESSAGES), "of_fields": FIELDS})

print(f"\n{'':24}{'Asked: valid':>14}{'fields':>8}{'Schema: valid':>16}{'fields':>8}")
for label, result in rows:
    a, s = result["asked"], result["schema"]
    print(f"{label:24}{a['valid']:>12}/5{a['right_fields']:>5}/{FIELDS}{s['valid']:>14}/5{s['right_fields']:>5}/{FIELDS}")
