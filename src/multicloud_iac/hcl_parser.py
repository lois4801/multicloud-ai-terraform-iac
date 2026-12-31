"""Lightweight Terraform HashiCorp Configuration Language (HCL) block parser (standard library only)."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
import re

BLOCK_RE = re.compile(r'^(resource|data|module|variable|output|locals|provider|terraform)\b([^{]*)\{\s*$')
LABEL_RE = re.compile(r'"([^"]+)"')
ATTR_RE = re.compile(r'^\s*([A-Za-z_][A-Za-z0-9_-]*)\s*=\s*(.+?)\s*$')


@dataclass
class Block:
    """One top-level Terraform block."""

    kind: str
    labels: tuple[str, ...]
    body: str
    file: str
    line: int
    attributes: dict[str, str] = field(default_factory=dict)

    @property
    def address(self) -> str:
        if self.kind in ("resource", "data"):
            return ".".join((self.kind,) + self.labels) if self.kind == "data" else ".".join(self.labels)
        return ".".join((self.kind,) + self.labels)


def strip_comments(text: str) -> str:
    """Remove #, //, and /* */ comments while keeping string literals and line counts."""
    out: list[str] = []
    in_block_comment = False
    for line in text.splitlines():
        result = []
        in_string = False
        i = 0
        while i < len(line):
            ch = line[i]
            nxt = line[i + 1] if i + 1 < len(line) else ""
            if in_block_comment:
                if ch == "*" and nxt == "/":
                    in_block_comment = False
                    i += 2
                    continue
                i += 1
                continue
            if ch == '"' and (i == 0 or line[i - 1] != "\\"):
                in_string = not in_string
            if not in_string:
                if ch == "#" or (ch == "/" and nxt == "/"):
                    break
                if ch == "/" and nxt == "*":
                    in_block_comment = True
                    i += 2
                    continue
            result.append(ch)
            i += 1
        out.append("".join(result))
    return "\n".join(out)


def _brace_delta(line: str) -> int:
    delta = 0
    in_string = False
    for i, ch in enumerate(line):
        if ch == '"' and (i == 0 or line[i - 1] != "\\"):
            in_string = not in_string
        elif not in_string:
            if ch in "{[":
                delta += 1
            elif ch in "}]":
                delta -= 1
    return delta


def parse_text(text: str, file: str = "<memory>") -> list[Block]:
    """Parse top-level blocks from Terraform source text."""
    lines = strip_comments(text).splitlines()
    blocks: list[Block] = []
    i = 0
    while i < len(lines):
        match = BLOCK_RE.match(lines[i].strip())
        if not match:
            i += 1
            continue
        kind = match.group(1)
        labels = tuple(LABEL_RE.findall(match.group(2)))
        depth = _brace_delta(lines[i])
        start = i
        body: list[str] = []
        i += 1
        while i < len(lines) and depth > 0:
            depth += _brace_delta(lines[i])
            if depth > 0:
                body.append(lines[i])
            i += 1
        block = Block(kind=kind, labels=labels, body="\n".join(body), file=file, line=start + 1)
        for body_line in body:
            attr = ATTR_RE.match(body_line)
            if attr and attr.group(1) not in block.attributes:
                block.attributes[attr.group(1)] = attr.group(2)
        blocks.append(block)
    return blocks


def parse_file(path: Path) -> list[Block]:
    return parse_text(path.read_text(encoding="utf-8"), str(path))


def find_tf_files(root: Path) -> list[Path]:
    """Return every .tf file under root, skipping .terraform caches."""
    return sorted(p for p in root.rglob("*.tf") if ".terraform" not in p.parts)


def nested_attribute(body: str, name: str) -> list[str]:
    """Return all values assigned to an attribute anywhere in a block body (including nested blocks)."""
    values = []
    pattern = re.compile(r'^\s*' + re.escape(name) + r'\s*=\s*(.+?)\s*$', re.MULTILINE)
    for m in pattern.finditer(body):
        values.append(m.group(1))
    return values
