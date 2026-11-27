import csv
from dataclasses import dataclass
from functools import cache
from importlib.resources import files

from .rules import collapse_repeats


@dataclass(frozen=True, slots=True)
class Sense:
    gloss: str
    neutral: str
    formal: str
    register: str
    status: str


@dataclass(frozen=True, slots=True)
class Lexicon:
    entries: dict[tuple[str, ...], tuple[Sense, ...]]
    elongated: dict[str, tuple[Sense, ...]]
    protected: frozenset[str]
    max_words: int


@cache
def load_lexicon() -> Lexicon:
    data = files("bahasagaul").joinpath("data")
    protected = frozenset(data.joinpath("dilindungi.txt").read_text(encoding="utf-8").split())
    entries: dict[tuple[str, ...], list[Sense]] = {}
    for filename in ("slang.tsv", "singkatan.tsv"):
        with data.joinpath(filename).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream, delimiter="\t"):
                sense = Sense(
                    row["gloss"], row["netral"], row["formal"], row["register"], row["status"]
                )
                for form in (row["istilah"], *row["varian"].split("|")):
                    if form:
                        senses = entries.setdefault(tuple(form.casefold().split()), [])
                        if sense not in senses:
                            senses.append(sense)

    lookup = {form: tuple(senses) for form, senses in entries.items()}
    by_shape: dict[str, set[tuple[Sense, ...]]] = {}
    for (word, *rest), senses in lookup.items():
        if not rest and word not in protected:
            by_shape.setdefault(collapse_repeats(word), set()).add(senses)
    elongated = {word: next(iter(senses)) for word, senses in by_shape.items() if len(senses) == 1}
    return Lexicon(lookup, elongated, protected, max(map(len, lookup)))
