"""Chat with a model in the console. usage: python chat.py [model] [--gpu]"""

import argparse
import base64
import io
import sys
import time
from pathlib import Path

from smalllab.runtime import MODELS, Server

HELP = """\
/model [name]    change the model and keep the conversation
/think           switch reasoning on or off
/image <file>    add a picture to your next message (.png, .jpg)
/audio <file>    add a recording to your next message (.wav, .mp3)
/speak           read answers aloud, on or off
/system <text>   tell the model how to behave and start again
/new             start a new conversation
/help            this list
/quit            leave"""
DIM, BOLD, OFF = ("\033[2m", "\033[1m", "\033[0m") if sys.stdout.isatty() else ("", "", "")


def pick_model() -> str:
    names = list(MODELS)
    print("Which model do you want to talk to?\n")
    for i, name in enumerate(names, 1):
        print(f"{i:3}  {MODELS[name]['label']:24} {MODELS[name]['note']}")
    while True:
        choice = input("\nNumber: ").strip()
        if choice.isdigit() and 1 <= int(choice) <= len(names):
            return names[int(choice) - 1]


def attachment(kind: str, file: str) -> dict:
    path = Path(file.strip("\"' "))
    data = base64.b64encode(path.read_bytes()).decode()
    suffix = path.suffix.lower().lstrip(".")
    if kind == "image":
        mime = {"jpg": "jpeg"}.get(suffix, suffix)
        return {"type": "image_url", "image_url": {"url": f"data:image/{mime};base64,{data}"}}
    return {"type": "input_audio", "input_audio": {"data": data, "format": suffix}}


def speak(server: Server, text: str) -> None:
    if sys.platform != "win32":
        print("(Reading aloud works only on Windows.)")
        return
    import winsound

    sound = server.client.audio.speech.create(model=server.name, voice="female", input=text, response_format="wav")
    winsound.PlaySound(io.BytesIO(sound.read()).getvalue(), winsound.SND_MEMORY)


def stream_answer(server: Server, messages: list, think: bool) -> str:
    """Print the answer while the model writes it. Ctrl+C stops the answer, not the program."""
    text, tokens, start, first, in_reasoning, finish = "", 0, time.perf_counter(), None, False, None
    stream = server.client.chat.completions.create(
        model=server.name, messages=messages, stream=True,
        extra_body={"chat_template_kwargs": {"enable_thinking": think}},
    )  # fmt: skip
    try:
        for chunk in stream:
            if not chunk.choices:
                continue
            finish = chunk.choices[0].finish_reason or finish
            delta = chunk.choices[0].delta
            thought = (delta.model_extra or {}).get("reasoning_content")
            if not thought and not delta.content:
                continue
            first = first or time.perf_counter()
            tokens += 1
            if thought:
                in_reasoning = True
                print(f"{DIM}{thought}{OFF}", end="", flush=True)
            if delta.content:
                if in_reasoning:
                    print("\n")
                    in_reasoning = False
                text += delta.content
                print(delta.content, end="", flush=True)
    except KeyboardInterrupt:
        print(" [stopped]", end="")
    finally:
        stream.close()
    if finish == "length":
        print("\n[The memory of the model is full, so the answer stops here. /new starts a new conversation.]", end="")
    if first:
        writing = max(time.perf_counter() - first, 0.001)
        print(f"\n{DIM}({first - start:.1f} s until the first word, about {tokens / writing:.0f} tokens/s){OFF}")
    return text


def without_attachments(messages: list) -> list:
    """Another model may not see or hear, so only the text of the conversation is kept."""
    return [
        {**m, "content": " ".join(p["text"] for p in m["content"] if p["type"] == "text")} if isinstance(m["content"], list) else m
        for m in messages
    ]


def chat(name: str, gpu: bool, messages: list) -> str | None:
    """Talk to one model. Returns the name of the next model, or None at the end."""
    info, think, loud, parts = MODELS[name], False, False, []
    print(f"\nLoading {info['label']} ...")
    with Server(name, gpu=gpu) as server:
        print(f"{BOLD}{info['label']}{OFF} is ready after {server.load_seconds:.1f} s. /help shows the commands.")
        while True:
            try:
                line = input(f"\n{BOLD}You:{OFF} ").strip()
            except (EOFError, KeyboardInterrupt):
                return None
            command, _, value = line.partition(" ")
            value = value.strip()
            if not line:
                continue
            if command == "/quit":
                return None
            if command == "/help":
                print(HELP)
            elif command == "/new":
                messages[:] = [m for m in messages if m["role"] == "system"]
                parts = []
                print("New conversation.")
            elif command == "/system":
                messages[:] = [{"role": "system", "content": value}] if value else []
                print("New conversation with this instruction." if value else "Instruction removed.")
            elif command == "/model":
                new = value or pick_model()
                if new in MODELS:
                    messages[:] = without_attachments(messages)
                    return new
                print("Unknown model. Known models:", ", ".join(MODELS))
            elif command == "/think":
                think = info["reasoning"] and not think
                print(f"Reasoning is {'on' if think else 'off'}." if info["reasoning"] else "This model has no reasoning mode.")
            elif command == "/speak":
                loud = info["speaks"] and not loud
                print(f"Reading aloud is {'on' if loud else 'off'}." if info["speaks"] else "Only lfm3-omni-2b can speak.")
            elif command in ("/image", "/audio"):
                kind = command[1:]
                able = [n for n, m in MODELS.items() if m["sees" if kind == "image" else "hears"]]
                if name not in able:
                    print(f"This model cannot do that. Try /model with: {', '.join(able)}")
                    continue
                try:
                    parts.append(attachment(kind, value))
                    print("Added. Write your question about it.")
                except OSError as error:
                    print(f"The file cannot be read: {error}")
            elif command.startswith("/"):
                print("Unknown command. /help shows the list.")
            else:
                content = [*parts, {"type": "text", "text": line}] if parts else line
                messages.append({"role": "user", "content": content})
                parts = []
                print(f"\n{BOLD}{info['label']}:{OFF} ", end="", flush=True)
                try:
                    text = stream_answer(server, messages, think)
                    messages.append({"role": "assistant", "content": text})
                    if loud and text:
                        speak(server, text)
                except Exception as error:  # the chat goes on after a failed request
                    messages.pop()
                    print(f"\nThe server refused the request: {error}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with a small model on your own computer.")
    parser.add_argument("model", nargs="?", choices=MODELS, metavar="model", help=", ".join(MODELS))
    device = parser.add_mutually_exclusive_group()
    device.add_argument("--cpu", action="store_true", help="use the processor (default)")
    device.add_argument("--gpu", action="store_true", help="use the graphics card")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    sys.stdin.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    messages: list = []
    try:
        name: str | None = args.model or pick_model()
        while name:
            name = chat(name, args.gpu, messages)
    except (EOFError, KeyboardInterrupt):
        pass
    print("\nGoodbye.")


if __name__ == "__main__":
    main()
