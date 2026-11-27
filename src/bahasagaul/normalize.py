from dataclasses import dataclass
from typing import Literal

from .lexicon import Sense, load_lexicon
from .mask import TOKENS, WORD_GAP
from .rules import REPEATED, collapse_repeats, copy_case

Register = Literal["netral", "formal"]
Status = Literal["diubah", "ambigu", "dijelaskan"]


@dataclass(frozen=True, slots=True)
class Finding:
    original: str
    start: int
    end: int
    status: Status
    senses: tuple[Sense, ...]
    replacement: str | None


@dataclass(frozen=True, slots=True)
class Result:
    text: str
    findings: tuple[Finding, ...]
    unmatched: tuple[str, ...]


def normalize(text: str, *, register: Register = "netral", aggressive: bool = False) -> Result:
    """Normalize known slang and report findings with offsets in the original text."""
    if register not in ("netral", "formal"):
        raise ValueError("register harus netral atau formal")

    lexicon = load_lexicon()
    tokens = list(TOKENS.finditer(text))
    findings: list[Finding] = []
    unmatched: dict[str, str] = {}
    output: list[str] = []
    index = cursor = 0
    while index < len(tokens):
        token = tokens[index]
        original = token[0]
        key = original.casefold()
        if token.lastgroup == "protected" or key in lexicon.protected:
            index += 1
            continue

        words: list[str] = []
        senses: tuple[Sense, ...] | None = None
        last = index
        for pos in range(index, min(index + lexicon.max_words, len(tokens))):
            part = tokens[pos]
            word = part[0].casefold()
            if part.lastgroup != "word" or word in lexicon.protected:
                break
            if pos > index and not WORD_GAP.fullmatch(text[tokens[pos - 1].end() : part.start()]):
                break
            words.append(word)
            if entry := lexicon.entries.get(tuple(words)):
                senses, last = entry, pos
        if senses is None and REPEATED.search(key):
            senses = lexicon.elongated.get(collapse_repeats(key))
        if senses is None:
            if any(char.isalpha() for char in original):
                unmatched.setdefault(key, original)
            index += 1
            continue

        start, end = token.start(), tokens[last].end()
        original = text[start:end]
        replacement = None
        status: Status = "dijelaskan"
        if len(senses) > 1:
            status = "ambigu"
        else:
            sense = senses[0]
            if sense.status == "aman" or (aggressive and sense.status == "kontekstual"):
                padanan = (sense.formal or sense.neutral) if register == "formal" else sense.neutral
                if padanan:
                    replacement = copy_case(original, padanan)
                    status = "diubah"
                    if start == 0:
                        replacement = replacement[0].upper() + replacement[1:]
                    output.extend((text[cursor:start], replacement))
                    cursor = end
        findings.append(Finding(original, start, end, status, senses, replacement))
        index = last + 1

    output.append(text[cursor:])
    rewritten = "".join(output)
    if (
        cursor
        and len(text.splitlines()) == 1
        and tokens[-1].lastgroup == "word"
        and tokens[-1].end() == len(text)
        and rewritten[-1].isalpha()
    ):
        rewritten += "."
    return Result(rewritten, tuple(findings), tuple(unmatched.values()))
