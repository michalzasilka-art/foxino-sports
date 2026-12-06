# blender -b -P mont.py -- out.png cols w file...   (grid montage via numpy, white gutters)
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; out,cols,W=a[0],int(a[1]),int(a[2]); fs=a[3:]
ims=[]
for f in fs:
    im=bpy.data.images.load(f); w,h=im.size; px=np.array(im.pixels[:],np.float32).reshape(h,w,4)
    H=int(h*W/w); yi=(np.arange(H)*h/H).astype(int); xi=(np.arange(W)*w/W).astype(int); ims.append(px[yi][:,xi]); bpy.data.images.remove(im)
H=ims[0].shape[0]; rows=(len(ims)+cols-1)//cols; g=3
can=np.ones((rows*(H+g),cols*(W+g),4),np.float32)
for i,p in enumerate(ims):
    r=rows-1-i//cols; c=i%cols; can[r*(H+g):r*(H+g)+H, c*(W+g):c*(W+g)+W]=p
o=bpy.data.images.new('m',can.shape[1],can.shape[0]); o.pixels[:]=can.ravel(); o.filepath_raw=out; o.file_format='PNG'; o.save()
