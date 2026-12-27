# Compare small language models

Eight small labs for developers who want to run language models on their own computer. They show how fast a small
model is, what it knows, how it uses tools, writes JSON and code, and where it fails. You can also chat with each
model in the console.

Created by Asura Codes with the support of AI tools.

## Labs

| Topic | Lab | What it shows |
|---|---|---|
| Speed and knowledge | [1](lab01/summary.md) | Run a model and measure its speed |
|  | [2](lab02/summary.md) | The same questions in English and in Polish |
| Thinking and acting | [3](lab03/summary.md) | Reasoning on and off |
|  | [4](lab04/summary.md) | Let the model call a tool |
| Reliable results | [5](lab05/summary.md) | Text to JSON, with and without a schema |
|  | [6](lab06/summary.md) | Answer from a document, or admit a gap |
|  | [7](lab07/summary.md) | Code that has to pass tests |
| Choose a model | [8](lab08/summary.md) | All models in one table |

Start with lab 1. After that you can choose what interests you.

## Models

| Name | Model | Size | Good to know | Licence |
|---|---|---:|---|---|
| `lfm3-1.7b` | LFM3 1.7B | 1.8 GB | made for agents and tools | LFM Open License 1.0 |
| `bielik-1.5b` | Bielik 1.5B v3 | 1.7 GB | made for Polish | Apache 2.0, [terms of use](https://www.bielik.ai/en/terms) |
| `bielik-4.5b` | Bielik 4.5B v3 | 5.1 GB | made for Polish | Apache 2.0, [terms of use](https://www.bielik.ai/en/terms) |
| `qwen3.5-2b` | Qwen 3.5 2B | 2.7 GB | general, sees images | Apache 2.0 |
| `qwen3.5-4b` | Qwen 3.5 4B | 4.8 GB | general, sees images | Apache 2.0 |
| `nemotron-3-nano-4b` | Nemotron 3 Nano 4B | 4.2 GB | general, tools | NVIDIA Nemotron Open Model License |
| `frognano-4b` | FrogNano 4B | 4.6 GB | coding agent, trained from Qwen 3.5 4B | Apache 2.0 |
| `granite-4.2-3b` | Granite 4.2 3B | 3.9 GB | general, tools | Apache 2.0 |
| `minicpm5-2b` | MiniCPM5 2B | 2.7 GB | general, tools | Apache 2.0 |
| `aion-1.0-2.3b` | Aion 1.0 Instruct 2.3B | 2.4 GB | text work on Windows | MIT |
| `lfm3-omni-2b` | LFM3 Omni 2B | 2.4 GB | sees, hears and speaks | LFM Open License 1.0 |

All models run with 8 bits per parameter (`Q8_0`), so that the comparison is fair. A model is downloaded when you use
it for the first time. The exact files and their checksums are in [models.json](models.json).

## Results

| Model | Writes | English | Polish | Puzzles | with reasoning | Tools | JSON | Document | Admits gaps | Code |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| LFM3 1.7B | 120 tok/s | 16/20 | 10/20 | 9/10 | 9/10 | 10/10 | 25/25 | 1/6 | 4/4 | 8/8 |
| Bielik 1.5B v3 | 156 tok/s | 13/20 | 14/20 | - | - | - | 21/25 | 5/6 | 4/4 | 6/8 |
| Bielik 4.5B v3 | 58 tok/s | 18/20 | 18/20 | - | - | - | 25/25 | 5/6 | 4/4 | 7/8 |
| Qwen 3.5 2B | 113 tok/s | 15/20 | 8/20 | 4/10 | 3/10 | 10/10 | 25/25 | 5/6 | 4/4 | 5/8 |
| Qwen 3.5 4B | 60 tok/s | 20/20 | 20/20 | 10/10 | 9/10 | 10/10 | 25/25 | 6/6 | 4/4 | 7/8 |
| Nemotron 3 Nano 4B | 64 tok/s | 17/20 | 11/20 | 5/10 | 10/10 | 10/10 | 23/25 | 5/6 | 4/4 | 8/8 |
| FrogNano 4B | 61 tok/s | 20/20 | 19/20 | 10/10 | 9/10 | 10/10 | 25/25 | 6/6 | 4/4 | 8/8 |
| Granite 4.2 3B | 76 tok/s | 17/20 | 12/20 | 7/10 | 10/10 | 8/10 | 25/25 | 5/6 | 4/4 | 8/8 |
| MiniCPM5 2B | 97 tok/s | 16/20 | 6/20 | 9/10 | 10/10 | 8/10 | 22/25 | 5/6 | 4/4 | 8/8 |
| Aion 1.0 Instruct 2.3B | 111 tok/s | 19/20 | 8/20 | - | - | 8/10 | 23/25 | 5/6 | 4/4 | 5/8 |
| LFM3 Omni 2B | 127 tok/s | 18/20 | 15/20 | - | - | 9/10 | 25/25 | 6/6 | 3/4 | 8/8 |

Measured on a laptop with an NVIDIA RTX 5050 graphics card (8 GB) and the Vulkan version of llama.cpp b13733. Between
two runs, the speeds differed by up to 16 percent and the scores not at all. On a processor, writing is several times
slower. `-` means that the lab left the model out: labs 3 and 4 need a reasoning
mode and a place for tools.

What the columns mean:

| Column | What it counts |
|---|---|
| Writes | Tokens per second, the middle of three runs. A token is a word or a part of a word |
| English, Polish | Right answers to the same 20 questions about facts, asked in each language. An answer with more than 20 words does not count, even if it contains the right word |
| Puzzles, with reasoning | Right results of 10 puzzles, first without and then with reasoning |
| Tools | 8 requests that need a tool with the right arguments, and 2 that need none |
| JSON | Right fields in 5 orders with 5 fields each, with a schema |
| Document | Right answers to 6 questions about a text |
| Admits gaps | 4 questions that the text does not answer, and the model says so |
| Code | Python functions, out of 8, that pass all their tests |

The Polish column counts the right answers to 20 questions. It does not measure how well a model writes Polish. The
tests are small, and each question was asked once, so a difference of one or two points says little.

- **All-round:** Qwen 3.5 4B and FrogNano 4B have the most right answers. FrogNano also passed all code tasks.
- **Long answers:** LFM3 1.7B often writes more than 20 words in Polish, which explains most of its lost points there.
- **Questions in Polish:** Qwen 3.5 4B, FrogNano 4B and Bielik 4.5B know most answers. Of the smallest models, LFM3
  Omni 2B and Bielik 1.5B do best, and Bielik 1.5B is the only model with more right answers in Polish than in
  English.
- **Reasoning:** it helps Nemotron and Granite most. Qwen 3.5 2B gets stuck in its own thoughts.
- **Documents:** LFM3 1.7B is too careful and says that the answer is missing. Lab 6 shows how one sentence changes
  that.

## Requirements

- Windows 10 or 11
- [Python](https://www.python.org/downloads/windows/) 3.12 or later
- [PowerShell 7](https://learn.microsoft.com/powershell/scripting/install/install-powershell-on-windows). The command is
  `pwsh`.
- 8 GB of free memory, and up to 6 GB of disk space per model
- [Docker Desktop](https://docs.docker.com/desktop/setup/install/windows-install/) for labs 7 and 8. It must be running
  before you start them.
- [ffmpeg](https://ffmpeg.org/) only for speech in other formats than WAV

A graphics card is not needed, only faster. With 8 GB of graphics memory, every model fits. You should be able to read
simple Python code.

## Run a lab

```powershell
git clone https://github.com/Asura-Codes/small-models-lab.git
cd small-models-lab
./setup.ps1
./.venv/Scripts/Activate.ps1
python -m lab01
```

The first run downloads [llama.cpp](https://github.com/ggml-org/llama.cpp) and a model of 2.7 GB, and shows the progress.
Each lab has a default model. You can also choose the models and the graphics card:

```powershell
python -m lab02 qwen3.5-2b bielik-1.5b --gpu
```

The labs were tested on Windows 11. On another system, install llama.cpp yourself and set `LLAMA_SERVER` to the path
of `llama-server`. This was not tested.

## Use Visual Studio Code

Open `SmallModels.code-workspace` and install the recommended extensions. *Terminal > Run Task* shows one task per lab,
for example `Lab 01: Run`, and tasks for the chat and the server. They ask where the model should run. Start with the
task `Set up` if you have not run `setup.ps1`.

To go through a lab step by step, open its `__main__.py`, click left of a line number to set a breakpoint, choose `Lab` in
*Run and Debug* and press F5.

## Chat in the console

```powershell
python chat.py qwen3.5-2b
```

| Command | What it does |
|---|---|
| `/model` | change the model and keep the conversation |
| `/think` | switch reasoning on or off |
| `/image <file>` | ask about a picture (Qwen 3.5 and LFM3 Omni) |
| `/audio <file>` | ask about a recording (LFM3 Omni) |
| `/speak` | read answers aloud (LFM3 Omni) |
| `/help` | show all commands |

Ctrl+C stops a long answer.

## Use a model in other programs

```powershell
python serve.py lfm3-omni-2b
```

Programs that speak the OpenAI API can then use `http://127.0.0.1:8080/v1` for chat, images, transcription and speech.
The same address without `/v1` opens a chat in the browser. In Python, with the package `openai`:

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8080/v1", api_key="any")
answer = client.chat.completions.create(model="any", messages=[{"role": "user", "content": "Hello!"}])
print(answer.choices[0].message.content)
```

Programs in a Docker container use `http://host.docker.internal:8080/v1`. The server runs one model and answers one
request after the other. For long texts or agents, add for example `--context 16384`; this needs more memory.

## Learn with an AI teacher

Open the repository in a coding agent and write "teach me". [AGENTS.md](AGENTS.md) tells the agent to act as a
teacher: it asks what you expect, lets you run the lab, gives you an exercise and helps with hints instead of
solutions.

`AGENTS.md` is an open format that many coding agents read. If yours does not, write "read AGENTS.md and teach me". An
agent can make mistakes; the output on your computer is what counts.

The labs work without an agent too.

## Questions

**The download stopped. Do I have to start again?** A finished file is kept. A file that was not finished starts again.

**`serve.py` says "Port 8080 is in use".** Choose another one: `python serve.py qwen3.5-2b --port 8081`.

**Can I add my own model?** Yes, if llama.cpp supports it. Add an entry to `models.json` with the address, the size and the
SHA-256 checksum of a GGUF file, and say what the model can do.

**The chat stops without an answer.** With reasoning, a small model can repeat a thought until its memory is full. Use
`/think` to switch reasoning off, and `/new` to start again.

**PowerShell says that `setup.ps1` is not digitally signed.** This happens if you downloaded a ZIP file. Run
`Get-ChildItem -Recurse | Unblock-File` in the folder of the repository, or use `git clone`.

**How do I remove everything?** Delete the folder: models, llama.cpp and the Python packages are inside. If you ran lab 7,
`docker image rm python:3.14-alpine` removes its image.

## Good to know

- The server accepts connections only from your own computer. Every program on it can use the model; websites that you
  visit in the browser cannot.
- Small models are often wrong and sound sure. Check important answers.
- The tests are small. They show differences between the models, not a ranking.
- `SMALL_MODELS_DIR` sets another folder for the models.

## Licence

The code is under the [MIT licence](LICENSE). Each model has its own licence. The LFM Open License limits commercial
use by companies with a yearly revenue of 10 million US dollars or more. Read the licence of a model before you use it
at work.
