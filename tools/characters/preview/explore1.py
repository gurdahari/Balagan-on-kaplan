import bpy, sys, time
from mathutils import Matrix
p=sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
t=time.time()
print([o for o in dir(bpy.ops.import_scene)], hasattr(bpy.ops.wm,'fbx_import'))
try:
    bpy.ops.import_scene.fbx(filepath=p)
    print('import_scene.fbx ok')
except Exception as e:
    print('ERR',e)
    bpy.ops.wm.fbx_import(filepath=p)
print('time',time.time()-t)
for o in bpy.data.objects:
    print(o.type,o.name,'parent',o.parent.name if o.parent else None, 'loc',tuple(round(v,4) for v in o.location),'rot',tuple(round(v,3) for v in o.rotation_euler),'scale',tuple(round(v,4) for v in o.scale))
    if o.type=='MESH':
        me=o.data
        print('   verts',len(me.vertices),'polys',len(me.polygons),'tris',sum(len(q.vertices)-2 for q in me.polygons),'mats',[m.name for m in me.materials],'uv',[u.name for u in me.uv_layers],'vg',len(o.vertex_groups),'sk',len(me.shape_keys.key_blocks) if me.shape_keys else 0)
        cnt={}
        for q in me.polygons: cnt[q.material_index]=cnt.get(q.material_index,0)+len(q.vertices)-2
        print('   tris per mat',cnt)
    if o.type=='ARMATURE':
        print('   bones',len(o.data.bones))
        for b in o.data.bones:
            m=b.matrix_local
            print('    ',b.name,'<-',b.parent.name if b.parent else None, 'head',tuple(round(v,3) for v in b.head_local),'x',tuple(round(v,2) for v in m.col[0][:3]),'y',tuple(round(v,2) for v in m.col[1][:3]),'z',tuple(round(v,2) for v in m.col[2][:3]))
