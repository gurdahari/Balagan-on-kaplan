# second film: joins the scenes, cuts on the bars of the game's own song "Ayalon Midnight" (140 bpm), sound mixed here
# usage: FILM=<folder> edit2.py [crf] [out, - = only check the sound] [WxH]; <folder>/out/ holds <scene>.v.mp4 and <scene>.wav written by film.mjs (scenes in tools/test/film/)
import subprocess,wave,numpy as np,sys,os
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))+'/'; F=os.environ.get('FILM','film').rstrip('/')+'/'; O=F+'out/'; A=R+'game/assets/audio/'; SR=48000; FPS=30; BAR=240/140; crf=sys.argv[1] if len(sys.argv)>1 else '20'; out=sys.argv[2] if len(sys.argv)>2 else F+'gta_tel_aviv.mp4'; size=sys.argv[3] if len(sys.argv)>3 else ''
# scene, first second used, length in bars (or seconds, negative), loudness change in dB
P=[('a_market',0,-6.6,6),('b_arrive',.913,8,5),('c_stairs',.4,4,8),('d_food',1.3,4,8),('e_guards',2.2,4,8),('f_theatre',.5,4,6),('g_2023',0,-8.6,1),('h_2026',0,-9.4,1)]
CURVE={'b_arrive':([0,7.0,7.12,9.0,10.0,15],[5,5,3,3,6,6]),'h_2026':([0,3.7,5.4,9.4],[1,1,-3,-3])}
def music(lay,at,B):
    M=-8
    if 'a_market' in at: lay(0,[(B(4)+.257,B(12)),(B(16),B(36)+.25)],M,.25,.35)
    if 'h_2026' in at: lay(at['h_2026']+5.4-B(1),[(B(35),B(38)+.4)],M+2,.3,1.0)
P=[p for p in P if os.path.exists(O+p[0]+'.wav')]
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout; return np.frombuffer(r,np.float32).reshape(-1,2).astype(np.float64)
db=lambda x:10**(x/20); fr=lambda t:int(round(t*FPS)); rows=[]; t=0; at={}
for s,a,n,g in P:
    L=-n if n<0 else n*BAR; i=fr(a); j=i+fr(t+L)-fr(t); rows.append((s,i,j,g,fr(t))); at[s]=t; t+=L
T=fr(t); N=int(T/FPS*SR); mix=np.zeros((N+SR,2)); print('length %.2f s'%(T/FPS)); X={}
for s,i,j,g,k in rows:
    w=X.setdefault(s,load(O+s+'.wav')); a=int(i/FPS*SR); n=int((j-i)/FPS*SR); pre=int(.02*SR) if a>.02*SR else 0; post=int(.06*SR); q=w[a-pre:a+n+post].copy(); e=np.ones(len(q)); f=max(pre*2,int(.012*SR)); e[:f]*=np.sin(np.linspace(0,np.pi/2,f))**2; f=min(post*2,len(q)); e[-f:]*=np.cos(np.linspace(0,np.pi/2,f))**2
    tt=np.arange(len(q))/SR+(a-pre)/SR; G=db(np.interp(tt,*CURVE[s]) if s in CURVE else np.full(len(q),float(g))); p0=int(k/FPS*SR)-pre; mix[p0:p0+len(q)]+=q*(e*G)[:,None]
    print('%6.2f  %-10s %.2f-%.2f rms %.1f'%(k/FPS,s,i/FPS,j/FPS,20*np.log10(np.sqrt((q*G[:,None])**2).mean()+1e-9)))
song=load(A+'radio_hiphop_2.mp3'); B=lambda n:n*BAR
def lay(t,parts,g,fi=.01,fo=.05):   # parts of the song [from, to] in seconds, joined with 12 ms cross-fades just before the bar
    c=int(.012*SR); y=np.zeros((0,2))
    for k,(a,b) in enumerate(parts):
        z=song[int(a*SR)-(c if k else 0):int(b*SR)].copy()
        if k: r=np.linspace(0,1,c)[:,None]; y[-c:]=y[-c:]*(1-r)+z[:c]*r; z=z[c:]
        y=np.concatenate([y,z])
    f=int(fi*SR); y[:f]*=np.linspace(0,1,f)[:,None]; f=int(fo*SR); y[-f:]*=(np.cos(np.linspace(0,np.pi/2,f))**2)[:,None]; p=int(t*SR); m=min(len(y),len(mix)-p); mix[p:p+m]+=y[:m]*db(g); print('music at %.2f, %.2f s'%(t,len(y)/SR))
music(lay,at,B)
mix=mix[:N]; f=int(.25*SR); mix[:f]*=np.linspace(0,1,f)[:,None]; f=int(1.0*SR); mix[-f:]*=(np.cos(np.linspace(0,np.pi/2,f))**2)[:,None]
def wav(p,x):
    w=wave.open(p,'wb'); w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); d=(np.clip(x,-1,1)*8388607).astype('<i4'); w.writeframes(d.view(np.uint8).reshape(-1,4)[:,:3].tobytes()); w.close()
wav(F+'mix2.wav',mix*.35)
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',F+'mix2.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr; I=float(r.rsplit('I:',1)[1].split('LUFS')[0]); gain=-14.5-I; print('integrated %.1f LUFS, gain %.1f dB'%(I,gain))
if out=='-': sys.exit()
src=[]
for s,*_ in rows: src+=['-i',O+s+'.v.mp4']
fc=''.join('[%d:v]trim=start_frame=%d:end_frame=%d,setpts=PTS-STARTPTS[p%d];'%(k,i,j,k) for k,(s,i,j,g,_) in enumerate(rows))
fc+=''.join('[p%d]'%k for k in range(len(rows)))+'concat=n=%d:v=1:a=0[f];[%d:v]format=rgba,fade=t=in:st=%.3f:d=0.6:alpha=1[c];[f][c]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.4,fade=t=out:st=%.3f:d=0.8%s,format=yuv420p[v];[%d:a]volume=%.2fdB,alimiter=limit=0.70:attack=3:release=90:level=disabled[a]'%(len(rows),len(rows)+1,at.get('h_2026',T/FPS-4)+5.9,T/FPS-.8,(',scale='+size) if size else '',len(rows),gain)
c=['ffmpeg','-y','-loglevel','error',*src,'-i',F+'mix2.wav','-loop','1','-framerate','30','-t','%.3f'%(T/FPS),'-i',R+'tools/test/film/credit.png','-filter_complex',fc,'-map','[v]','-map','[a]','-c:v','libx264','-preset','slow' if not size else 'veryfast','-crf',crf,'-maxrate','6.5M','-bufsize','13M','-profile:v','high','-r','30','-c:a','aac','-b:a','192k','-movflags','+faststart',out]
subprocess.run(c,check=True); print(out,os.path.getsize(out)/1e6,'MB')
r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',out,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; print(' '.join(r.rsplit('Summary:',1)[1].split()))
