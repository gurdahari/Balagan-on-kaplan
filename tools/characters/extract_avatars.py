"""Step 1b: read the Rocketbox avatar FBX files into plain npz (three.js axes, metres).

Run with a Python that has Blender's `bpy`:   python extract_avatars.py <out dir> <avatar folder> [<avatar folder> ...]
An avatar folder is  <...>/Male_Adult_17  with  Export/*.fbx  and  Textures/*.tga
Source: Microsoft Rocketbox avatar library, MIT licence, https://github.com/microsoft/Microsoft-Rocketbox
Output: <out>/<id>.npz : v [V,3], tri [T,3], uv [T,3,2] (v up), nrm [T,3,3], mat [T], mats (names),
        bones (names), parents, B [N,4,4] (world rest), wi [V,8] wv [V,8]
"""
import bpy, sys, os, glob, time
import numpy as np
B2T = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]], float)

def extract(folder, out):
    t0 = time.time()
    aid = os.path.basename(folder.rstrip('/')).lower()
    fbx = [p for p in glob.glob(os.path.join(folder, 'Export', '*.fbx')) if 'facial' not in p][0]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.fbx(filepath=fbx)
    arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
    ob = max((o for o in bpy.data.objects if o.type == 'MESH'), key=lambda o: len(o.data.vertices))
    me = ob.data; me.calc_loop_triangles()
    W = B2T @ np.array(ob.matrix_world)
    V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3)
    V = V @ W[:3, :3].T + W[:3, 3]
    T = len(me.loop_triangles)
    tri = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tri); tri = tri.reshape(-1, 3)
    lp = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get('loops', lp); lp = lp.reshape(-1, 3)
    mt = np.empty(T, np.int32); me.loop_triangles.foreach_get('material_index', mt)
    uv = np.empty(len(me.loops) * 2); me.uv_layers[0].uv.foreach_get('vector', uv); uv = uv.reshape(-1, 2)[lp]
    nr = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)[lp]
    N = np.linalg.inv(W[:3, :3]).T; nr = nr @ N.T; nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-12
    names = [b.name for b in arm.data.bones]; idx = {n: i for i, n in enumerate(names)}
    A = B2T @ np.array(arm.matrix_world)
    B = np.array([A @ np.array(b.matrix_local) for b in arm.data.bones])
    B[:, :3, :3] /= np.linalg.norm(B[:, :3, 0], axis=-1)[:, None, None]
    par = np.array([idx[b.parent.name] if b.parent else -1 for b in arm.data.bones])
    gmap = {g.index: idx.get(g.name, -1) for g in ob.vertex_groups}
    wi = np.zeros((len(V), 8), np.int32); wv = np.zeros((len(V), 8), np.float32); mx = 0
    for k, v in enumerate(me.vertices):
        g = sorted(((x.weight, gmap[x.group]) for x in v.groups if x.weight > 0 and gmap[x.group] >= 0), reverse=True)
        mx = max(mx, len(g))
        for q, (w, b) in enumerate(g[:8]): wi[k, q] = b; wv[k, q] = w
    wv /= wv.sum(1, keepdims=True)
    os.makedirs(out, exist_ok=True)
    np.savez_compressed(os.path.join(out, aid + '.npz'), v=V.astype(np.float32), tri=tri, uv=uv.astype(np.float32), nrm=nr.astype(np.float32),
        mat=mt, mats=np.array([m.name for m in me.materials]), bones=np.array(names), parents=par, B=B, wi=wi, wv=wv, folder=folder)
    print(f'{aid:24s} V {len(V)} T {T} h {V[:,1].max():.3f} miny {V[:,1].min():.4f} maxinf {mx} pelvis {B[0][:3,3].round(3)} mats {[m.name for m in me.materials]} {time.time()-t0:.1f}s', flush=True)

if __name__ == '__main__':
    for f in sys.argv[2:]: extract(f, sys.argv[1])
