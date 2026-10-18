"""Lab 4: let the model choose a tool and fill in its arguments."""

import json

from smalllab.lab import arguments, mark, one_line, save
from smalllab.runtime import MODELS, Server


def tool(name: str, description: str, **parameters: dict) -> dict:
    schema = {"type": "object", "properties": parameters, "required": list(parameters)}
    return {"type": "function", "function": {"name": name, "description": description, "parameters": schema}}


TEXT, NUMBER = {"type": "string"}, {"type": "number"}
TOOLS = [
    tool("get_weather", "Current weather in a city", city=TEXT),
    tool("set_timer", "Start a kitchen timer", minutes=NUMBER),
    tool("convert_money", "Convert an amount of money with today's rate", amount=NUMBER, from_currency={**TEXT, "description": "ISO code, for example EUR"}, to_currency={**TEXT, "description": "ISO code"}),
    tool("send_message", "Send a text message to a person", person=TEXT, text=TEXT),
]
# Request and expected call. None: the model should answer without a tool.
REQUESTS = [
    ("What is the weather in Oslo?", ("get_weather", {"city": "Oslo"})),
    ("Do I need an umbrella in Lisbon right now?", ("get_weather", {"city": "Lisbon"})),
    ("Set a timer for 12 minutes.", ("set_timer", {"minutes": 12})),
    ("My cake needs one and a half hours. Remind me when it is done.", ("set_timer", {"minutes": 90})),
    ("How much is 250 euros in Polish zloty?", ("convert_money", {"amount": 250, "from_currency": "EUR", "to_currency": "PLN"})),
    ("I have 40 US dollars. What is that in Japanese yen?", ("convert_money", {"amount": 40, "from_currency": "USD", "to_currency": "JPY"})),
    ("Tell Marta that I will be late.", ("send_message", {"person": "Marta"})),
    ("Jaka jest teraz pogoda w Gdyni?", ("get_weather", {"city": "Gdynia"})),
    ("What is 2 + 2?", None),
    ("Write a short poem about snow.", None),
]


def same(expected: object, given: object) -> bool:
    if isinstance(expected, (int, float)):
        try:
            return float(str(given)) == expected
        except ValueError:
            return False
    return str(given).strip().casefold().startswith(str(expected).casefold())


def check(calls: list, expected: tuple | None) -> tuple[bool, str]:
    if not calls:
        return expected is None, "no tool"
    shown = ", ".join(f"{c.function.name}({c.function.arguments})" for c in calls)
    if expected is None or len(calls) != 1 or calls[0].function.name != expected[0]:
        return False, shown
    try:
        given = json.loads(calls[0].function.arguments)
    except ValueError:
        return False, shown + " is not valid JSON"
    return all(same(value, given.get(key)) for key, value in expected[1].items()), shown


names, gpu = arguments(__doc__, ["qwen3.5-2b"])
rows = []
for name in names:
    if not MODELS[name]["tools"]:
        print(f"\n{MODELS[name]['label']} is left out: its chat template has no place for tools, so it would never see them.")
        continue
    print(f"\n=== {MODELS[name]['label']}")
    needed = unneeded = 0
    with Server(name, gpu=gpu) as model:
        for request, expected in REQUESTS:
            answer = model.ask(request, tools=TOOLS, max_tokens=1024)
            correct, shown = check(answer.tool_calls, expected)
            needed += correct and expected is not None
            unneeded += correct and expected is None
            print(f"{mark(correct)} {request}\n      {shown}" + ("" if answer.tool_calls else f": {one_line(answer.text)[:160]}"))

        # The whole circle: the program runs the tool and the model uses the result.
        question = {"role": "user", "content": "What is the weather in Oslo?"}
        first = model.ask([question], tools=TOOLS, max_tokens=1024)
        used = False
        if first.tool_calls:
            result = {"role": "tool", "tool_call_id": first.tool_calls[0].id, "content": '{"temperature": -7, "sky": "snow"}'}
            last = model.ask([question, first.message, result], tools=TOOLS, max_tokens=1024)
            used = "7" in last.text and "snow" in last.text.lower()
            print(f"{mark(used)} The answer with the result of the tool: {one_line(last.text)}")
        else:
            print(f"{mark(False)} The model did not call the tool, so there is no result to use.")
    rows.append((MODELS[name]["label"], needed, unneeded, used))
    save("lab04", name, gpu, {"right_call": needed, "of_calls": 8, "no_call": unneeded, "of_no_call": 2, "uses_result": used})

if rows:
    print(f"\n{'':24}{'Right call':>12}{'No call needed':>16}{'Uses the result':>17}")
for label, needed, unneeded, used in rows:
    print(f"{label:24}{needed:>10}/8{unneeded:>14}/2{'yes' if used else 'no':>17}")
