"""Cycles previews for the vehicle generator (only used while modelling, not part of the build)."""
import bpy, os, sys, numpy as np
from math import radians, sin, cos, pi, tan, atan
from mathutils import Matrix, Vector
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SCR = '/tmp/claude-0/s/565722510795/scratchpad/veh'
C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])                       # game (y up) -> blender (z up)

MATS = [  # name, colour, metallic, rough, coat, emission strength
    ('paint', (.35, .02, .02), .25, .38, 1, 0), ('paint2', (.02, .05, .30), 0, .4, 1, 0), ('dark', (.012, .012, .013), 0, .45, 0, 0),
    ('chrome', (.75, .76, .78), 1, .12, 0, 0), ('rubber', (.018, .018, .018), 0, .85, 0, 0), ('head', (.9, .93, 1), 0, .2, 0, 1.2),
    ('tail', (.55, .01, .01), 0, .25, 0, .5), ('ind', (.9, .35, .02), 0, .25, 0, .3), ('sred', (.8, .02, .02), 0, .2, 0, .8), ('sblue', (.02, .08, .9), 0, .2, 0, .8),
    ('interior', (.03, .03, .033), 0, .7, 0, 0), ('decal', (1, 1, 1), 0, .45, 0, 0), ('metal', (.42, .42, .43), 1, .35, 0, 0), ('seat', (.05, .052, .06), 0, .9, 0, 0),
    ('white', (.8, .8, .8), 0, .4, 0, 0), ('glass15', (.02, .025, .03), 0, .05, 1, 0)]


def env_image(kind='street'):
    H, W = 512, 1024
    v = (np.arange(H) + .5) / H; el = (0.5 - v) * pi                    # row 0 = zenith
    im = np.zeros((H, W, 3), np.float32); az = (np.arange(W) + .5) / W * 2 * pi
    e = el[:, None]
    sky = np.where(e > 0, 1, 0)
    t = np.clip(e / (pi / 2), 0, 1) ** .55
    hor, zen = np.array([.95, .97, 1.0]), np.array([.16, .30, .62])
    im[:] = (hor * (1 - t[..., None]) + zen * t[..., None]) * 1.05
    rng = np.random.default_rng(3)
    if kind == 'street':                                                 # skyline of blocks, hard edges
        x = 0
        while x < W:
            w = int(rng.integers(18, 60)); h = radians(rng.uniform(3, 17)); g = rng.uniform(.28, .75)
            c = np.array([g, g * .97, g * .9]) * rng.uniform(.8, 1.1)
            m = (el > 0) & (el < h); im[np.ix_(m, np.arange(x, min(W, x + w)))] = c
            for fl in np.arange(radians(1.5), h, radians(1.6)):          # window rows
                r = np.flatnonzero((el > fl) & (el < fl + radians(.7)))
                if len(r): im[np.ix_(r, np.arange(x + 2, min(W, x + w - 2)))] = c * .45
            x += w + (int(rng.integers(0, 14)) if rng.random() < .4 else 0)
    if kind == 'studio':                                                 # zebra stripes for surface analysis
        s = (np.floor(np.degrees(el) / 6) % 2)[:, None, None]; im[:] = .06 + s * 1.1
    gr = np.array([.17, .165, .16])
    im = np.where((e > 0)[..., None], im, gr * (1 + .3 * np.clip(-e / .5, 0, 1))[..., None])
    out = np.ones((H, W, 4), np.float32); out[..., :3] = im[::-1]
    b = bpy.data.images.new('env_' + kind, W, H, float_buffer=True, alpha=False)
    b.colorspace_settings.name = 'Linear Rec.709'
    b.pixels.foreach_set(out.ravel()); b.update(); return b


class Stage:
    def __init__(s, w=640, h=400, samples=24, env='street', sun=3.2, atlas=None, threads=2, ground=True):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        sc = s.sc = bpy.context.scene; sc.render.engine = 'CYCLES'
        cy = sc.cycles; cy.device = 'CPU'; cy.samples = samples; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03
        cy.use_denoising = True
        try: cy.denoiser = 'OPENIMAGEDENOISE'
        except Exception: pass
        cy.max_bounces = 6; cy.transparent_max_bounces = 12; cy.caustics_reflective = cy.caustics_refractive = False
        sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
        sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.film_transparent = False
        sc.view_settings.view_transform = 'AgX'
        try: sc.view_settings.look = 'AgX - Medium High Contrast'
        except Exception: pass
        sc.render.use_persistent_data = True
        wd = bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; nt = wd.node_tree
        bg = nt.nodes.get('Background') or nt.nodes.new('ShaderNodeBackground')
        t = nt.nodes.new('ShaderNodeTexEnvironment'); t.image = env_image(env)
        nt.links.new(t.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .9
        if sun:
            l = bpy.data.lights.new('sun', 'SUN'); l.energy = sun; l.angle = radians(1.5); o = bpy.data.objects.new('sun', l)
            o.rotation_euler = (radians(48), 0, radians(38)); sc.collection.objects.link(o)
        if ground:
            me = bpy.data.meshes.new('g'); q = 60
            me.from_pydata([(-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0)], [], [(0, 1, 2, 3)])
            g = bpy.data.objects.new('g', me); sc.collection.objects.link(g)
            m = bpy.data.materials.new('ground'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
            b.inputs['Base Color'].default_value = (.13, .13, .135, 1); b.inputs['Roughness'].default_value = .8; me.materials.append(m)
        s.atlas = atlas; s.objs = []; s.mats = {}

    def material(s, i, colors):
        key = (i, tuple(colors.get(i, ())))
        if key in s.mats: return s.mats[key]
        n, c, me, ro, co, em = MATS[i]; c = colors.get(i, c)
        m = bpy.data.materials.new(n); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']
        b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = me; b.inputs['Roughness'].default_value = ro
        b.inputs['Coat Weight'].default_value = co; b.inputs['Coat Roughness'].default_value = .03
        if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
        if i == 11 and s.atlas:
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(s.atlas, check_existing=True)
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            pc = colors.get(0, MATS[0][1])
            mx.inputs[6].default_value = (*pc, 1); nt.links.new(t.outputs[1], mx.inputs[0]); nt.links.new(t.outputs[0], mx.inputs[7])
            nt.links.new(mx.outputs[2], b.inputs['Base Color'])
        s.mats[key] = m; return m

    def glassmat(s, i):
        key = ('g', i)
        if key in s.mats: return s.mats[key]
        m = bpy.data.materials.new('glass%d' % i); m.use_nodes = True; nt = m.node_tree
        for n in list(nt.nodes):
            if n.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n)
        out = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        tint = {15: (.42, .47, .46), 5: (.93, .95, .97), 6: (.75, .05, .04), 7: (1, .5, .1)}.get(i, (.5, .5, .5))
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (*tint, 1)
        gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02
        fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.5
        mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], out.inputs[0]); s.mats[key] = m; return m

    def add(s, arr, M=None, colors={}, glass=False, name='m'):
        """arr = (P, N, U, M, T) in game space"""
        P, N, U, mid, T = arr
        if len(T) == 0: return None
        if M is not None:
            M = np.asarray(M, float); P = P @ M[:3, :3].T + M[:3, 3]; N = N @ np.linalg.inv(M[:3, :3])
            if np.linalg.det(M[:3, :3]) < 0: T = T[:, ::-1]
        P = P @ C.T; N = N @ C.T
        me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype(np.float32).ravel())
        me.loops.add(len(T) * 3); me.loops.foreach_set('vertex_index', T.astype(np.int32).ravel())
        me.polygons.add(len(T)); me.polygons.foreach_set('loop_start', np.arange(0, len(T) * 3, 3, dtype=np.int32))
        ids = sorted(set(mid[T[:, 0]].tolist()))
        for i in ids: me.materials.append(s.glassmat(i) if glass else s.material(i, colors))
        lut = np.zeros(16, np.int32); lut[ids] = np.arange(len(ids))
        me.polygons.foreach_set('material_index', lut[mid[T[:, 0]]])
        uv = me.uv_layers.new(name='uv'); uv.data.foreach_set('uv', U[T].reshape(-1, 2).astype(np.float32).ravel())
        me.update(calc_edges=True); me.validate(verbose=False)
        n = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        if len(me.loops) == len(T) * 3: me.normals_split_custom_set(n[T].reshape(-1, 3).astype(np.float32))
        o = bpy.data.objects.new(name, me); s.sc.collection.objects.link(o); s.objs.append(o); return o

    def clear(s):
        for o in s.objs: bpy.data.objects.remove(o, do_unlink=True)
        s.objs = []

    def shoot(s, out, az=35, el=12, dist=7, tgt=(0, .7, 0), fov=30, ortho=None):
        """az: 0 = from the front (+Z), 90 = from the car's left (+X)"""
        a, e = radians(az), radians(el); t = np.array(tgt, float)
        p = t + dist * np.array([sin(a) * cos(e), sin(e), cos(a) * cos(e)])
        cam = s.sc.camera
        if cam is None:
            cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.sc.collection.objects.link(cam); s.sc.camera = cam
        pb, tb = Vector(C @ p), Vector(C @ t)
        up = 'Y'; q = (tb - pb).to_track_quat('-Z', up); cam.matrix_world = Matrix.Translation(pb) @ q.to_matrix().to_4x4()
        cam.data.clip_start = .02; cam.data.clip_end = 300
        if ortho: cam.data.type = 'ORTHO'; cam.data.ortho_scale = ortho
        else: cam.data.type = 'PERSP'; cam.data.angle = radians(fov)
        s.sc.render.filepath = out; s.sc.render.image_settings.file_format = 'PNG'
        so = os.dup(1); dn = os.open(os.devnull, os.O_WRONLY); os.dup2(dn, 1)
        try: bpy.ops.render.render(write_still=True)
        finally: os.dup2(so, 1); os.close(so); os.close(dn)
        return out


def sheet(files, out, cols=2):
    ims = [Image.open(f).convert('RGB') for f in files]; w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    S = Image.new('RGB', (w * cols, h * rows))
    for i, im in enumerate(ims): S.paste(im, (w * (i % cols), h * (i // cols)))
    S.save(out); return out
