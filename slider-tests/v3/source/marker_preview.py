import sys; sys.path.insert(0,'/tmp/gc/Gutta-Caddy-handoff/source'); sys.path.insert(0,'/tmp/s')
import numpy as np, trimesh
from build_lib import to_mf, from_mf, box
from render2 import render
from PIL import Image
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
L=lambda d,n: trimesh.Trimesh(np.load(d+n+'_v.npy'),np.load(d+n+'_f.npy'),process=False)
NAVY=(34/255,46/255,64/255); WH=(0.97,0.97,0.955); OR=(232/255,100/255,44/255)
rail=from_mf(to_mf(L('/tmp/w/out3/','railC'))^box(-10.5,11.5,-9,9,-1,9))
def mv(m,x): m=m.copy(); m.apply_translation([x,0,0]); return m
X=0.7
mk=L('/tmp/w/out3/','markerC'); mk.apply_translation([0,0,0.004])
opts=[('Before (revision 2): thin line',[(mv(L('/tmp/w/out2/','sliderC_std'),X),WH)]),
      ('1  Recessed arrowheads, one colour',[(mv(L('/tmp/w/out3/','sliderC_std'),X),WH)]),
      ('2  Arrowheads inlaid in orange',[(mv(L('/tmp/w/out3/','sliderC_std'),X),WH),(mv(mk,X),OR)]),
      ('3  Arrowheads inlaid in navy',[(mv(L('/tmp/w/out3/','sliderC_std'),X),WH),(mv(mk,X),NAVY)])]
fig=plt.figure(figsize=(17,11)); fig.patch.set_facecolor('white')
fig.text(0.03,0.955,'C slider reference mark: options  (preview, not yet printed)',fontsize=21,weight='bold',color='#1c2636')
fig.text(0.03,0.925,'Two arrowheads, one pointing at the number row and one at the tick row. The tips sit exactly on the click position.',fontsize=12.5,color='#444')
for i,(t,sl) in enumerate(opts):
    render([(rail,NAVY)]+sl,[0,-0.55,1],0.02,'/tmp/w/mk_%d.png'%i,pad=0.5)
    ax=fig.add_axes([0.03+0.49*(i%2),0.47-0.45*(i//2),0.46,0.40]); ax.imshow(Image.open('/tmp/w/mk_%d.png'%i)); ax.axis('off')
    ax.set_title(t,fontsize=15,loc='left',weight='bold',color='#e8642c' if i else '#555')
fig.savefig('/tmp/w/Gutta-Caddy-C-slider-marker-options.png',dpi=85); print('ok')
