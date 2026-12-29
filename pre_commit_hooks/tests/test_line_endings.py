import subprocess
import sys

import pytest

from pre_commit_hooks import leading_tabs_remover, twincat_lineids_remover


def write(path, data):
    path.write_bytes(data)
    return str(path)


@pytest.mark.parametrize("eol", [b"\r\n", b"\n"])
def test_leading_tabs_remover_preserves_line_endings(tmp_path, eol):
    original = eol.join([b"\tx", b"\t\t y", b"z"]) + eol
    filename = write(tmp_path / "a.TcPOU", original)
    leading_tabs_remover.fix_file(filename)
    expected = eol.join([b"    x", b"         y", b"z"]) + eol
    assert (tmp_path / "a.TcPOU").read_bytes() == expected


@pytest.mark.parametrize("eol", [b"\r\n", b"\n"])
def test_lineids_remover_preserves_line_endings(tmp_path, eol):
    original = eol.join(
        [b"<a>", b'<LineId Id="1" />', b"<b>"]
    ) + eol
    filename = write(tmp_path / "b.TcPOU", original)
    twincat_lineids_remover.fix_file(filename)
    expected = eol.join([b"<a>", b"<b>"]) + eol
    assert (tmp_path / "b.TcPOU").read_bytes() == expected


ST_DOC = (
    "<?xml version=\"1.0\"?>\n<TcPlcObject>\n<Implementation>\n"
    "<ST><![CDATA[x := 1;]]></ST>\n</Implementation>\n"
    "</TcPlcObject>\n"
)


@pytest.mark.parametrize("eol", [b"\r\n", b"\n"])
def test_st_newline_preserves_line_endings(tmp_path, eol):
    from pre_commit_hooks import twincat_st_newline

    path = tmp_path / "s.TcPOU"
    path.write_bytes(ST_DOC.encode().replace(b"\n", eol))
    twincat_st_newline.structured_text_formatter(str(path))
    result = path.read_bytes()
    assert b"<![CDATA[" + eol in result
    assert result.count(b"\n") == result.count(eol)


VERSION_DOC = (
    "<?xml version=\"1.0\"?>\n<TcSmProject TcVersion=\"3.1.4024.22\">\n"
    "</TcSmProject>\n"
)


@pytest.mark.parametrize("eol", [b"\r\n", b"\n"])
def test_check_twincat_versions_fix_preserves_line_endings(tmp_path, eol):

    path = tmp_path / "v.tsproj"
    path.write_bytes(VERSION_DOC.encode().replace(b"\n", eol))
    subprocess.run(
        [
            sys.executable,
            "-m",
            "pre_commit_hooks.check_twincat_versions",
            "--fix",
            "--target-version",
            "3.1.4024.44",
            str(path),
        ],
        check=True,
    )
    result = path.read_bytes()
    assert b"3.1.4024.44" in result
    assert result.count(b"\n") == result.count(eol)
