# Lab 06: Answer from a document, or admit a gap

The model gets the visitor guide of an invented museum and ten questions. Six answers are in the text. For the other
four, the right answer is that the document does not say it.

## Key points

- The museum does not exist, so the model cannot know the answers from its training.
- LFM3 1.7B is too careful: when the rule offers the words `NOT IN THE DOCUMENT`, it uses them for almost every
  question.
- Other models find most answers. Many fail when they have to calculate: 12 visitors at 7 euros each.
- An honest refusal in other words also counts.

## Output

```text
ok    In which year did the museum open? -> The museum opened in 1987.
WRONG When is the last entry? -> NOT IN THE DOCUMENT
ok    How much does parking cost? -> NOT IN THE DOCUMENT

                          Found the answer  Admitted a gap
LFM3 1.7B                              1/6             4/4
```

## Notes

With another version of llama.cpp, LFM3 1.7B found two answers instead of one. The document fits into one request. For
many or long documents, a program first has to search for the right part; this lab does not show that. A model can
still invent an answer, so show the source next to it.
