import bpy as b,math,os,json,sys
from mathutils import Vector
s=b.context.scene;s.frame_set(960);r=s.render
from bpy_extras.object_utils import world_to_camera_view as project
white=b.data.materials["silk"]
def mat(n,c,m=0,rough=.32):
 a=b.data.materials.new(n);a.use_nodes=True;v=next(i for i in a.node_tree.nodes if i.type=='BSDF_PRINCIPLED').inputs
 a.diffuse_color=v['Base Color'].default_value=(*c,1);v['Metallic'].default_value=m;v['Roughness'].default_value=rough
 return a
def link(n,data=None,parent=None):
 o=b.data.objects.new(n,data);s.collection.objects.link(o);o.parent=parent;return o
def key(o,k,v,f):
 setattr(o,k,v);o.keyframe_insert(k,frame=f)
def drop(n,f,h=24,t=22):
 o=link(n);key(o,'location',(0,0,h+60),f-t-8);key(o,'location',(0,0,h),f-t);key(o,'location',(0,0,0),f);return o
def box(x,y,z,w,d,h,a,e=.04,g=None,N=4):
 u=math.pi/N if N==4 else 0;R=math.sqrt(2) if N==4 else 1
 vs=[(R*w*.5*math.cos(i*math.tau/N+u),R*d*.5*math.sin(i*math.tau/N+u),h*j*.5) for j in (-1,1) for i in range(N)]
 fs=[list(reversed(range(N))),list(range(N,N*2))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)]
 m=b.data.meshes.new(a.name);m.from_pydata(vs,[],fs);m.materials.append(a);o=link(a.name,m,g);o.location=x,y,z
 if e:
  mod=o.modifiers.new('Edge','BEVEL');mod.width=min(e,.4*min(w,d,h));mod.segments=3;mod.harden_normals=True
 return o
def disk(x,y,z,d,h,a,g=None):return box(x,y,z,d,d,h,a,.018,g,32)
def line(points,z,w,a,g=None):
 for idx,((x,y),(X,Y)) in enumerate(zip(points,points[1:])):
  o=box((x+X)/2,(y+Y)/2,z+.0014*(idx%2),math.hypot(X-x,Y-y)+w*.37,w,.018,a,0,g);o.rotation_euler.z=math.atan2(Y-y,X-x)
font=b.data.fonts.load('assets/fonts/ibmplexmono/IBMPlexMono-Regular.ttf')
def txt(x,y,z,t,size,a=white,g=None):
 c=b.data.curves.new(t,'FONT');c.font=font;c.body=t;c.align_x='CENTER';c.align_y='CENTER';c.size=size;c.materials.append(a);o=link(t,c,g);o.location=x,y,z;return o
s.unit_settings.system='METRIC';s.unit_settings.scale_length=.001;s.unit_settings.length_unit='MILLIMETERS'
for o in list(s.objects):
 if o.type=='LIGHT' or o.name.startswith('slate'):b.data.objects.remove(o,do_unlink=True);continue
 if o.type=='CAMERA':continue
 o.animation_data_clear()
 if not o.parent:o.location+=Vector((255,21,10.6))
 elif o.parent.name.startswith('Type-C') and o.location.x < -80:
  o.scale.z=26/108;o.location.x=-64
old=set(s.objects)
metal=mat('Space Black',(.047,.051,.061),.74,.34);rim=mat('Edge',(.15,.17,.2),.81)
dark=mat('Obsidian',(.004,.005,.007),.15);keycap=mat('Keycaps',(.012,.015,.02));white=mat('Backlight',(.9,.95,1))
def slab(n,x,y,z,w,h,t,q,a,be=.35,g=None):
 v=[]
 for k in [-1,1]:
  for j in range(4):
   for i in range(10):
    u=(j+i/9)*math.pi/2
    v.append(((w/2-q)*(1 if j in [0,3] else -1)+q*math.cos(u),(h/2-q)*(1 if j<2 else -1)+q*math.sin(u),k*t/2))
 m=b.data.meshes.new(n);m.from_pydata(v,[],[list(range(40))[::-1],list(range(40,80))]+[(i,(i+1)%40,(i+1)%40+40,i+40) for i in range(40)]);m.materials.append(a);o=link(n,m,g);o.location=(x,y,z)
 if be:
  mod=o.modifiers.new('Radius','BEVEL');mod.width=be;mod.segments=4;mod.harden_normals=True
 return o
box(0,0,-1,40000,40000,2,mat('Basalt',(.012,.022,.036),.23,.47))
slab('Unibody',0,0,6.6,312.6,221.2,11,14,metal,3.3)
slab('Deck',0,0,11.52,312.6,221.2,1.3,14,metal,.48)
slab('Trackpad lip',0,-61.5,12.2,129,81,.11,5,dark,.02)
slab('Force Touch',0,-61.5,12.29,128,80,.12,4.6,metal,.02)
slab('Keyboard well',0,42,12.22,276,115,.14,5,dark,.04)
for j,row in enumerate(['esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 •','` 1 2 3 4 5 6 7 8 9 0 - = delete','tab Q W E R T Y U I O P [ ] \\','caps A S D F G H J K L ; ’ return','shift Z X C V B N M , . / shift','fn ctrl opt cmd _ cmd opt < ^ >']):
 keys=row.split();ws=[{'shift':2.32,'_':5.15,'caps':1.8,'return':1.8,'delete':1.55,'tab':1.52,'cmd':1.34}.get(c,1) for c in keys];x=-136
 for c,k in zip(keys,ws):
  w=k*272/sum(ws);y=88.5-j*18.6
  slab('Key',x+w/2,y,12.98,w-1.65,16.8,1.36,2.1,keycap,.46)
  if c!='_':txt(x+w/2,y,13.68,c,4.3 if len(c)==1 else 2.85,white)
  x+=w
for sign in [-1,1]:
 for i in range(5):
  for j in range(69):disk(sign*(140.9+i*1.62),-13+j*1.62,12.19,.85,.05,dark)
box(164,26.59,12.32,17,10,5.7,keycap,1.4)
box(176,26.59,12.32,8,5.7,5.5,dark,.8)
for o in list(s.objects):
 if o not in old and o.location.x in [164,176]:o.location.z-=4
for o in old:
 if o.parent and o.parent.name.startswith('Type-C') and o.location.x < -60:
  o.location.z=-.28;o.rotation_euler.y=math.pi/2-math.atan2(4,26)
lid=link('Display hinge');lid.location=(0,105,12);lid.rotation_euler.x=math.radians(76)
slab('Display housing',0,110,0,312.6,221.2,4,13,metal,1,lid)
slab('Black glass',0,110,2.06,311,219,.38,12,dark,.12,lid)
m=b.data.meshes.new('Retina');m.from_pydata([(-151.2,18,2.27),(151.2,18,2.27),(151.2,214.4,2.27),(-151.2,214.4,2.27)],[],[(0,1,2,3)])
u=m.uv_layers.new()
for i,uv in enumerate([(0,0),(1,0),(1,1),(0,1)]):u.data[i].uv=uv
glass=mat('OLED black',(.004,.007,.014),.2,.24)
m.materials.append(glass);mac=link('Liquid Retina',m,lid)
slab('Camera notch',0,211,2.46,34,9,.33,2,dark,.1,lid)
# Rounded portrait cradle, molded ears and a contrasting inner bezel.
cream=mat('Almond shell',(.88,.79,.62),0,.29)
orange=mat('Apricot',(.95,.29,.094),.06,.27)
jade=mat('Petrol',(.013,.067,.069),.14,.34)
leaf=mat('Sprout green',(.24,.64,.07),.05,.38)
home=link('Dot • desktop cradle')
home.location=(322,38,24);home.rotation_euler=(math.radians(77),0,math.radians(-9))
slab('Shell',0,0,0,44,45,17,8,cream,2.8,home)
slab('Back',0,0,-8,43,44,6,7,jade,1.8,home)
slab('Rim',0,1.35,8.42,32.4,32.4,1.1,4,orange,.4,home)
slab('Glass',0,1.35,9,31.1,31.1,1,3.6,glass,.36,home)
for k in [-1,1]:
 ear=slab('Ear',k*13,21,-1,11,11,9,2.45,cream,1.9,home);ear.rotation_euler.z=.785
 ear=slab('Ear inner',k*13,22,3.6,6.8,6.8,.6,1.25,orange,.2,home);ear.rotation_euler.z=.785
 foot=slab('Foot',322+k*12,39-k*1.9,2.3,13,24,4.6,4,jade,.9);foot.rotation_euler.z=-.157
 spr=slab('Leaf',k*2.2,24,0,5.7,2.8,3,1.34,leaf,.94,home);spr.rotation_euler.z=k*.56
for x in [-12,-10,-8,8,10,12]:disk(x,-17.6,8.54,.98,.22,jade,home)
txt(0,-17.8,8.55,'DOT',3.75,jade,home)
q=b.data.meshes.new('Active area')
q.from_pydata([(x,y+1.35,9.54) for x,y in [(-11.7,-11.7),(11.7,-11.7),(11.7,11.7),(-11.7,11.7)]],[],[(0,1,2,3)])
q.materials.append(glass);lcd=link('ST7789',q,home)
for j in range(8):
 c=b.data.curves.new('SPI lead','CURVE');c.dimensions='3D';c.bevel_depth=.55;c.bevel_resolution=3
 sp=c.splines.new('BEZIER');sp.bezier_points.add(4)
 for pt,xyz in zip(sp.bezier_points,[(239+j*2.54,33.7,10),(241+j*2.5,43,18),(268+j*1.6,68+j,6),(305,73+j,4),(322+j*1.2,45,14)]):
  pt.co=xyz;pt.handle_left_type=pt.handle_right_type='AUTO'
 c.materials.append([jade,dark,orange,metal][j%4]);link('SPI',c)
for pos,size,power,col in [((-320,-190,450),350,2200000,(.8,.91,1)),((190,320,315),255,2400000,(.44,.72,1)),((370,-180,190),220,830000,(1,.83,.66)),((390,123,83),90,140000,(.36,.94,.93))]:
 l=b.data.lights.new('Strip','AREA');l.shape='RECTANGLE';l.size=size;l.size_y=size*.39;l.energy=power;l.color=col;o=link('Strip',l);o.location=pos;o.rotation_euler=(Vector((190,10,25))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
cam=s.camera;cam.animation_data_clear();cam.data.animation_data_clear();cam.data.clip_end=5000
s.timeline_markers.clear();s.frame_end=384;r.fps=24
for m in b.data.materials:
 if m.node_tree:m.node_tree.animation_data_clear()
shots=[
 (1,72,54,(123,-710,317),(4,-294,172),(46,93,110),(5,117,119)),
 (73,110,51,(4,-294,172),(180,-304,204),(5,117,119),(76,98,91)),
 (111,158,56,(126,-157,147),(235,-89,100),(142,33,12),(227,27,10)),
 (159,202,54,(250,-61,79),(299,-95,90),(252,24,11),(287,35,18)),
 (203,270,58,(353,-125,86),(316,-114,59),(321,36,27),(322,35,27)),
 (271,326,55,(314,-120,48),(262,-157,79),(322,36,27),(304,30,24)),
 (327,384,54,(222,-178,110),(166,-235,106),(269,28,24),(267,31,28))]
s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
s.render.image_settings.compression=35
s.render.use_motion_blur=False
b.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
data=[]
for a,z,fl,A,B,T,U in shots:
 s.timeline_markers.new('Shot '+str(a),frame=a)
 for f in range(a,z+1):
  u=(f-a)/(z-a);u=u*u*(3-2*u)
  pos=Vector(A).lerp(Vector(B),u);to=Vector(T).lerp(Vector(U),u)
  key(cam,'location',pos,f);key(cam,'rotation_euler',(to-pos).to_track_quat('-Z','Y').to_euler(),f);key(cam.data,'lens',fl,f)
  s.frame_set(f);b.context.view_layer.update()
  def xy(v):
   x,y,d=project(s,cam,Vector(v));return [x*1920,1080-y*1080,d]
  data.append([[xy(o.matrix_world@v.co) for v in o.data.vertices] for o in [mac,lcd]]+[[xy(v) for v in [(156,26.59,8),(180,26.59,8),(204,26.59,10),(224,26.59,12),(245,26.2,12),(252,34,12),(257,43,18),(274,72,7),(305,77,5),(322,49,20)]]])
json.dump(data,open('build/tracks.json','w'))
p=b.context.preferences.addons['cycles'].preferences;p.compute_device_type='METAL';p.refresh_devices()
for d in p.devices:d.use=d.type=='METAL'
s.cycles.device='GPU' if any(d.use for d in p.devices) else 'CPU';s.cycles.samples=5;s.cycles.use_denoising=True;s.cycles.denoising_use_gpu=True
r.filepath='//frames/';s.frame_set(245)
for f in b.data.fonts:
 if f.filepath!='<builtin>':f.filepath=os.path.abspath('assets/fonts/ibmplexmono/IBMPlexMono-Regular.ttf')
b.ops.file.pack_all();b.ops.wm.save_as_mainfile(filepath=os.path.abspath('build/PixelPet.blend'))
