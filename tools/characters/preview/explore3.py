import bpy, sys, time
import numpy as np
p=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
t=time.time()
bpy.ops.import_scene.fbx(filepath=p)
print('import time',time.time()-t)
sc=bpy.context.scene
print('fps',sc.render.fps,sc.render.fps_base,'range',sc.frame_start,sc.frame_end)
for o in bpy.data.objects:
    print(o.type,o.name,'parent',o.parent.name if o.parent else None, o.matrix_world.to_translation()[:], o.animation_data.action.frame_range[:] if o.animation_data and o.animation_data.action else None)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
print(len(arm.data.bones),[b.name for b in arm.data.bones][:40])
for b in arm.data.bones:
    if b.name.split('Bip01 ')[-1] in ('L Clavicle','L Thigh','Neck','Spine','Pelvis'): print(b.name,'<-',b.parent.name if b.parent else None)
a=arm.animation_data.action
t=time.time()
for f in (1,2,30,60):
    sc.frame_set(f)
    print(f,arm.matrix_world.to_translation()[:], (arm.matrix_world@arm.pose.bones['Bip01 Pelvis'].matrix).to_translation()[:], (arm.matrix_world@arm.pose.bones['Bip01 L Foot'].matrix).to_translation()[:])
print('t4',time.time()-t)
