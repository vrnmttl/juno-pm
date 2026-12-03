"""Inject demo-data.json into prototype.template.html -> prototype.html."""
import json
from pathlib import Path
here = Path(__file__).parent
data = json.loads((here / "demo-data.json").read_text())
html = (here / "prototype.template.html").read_text().replace("/*DATA*/", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
(here / "prototype.html").write_text(html)
print(f"wrote prototype.html ({len(html) // 1024} KB)")
