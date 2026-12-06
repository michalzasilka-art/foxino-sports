# mont.py out.png cols img1 img2 ... (run with blender -b --factory-startup -P mont.py -- ...)
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]
out,cols=a[0],int(a[1]); files=[d+"/"+f for d in [a[2]] for f in a[3].split(",")]
ims=[]
for f in files:
    im=bpy.data.images.load(f); w,h=im.size; px=np.array(im.pixels[:],dtype=np.float32).reshape(h,w,4); ims.append(px)
h=max(i.shape[0] for i in ims); w=max(i.shape[1] for i in ims)
rows=(len(ims)+cols-1)//cols
canvas=np.ones((rows*h,cols*w,4),dtype=np.float32)
for k,px in enumerate(ims):
    r=rows-1-k//cols; c=k%cols
    canvas[r*h:r*h+px.shape[0], c*w:c*w+px.shape[1]]=px
img=bpy.data.images.new('m',cols*w,rows*h,alpha=True); img.pixels=canvas.ravel(); img.filepath_raw=out; img.file_format=('JPEG' if out.lower().endswith('.jpg') else 'PNG'); img.save(quality=88) if out.lower().endswith('.jpg') else img.save()
