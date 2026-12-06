"""Rebuild everything:  python code/run_all.py   (about 30 minutes, mostly the reversal tests).
    python code/run_all.py --quick   re-uses the saved reversal scan (a few minutes)."""
import subprocess, sys, shutil
from pathlib import Path
C=Path(__file__).resolve().parent
STEPS=["s01_generate.py","s02_optimise.py","s03_validate.py","kpi.py","s08_bom.py","s04_excel.py","s06_dashboards.py","s07_screenshots.py","s09_docs.py"]
for s in STEPS:
    print("==",s,flush=True); extra=["--reuse-reversal"] if s=="s02_optimise.py" and "--quick" in sys.argv else []
    subprocess.run([sys.executable,str(C/s),*extra],check=True)
# PivotTables need LibreOffice and its Python bindings; skipped when unavailable
py="/usr/bin/python3"
if shutil.which("soffice") and Path(py).exists(): subprocess.run([py,str(C/"s05_pivot.py")],check=False)
print("Done. Note: formula values in the workbook are calculated when Excel or LibreOffice opens it.")
