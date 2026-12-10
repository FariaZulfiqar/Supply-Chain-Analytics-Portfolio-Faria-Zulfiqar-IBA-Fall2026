"""Rebuild everything from the approved Milestone 2 inputs in data/upstream_m2. Seed 42.
Steps 06 (screenshots) and 07 (Excel check) need Playwright/Chromium and LibreOffice; use --core to skip them."""
import sys, subprocess, time
from pathlib import Path
here=Path(__file__).resolve().parent
core=["s01_bom.py","s02_generate.py","s03_validate.py","s04_analytics.py"]
full=["s05_dashboards.py","s06_screenshots.py","s07_excel.py","s08_docs.py","s09_memo.py"]
for s in core+([] if "--core" in sys.argv else full):
    t=time.time(); print(">>",s,flush=True); subprocess.run([sys.executable,str(here/s)],check=True,cwd=here); print(f"   done in {time.time()-t:.0f}s")
