from pathlib import Path
import hashlib,json,struct,zlib
ROOT=Path(__file__).resolve().parents[1]
def sha(path):
 h=hashlib.sha256()
 with open(path,'rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def local(rel):
 p=(ROOT/rel).resolve()
 if not p.is_relative_to(ROOT):raise ValueError('Path outside project: '+str(rel))
 return p
def load(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def dump(path,obj):
 path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);tmp=path.with_suffix(path.suffix+'.tmp')
 with open(tmp,'w',encoding='utf-8',newline='\n') as f:f.write(json.dumps(obj,indent=2))
 tmp.replace(path)
def png_ok(path,width=None,height=None):
 try:
  with open(path,'rb') as f:
   if f.read(8)!=b'\x89PNG\r\n\x1a\n':return False
   first=True;idat=False
   while True:
    head=f.read(8)
    if len(head)!=8:return False
    n,kind=struct.unpack('>I4s',head)
    if n>256*1024*1024:return False
    data=f.read(n);crc=f.read(4)
    if len(data)!=n or len(crc)!=4 or (zlib.crc32(kind+data)&0xffffffff)!=struct.unpack('>I',crc)[0]:return False
    if first:
     if kind!=b'IHDR' or n!=13:return False
     w,h=struct.unpack('>II',data[:8]);first=False
     if (width is not None and w!=width) or (height is not None and h!=height):return False
    if kind==b'IDAT':idat=True
    if kind==b'IEND':return idat and n==0 and not f.read(1)
 except OSError:return False
