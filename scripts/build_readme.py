"""Builds README.md from README.template and config.yml."""
from pathlib import Path
import yaml
from jinja2 import Environment

root = Path(__file__).resolve().parent.parent
config = yaml.safe_load((root / "config.yml").read_text(encoding="utf-8"))
template = Environment(keep_trailing_newline=True).from_string((root / "README.template").read_text(encoding="utf-8"))
(root / "README.md").write_text(template.render(**config), encoding="utf-8")
for p in config["projects"]:
    assert (root / "assets/sky" / f"{p['scene']}.svg").exists(), p["scene"]
