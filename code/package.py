"""Build the LMS submission ZIP:  python code/package.py"""
import zipfile
from params import ROOT
NAME="MGT353_Network_M3_FariaZulfiqar_28774_Abbott_SurbexZ"
def main():
    out=ROOT.parent/f"{NAME}.zip"
    with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
        for f in sorted(ROOT.rglob("*")):
            if f.is_file() and "__pycache__" not in f.parts and not f.name.startswith((".","~$")): z.write(f,f"{NAME}/{f.relative_to(ROOT)}")
    print(out)
if __name__=="__main__": main()
