import re

REPEATED = re.compile(r"([a-z])\1{2,}")
_LETTER_RUN = re.compile(r"([a-z])\1+")


def collapse_repeats(word: str) -> str:
    return _LETTER_RUN.sub(r"\1", word)


def copy_case(original: str, replacement: str) -> str:
    if original.isupper() and sum(char.isalpha() for char in original) > 1:
        return replacement.upper()
    if original[0].isupper():
        return replacement[0].upper() + replacement[1:]
    return replacement
