import sys, json, os
from PIL import Image
SRC="/mnt/user-data/uploads/POKEMON/pokesurvivor-offline-src/assets/pokemon"
def load(d,n):
    p=f"{SRC}/{d}/{n}.png"
    return Image.open(p).convert("RGBA") if os.path.exists(p) else None
def detect_fw(im, lo=16):
    W,H=im.size; fh=H//8; px=im.load(); cand=[]
    for n in range(2,20):
        if W%n: continue
        fw=W//n
        if fw<lo: continue
        cross=0
        for k in range(1,n):
            x=k*fw
            for y in range(H):
                if px[x-1,y][3]>0 and px[x,y][3]>0: cross+=1
        cand.append((cross,abs(fw-fh),fw))
    if not cand: return W
    ok=[c for c in cand if c[0]<=4]
    if ok: return min(ok,key=lambda c:(c[1],c[2]))[2]
    return min(cand,key=lambda c:(c[0],c[1]))[2]
def cells(im,row):
    W,H=im.size; fh=H//8; fw=detect_fw(im)
    return [im.crop((c*fw,row*fh,c*fw+fw,row*fh+fh)) for c in range(W//fw)], fw, fh
def bbox(c): return c.getbbox() or (0,0,c.width,c.height)
ROW=2  # 右
def enemy(dex):
    walk,wfw,wfh=cells(load(dex,"Walk"),ROW)
    base=max(bbox(c)[3] for c in walk)
    frames={}
    def put(name,c,mode):
        bb=bbox(c); cr=c.crop(bb)
        if mode=="walk": ax=c.width/2-bb[0]; ay=base-bb[1]
        else: ax=(bb[2]-bb[0])/2; ay=cr.height
        frames[name]=(cr,ax,ay)
    nw=len(walk)
    # idle：走路第 0 帧 + 另一帧
    put("idle0",walk[0],"walk"); put("idle1",walk[1%nw],"walk")
    for i in range(6): put(f"walk{i}",walk[i%nw],"walk")
    at=load(dex,"Attack"); a,_,_=cells(at,ROW)
    na=len(a)
    put("windup",a[min(2,na-1)],"o"); put("strike",a[min(5,na-1)],"o"); put("recover",a[min(8,na-1)],"o")
    hu=load(dex,"Hurt"); h,_,_=cells(hu,ROW)
    put("hurt",h[min(1,len(h)-1)],"o"); put("fall",h[-1],"o")
    fa=load(dex,"Faint")
    if fa: f,_,_=cells(fa,ROW); put("down",f[-1],"o")
    else: put("down",h[-1],"o")
    return frames
def pack(frames,out_png):
    x=0; meta={}; H=max(f[0].height for f in frames.values())+2
    W=sum(f[0].width+2 for f in frames.values())
    sheet=Image.new("RGBA",(W,H),(0,0,0,0))
    for n,(im,ax,ay) in frames.items():
        sheet.paste(im,(x,0)); meta[n]=[x,0,im.width,im.height,round(ax,1),round(ay,1)]; x+=im.width+2
    sheet.save(out_png); return meta
if __name__=="__main__":
    out=sys.argv[1]; os.makedirs(out+"/art/pokemon",exist_ok=True)
    allm={}
    for d in range(1,11):
        fr=enemy(d); allm[str(d)]=pack(fr,f"{out}/art/pokemon/e{d}.png")
        print(d,len(fr),"walkfw",detect_fw(load(d,'Walk')),"atk",detect_fw(load(d,'Attack')),"hurt",detect_fw(load(d,'Hurt')))
    json.dump(allm,open(out+"/art/pokemon/enemies.json","w"))
    # 主角：皮卡丘
    W=load(25,"Walk"); rows={"front":0,"side":2,"back":4}; fw=detect_fw(W); fh=W.height//8
    base=0
    for r in rows.values():
        for c in range(W.width//fw): base=max(base,bbox(W.crop((c*fw,r*fh,c*fw+fw,r*fh+fh)))[3])
    n=W.width//fw; print("hero fw",fw,fh,"frames",n,"base",base)
    anim={"idle":[0,0],"run":list(range(n)),"cast":[0,0],"charge":[0,0],"roll":[1%n,2%n,3%n],"hurt":[0],"dead":[0]}
    at=Image.new("RGBA",(fw*n,fh*3),(0,0,0,0)); j={"ui":{"portrait":[[0,0,fw,fh,fw//2,base]]}}
    for i,(d,r) in enumerate(rows.items()):
        for c in range(n): at.paste(W.crop((c*fw,r*fh,c*fw+fw,r*fh+fh)),(c*fw,i*fh))
        j[d]={a:[[c*fw,i*fh,fw,fh,fw//2,base] for c in cols] for a,cols in anim.items()}
    os.makedirs(out+"/art/wild3d/rin",exist_ok=True)
    at.save(out+"/art/wild3d/rin/atlas.png"); json.dump(j,open(out+"/art/wild3d/rin/atlas.json","w"))
