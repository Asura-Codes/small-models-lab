# Lab 02: The same questions in English and in Polish

A model gets 20 short questions in English and the same 20 in Polish. The program compares each answer with a list of
accepted words.

## Key points

- A small model can know a fact in one language and not in the other.
- Bielik was made for Polish. The smallest one gives more right answers in Polish than in English, Qwen 3.5 2B does
  the opposite.
- Ten questions are general knowledge and ten are about Poland.
- An answer with more than 20 words is marked `LONG` and does not count: it can name several possibilities.

## Output

```text
ok    Who wrote Hamlet? -> William Shakespeare.
WRONG Kto napisał Hamleta? -> Hamlet został napisany przez angielskiego dramaturga **Williama Shakespea**.

Correct answers            English    Polish
Qwen 3.5 2B                  15/20      8/20
Bielik 1.5B v3               13/20     14/20
```

## Notes

The Polish column counts the right answers to 20 questions. It does not measure how well a model writes Polish:
grammar, style and longer texts are not checked. Twenty questions show a tendency, not a precise value. A list of
accepted words can be wrong too: read the answers, not only the numbers. Do not use a small model as an encyclopedia.
