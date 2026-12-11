import re, numpy as np, trimesh
def load(path):
    s=open(path).read()
    out={}
    for m in re.finditer(r'<object id="(\d+)"[^>]*>(.*?)</object>',s,re.S):
        oid=int(m.group(1)); b=m.group(2)
        v=np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"',b),float)
        t=np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"',b),int)
        out[oid]=trimesh.Trimesh(v,t,process=False)
    return out
