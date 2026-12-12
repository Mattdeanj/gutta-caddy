"""Build Gutta-Caddy-Slider-Test-ABC-A1.3mf from the existing slider test 3MF (template, untouched)."""
import sys, os, re, shutil, zipfile, numpy as np
sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source')
O='/tmp/w/out6/'; SRC='/tmp/w/t'; W='/tmp/w/pk6'; DST=sys.argv[1]
shutil.rmtree(W,ignore_errors=True); shutil.copytree(SRC,W)
def mesh_xml(v,f):
    return '<mesh>\n    <vertices>'+''.join('<vertex x="%.6g" y="%.6g" z="%.6g"/>'%tuple(p) for p in v)+'</vertices>\n    <triangles>'+''.join('<triangle v1="%d" v2="%d" v3="%d"/>'%tuple(t) for t in f)+'</triangles>\n   </mesh>'
def ld(n): return np.load(O+n+'_v.npy'),np.load(O+n+'_f.npy')
def flip(v):  # print orientation for sliders: rotate 180 deg about x, sit on z=0
    v=v*np.array([1,-1,-1.0]); v[:,2]-=v[:,2].min(); return v
def centre(v): v=v.copy(); v[:,0]-=(v[:,0].min()+v[:,0].max())/2; v[:,1]-=(v[:,1].min()+v[:,1].max())/2; return v
# mesh id, wrapper id, name, verts, faces, placements (x,y)
FD='C2 rail printed FACE-DOWN on supports'
SUP=''.join('    <metadata key="%s" value="%s"/>\n'%kv for kv in (('enable_support','1'),('support_type','normal(auto)'),('support_style','snug'),('support_on_build_plate_only','1'),('support_threshold_angle','40'),('support_interface_top_layers','3'),('support_interface_spacing','0.35')))
objs=[]
v,f=ld('railA'); objs.append((3,4,'A rail, unchanged (V9-V13)',centre(v),f,[(88,165)]))
v,f=ld('railB'); objs.append((5,6,'B2 housed rail (slide-in, end gate)',centre(v),f,[(88,128)]))
v,f=ld('railC'); objs.append((7,8,'C2 open rail (slide-on, end gate)',centre(v),f,[(88,93)]))
for mid,wid,n,nm,pl in [(9,10,'sliderB_std','B2 slider standard spring',[(138,128),(153,128)]),
                        (11,12,'sliderB_firm','B2 slider firm spring (dot)',[(168,128),(183,128)]),
                        (13,14,'sliderC_std','C2 slider standard spring, arrow as v6',[(138,93)]),
                        (15,16,'sliderC_firm','C2 slider firm spring (dot), arrow as v6',[(168,93)]),
                        (19,20,'sliderC_std_short','C2 slider standard spring, short arrow (side dot)',[(153,93)]),
                        (21,22,'sliderC_firm_short','C2 slider firm spring (dot), short arrow (side dot)',[(183,93)])]:
    v,f=ld(n); objs.append((mid,wid,nm,centre(flip(v)),f,pl))
v,f=ld('railC_fd'); objs.append((23,24,FD,centre(flip(v)),f,[(88,58)]))
v,f=ld('sliderA_plus'); v=centre(v); v[:,2]-=v[:,2].min(); objs.append((17,18,'A+ slider rounded slit ends (dot)',v,f,[(168,165),(183,165)]))
A_SL=[(138,165),(153,165)]
# --- object_1.model: replace rail mesh (id 3), append the rest
p=W+'/3D/Objects/object_1.model'; s=open(p).read()
s,n=re.subn(r'(<object id="3"[^>]*>\s*)<mesh>.*?</mesh>',lambda m:m.group(1)+mesh_xml(objs[0][3],objs[0][4]),s,flags=re.S); assert n==1
add=''.join('  <object id="%d" p:UUID="000%02d000-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   %s\n  </object>\n'%(mid,mid,mesh_xml(v,f)) for mid,wid,nm,v,f,pl in objs[1:])
s=s.replace(' </resources>',add+' </resources>'); open(p,'w').write(s)
# --- 3dmodel.model: wrappers + build items
p=W+'/3D/3dmodel.model'; m=open(p).read()
wr=''.join('''  <object id="%d" p:UUID="000000%02d-61cb-4c03-9d28-80fed5dfa1dc" type="model">
   <components>
    <component p:path="/3D/Objects/object_1.model" objectid="%d" p:UUID="000%02d001-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>
   </components>
  </object>
'''%(wid,wid,mid,mid) for mid,wid,nm,v,f,pl in objs[1:])
m=m.replace(' </resources>',wr+' </resources>')
items=[]; k=0
def item(oid,x,y,z):
    global k; k+=1
    return '<item objectid="%d" p:UUID="000%05d-0000-4000-8000-000000000000" transform="1 0 0 0 1 0 0 0 1 %g %g %s" printable="1"/>'%(oid,k,x,y,z)
for mid,wid,nm,v,f,pl in objs:
    for x,y in pl: items.append(item(wid,x,y,0))
for x,y in A_SL: items.append(item(2,x,y,'2.11000543'))
bld=re.search(r'(<build[^>]*>)(.*?)(</build>)',m,re.S)
m=m[:bld.start(2)]+'\n  '+'\n  '.join(items)+'\n '+m[bld.end(2):]
m=re.sub(r'<metadata name="Title">[^<]*</metadata>','<metadata name="Title">Gutta Caddy slider test A-B-C v6</metadata>',m)
open(p,'w').write(m)
# --- model_settings.config
p=W+'/Metadata/model_settings.config'; c=open(p).read()
c=c.replace('Gutta-Caddy-Slider-Test-A1.3mf','Gutta-Caddy-Slider-Test-ABC-v6-A1.3mf').replace('value="V7 slim slider"','value="A current slider (V7)"')
c=re.sub(r'(<object id="4">.*?<metadata face_count=")\d+',lambda mm:mm.group(1)+str(len(objs[0][4])),c,count=1,flags=re.S)
c=re.sub(r'(<part id="3"[\s\S]*?<mesh_stat face_count=")\d+',lambda mm:mm.group(1)+str(len(objs[0][4])),c,count=1)
c=c.replace('V9 slider test rail',objs[0][2])
blk=''
for mid,wid,nm,v,f,pl in objs[1:]:
    blk+='''  <object id="%d">
    <metadata key="name" value="%s"/>
    <metadata key="extruder" value="1"/>
%s    <metadata face_count="%d"/>
    <part id="%d" subtype="normal_part">
      <metadata key="name" value="%s"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 0 0 0 0 1"/>
      <mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>
  </object>
'''%(wid,nm,SUP if nm==FD else '',len(f),mid,nm,len(f))
c=c.replace('  <plate>',blk+'  <plate>',1)
a=c.index('<model_instance>'); b=c.rindex('</model_instance>')+len('</model_instance>')
mi=lambda oid,iid,ident:'<model_instance>\n      <metadata key="object_id" value="%d"/>\n      <metadata key="instance_id" value="%d"/>\n      <metadata key="identify_id" value="%d"/>\n    </model_instance>'%(oid,iid,ident)
ins=[]; ident=100
for mid,wid,nm,v,f,pl in objs:
    for i,_ in enumerate(pl): ins.append(mi(wid,i,ident)); ident+=1
for i in range(len(A_SL)): ins.append(mi(2,i,ident)); ident+=1
c=c[:a]+'\n    '.join(ins)+c[b:]
c=re.sub(r'<metadata key="plater_name" value="[^"]*"/>','<metadata key="plater_name" value="Slider test A-B-C v6: 3 rails + 4 sliders each + C rail face-down"/>',c)
open(p,'w').write(c)
# thumbnails
if len(sys.argv)>2:
    from PIL import Image
    im=Image.open(sys.argv[2]).convert('RGB'); 
    for fn,sz in [('plate_1.png',512),('plate_1_small.png',128)]:
        t=im.copy(); t.thumbnail((sz,sz)); bg=Image.new('RGB',(sz,sz),(255,255,255)); bg.paste(t,((sz-t.width)//2,(sz-t.height)//2)); bg.save(W+'/Metadata/'+fn)
files=[]
for root,_,fs in os.walk(W):
    for fn in fs: files.append(os.path.relpath(os.path.join(root,fn),W))
order=['[Content_Types].xml','_rels/.rels']; files=order+[x for x in sorted(files) if x not in order]
with zipfile.ZipFile(DST,'w',zipfile.ZIP_DEFLATED) as zo:
    for fn in files: zo.write(os.path.join(W,fn),fn)
print('wrote',DST)
