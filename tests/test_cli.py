import io
import json
import subprocess
import sys

import pytest

from bahasagaul.cli import main


def test_module_entry_point():
    result = subprocess.run(
        [sys.executable, "-m", "bahasagaul", "gw mah gpp, yg penting lo bahagia"],
        check=True,
        capture_output=True,
        text=True,
    )
    assert result.stdout == "Saya tidak apa-apa, yang penting kamu bahagia.\n"
    assert result.stderr == ""


@pytest.mark.parametrize("args", [[], ["-"]])
def test_stdin(args, monkeypatch, capsys):
    monkeypatch.setattr(sys, "stdin", io.StringIO("lu dmn?\n"))
    assert main([*args, "--register", "formal"]) == 0
    assert capsys.readouterr().out == "Anda di mana?\n"


def test_file_json_preserves_line_breaks(tmp_path, capsys):
    source = tmp_path / "tweet.txt"
    source.write_bytes(b"gw\r\ngpp")
    assert main(["--file", str(source), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["text"] == "Saya\r\ntidak apa-apa"
    assert data["findings"][1]["start"] == 4
    assert source.read_bytes() == b"gw\r\ngpp"


def test_explain_shows_alternative_senses(capsys):
    assert main(["--explain", "salty"]) == 0
    output = capsys.readouterr().out
    assert output.startswith("salty\n")
    assert "[ambigu]" in output
    assert "asin" in output and "kesal" in output


@pytest.mark.parametrize("args", [["--explain", "--json", "gpp"], ["gpp", "--file", "tweet.txt"]])
def test_conflicting_flags(args, capsys):
    with pytest.raises(SystemExit) as error:
        main(args)
    assert error.value.code == 2
    assert capsys.readouterr().out == ""


@pytest.mark.parametrize("payload", [None, b"\xff"])
def test_file_errors(tmp_path, capsys, payload):
    source = tmp_path / "tweet.txt"
    if payload is not None:
        source.write_bytes(payload)
    with pytest.raises(SystemExit) as error:
        main(["-f", str(source)])
    assert error.value.code == 1
    output = capsys.readouterr()
    assert "gagal membaca input" in output.err
    assert output.out == ""
