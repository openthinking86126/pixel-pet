"""Build a small, transparent indexed sprite atlas from Dot's Blender poses."""
from PIL import Image
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sheet=Image.new('RGBA',(160,480))
for k,name in enumerate(['idle','blink','flick']):
    src=Image.open(root/'assets'/f'{name}.png').convert('RGBA')
    src=src.crop((4,10,302,308)).resize((160,160),Image.Resampling.LANCZOS)
    sheet.paste(src,(0,k*160))
pal=sheet.convert('RGB').quantize(colors=127,method=Image.Quantize.MEDIANCUT)
rgb=pal.getpalette()
pixels=bytes((n+1 if a>128 else 0) for n,a in zip(pal.tobytes(),sheet.getchannel('A').tobytes()))
def values(v):
    return ',\n'.join(','.join(map(str,v[i:i+32])) for i in range(0,len(v),32))
colors=[0]+[((r>>3)<<11)|((g>>2)<<5)|(b>>3) for r,g,b in zip(rgb[::3],rgb[1::3],rgb[2::3])]
(root/'core'/'sprites.inc').write_text('// Generated with tools/sprites.py\nstatic const uint16_t palette[]={\n'+values(colors)+'};\nstatic const uint8_t atlas[]={\n'+values(pixels)+'};\n')
