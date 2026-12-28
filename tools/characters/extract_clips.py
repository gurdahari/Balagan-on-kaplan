"""Step 1a: read the Rocketbox mocap FBX files and store world-space bone matrices.

Run with a Python that has Blender's `bpy`:   python extract_clips.py <Animations dir> <out dir>
Source: Microsoft Rocketbox avatar library, MIT licence, https://github.com/microsoft/Microsoft-Rocketbox
        Assets/Animations/all_animations_max_motextr_{static,xy,xyz}/*.max.fbx
Output: <out>/<clip>.npz with  bones, fps, M [F,22,4,4] float32 (world, three.js axes, metres)
"""
import bpy, sys, os, glob, time
import numpy as np

BONES = ['Pelvis','Spine','Spine1','Spine2','Neck','Head',
         'L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand',
         'L Thigh','L Calf','L Foot','L Toe0','R Thigh','R Calf','R Foot','R Toe0']
# blender world (x left, -y forward, z up) -> three.js (x left, y up, z forward)
B2T = np.array([[1,0,0,0],[0,0,1,0],[0,-1,0,0],[0,0,0,1]], float)

def main(src, out):
    os.makedirs(out, exist_ok=True)
    for p in sorted(glob.glob(os.path.join(src, '*', '*.fbx'))):
        name = os.path.basename(p).split('.')[0]
        dst = os.path.join(out, name + '.npz')
        if os.path.exists(dst): continue
        t = time.time()
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.fbx(filepath=p)
        arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        sc = bpy.context.scene
        a0, a1 = arm.animation_data.action.frame_range
        a0, a1 = int(round(a0)), int(round(a1))
        pre = 'Bip01 ' if 'Bip01 Pelvis' in arm.pose.bones else ''
        pb = [arm.pose.bones[pre + b] for b in BONES]
        M = np.empty((a1 - a0 + 1, len(BONES), 4, 4))
        for k, f in enumerate(range(a0, a1 + 1)):
            sc.frame_set(f)
            W = np.array(arm.matrix_world)
            for j, b in enumerate(pb): M[k, j] = W @ np.array(b.matrix)
        M = np.einsum('ij,fbjk->fbik', B2T, M)
        # remove the 0.01 scale that the importer keeps on the armature object
        s = np.linalg.norm(M[..., :3, 0], axis=-1)[..., None, None]
        M[..., :3, :3] /= s
        np.savez_compressed(dst, bones=np.array(BONES), fps=sc.render.fps / sc.render.fps_base, M=M.astype(np.float32),
                            folder=os.path.basename(os.path.dirname(p)))
        print(f'{name:34s} frames {len(M):5d} fps {sc.render.fps}  {time.time()-t:.1f}s', flush=True)

if __name__ == '__main__': main(sys.argv[-2], sys.argv[-1])
