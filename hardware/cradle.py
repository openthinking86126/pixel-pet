"""Open-backed bezel and slide-on foot. Dimensions are mm, +Z is the print axis.
Run from repo root after pip installing trimesh, numpy, scipy, networkx and manifold3d.
"""
import trimesh as tm
from pathlib import Path
out=Path('hardware')
# Measure your PCB and adjust these clearances, window and offset before printing.
pocket=(37,38)
window=25.6
offset=1.2
def box(x,y,z,w,h,d):
    return tm.creation.box([w,h,d]).apply_translation([x,y,z])
def disc(x,y,z,r,d):
    return tm.creation.cylinder(r,d,sections=64).apply_translation([x,y,z])
def rounded(x,y,z,w,h,d,r):
    return tm.util.concatenate([disc(x+i*(w/2-r),y+j*(h/2-r),z,r,d) for i in [-1,1] for j in [-1,1]]).convex_hull
def export(m,name):
    assert m.is_volume and m.is_watertight and m.body_count==1
    m.export(out/(name+'.stl'))
    reloaded=tm.load(out/(name+'.stl'))
    assert reloaded.is_volume and reloaded.is_watertight
    print(name, m.extents,len(m.faces),'triangles')
ears=[tm.util.concatenate([disc(s*x,y,4,1.8,8) for x,y in [(7,20),(14,27),(20,18)]]).convex_hull for s in [-1,1]]
body=tm.boolean.union([rounded(0,0,6,45,47,12,6),*ears],engine='manifold')
# Face rests on bed, aperture is slightly larger than the LCD active area.
body=body.difference([rounded(0,0,8,*pocket,12,2),rounded(0,offset,2,window,window,8,1.2),
                     box(20,0,10,8,14,10)],engine='manifold')
export(body,'Dot-bezel')
base=rounded(0,0,4,42,29,8,5)
export(base.difference(box(0,0,7,47,12.6,7),engine='manifold'),'Dot-foot')
