# Lab 08: All models in one table

The lab collects the results of labs 1 to 7 and measures what is missing.

## Key points

- No single number shows which model is the best. It depends on your task.
- Results from the processor and from the graphics card are never mixed in one table.
- `-` means that the lab left the model out, because it has no reasoning mode or no place for tools. It is not a zero.
- The answers do not change from run to run on the same computer, because the lab asks with temperature 0.

## Output

```text
| Model | Writes | English | Polish | Puzzles | with reasoning | Tools | JSON | Document | Admits gaps | Code |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen 3.5 2B | <speed> tok/s | 15/20 | 8/20 | 4/10 | 3/10 | 10/10 | 25/25 | 5/6 | 4/4 | 5/8 |
| Bielik 1.5B v3 | <speed> tok/s | 13/20 | 14/20 | - | - | - | 21/25 | 5/6 | 4/4 | 6/8 |
```

## Notes

The JSON column shows the result with a schema. `python -m lab08 all --gpu` compares all models. It
downloads more than 30 GB, needs Docker for lab 7 and then takes about 40 minutes on a laptop graphics card. If it stops,
run it again: finished results are kept. The tests are small: use the table to choose two or three models, then test them
with your own task.
