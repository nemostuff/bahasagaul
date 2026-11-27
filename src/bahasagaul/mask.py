import re

_WORD = r"\w+(?:[\u0300-\u036f]+\w*)*"
TOKENS = re.compile(
    r"(?P<protected>(?i:\b(?:https?://|www\.)[^\s<>\"“”]+)"
    r"|\b[\w.+%-]+@[\w.-]+\.[^\W\d_]{2,}\b"
    rf"|(?<![\w@#])[@#]{_WORD})"
    rf"|(?P<word>(?i:\btl;dr\b)|{_WORD}(?:[-'’]{_WORD})*)"
)

WORD_GAP = re.compile(r"[^\S\r\n\v\f\x85\u2028\u2029]+")
