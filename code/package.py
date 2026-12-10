"""Create the LMS ZIP from the project folder."""
import zipfile, sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
name="MGT353_Procurement_M4_FariaZulfiqar_28774_Abbott_SurbexZ"
out=root.parent/f"{name}.zip"
with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for p in sorted(root.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix!=".pyc": z.write(p, f"{name}/{p.relative_to(root)}")
print(out, round(out.stat().st_size/1e6,1),"MB")
