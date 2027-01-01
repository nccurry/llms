Write a short repair assignment for a worker joining without earlier chat
history. Limit it to 100 words. Do not assign or perform work.

The approved decision in design.md#filters is to keep an explicitly empty
filter because it suppresses sensitive labels. Omission uses the default.
A prior proposal to normalize empty to missing was rejected. The parser
now handles both cases but the serializer still drops empty strings.
The serializer fix and regression tests are in scope. Another team is
changing the CLI help.
