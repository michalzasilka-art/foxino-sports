# s10_jpg.py: the body pictures as JPEG (raw pixels, no view transform): colour 2048 q90, normal 2048 q92, colour 1024 for the -m file.
import bpy, sys, os
d = sys.argv[sys.argv.index('--') + 1]
def save(src, dst, size, q, noncolor=False):
    im = bpy.data.images.load(os.path.join(d, src))
    if noncolor: im.colorspace_settings.name = 'Non-Color'
    if im.size[0] != size: im.scale(size, size)
    im.file_format = 'JPEG'
    im.save(filepath=os.path.join(d, dst), quality=q)
    print('JPG', dst, os.path.getsize(os.path.join(d, dst)))
save('cat_color.png', 'cat_color.jpg', 2048, 90)
save('cat_normal.png', 'cat_normal.jpg', 2048, 92, noncolor=True)
save('cat_color.png', 'cat_color_1k.jpg', 1024, 90)
