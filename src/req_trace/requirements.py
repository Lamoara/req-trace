"""Reads requirements from a Markdown document.

A requirement is a heading that starts with an identifier, followed by its
text and an optional "Verification:" line:

    ### PFD-ALT-001 Altimeter setting
    Altitude shall be corrected with the QNH...
    Verification: test
"""

import re
from dataclasses import dataclass

ID = r"[A-Z][A-Z0-9]*(?:-[A-Z][A-Z0-9]*)*-\d{3,}"

_HEADING = re.compile(r"^(#{1,6})\s+(.*?)\s*#*$")
_REQUIREMENT = re.compile(rf"^({ID})\b[\s:.–-]*(.*)$")
_VERIFICATION = re.compile(r"^verification:\s*(.+?)\s*$", re.IGNORECASE)
_METHODS = ("test", "inspection", "analysis", "demonstration")


class RequirementsError(ValueError):
    """The document cannot be used as a list of requirements."""


@dataclass(frozen=True)
class Requirement:
    id: str
    title: str
    text: str
    verification: str = "test"
    section: str = ""


def parse_requirements(markdown: str) -> list[Requirement]:
    found: list[Requirement] = []
    section = ""
    current: dict | None = None
    in_code = False

    def close() -> None:
        if current is None:
            return
        text = " ".join(" ".join(current.pop("lines")).split())
        if not text:
            raise RequirementsError(f"{current['id']} has no text")
        found.append(Requirement(text=text, **current))

    for number, line in enumerate(markdown.splitlines(), start=1):
        if line.lstrip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue

        if heading := _HEADING.match(line):
            close()
            current = None
            if match := _REQUIREMENT.match(heading[2]):
                current = {"id": match[1], "title": match[2], "section": section, "lines": []}
            else:
                section = heading[2]
        elif current is not None:
            if match := _VERIFICATION.match(line):
                method = match[1].lower()
                if method not in _METHODS:
                    raise RequirementsError(
                        f"line {number}: unknown verification method '{match[1]}' "
                        f"(use {', '.join(_METHODS)})"
                    )
                current["verification"] = method
            else:
                current["lines"].append(line)
    close()

    if not found:
        raise RequirementsError("no requirements found")
    seen = set()
    for requirement in found:
        if requirement.id in seen:
            raise RequirementsError(f"{requirement.id} is defined twice")
        seen.add(requirement.id)
    return found
