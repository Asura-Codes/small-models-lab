# Lab 04: Let the model call a tool

The model gets a list of four tools and ten requests. It has to choose the right tool, fill in the arguments, or
answer without a tool.

## Key points

- The model never runs anything. It returns the name of a tool and its arguments as JSON, and your program decides.
- The description of a parameter matters. The hint "ISO code" makes the model write `PLN` instead of "zloty".
- After the tool has run, the program sends the result back and the model turns it into a sentence.
- The chat template of some models, for example Bielik, has no place for tools. Such a model would never see the list,
  so the lab leaves it out.

## Output

```text
ok    My cake needs one and a half hours. Remind me when it is done.
      set_timer({"minutes":90})
ok    What is 2 + 2?
      no tool: 2 + 2 = 4.
ok    The answer with the result of the tool: The weather in Oslo is currently -7°C with snow.

                          Right call  No call needed  Uses the result
Qwen 3.5 2B                      8/8             2/2              yes
```

## Notes

The tools are not real: the lab checks the call and invents the weather. For `send_message` it checks only the person,
not the text. In a real program, check each argument before
you use it, and ask the user before a tool sends, buys or deletes something.
