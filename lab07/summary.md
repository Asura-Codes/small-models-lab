# Lab 07: Code that has to pass tests

The model writes eight Python functions, and the program runs tests on them. FrogNano 4B, a model for coding agents,
was trained from Qwen 3.5 4B, so the lab compares these two.

## Key points

- Code from a model can do anything. It runs in a Docker container without network, without your files, as a user
  without rights, with little memory and for at most 30 seconds.
- The model sees only the first test. The other tests check cases that are easy to forget.
- The container returns only the results, and the lab compares them outside of it. The code never sees what is
  expected, so it cannot simply report a success.

## Output

```text
WRONG next_leap_year: next_leap_year(2024) gives 2024, expected 2028

                          All tests passed   Writing
Qwen 3.5 4B                            7/8  <time> s
FrogNano 4B                            8/8  <time> s
```

## Notes

Eight small functions do not show the main strength of a coding agent, which is working in a whole project. A
container is a strong barrier but not a perfect one: never give it a folder with private files.
