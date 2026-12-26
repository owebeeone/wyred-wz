"""The full board as one web page: KiCad's own part models and every copper layer.

The page holds everything it needs, so it opens offline and can be sent to someone.
"""

from __future__ import annotations

import base64
import html
from pathlib import Path


def write_page(glb: Path, title: str, out: Path) -> Path:
    template = Path(__file__).with_name("page.html").read_text(encoding="utf-8")
    head, tail = template.split("@GLB@")
    out.write_text(head.replace("@TITLE@", html.escape(title))
                   + base64.b64encode(glb.read_bytes()).decode("ascii") + tail,
                   encoding="utf-8")
    return out
