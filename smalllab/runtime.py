"""Download llama.cpp and the models, and run a model on a local server that speaks the OpenAI API."""

import ctypes
import hashlib
import json
import os
import re
import secrets
import shutil
import socket
import struct
import subprocess
import sys
import time
import urllib.request
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "models.json").read_text(encoding="utf-8"))
MODELS = CONFIG["models"]

# SMALL_MODELS_DIR: another folder for the models. LLAMA_SERVER: your own llama-server program.
MODELS_DIR = Path(os.environ.get("SMALL_MODELS_DIR", ROOT / "models"))
TOOLS_DIR = ROOT / "tools"
THREADS = max(1, (os.cpu_count() or 2) // 2)


def download(url: str, target: Path, sha256: str) -> None:
    """Load a file and check that it is exactly the expected one."""
    target.parent.mkdir(parents=True, exist_ok=True)
    part = target.with_name(target.name + ".part")
    digest = hashlib.sha256()
    request = urllib.request.Request(url, headers={"User-Agent": "small-models-lab"})
    with urllib.request.urlopen(request, timeout=60) as response, open(part, "wb") as out:
        total, done = int(response.headers.get("Content-Length", 0)), 0
        while block := response.read(1 << 20):
            out.write(block)
            digest.update(block)
            done += len(block)
            print(f"\r{target.name}: {done / 1e9:.2f} of {total / 1e9:.2f} GB", end="", flush=True)
    print()
    if digest.hexdigest() != sha256:
        part.unlink()
        raise RuntimeError(f"{target.name}: the checksum is wrong, the file was removed")
    part.replace(target)


def server_program() -> Path:
    if own := os.environ.get("LLAMA_SERVER"):
        return Path(own)
    info = CONFIG["llama_cpp"]
    folder = TOOLS_DIR / f"llama-{info['version']}"
    if not folder.exists():
        if sys.platform != "win32":
            raise RuntimeError("Set LLAMA_SERVER to the path of your llama-server program.")
        archive = TOOLS_DIR / f"{folder.name}.zip"
        download(info["url"], archive, info["sha256"])
        unpacked = folder.with_name(folder.name + ".part")
        shutil.rmtree(unpacked, ignore_errors=True)
        with zipfile.ZipFile(archive) as z:
            z.extractall(unpacked)
        unpacked.replace(folder)
        archive.unlink()
    return next(folder.rglob("llama-server.exe"))


def graphics_card() -> str:
    """The device for --gpu. Laptops often list the slower built-in graphics first, so an NVIDIA card is preferred."""
    result = subprocess.run([server_program(), "--list-devices"], capture_output=True, text=True, errors="replace")
    cards = re.findall(r"^\s*(\w+\d+): (.+?) \(\d+ MiB", result.stdout + result.stderr, re.MULTILINE)
    if not cards:
        raise SystemExit("No supported graphics card was found. Run it without --gpu.")
    return next((device for device, label in cards if "NVIDIA" in label), cards[0][0])


def model_files(name: str) -> dict[str, Path]:
    """Paths of the files of a model. Missing files are loaded first."""
    if name not in MODELS:
        raise SystemExit(f"Unknown model {name!r}. Known models: {', '.join(MODELS)}")
    paths = {}
    for part in ("model", "projector"):
        if info := MODELS[name].get(part):
            path = MODELS_DIR / info["file"]
            if not path.exists() or path.stat().st_size != info["size"]:
                download(info["url"], path, info["sha256"])
            paths[part] = path
    return paths


def download_size(names: list[str]) -> float:
    """Gigabytes that are still missing for these models."""
    files = [info for name in names for part in ("model", "projector") if (info := MODELS[name].get(part))]
    return sum(info["size"] for info in files if not (MODELS_DIR / info["file"]).exists()) / 1e9


def split_thoughts(text: str) -> tuple[str, str]:
    """Separate thoughts and answer. Some models write <think> into the answer although reasoning is off."""
    if "</think>" in text:
        thoughts, _, answer = text.rpartition("</think>")
    elif text.lstrip().startswith("<think>"):  # cut off before the answer began
        thoughts, answer = text, ""
    else:
        thoughts, answer = "", text
    return thoughts.replace("<think>", "").strip(), answer.strip()


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def end_with_this_program(process: subprocess.Popen) -> None:
    """Windows: stop the server when Python ends, also after a crash or a stop in the debugger."""
    if sys.platform != "win32":
        return
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = ctypes.c_void_p
    kernel.SetInformationJobObject.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_uint32]
    kernel.AssignProcessToJobObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    job = kernel.CreateJobObjectW(None, None)
    limits = ctypes.create_string_buffer(144)  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
    struct.pack_into("I", limits, 16, 0x2000)  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    kernel.SetInformationJobObject(job, 9, limits, 144)
    kernel.AssignProcessToJobObject(job, int(process._handle))  # type: ignore[attr-defined]


@dataclass
class Answer:
    text: str
    reasoning: str = ""
    tool_calls: list = field(default_factory=list)
    tokens: int = 0  # tokens the model wrote, reasoning included
    speed: float = 0.0  # tokens per second while writing
    read_speed: float = 0.0  # tokens per second while reading the question
    seconds: float = 0.0  # from the request to the end of the answer
    finish: str = ""  # "length" means: cut off at the token limit
    message: dict = field(default_factory=dict)  # to continue the conversation


class Server:
    """Runs one model: `with Server("qwen3.5-2b") as model: print(model.ask("Hello").text)`"""

    def __init__(self, name: str, gpu: bool = False, context: int = 8192, port: int | None = None):
        self.name, self.gpu, self.port = name, gpu, port or free_port()
        self.files = model_files(name)
        self.key = secrets.token_hex(16)  # without it, a web page in your browser could use the model too
        self.args = [
            str(server_program()), "--model", str(self.files["model"]), "--alias", name,
            "--host", "127.0.0.1", "--port", str(self.port), "--api-key", self.key,
            "--ctx-size", str(context), "--parallel", "1", "--threads", str(THREADS),
        ]  # fmt: skip
        # The template of some models has no place for tools. With --jinja, llama.cpp then also refuses a JSON schema.
        self.args.append("--jinja" if MODELS[name]["tools"] else "--no-jinja")
        if "projector" in self.files:
            self.args += ["--mmproj", str(self.files["projector"])]
        if gpu:
            self.args += ["--device", graphics_card()]
        else:
            self.args += ["--device", "none", "--n-gpu-layers", "0", "--no-mmproj-offload"]
        if MODELS[name]["speaks"]:
            self.args += ["--tts-lang", "en", "--tts-voice", "female"]
        self.url = f"http://127.0.0.1:{self.port}/v1"
        self.log = ROOT / "logs" / f"{name}-{self.port}.log"

    def __enter__(self) -> "Server":
        self.log.parent.mkdir(exist_ok=True)
        start = time.perf_counter()
        with open(self.log, "wb") as log:
            self.process = subprocess.Popen(self.args, stdout=log, stderr=log, stdin=subprocess.DEVNULL)
        end_with_this_program(self.process)
        try:
            self._wait_until_ready()
        except BaseException:
            self.stop()
            raise
        self.load_seconds = time.perf_counter() - start
        self.client = OpenAI(base_url=self.url, api_key=self.key, timeout=1800, max_retries=0)
        return self

    def __exit__(self, *_) -> None:
        self.stop()
        self.log.unlink(missing_ok=True)

    def _wait_until_ready(self) -> None:
        for _ in range(600):
            if self.process.poll() is not None:
                raise RuntimeError(f"The server stopped. The reason is at the end of {self.log}")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{self.port}/health", timeout=2):
                    return
            except OSError:
                time.sleep(0.2)
        raise RuntimeError(f"The server did not become ready. See {self.log}")

    def stop(self) -> None:
        self.process.terminate()
        self.process.wait()

    def ask(self, prompt: str | list, think: bool = False, max_tokens: int = 1024, **options) -> Answer:
        """Ask with a text or a list of messages. The same question gives the same answer (temperature 0)."""
        messages = [{"role": "user", "content": prompt}] if isinstance(prompt, str) else prompt
        options.setdefault("temperature", 0)
        start = time.perf_counter()
        reply = self.client.chat.completions.create(
            model=self.name, messages=messages, max_tokens=max_tokens, seed=1,
            extra_body={"chat_template_kwargs": {"enable_thinking": think}}, **options,
        )  # fmt: skip
        choice = reply.choices[0]
        extra = choice.message.model_extra or {}
        timings = (reply.model_extra or {}).get("timings", {})
        thoughts, text = split_thoughts(choice.message.content or "")
        return Answer(
            text=text,
            reasoning=(extra.get("reasoning_content") or thoughts).strip(),
            tool_calls=choice.message.tool_calls or [],
            tokens=reply.usage.completion_tokens if reply.usage else 0,
            speed=timings.get("predicted_per_second", 0.0),
            read_speed=timings.get("prompt_per_second", 0.0),
            seconds=time.perf_counter() - start,
            finish=choice.finish_reason,
            message=choice.message.model_dump(exclude_none=True),
        )
