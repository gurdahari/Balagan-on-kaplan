from pv_common import *
ims=[]
for a in sys.argv[2:]:
    im=Image.open(W+f'avt2/av_{a}.webp') if os.path.exists(W+f'avt2/av_{a}.webp') else Image.open(f'/home/user/balagan/game/assets/chars/av_{a}.webp'); al=np.array(im)[...,3]; rgb=np.array(im)[...,:3].copy(); bg=np.array([255,0,255]); cut=al<90; rgb2=rgb.copy(); rgb2[cut]=(rgb2[cut]*.25+bg*.4).astype(np.uint8); t=(al>=100)&(al<160); rgb3=rgb2.copy(); rgb3[t]=(rgb3[t]*.6+np.array([0,110,0])).clip(0,255).astype(np.uint8); ims.append(Image.fromarray(np.concatenate([rgb2,rgb3[:, :512]],1)))
P.sheet(ims,int(os.environ.get('COLS','1')),W+f'sheets/{sys.argv[1]}.png')
