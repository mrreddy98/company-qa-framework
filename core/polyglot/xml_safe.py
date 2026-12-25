"""XML parsing for untrusted report files, without DTD or entity processing."""

from __future__ import annotations

from pathlib import Path
from typing import NoReturn
from xml.etree.ElementTree import Element, TreeBuilder
from xml.parsers import expat

MAX_REPORT_BYTES = 100 * 1024 * 1024


class ReportError(ValueError):
    """A report is missing, malformed or unsafe. The gate treats this as a failure."""


def read_report(path: Path) -> bytes:
    try:
        if path.stat().st_size > MAX_REPORT_BYTES:
            raise ReportError(f"{path}: larger than {MAX_REPORT_BYTES} bytes")
        data = path.read_bytes()
    except OSError as exc:
        raise ReportError(f"{path}: cannot read report ({exc.strerror})") from exc
    if not data.strip():
        raise ReportError(f"{path}: file is empty")
    return data


def parse_xml(path: Path, *, allow_external_doctype: bool = False) -> Element:
    """Parse XML while rejecting DTDs, the source of XXE and entity-expansion attacks.

    JaCoCo and Cobertura write a one-line DOCTYPE naming an external DTD. With
    `allow_external_doctype` that line is accepted but never fetched; an internal subset,
    where entities are declared, is still rejected.
    """
    data = read_report(path)
    builder = TreeBuilder()
    parser = expat.ParserCreate()

    def on_doctype(_name: str, _system: str, _public: str, has_internal_subset: int) -> None:
        if has_internal_subset or not allow_external_doctype:
            raise ReportError(f"{path}: DTD declarations are not allowed")

    def on_entity(*_args: object) -> NoReturn:
        raise ReportError(f"{path}: entity declarations are not allowed")

    parser.StartDoctypeDeclHandler = on_doctype
    parser.EntityDeclHandler = on_entity
    parser.StartElementHandler = builder.start
    parser.EndElementHandler = builder.end
    parser.CharacterDataHandler = builder.data
    try:
        parser.Parse(data, True)
    except ReportError:
        raise
    except (expat.ExpatError, ValueError, LookupError) as exc:
        raise ReportError(f"{path}: malformed XML ({exc})") from exc
    return builder.close()
