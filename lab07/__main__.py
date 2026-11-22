"""Lab 7: let the model write Python functions and run tests on them in a closed container."""

import ast
import re
import subprocess
import uuid

from smalllab.lab import arguments, mark, need_docker, save
from smalllab.runtime import MODELS, Server

IMAGE = "python:3.14-alpine"
# Task and tests: a call and its result. The model sees the task and the first test only.
TASKS = [
    ("is_palindrome(text: str) -> bool: True if the text reads the same in both directions. Ignore case and everything that is not a letter or digit.",
     [("is_palindrome('A man, a plan, a canal: Panama')", True), ("is_palindrome('tram')", False), ("is_palindrome('')", True), ("is_palindrome('1a2')", False)]),
    ("roman(n: int) -> str: the Roman numeral of a number from 1 to 3999.",
     [("roman(1994)", 'MCMXCIV'), ("roman(4)", 'IV'), ("roman(3999)", 'MMMCMXCIX'), ("roman(40)", 'XL')]),
    ("merge(intervals: list[list[int]]) -> list[list[int]]: join intervals that overlap or touch, sorted by start.",
     [("merge([[1, 3], [2, 6], [8, 10]])", [[1, 6], [8, 10]]), ("merge([])", []), ("merge([[5, 6], [1, 5]])", [[1, 6]]), ("merge([[1, 9], [2, 3]])", [[1, 9]])]),
    ("change(amount: int, coins: list[int]) -> int: the smallest number of coins that gives the amount, or -1 if it is impossible.",
     [("change(11, [1, 2, 5])", 3), ("change(6, [1, 3, 4])", 2), ("change(3, [2])", -1), ("change(0, [1])", 0)]),
    ("balanced(text: str) -> bool: True if all brackets ()[]{} in the text are closed in the right order. Ignore other characters.",
     [("balanced('f(a[0]) {x}')", True), ("balanced('([)]')", False), ("balanced('((')", False), ("balanced(')(')", False)]),
    ("run_length(text: str) -> str: write each group of equal characters as the character and its number.",
     [("run_length('aaabcc')", 'a3b1c2'), ("run_length('')", ''), ("run_length('zzzzzzzzzzzz')", 'z12'), ("run_length('aba')", 'a1b1a1')]),
    ("rotate(matrix: list[list[int]]) -> list[list[int]]: a new matrix, turned by 90 degrees clockwise. It may have different numbers of rows and columns.",
     [("rotate([[1, 2], [3, 4]])", [[3, 1], [4, 2]]), ("rotate([[1, 2, 3]])", [[1], [2], [3]]), ("rotate([[1], [2]])", [[2, 1]])]),
    ("next_leap_year(year: int) -> int: the first leap year after the given year.",
     [("next_leap_year(2024)", 2028), ("next_leap_year(1896)", 1904), ("next_leap_year(1999)", 2000), ("next_leap_year(2099)", 2104)]),
]  # fmt: skip
LIMITS = [
    "--network=none", "--read-only", "--user=65534:65534", "--cap-drop=ALL", "--security-opt=no-new-privileges",
    "--memory=256m", "--memory-swap=256m", "--cpus=1", "--pids-limit=64",
]  # fmt: skip


def code_of(answer: str) -> str:
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", answer, re.DOTALL)
    return "\n\n".join(blocks) if blocks else answer


def example(call: str, expected: object) -> str:
    return f"{call} {'is' if isinstance(expected, bool) else '=='} {expected!r}"


def run_tests(code: str, tests: list[tuple]) -> str:
    """Run the code in a container without network and without files of this computer. Returns '' if all is well.

    The container only returns the results. They are compared here, so the code cannot see what is expected.
    """
    program = f"{code}\n\nprint()\nprint(repr([{', '.join(call for call, _ in tests)}]))\n"
    container = f"small-models-lab-{uuid.uuid4().hex[:12]}"
    command = ["docker", "run", "--rm", "--interactive", "--name", container, *LIMITS, IMAGE, "python", "-I", "-"]
    try:
        done = subprocess.run(command, input=program, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker", "rm", "--force", container], capture_output=True)
        return "stopped after 30 seconds"
    if done.returncode:
        return (done.stderr.strip().splitlines() or ["the program ended with an error"])[-1]
    try:
        results = ast.literal_eval(done.stdout.strip().splitlines()[-1])
        pairs = list(zip(tests, results, strict=True))
    except (ValueError, SyntaxError, TypeError, IndexError, MemoryError, RecursionError):
        return "the program returned no results"
    for (call, expected), result in pairs:
        if type(result) is not type(expected) or result != expected:
            return f"{call} gives {repr(result)[:80]}, expected {expected!r}"
    return ""


names, gpu = arguments(__doc__, ["qwen3.5-4b", "frognano-4b"])
need_docker()
if subprocess.run(["docker", "image", "inspect", IMAGE], capture_output=True).returncode:
    if subprocess.run(["docker", "pull", IMAGE]).returncode:
        raise SystemExit(f"The image {IMAGE} could not be downloaded.")

rows = []
for name in names:
    print(f"\n=== {MODELS[name]['label']}")
    passed, seconds = 0, 0.0
    with Server(name, gpu=gpu) as model:
        for task, tests in TASKS:
            prompt = f"Write this Python function:\n\n{task}\n\nExample: {example(*tests[0])}\n\nReturn only the code in one Python code block."
            answer = model.ask(prompt, max_tokens=1500)
            seconds += answer.seconds
            problem = "cut off at the limit" if answer.finish == "length" else run_tests(code_of(answer.text), tests)
            passed += not problem
            print(f"{mark(not problem)} {task.split('(')[0]}" + (f": {problem}" if problem else ""))
    rows.append((MODELS[name]["label"], passed, seconds))
    save("lab07", name, gpu, {"passed": passed, "of": len(TASKS), "seconds": seconds})

print(f"\n{'':24}{'All tests passed':>18}{'Writing':>10}")
for label, passed, seconds in rows:
    print(f"{label:24}{passed:>16}/{len(TASKS)}{seconds:>8.0f} s")
