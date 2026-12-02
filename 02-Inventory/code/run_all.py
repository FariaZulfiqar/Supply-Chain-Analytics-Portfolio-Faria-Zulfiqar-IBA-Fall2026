"""Runs the full pipeline in order (seed 42). Requires: pip install -r ../requirements.txt; playwright install chromium (for screenshots)."""
import subprocess,sys
for s in ["s01_bom.py","s02_generate.py","s03_validate.py","s04_dashboards.py","s05_screenshots.py","s06_excel.py","s07_docs.py","s08_memo.py"]:
    print("running",s); subprocess.run([sys.executable,s],check=True)
