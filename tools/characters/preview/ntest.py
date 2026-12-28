from pv_common import *
import cv2
R='/tmp/claude-0/s/565722510795/scratchpad/ext/rb/files/Assets/Avatars'
for n in ('m022_body','m022_head','m001_body','f008_body','m025_head'):
    im=np.array(Image.open(glob.glob(R+f'/*/*/Textures/{n}_normal.tga')[0]).convert('RGB')).astype(np.float32)/127.5-1; col=np.array(Image.open(glob.glob(R+f'/*/*/Textures/{n}_color.tga')[0]).convert('RGB')).astype(np.float32).mean(-1)
    r,g,b=[cv2.GaussianBlur(im[...,k],(0,0),1.0) for k in range(3)]; ry=np.gradient(r,axis=0); gx=np.gradient(g,axis=1); m=(np.abs(ry)+np.abs(gx))>.004
    c=np.corrcoef(ry[m],gx[m])[0,1]; print(n,im.shape,'mean',np.round(im.mean((0,1)),3),'corr(dR/dy_down,dG/dx)=%.3f'%c,'=> green',('DOWN (DirectX)' if c>0 else 'UP (OpenGL)'),'len',round(float(np.linalg.norm(im,axis=-1).mean()),3))
