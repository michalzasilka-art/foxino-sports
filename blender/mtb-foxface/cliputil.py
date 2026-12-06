# cliputil.py: play one clip of the imported foxino-ride actions on every object it drives (slotted actions, the armature's slot is OBArmature)
import bpy
def setclip(name, frame=None):
    act = bpy.data.actions[name] if name else None
    for o in bpy.context.scene.objects:
        if act is None:
            if o.animation_data: o.animation_data.action = None
            continue
        ids = ['OB' + o.name] + (['OBArmature'] if o.type == 'ARMATURE' else [])
        slot = next((act.slots[i] for i in ids if i in act.slots), None)
        if slot is None: continue
        ad = o.animation_data or o.animation_data_create()
        ad.action = act; ad.action_slot = slot
    if frame is not None: bpy.context.scene.frame_set(int(frame))
    bpy.context.view_layer.update()
