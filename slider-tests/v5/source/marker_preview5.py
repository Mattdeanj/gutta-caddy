import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from build_lib import to_mf, from_mf, box
from render2 import render
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
L=lambda d,n: trimesh.Trimesh(np.load(d+n+'_v.npy'),np.load(d+n+'_f.npy'),process=False)
NAVY=(34/255,46/255,64/255); WH=(0.97,0.97,0.955)
rail=from_mf(to_mf(L('/tmp/w/out5/','railC'))^box(-10.5,11.5,-9,9,-1,9))
def mv(m,x): m=m.copy(); m.apply_translation([x,0,0]); return m
S=mv(L('/tmp/w/out5/','sliderC_std'),0.7)
fig=plt.figure(figsize=(17,7.6)); fig.patch.set_facecolor('white')
fig.text(0.03,0.93,'C slider reference mark: see-through arrowheads, one colour  (preview, not yet printed)',fontsize=20,weight='bold',color='#1c2636')
fig.text(0.03,0.885,'A narrow arrowhead is cut right through each side of the slider, base toward the centre and point toward the scale. The navy body shows through it.',fontsize=12.5,color='#444')
for i,(t,cam,px) in enumerate((('Seen from above',[0,-0.0005,1],0.02),('Seen at an angle',[-0.35,-0.8,1],0.02))):
    render([(rail,NAVY),(S,WH)],cam,px,'/tmp/w/mk5_%d.png'%i,pad=0.5)
    ax=fig.add_axes([0.03+0.49*i,0.03,0.46,0.8]); ax.imshow(Image.open('/tmp/w/mk5_%d.png'%i)); ax.axis('off'); ax.set_title(t,fontsize=14,loc='left',weight='bold',color='#e8642c')
fig.savefig('/tmp/w/Gutta-Caddy-C-slider-arrow-cutout-marker.png',dpi=85); print('ok')
