# Lab 01: Run a model and measure its speed

The lab starts a model on your computer, asks it a question and measures how fast it reads and writes.

## Key points

- `llama-server` runs the model. The program talks to it over HTTP, in the same format as the OpenAI API.
- A model reads and writes tokens, which are words or parts of words.
- Reading is much faster than writing: a text is read in large blocks, but written one token after the other.
- The parameters are stored with 8 bits each (`Q8_0`), so a file has about one gigabyte per billion parameters.

## Output

```text
Model                        File   Loading         Reads        Writes
Qwen 3.5 2B                2.7 GB  <time> s  <speed> tok/s  <speed> tok/s
```

## Notes

Your numbers depend on the computer, the power mode and other programs. The lab uses half of the processor threads.
The size includes the part that reads images. The lab says nothing about the quality of the answers.
