"""ZIP packaging script: creates Milestone2_Submission.zip from the project folder."""
import zipfile,os
root=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
with zipfile.ZipFile(os.path.join(root,"..","Milestone2_Submission.zip"),"w",zipfile.ZIP_DEFLATED) as z:
    for d,_,fs in os.walk(root):
        if "__pycache__" in d: continue
        for f in fs: z.write(os.path.join(d,f),os.path.relpath(os.path.join(d,f),os.path.dirname(root)))
print("done")
