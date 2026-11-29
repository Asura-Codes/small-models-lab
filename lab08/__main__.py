"""Lab 8: put the results of labs 1 to 7 in one table. Missing results are measured first."""

import json
import subprocess
import sys

from smalllab.lab import RESULTS, arguments, need_docker
from smalllab.runtime import MODELS, ROOT, download_size

LABS = [f"lab{i:02d}" for i in range(1, 8)]
NEEDS = {"lab03": "reasoning", "lab04": "tools"}  # a model without this ability is left out of the lab


def load(lab: str, name: str) -> dict | None:
    path = RESULTS / lab / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


names, gpu = arguments(__doc__, ["qwen3.5-2b", "bielik-1.5b"])
if any((load("lab07", name) or {}).get("gpu") != gpu for name in names):
    need_docker()  # better now than after half an hour
if size := download_size(names):
    print(f"The missing models are a download of {size:.1f} GB.")
for lab in LABS:
    usable = [name for name in names if NEEDS.get(lab) is None or MODELS[name][NEEDS[lab]]]
    # A result from the processor and one from the graphics card must not stand in the same table.
    missing = [name for name in usable if (load(lab, name) or {}).get("gpu") != gpu]
    if missing:
        print(f"\n##### {lab}: {', '.join(missing)}")
        if subprocess.run([sys.executable, "-m", lab, *missing, *(["--gpu"] if gpu else [])], cwd=ROOT).returncode:
            raise SystemExit(f"{lab} stopped. Run lab 8 again to continue: finished results are kept.")

HEAD = ["Model", "Writes", "English", "Polish", "Puzzles", "with reasoning", "Tools", "JSON", "Document", "Admits gaps", "Code"]
table = [HEAD]
for name in names:
    speed, language, puzzles, tools, fields, document, code = (load(lab, name) for lab in LABS)
    assert speed and language and fields and document and code
    table.append([
        MODELS[name]["label"],
        f"{speed['writes']:.0f} tok/s",
        f"{language['english']}/{language['of']}",
        f"{language['polish']}/{language['of']}",
        f"{puzzles['off']['right']}/{puzzles['of']}" if puzzles else "-",
        f"{puzzles['on']['right']}/{puzzles['of']}" if puzzles else "-",
        f"{tools['right_call'] + tools['no_call']}/{tools['of_calls'] + tools['of_no_call']}" if tools else "-",
        f"{fields['schema']['right_fields']}/{fields['of_fields']}",
        f"{document['found']}/{document['of_found']}",
        f"{document['admitted']}/{document['of_admitted']}",
        f"{code['passed']}/{code['of']}",
    ])  # fmt: skip

lines = ["| " + " | ".join(row) + " |" for row in table]
lines.insert(1, "|---" + "|---:" * (len(HEAD) - 1) + "|")
text = "\n".join(lines) + "\n"
(RESULTS / "table.md").write_text(text, encoding="utf-8")
print(f"\nMeasured on the {'graphics card' if gpu else 'processor'}:\n\n{text}\nSaved in results/table.md")
