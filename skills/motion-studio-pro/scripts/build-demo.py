"""Build the original self-contained demo without external resources."""
from pathlib import Path
import argparse
root=Path(__file__).resolve().parent.parent
ap=argparse.ArgumentParser()
ap.add_argument("output",type=Path)
args=ap.parse_args()
html=(root/"assets/demo-template.html").read_text()
core=(root/"assets/motion-core.js").read_text()
assert html.count("/*__MOTION_CORE__*/")==1
args.output.write_text(html.replace("/*__MOTION_CORE__*/",core),encoding="utf-8")
print(args.output.resolve())
