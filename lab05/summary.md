# Lab 05: Text to JSON, with and without a schema

The model reads five orders and returns the customer, product, quantity, date and express delivery as JSON. First it
is only asked for JSON. Then the server enforces a schema.

## Key points

- Without a schema, a model may put the JSON in a Markdown block or add text. `json.loads` then fails.
- With a schema, the server allows only tokens that fit. The result is always valid JSON with the right fields.
- A schema guards the form, not the content: a wrong quantity is still valid JSON.
- `delivery_date` allows `null`, so the model can say that the message names no date.

## Output

```text
=== MiniCPM5 2B, only asked for JSON
WRONG ```json { "customer": "Maria Silva", "product": "notebooks", "quantity": 2, "delivery_date": "2027-06-01", ... } ```
      wrong: not valid JSON

=== MiniCPM5 2B, with a schema
WRONG { "customer": "Maria Silva", "product": "notebook", "quantity": 2, "delivery_date": "2027-06-01", "express": false }
      wrong: quantity=2

                          Asked: valid  fields   Schema: valid  fields
MiniCPM5 2B                        3/5   14/25             5/5   22/25
```

## Notes

The program compares every field with the expected value. Five messages are enough to see the difference, not to
choose a model. In a real program, also check the content, for example that the date is in the future.
