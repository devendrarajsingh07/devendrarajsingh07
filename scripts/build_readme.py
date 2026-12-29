"""Builds README.md from README.template and config.yml."""
from pathlib import Path
import hashlib
import re
import yaml
from jinja2 import Environment

root = Path(__file__).resolve().parent.parent
config = yaml.safe_load((root / "config.yml").read_text(encoding="utf-8"))
template = Environment(keep_trailing_newline=True).from_string((root / "README.template").read_text(encoding="utf-8"))

def version_asset(match):
    """Refresh GitHub image caches only when a referenced SVG changes."""
    path = match.group()
    data = (root / path).read_bytes().replace(b"\r\n", b"\n")
    return path + "?v=" + hashlib.sha256(data).hexdigest()[:10]

html = template.render(**config)
html = re.sub(r"assets/sky/[a-z0-9-]+\.svg", version_asset, html)
(root / "README.md").write_text(html, encoding="utf-8", newline="\n")
