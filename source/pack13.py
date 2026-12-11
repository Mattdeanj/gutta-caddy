import os
H = os.environ.get('GC_HOME', os.path.expanduser('~'))  # workspace; rebuild.sh sets it
import numpy as np, re, shutil, os, zipfile, json, sys
sys.path.insert(0,'.'); from load import load
exec(open('pack7.py').read().split('D=')[0])          # mesh_xml, put, rw, pack helpers
D=H+'/deliver'
out=H+'/out13'; shutil.rmtree(out,ignore_errors=True); shutil.copytree(H+'/out12',out)
nv,nf,wv,wf,ov,of=[np.load(f'{k}.npy') for k in ['navy_v','navy_f','white_v','white_f','orange_v','orange_f']]
def fixmodel(s):
    s=put(put(s,1,nv,nf),2,wv,wf)
    return s.replace('</resources>','  <object id="5" p:UUID="00050000-81cb-4c03-9d28-80fed5dfa1dc" type="model">\n   '+mesh_xml(ov,of)+'\n  </object>\n </resources>')
rw(out+'/3D/Objects/object_1.model',fixmodel)
L,W,g=124.9,52.4,6.0; s0=(256-(L+W+g))/2
cen=[(s0+L/2,s0+W/2),(s0+L+g+W/2,s0+L/2),(s0+W+g+L/2,s0+L+g+W/2),(s0+W/2,s0+W+g+L/2)]
def fixbuild(m):
    items=re.findall(r'<item objectid="4" [^>]*transform="([^"]+)"',m)
    for t,(cx,cy) in zip(items,cen):
        v=t.split(); v[9]='%.2f'%cx; v[10]='%.2f'%cy; m=m.replace('transform="%s"'%t,'transform="%s"'%' '.join(v),1)
    m=m.replace('<component p:path="/3D/Objects/object_1.model" objectid="3"',
      '<component p:path="/3D/Objects/object_1.model" objectid="5" p:UUID="00010003-b206-40ff-9872-83e8017abed1" transform="1 0 0 0 1 0 0 0 1 0 0 5.870000"/>\n    <component p:path="/3D/Objects/object_1.model" objectid="3"')
    return re.sub(r'<metadata name="Title">[^<]*</metadata>','<metadata name="Title">Gutta Caddy V13 - four bodies, three colours</metadata>',m)
rw(out+'/3D/3dmodel.model',fixbuild)
def fixms(c):
    c=re.sub(r'<metadata face_count="\d+"/>','<metadata face_count="%d"/>'%(len(nf)+len(wf)+len(of)+24),c,count=1)
    c=re.sub(r'(<part id="1"[\s\S]*?<mesh_stat face_count=")\d+',lambda mm:mm.group(1)+str(len(nf)),c,count=1)
    c=re.sub(r'(<part id="2"[\s\S]*?<mesh_stat face_count=")\d+',lambda mm:mm.group(1)+str(len(wf)),c,count=1)
    c=c.replace('value="White - 0.64 mm flush legends and scale marks"','value="White - flush legends, scale marks and side lettering"')
    c=c.replace('value="Navy - two long-edge logos, body, flow passages and original rails"','value="Navy - body, rails, wells"')
    orange='''    <part id="5" subtype="normal_part">
      <metadata key="name" value="Orange - caddy-bag U in the side lettering"/>
      <metadata key="matrix" value="1 0 0 0 0 1 0 0 0 0 1 5.870000 0 0 0 1"/>
      <metadata key="source_offset_z" value="5.870000"/>
      <metadata key="extruder" value="3"/>
      <mesh_stat face_count="%d" edges_fixed="0" degenerate_facets="0" facets_removed="0" facets_reversed="0" backwards_edges="0"/>
    </part>
'''%len(of)
    c=c.replace('    <part id="3" subtype="support_blocker">',orange+'    <part id="3" subtype="support_blocker">')
    return c.replace('Gutta Caddy V12','Gutta Caddy V13').replace('Gutta-Caddy-V12-Body-A1.3mf','Gutta-Caddy-V13-Body-3color-A1.3mf')
rw(out+'/Metadata/model_settings.config',fixms)
# third filament: copy the white filament's settings, orange colour, flush table for three filaments
p=out+'/Metadata/project_settings.config'; d=json.load(open(p))
skip=lambda k: k.startswith('machine_') or k in ('start_end_points',)
n=0
for k,v in list(d.items()):
    if isinstance(v,list) and len(v)==2 and not skip(k): d[k]=v+[v[1]]; n+=1
ORANGE='#E8642C'
d['filament_colour'][2]=ORANGE; d['filament_multi_colour'][2]=ORANGE; d['filament_self_index'][2]='3'
for k in ('inherits_group','different_settings_to_system'): d[k]=d[k][:3]+['']+d[k][3:]
d['flush_volumes_vector']=d['flush_volumes_vector']+['140','140']
#                 to: navy white orange
d['flush_volumes_matrix']=['0','690','400',   '300','0','220',   '260','560','0']
json.dump(d,open(p,'w'),indent=4)
print('extended',n,'per-filament settings')
pack(out,D+'/Gutta-Caddy-V13-Body-3color-A1.3mf')
shutil.rmtree(H+'/chk',ignore_errors=True); zipfile.ZipFile(D+'/Gutta-Caddy-V13-Body-3color-A1.3mf').extractall(H+'/chk')
ms=load(H+'/chk/3D/Objects/object_1.model'); print({k:(len(x.faces),x.is_volume,x.bounds.round(1).tolist()) for k,x in ms.items()})
d=json.load(open(H+'/chk/Metadata/project_settings.config')); print(d['filament_colour'], len(d['filament_settings_id']), d['flush_volumes_matrix'])
print(re.findall(r'objectid="\d"',open(H+'/chk/3D/3dmodel.model').read()))
