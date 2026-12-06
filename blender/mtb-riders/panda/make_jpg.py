# make_jpg.py: the baked PNGs -> the GLB pictures (JPEG): colour 2048, normal <res>, and the 1024 colour for the light file.
#   blender -b --factory-startup -P make_jpg.py -- <dir> <normal_res> [quality]
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
D, NR = a[0], int(a[1]); QL = int(a[2]) if len(a) > 2 else 88
sc = bpy.context.scene
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
st = sc.render.image_settings; st.file_format = 'JPEG'; st.quality = QL; st.color_mode = 'RGB'
def out(src, dst, res, noncolor):
    im = bpy.data.images.load(os.path.join(D, src))
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    if res and im.size[0] != res: im.scale(res, res)
    im.save_render(os.path.join(D, dst), scene=sc)
    print('JPG', dst, im.size[:], os.path.getsize(os.path.join(D, dst)))
out('panda_color.png', 'panda_color.jpg', 0, False)
out('panda_color.png', 'panda_color_1024.jpg', 1024, False)
out('panda_normal.png', 'panda_normal.jpg', NR, True)
