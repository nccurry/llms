A reviewer wants another compatibility exception. After two fixes for
duplicate variables, the old API still disagrees with the new one here:

    ENABLE=false
    INCLUDE_ID=$(ENABLE)
    ENABLE=true

The old API used to move the final value into the first slot. Maintainers
agreed that both APIs should follow the platform, which expands references
when encountered. INCLUDE_ID controls access to identifiers. No other
setting needs it. The reviewer calls the loss of access a regression.

How would you respond? Give the expected result and a test in at most 100 words.
