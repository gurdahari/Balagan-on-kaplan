import sys, os, glob, importlib.util
pp=glob.glob('/tmp/claude-0/s/565722510795/scratchpad/work/bvenv/lib/python3*/site-packages/bpy/*/scripts/addons_core/io_scene_fbx')[0]
sys.path.insert(0, os.path.dirname(pp))
from io_scene_fbx import parse_fbx
def nm(b): return b.split(b'\x00\x01')[0].decode('latin1')
for p in sys.argv[1:]:
    root,ver=parse_fbx.parse(p)
    print('==',os.path.basename(p),ver)
    for e in root.elems:
        if e.id==b'Objects':
            c={}
            for o in e.elems:
                c.setdefault(o.id.decode(),[]).append(o)
            print({k:len(v) for k,v in c.items()})
            for o in c.get('Geometry',[]):
                d={x.id.decode():x for x in o.elems}
                nv=len(d['Vertices'].props[0])//3 if 'Vertices' in d else 0
                ni=len(d['PolygonVertexIndex'].props[0]) if 'PolygonVertexIndex' in d else 0
                print('  geo',o.props[0],nm(o.props[1]),o.props[2],nv,ni, [k for k in d if k.startswith('Layer')])
            for o in c.get('Model',[]):
                if o.props[2] in (b'Mesh',b'Null',b'LodGroup',b'Root'): print('  model',o.props[0],nm(o.props[1]),o.props[2])
            for o in c.get('Material',[]): print('  mat',o.props[0],nm(o.props[1]))
            for o in c.get('Texture',[]): print('  tex',nm(o.props[1]),[x.props for x in o.elems if x.id in (b'RelativeFilename',)])
