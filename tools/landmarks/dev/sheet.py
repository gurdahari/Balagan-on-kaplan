"""contact sheet: sheet.py out.jpg cols 'cam1' 'cam2' ... (cam = x,y,z,tx,ty,tz,fov,hour,weather); env NOSUN=1 switches the sun off"""
import sys, urllib.request, urllib.parse, os
from PIL import Image
out, cols, cams = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; D='/tmp/claude-0/s/565722510795/scratchpad/lm_azrieli/'; port=os.environ.get('PORT','8791'); op=urllib.request.build_opener(urllib.request.ProxyHandler({}))
def js(t): return op.open(urllib.request.Request(f'http://localhost:{port}/js', data=t.encode())).read().decode()
js("(()=>{let L=[];game.R.scene.traverse(o=>{if(o.isDirectionalLight)L.push(o)});for(const l of L){if(%s){if(!l._k){l._k=1;let v=l.intensity;Object.defineProperty(l,'intensity',{configurable:true,get:()=>window._sun===0?0:v,set:x=>{v=x}})}}}window._sun=%s;return L.length})()" % ('true','0' if os.environ.get('NOSUN') else '1'))
js("(()=>{const d=%s;game.R.scene.traverse(o=>{if(o.geometry?.parameters?.width===3000){o._y??=o.position.y;o.position.y=o._y-d;o.updateMatrixWorld()}});return 1})()" % os.environ.get('LOW','6'))
ims=[]
for i,c in enumerate(cams):
    f=f'{D}_s{i}.png'; r=op.open(f'http://localhost:{port}/shot?out={f}&cam={c}').read().decode().strip()
    if i==0 or 'rror' in r: print(r[-200:])
    ims.append(Image.open(f).convert('RGB'))
w,h=ims[0].size; k=1000/(w*cols)*float(os.environ.get('Z','1.6')); W,H=int(w*k),int(h*k); rows=(len(ims)+cols-1)//cols; S=Image.new('RGB',(W*cols,H*rows))
for i,m in enumerate(ims): S.paste(m.resize((W,H),Image.LANCZOS),((i%cols)*W,(i//cols)*H))
S.save(out,quality=88)
