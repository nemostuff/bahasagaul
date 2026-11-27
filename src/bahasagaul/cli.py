import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

from .normalize import normalize


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="gaul", description="Ubah bahasa gaul menjadi bahasa Indonesia yang mudah dipahami."
    )
    source = parser.add_mutually_exclusive_group()
    source.add_argument("teks", nargs="?", help="teks langsung; - atau kosong untuk stdin")
    source.add_argument("-f", "--file", type=Path, metavar="PATH", help="baca berkas UTF-8")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--explain", action="store_true", help="tampilkan hasil dan arti istilah")
    mode.add_argument("--json", action="store_true", help="keluarkan hasil terstruktur")
    parser.add_argument("--register", choices=("netral", "formal"), default="netral")
    parser.add_argument(
        "--aggressive", action="store_true", help="izinkan padanan yang bergantung pada konteks"
    )
    args = parser.parse_args(argv)

    try:
        if args.file is not None:
            with args.file.open(encoding="utf-8", newline="") as file:
                text = file.read()
        elif args.teks in (None, "-"):
            if sys.stdin.isatty():
                parser.error("masukkan teks, gunakan --file, atau kirim teks lewat stdin")
            text = sys.stdin.read()
        else:
            text = args.teks
    except (OSError, UnicodeError) as error:
        parser.exit(1, f"gaul: gagal membaca input: {error}\n")

    result = normalize(text, register=args.register, aggressive=args.aggressive)
    if args.json:
        print(json.dumps(asdict(result), ensure_ascii=False, indent=2))
    elif args.explain:
        print(result.text, end="" if result.text.endswith(("\n", "\r")) else "\n")
        if result.findings:
            print("\nIstilah:")
            for finding in result.findings:
                glosses = "; ".join(sense.gloss for sense in finding.senses)
                detail = f" → {finding.replacement}" if finding.replacement else ""
                print(f"- {finding.original!r}{detail} [{finding.status}]: {glosses}")
        else:
            print("\nTidak ada istilah kamus yang ditemukan.")
    elif result.text:
        print(result.text, end="" if result.text.endswith(("\n", "\r")) else "\n")
    return 0
