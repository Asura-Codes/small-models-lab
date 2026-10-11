"""Lab 1: run a model and measure how fast it reads and writes."""

from smalllab.lab import arguments, one_line, save
from smalllab.runtime import MODELS, Server

QUESTION = "Explain in three sentences why the sky is blue."
FILLER = "The river flows past the old mill and the green fields. " * 120

names, gpu = arguments(__doc__, ["qwen3.5-2b"])
rows = []
for name in names:
    print(f"\n=== {MODELS[name]['label']} ({MODELS[name]['parameters']} billion parameters)")
    with Server(name, gpu=gpu) as model:
        model.ask("Hello", max_tokens=8)  # the first request is slower, so it is not measured
        runs = [model.ask(QUESTION, max_tokens=200) for _ in range(3)]
        print(one_line(runs[0].text))
        # A new long text each time: the server remembers a text that it has already read.
        reading = [model.ask(f"Text {i}. {FILLER}\nWhich building is in the text?", max_tokens=16) for i in range(3)]
        writes = sorted(a.speed for a in runs)[1]
        reads = sorted(a.read_speed for a in reading)[1]
        size = sum(path.stat().st_size for path in model.files.values()) / 1e9
        rows.append((MODELS[name]["label"], size, model.load_seconds, reads, writes))
        save("lab01", name, gpu, {"file_gb": size, "load_seconds": model.load_seconds, "reads": reads, "writes": writes})

print(f"\n{'Model':24}{'File':>9}{'Loading':>10}{'Reads':>14}{'Writes':>14}")
for label, size, load, reads, writes in rows:
    print(f"{label:24}{size:6.1f} GB{load:8.1f} s{reads:8.0f} tok/s{writes:8.1f} tok/s")
