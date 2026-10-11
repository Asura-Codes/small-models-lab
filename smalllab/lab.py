"""What all labs share: the command line, the check of short answers and the saved results."""

import argparse
import json
import re
import subprocess
import sys

from smalllab.runtime import MODELS, ROOT

RESULTS = ROOT / "results"


def arguments(description: str, default: list[str]) -> tuple[list[str], bool]:
    """Read the models and --gpu from the command line."""
    parser = argparse.ArgumentParser(description=description, epilog="Models: " + ", ".join(MODELS))
    parser.add_argument("models", nargs="*", metavar="model", help=f"names, or `all` (default: {' '.join(default)})")
    device = parser.add_mutually_exclusive_group()
    device.add_argument("--cpu", action="store_true", help="use the processor (default)")
    device.add_argument("--gpu", action="store_true", help="use the graphics card")
    args = parser.parse_args()
    names = list(MODELS) if args.models == ["all"] else args.models or default
    if unknown := [name for name in names if name not in MODELS]:
        parser.error(f"unknown model {', '.join(unknown)}")
    sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)  # type: ignore[union-attr]
    return names, args.gpu


def need_docker() -> None:
    try:
        answers = subprocess.run(["docker", "info", "--format", "{{.ID}}"], capture_output=True).returncode == 0
    except OSError:
        answers = False
    if not answers:
        raise SystemExit("Docker does not answer. Install it or start Docker Desktop, and try again.\nCode from a model must not run directly on your computer.")


def mentions(answer: str, accepted: list[str]) -> bool:
    """True if the answer contains an accepted word. `Mickiewicz*` also accepts other endings, as Polish needs them."""
    for word in accepted:
        end = r"\w*" if word.endswith("*") else ""
        if re.search(rf"(?<!\w){re.escape(word.rstrip('*'))}{end}(?!\w)", answer, re.IGNORECASE):
            return True
    return False


def one_line(text: str) -> str:
    return " ".join(text.split()) or "(empty answer)"


def mark(correct: bool) -> str:
    return "ok   " if correct else "WRONG"


def save(lab: str, model: str, gpu: bool, values: dict) -> None:
    """Keep the result for the comparison in lab 8."""
    folder = RESULTS / lab
    folder.mkdir(parents=True, exist_ok=True)
    data = {"model": model, "gpu": gpu, **values}
    (folder / f"{model}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
