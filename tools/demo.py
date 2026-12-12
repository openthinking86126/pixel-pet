"""Bake the C renderer into a self-contained browser demo."""
import base64,io,json,ctypes as c,subprocess,sys
from PIL import Image
from pathlib import Path
Path('build').mkdir(exist_ok=True)
subprocess.run(['cc','-O2','-shared','-fPIC','-Icore','core/pet.c','-o','build/pet.so'],check=True)
lib=c.CDLL('build/pet.so')
class Pet(c.Structure):
    _fields_=[('mood',c.c_int),('since',c.c_uint32)]
out=(c.c_uint16*(240*240))()
def encode(state,period):
    p=Pet(state,0)
    images=[]
    for ms in range(0,period,80):
        lib.pet_frame(c.byref(p),ms,out)
        images.append(Image.frombytes('RGB',(240,240),bytes(out),'raw','BGR;16'))
    f=io.BytesIO()
    images[0].save(f,format='PNG',save_all=True,append_images=images[1:],duration=80,loop=0)
    return base64.b64encode(f.getvalue()).decode()
data=[encode(s,t) for s,t in enumerate([1200,960,3680,1760,2240])]
cat=base64.b64encode(Path('assets/idle.png').read_bytes()).decode()
Path('docs/index.html').write_text(Path('tools/demo.html').read_text().replace('SPRITE_DATA',json.dumps(data)).replace('CAT_DATA',cat))
