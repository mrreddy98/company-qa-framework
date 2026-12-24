"""Line-coverage readers for lcov, Cobertura and JaCoCo."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

from core.polyglot.xml_safe import ReportError, parse_xml, read_report


@dataclass(frozen=True)
class LineCoverage:
    path: str
    covered: int
    total: int

    def __post_init__(self) -> None:
        if self.total <= 0:
            raise ReportError(f"{self.path}: coverage report measures no lines")
        if self.covered > self.total:
            raise ReportError(f"{self.path}: {self.covered} covered of {self.total} is impossible")

    @property
    def percent(self) -> float:
        return self.covered / self.total * 100.0


def _whole(path: Path, value: str | None) -> int:
    if value is None or not (value.isascii() and value.isdigit()):
        raise ReportError(f"{path}: expected a whole number, found {value!r}")
    return int(value)


def _from_hits(path: Path, hits: dict[tuple[str, int], int]) -> LineCoverage:
    return LineCoverage(str(path), sum(h > 0 for h in hits.values()), len(hits))


def parse_lcov(path: Path) -> LineCoverage:
    """Count `DA` lines, so a source file listed twice is not counted twice."""
    hits: dict[tuple[str, int], int] = {}
    source: str | None = None
    try:
        lines = read_report(path).decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise ReportError(f"{path}: not a UTF-8 lcov file") from exc
    for raw in lines:
        line = raw.strip()
        if line.startswith("SF:"):
            if source is not None:
                raise ReportError(f"{path}: record for {source} has no end_of_record")
            source = line[3:]
        elif line == "end_of_record":
            source = None
        elif line.startswith("DA:"):
            if source is None:
                raise ReportError(f"{path}: DA line outside a source file record")
            number, _, rest = line[3:].partition(",")
            key = (source, _whole(path, number))
            hits[key] = max(hits.get(key, 0), _whole(path, rest.split(",")[0]))
    if source is not None:
        raise ReportError(f"{path}: truncated, last record has no end_of_record")
    return _from_hits(path, hits)


def parse_cobertura(path: Path) -> LineCoverage:
    root = parse_xml(path, allow_external_doctype=True)
    if root.tag != "coverage":
        raise ReportError(f"{path}: expected <coverage>, found <{root.tag}>")
    hits: dict[tuple[str, int], int] = {}
    for cls in root.iter("class"):
        filename = cls.get("filename") or cls.get("name") or ""
        # "lines/line" skips the copies some tools repeat under methods/method/lines.
        for line in cls.findall("lines/line"):
            key = (filename, _whole(path, line.get("number")))
            hits[key] = max(hits.get(key, 0), _whole(path, line.get("hits")))
    if hits:
        return _from_hits(path, hits)
    return LineCoverage(
        str(path),
        _whole(path, root.get("lines-covered")),
        _whole(path, root.get("lines-valid")),
    )


def parse_jacoco(path: Path) -> LineCoverage:
    root = parse_xml(path, allow_external_doctype=True)
    if root.tag != "report":
        raise ReportError(f"{path}: expected <report>, found <{root.tag}>")
    # Only the counter directly under <report> is the total; nested ones are subtotals.
    counter = root.find("counter[@type='LINE']")
    if counter is None:
        raise ReportError(f"{path}: no LINE counter; compile with debug information")
    covered = _whole(path, counter.get("covered"))
    return LineCoverage(str(path), covered, covered + _whole(path, counter.get("missed")))


_PARSERS: dict[str, Callable[[Path], LineCoverage]] = {
    "lcov": parse_lcov,
    "cobertura": parse_cobertura,
    "jacoco": parse_jacoco,
}


def parse_coverage(fmt: str, path: Path) -> LineCoverage:
    if fmt not in _PARSERS:
        raise ReportError(f"unknown coverage format {fmt!r}; use one of {', '.join(_PARSERS)}")
    return _PARSERS[fmt](path)
