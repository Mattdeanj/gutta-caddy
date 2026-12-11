import os
H = os.environ.get('GC_HOME', os.path.expanduser('~'))  # workspace; rebuild.sh sets it
import numpy as np, re, shutil, os, zipfile, json, sys
sys.path.insert(0,'.'); from load import load
def mesh_xml(v,f):
    return '<mesh>\n    <vertices>'+''.join('<vertex x="%.6g" y="%.6g" z="%.6g"/>'%tuple(p) for p in v)+'</vertices>\n    <triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f)+'</triangles>\n   </mesh>'
def put(s,oid,v,f):
    s,n=re.subn(r'(<object id="%d"[^>]*>\s*)<mesh>.*?</mesh>'%oid,lambda m:m.group(1)+mesh_xml(v,f),s,flags=re.S); assert n==1; return s
def rw(p,fn):
    s=open(p).read(); s=fn(s); open(p,'w').write(s)
def pack(srcdir,dst):
    files=[]
    for root,_,fs in os.walk(srcdir):
        for f in fs: files.append(os.path.relpath(os.path.join(root,f),srcdir))
    order=['[Content_Types].xml','_rels/.rels']; files=order+[f for f in sorted(files) if f not in order]
    with zipfile.ZipFile(dst,'w',zipfile.ZIP_DEFLATED) as zo:
        for f in files: zo.write(os.path.join(srcdir,f),f)
D=H+'/deliver'
# body
out=H+'/out7'; shutil.rmtree(out,ignore_errors=True); shutil.copytree(H+'/out6',out)
nv,nf,wv,wf=[np.load(f'{k}.npy') for k in ['navy_v','navy_f','white_v','white_f']]
rw(out+'/3D/Objects/object_1.model',lambda s:put(put(s,1,nv,nf),2,wv,wf))
L,W,g=134.0,54.4,6.0; s0=(256-(L+W+g))/2
cen=[(s0+L/2,s0+W/2),(s0+L+g+W/2,s0+L/2),(s0+W+g+L/2,s0+L+g+W/2),(s0+W/2,s0+W+g+L/2)]
def fixbuild(m):
    items=re.findall(r'<item objectid="4" [^>]*transform="([^"]+)"',m)
    for t,(cx,cy) in zip(items,cen):
        v=t.split(); v[9]='%.2f'%cx; v[10]='%.2f'%cy; m=m.replace('transform="%s"'%t,'transform="%s"'%' '.join(v),1)
    return m.replace('V6','V7 slim')
rw(out+'/3D/3dmodel.model',fixbuild)
def fixms(c):
    c=re.sub(r'<metadata face_count="\d+"/>','<metadata face_count="%d"/>'%(len(nf)+len(wf)+24),c,count=1)
    return re.sub(r'(<part id="1"[\s\S]*?<mesh_stat face_count=")\d+',lambda mm:mm.group(1)+str(len(nf)),c,count=1)
rw(out+'/Metadata/model_settings.config',fixms)
pack(out,D+'/Gutta-Caddy-V7-Slim-Body-A1.3mf')
# sliders
sv,sf=np.load('slider7_v.npy'),np.load('slider7_f.npy')
out2=H+'/outs7'; shutil.rmtree(out2,ignore_errors=True); shutil.copytree(H+'/x1',out2)
rw(out2+'/3D/Objects/object_1.model',lambda s:put(s,1,sv,sf))
rw(out2+'/3D/3dmodel.model',lambda m:re.sub(r'<metadata name="Title">[^<]*</metadata>','<metadata name="Title">Gutta Caddy V7 - 32 slim snap-on sliders</metadata>',m))
rw(out2+'/Metadata/model_settings.config',lambda c:c.replace('Tooth-Hugger-32-Strong-Snap-On-Sliders-A1.3mf','Gutta-Caddy-V7-Sliders-32-A1.3mf').replace('32 strong snap-on sliders','32 V7 slim sliders').replace('Existing tray - reinforced snap-on slider','V7 slim slider'))
pack(out2,D+'/Gutta-Caddy-V7-Sliders-32-A1.3mf')
# test piece + 4 sliders
dv,df=np.load('demo_v.npy'),np.load('demo_f.npy')
dv=dv-np.array([(dv[:,0].min()+dv[:,0].max())/2,(dv[:,1].min()+dv[:,1].max())/2,0])
out3=H+'/outd7'; shutil.rmtree(out3,ignore_errors=True); shutil.copytree(H+'/x1',out3)
rw(out3+'/3D/Objects/object_1.model',lambda s:put(s,1,sv,sf).replace('</resources>','  <object id="3" p:UUID="00020000-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   '+mesh_xml(dv,df)+'\n  </object>\n </resources>'))
def fixb3(m):
    m=m.replace('</resources>','''  <object id="4" p:UUID="00000002-61cb-4c03-9d28-80fed5dfa1dc" type="model">
   <components>
    <component p:path="/3D/Objects/object_1.model" objectid="3" p:UUID="00020001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
   </components>
  </object>
 </resources>''')
    bld=re.search(r'(<build[^>]*>)(.*?)(</build>)',m,re.S); first=re.findall(r'<item [^>]*/>',bld.group(2))[0]
    its=['<item objectid="4" p:UUID="00040000-0000-4000-8000-000000000000" transform="1 0 0 0 1 0 0 0 1 128 110 0" printable="1"/>']
    for i,(x,y) in enumerate([(104,150),(120,150),(136,150),(152,150)]):
        it=re.sub(r'transform="[^"]+"','transform="1 0 0 0 1 0 0 0 1 %d %d 2.11000543"'%(x,y),first)
        its.append(re.sub(r'p:UUID="[^"]+"','p:UUID="00030%03d-0000-4000-8000-000000000000"'%i,it))
    m=m[:bld.start(2)]+'\n  '+'\n  '.join(its)+'\n '+m[bld.end(2):]
    return re.sub(r'<metadata name="Title">[^<]*</metadata>','<metadata name="Title">Gutta Caddy V7 slider test</metadata>',m)
rw(out3+'/3D/3dmodel.model',fixb3)
def fixms3(c):
    c=c.replace('Tooth-Hugger-32-Strong-Snap-On-Sliders-A1.3mf','Gutta-Caddy-V7-Slider-Test-A1.3mf')
    c=c.replace('Existing tray - reinforced snap-on slider','V7 slim slider')
    obj4='''  <object id="4">
    <metadata key="name" value="V7 slider test rail"/>
    <metadata key="extruder" value="1"/>
    <metadata face_count="%d"/>
    <part id="3" subtype="normal_part">
      <metadata key="name" value="V7 slider test rail"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>
  </object>
'''%(len(df),len(df))
    c=c.replace('  <plate>',obj4+'  <plate>',1)
    a=c.index('<model_instance>'); b=c.rindex('</model_instance>')+len('</model_instance>')
    mi=lambda oid,iid,ident:'<model_instance>\n      <metadata key="object_id" value="%d"/>\n      <metadata key="instance_id" value="%d"/>\n      <metadata key="identify_id" value="%d"/>\n    </model_instance>'%(oid,iid,ident)
    c=c[:a]+'\n    '.join([mi(4,0,100)]+[mi(2,i,101+i) for i in range(4)])+c[b:]
    return re.sub(r'<metadata key="plater_name" value="[^"]*"/>','<metadata key="plater_name" value="V7 slider test - rail section + 4 sliders"/>',c)
rw(out3+'/Metadata/model_settings.config',fixms3)
pack(out3,D+'/Gutta-Caddy-V7-Slider-Test-A1.3mf')
for f in ['Gutta-Caddy-V7-Slim-Body-A1.3mf','Gutta-Caddy-V7-Sliders-32-A1.3mf','Gutta-Caddy-V7-Slider-Test-A1.3mf']:
    shutil.rmtree(H+'/chk',ignore_errors=True); zipfile.ZipFile(D+'/'+f).extractall(H+'/chk')
    ms=load(H+'/chk/3D/Objects/object_1.model'); mm=open(H+'/chk/3D/3dmodel.model').read()
    print(f,{k:(len(x.faces),x.is_volume,x.bounds.round(1).tolist()) for k,x in ms.items()},'items',len(re.findall('<item ',mm)),'inst',open(H+'/chk/Metadata/model_settings.config').read().count('<model_instance>'))
