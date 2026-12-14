import io,struct,sys
from PIL import Image
def to_dds(src,dst,fmt="DXT1",min_size=4):
    im=Image.open(src).convert("RGBA" if fmt=="DXT5" else "RGB")
    w,h=im.size; levels=[]; cur=im
    while True:
        b=io.BytesIO(); cur.save(b,"DDS",pixel_format=fmt); levels.append(b.getvalue()[128:])
        if cur.width<=min_size or cur.height<=min_size: break
        cur=cur.resize((max(1,cur.width//2),max(1,cur.height//2)),Image.LANCZOS)
    fourcc=fmt.encode()
    blk=8 if fmt=="DXT1" else 16
    flags=0x1|0x2|0x4|0x1000|0x20000|0x80000
    hdr=struct.pack("<4s7I",b"DDS ",124,flags,h,w,max(1,(w+3)//4)*blk*max(1,(h+3)//4),0,len(levels))
    hdr+=b"\0"*44+struct.pack("<2I4s5I",32,0x4,fourcc,0,0,0,0,0)+struct.pack("<5I",0x1000|0x8|0x400000,0,0,0,0)
    open(dst,"wb").write(hdr+b"".join(levels))
    return len(levels)
if __name__=="__main__":
    print(to_dds(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else "DXT1"))
