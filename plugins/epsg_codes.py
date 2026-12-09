"""Write the hover descriptions for the {epsg} role to plugins/epsg_codes.json.

The script finds every {epsg}`...` role in the book's .md and .ipynb files and
asks pyproj for a one-line description of each code, in the form

    Geographic 3D CRS: ITRF2014 (3D)
    Compound CRS: WGS 84 (G1150) + EGM2008 height (3D)

Run it after adding a code to a page, and commit the JSON with the page:

    pixi run epsg-codes

The book build reads the JSON and does not need pyproj.
"""

import json
import re
from pathlib import Path

from pyproj import CRS
from pyproj.exceptions import CRSError

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "plugins" / "epsg_codes.json"
SKIP = {"_build", ".pixi", ".git"}

# {epsg}`7912`, {epsg}`EPSG:7912` or {epsg}`6318+5703`
ROLE = re.compile(r"\{epsg\}`(?:EPSG:)?([0-9]+(?:\+[0-9]+)?)`")


def find_codes():
    codes = set()
    for path in ROOT.rglob("*"):
        if path.suffix not in {".md", ".ipynb"} or SKIP & set(path.parts):
            continue
        codes.update(ROLE.findall(path.read_text(encoding="utf-8")))
    return codes


def describe(code):
    try:
        crs = CRS(f"EPSG:{code}")
    except CRSError:
        # Some pages show compound codes that PROJ rejects, such as
        # EPSG:32604+7912. Name the parts and say that the pair is invalid.
        parts = [CRS(f"EPSG:{part}").name for part in code.split("+")]
        return f"Invalid compound CRS in PROJ: {' + '.join(parts)}"
    return f"{crs.type_name}: {crs.name} ({len(crs.axis_info)}D)"


def main():
    codes = sorted(find_codes(), key=lambda c: [int(p) for p in c.split("+")])
    descriptions = {code: describe(code) for code in codes}
    OUT.write_text(json.dumps(descriptions, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {len(descriptions)} codes to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
