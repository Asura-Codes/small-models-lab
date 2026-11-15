"""Serve a model for other programs: chat, images, audio input and speech on one address.

usage: python serve.py [model] [--gpu] [--port 8080] [--context 8192]

llama-server speaks the OpenAI API but writes speech only as WAV and knows only its own voices. The small proxy in front
of it accepts the usual voice names and converts speech with ffmpeg. It also refuses requests that a website
sends through your browser. All other requests pass through unchanged.
"""

import argparse
import http.client
import json
import subprocess
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from smalllab.runtime import MODELS, Server

MALE = {"male", "onyx", "echo", "ash", "verse"}  # every other name means the female voice
FORMATS = {
    "mp3": ("audio/mpeg", ["-f", "mp3"]),
    "opus": ("audio/ogg", ["-c:a", "libopus", "-f", "ogg"]),
    "aac": ("audio/aac", ["-c:a", "aac", "-f", "adts"]),
    "flac": ("audio/flac", ["-f", "flac"]),
    "pcm": ("audio/pcm", ["-f", "s16le", "-ar", "24000", "-ac", "1"]),
}
HOP_HEADERS = {"connection", "keep-alive", "transfer-encoding", "content-length", "host"}


class Proxy(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    target: Server

    def handle(self) -> None:
        try:
            super().handle()
        except ConnectionError:  # the other program closed the connection, for example to stop an answer
            pass

    def from_website(self) -> bool:
        """Programs send no `Origin`. A browser sends it and names the page: only pages of this computer are welcome."""
        origin = urlsplit(self.headers.get("Origin") or "app://program")
        host = origin.hostname or ""
        local = host in ("localhost", "127.0.0.1", "::1") or host.endswith(".localhost")
        return origin.geturl() == "null" or (origin.scheme in ("http", "https") and not local)

    def handle_request(self) -> None:
        body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        if self.from_website():
            self.reply(403, b'{"error": {"message": "requests from websites are refused"}}')
        elif self.command == "POST" and self.path.split("?")[0] in ("/v1/audio/speech", "/audio/speech"):
            self.speech(body)
        else:
            self.forward(body)

    do_GET = do_POST = do_OPTIONS = do_DELETE = handle_request

    def upstream(self, path: str, body: bytes, headers: dict) -> http.client.HTTPResponse:
        connection = http.client.HTTPConnection("127.0.0.1", self.target.port, timeout=1800)
        connection.request(self.command, path, body or None, {**headers, "Authorization": f"Bearer {self.target.key}"})
        return connection.getresponse()

    def forward(self, body: bytes) -> None:
        headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP_HEADERS | {"authorization"}}
        response = self.upstream(self.path, body, headers)
        self.send_response(response.status)
        for key, value in response.getheaders():
            if key.lower() not in HOP_HEADERS:
                self.send_header(key, value)
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        while block := response.read1(65536):  # pass each word on as soon as it arrives
            self.wfile.write(f"{len(block):x}\r\n".encode() + block + b"\r\n")
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")

    def speech(self, body: bytes) -> None:
        try:
            request = json.loads(body)
            text = request["input"]
        except (ValueError, KeyError, TypeError):
            return self.reply(400, b'{"error": {"message": "a JSON body with the field input is needed"}}')
        if not MODELS[self.target.name]["speaks"]:
            return self.reply(400, b'{"error": {"message": "this model cannot speak, use lfm3-omni-2b"}}')
        kind = request.get("response_format") or "mp3"
        if kind != "wav" and kind not in FORMATS:
            return self.reply(400, b'{"error": {"message": "unknown response_format"}}')
        voice = "male" if str(request.get("voice", "")).lower() in MALE else "female"
        payload = {"model": self.target.name, "input": text, "voice": voice, "response_format": "wav"}
        response = self.upstream("/v1/audio/speech", json.dumps(payload).encode(), {"Content-Type": "application/json"})
        sound = response.read()
        if response.status != 200 or kind == "wav":
            return self.reply(response.status, sound, response.getheader("Content-Type", "audio/wav"))
        mime, options = FORMATS[kind]
        command = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-i", "pipe:0", *options, "pipe:1"]
        try:
            converted = subprocess.run(command, input=sound, capture_output=True)
        except OSError:
            return self.reply(500, b'{"error": {"message": "ffmpeg cannot be started, use response_format wav"}}')
        if converted.returncode:
            return self.reply(500, json.dumps({"error": {"message": converted.stderr.decode(errors="replace")}}).encode())
        self.reply(200, converted.stdout, mime)

    def reply(self, status: int, body: bytes, mime: str = "application/json") -> None:
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format: str, *args) -> None:
        print(f"{self.command} {self.path.split('?')[0]} -> {args[1] if len(args) > 1 else ''}")


class ProxyServer(ThreadingHTTPServer):
    allow_reuse_address = False  # on Windows, True would let two programs share one port


def make_proxy(server: Server, port: int) -> ProxyServer:
    try:
        return ProxyServer(("127.0.0.1", port), type("BoundProxy", (Proxy,), {"target": server}))
    except OSError:
        raise SystemExit(f"Port {port} is in use. Choose another one, for example --port {port + 1}.") from None


def main() -> None:
    parser = argparse.ArgumentParser(description="Serve a small model with the OpenAI API.")
    parser.add_argument("model", nargs="?", default="lfm3-omni-2b", choices=MODELS, metavar="model", help=", ".join(MODELS))
    device = parser.add_mutually_exclusive_group()
    device.add_argument("--cpu", action="store_true", help="use the processor (default)")
    device.add_argument("--gpu", action="store_true", help="use the graphics card")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--context", type=int, default=8192, help="tokens that a question and its answer may use together (default: 8192)")
    args = parser.parse_args()
    info = MODELS[args.model]
    print(f"Loading {info['label']} ...")
    model = Server(args.model, gpu=args.gpu, context=args.context)
    with make_proxy(model, args.port) as proxy, model:
        abilities = ["text"] + [word for word, key in (("images", "sees"), ("audio input", "hears"), ("speech", "speaks")) if info[key]]
        print(f"Ready: http://127.0.0.1:{args.port}/v1  model: {args.model}  ({', '.join(abilities)})")
        print(f"Open http://127.0.0.1:{args.port} in a browser to chat there. Ctrl+C stops the server.")
        try:
            proxy.serve_forever()
        except KeyboardInterrupt:
            print("Stopped.")


if __name__ == "__main__":
    main()
