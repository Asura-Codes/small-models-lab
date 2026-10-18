# Lab 03: Reasoning on and off

Some models can write down their thoughts before they answer. The lab gives ten puzzles to the same model, first
without and then with reasoning.

## Key points

- `enable_thinking` in the request switches reasoning on or off. The thoughts arrive in a separate field.
- Nemotron 3 Nano answers at once without reasoning and solves 5 of 10. With reasoning it solves all of them, but
  writes about 30 times as many tokens.
- Reasoning is not always better. Try `qwen3.5-2b`: it often repeats the same thought until the limit of 4096 tokens
  and never gives an answer. This takes several minutes, on the processor more than half an hour.

## Output

```text
WRONG What is 47 * 36 - 58 * 19? -> 10, expected 590 (6 tokens)
ok    What is 47 * 36 - 58 * 19? -> 590, expected 590 (<n> tokens)

                                     Reasoning off              Reasoning on
Nemotron 3 Nano 4B            5/10, <time> s, 56 tok  10/10, <time> s, 1646 tok
```

## Notes

The program reads the number after `Answer:`. A model that solves the puzzle but forgets this line gets no point. Some
models write down thoughts although reasoning is off; the program separates them from the answer.
