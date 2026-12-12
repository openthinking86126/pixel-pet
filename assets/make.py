import bpy as b,math,os
from math import sin,cos,pi
s=b.context.scene
for o in list(s.objects): b.data.objects.remove(o,do_unlink=True)
s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False
s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=1024;s.render.resolution_percentage=100
s.view_settings.view_transform='Standard';s.render.image_settings.color_mode='RGBA';s.render.fps=24;s.frame_end=288
b.ops.object.camera_add(location=(0,0,15));s.camera=b.context.object;s.camera.data.type='ORTHO';s.camera.data.ortho_scale=10
ink='502F28';milk='FFF5DC';fox='FFB463';light='FFCD75';pink='FF8A82';mint='BCF651';teal='159F9D';deep='10646D';ice='6AEADB'
mats={};z=0
def mat(k):
 if k not in mats:
  m=b.data.materials.new(k);m.use_nodes=True;n=m.node_tree.nodes;e=n.new('ShaderNodeEmission')
  rgb=[int(k[i:i+2],16)/255 for i in (0,2,4)];m.diffuse_color=e.inputs[0].default_value=[((v+.055)/1.055)**2.4 if v>.04045 else v/12.92 for v in rgb]+[1]
  m.node_tree.links.new(e.outputs[0],n.get('Material Output').inputs[0]);mats[k]=m
 return mats[k]
def control(name,x,y,p=None):
 o=b.data.objects.new(name,None);s.collection.objects.link(o);o.empty_display_size=.19;o.parent=p
 o['x']=x;o['y']=y;o.location=((x-(p['x'] if p else 500))/100,((p['y'] if p else 500)-y)/100,0)
 o.lock_scale=(True,)*3;o.lock_rotation=(True,True,False);return o
root=control('BYTE • Master',500,900)
tail=control('Tail',585,800,root);head=control('Head',467,536,root)
eyes=control('Blink',454,403,head);look=control('Gaze',454,403,eyes)
def draw(p,k,d,w=0,closed=True):
 global z
 z+=.004
 cv=b.data.curves.new(p.name,'CURVE');cv.dimensions='3D' if w else '2D';cv.resolution_u=24
 if w:cv.bevel_depth=w/200;cv.bevel_resolution=3;cv.use_fill_caps=True
 else:cv.fill_mode='BOTH'
 sp=cv.splines.new('BEZIER');sp.use_cyclic_u=closed
 def v(x,y):return ((x-p['x'])/100,(p['y']-y)/100,0)
 for i,a in enumerate(d):
  if i:sp.bezier_points.add(1)
  q=sp.bezier_points[i];q.co=q.handle_left=q.handle_right=v(*a[-2:])
  if len(a)==6:sp.bezier_points[i-1].handle_right=v(*a[:2]);q.handle_left=v(*a[2:4])
 o=b.data.objects.new(p.name+' • '+k,cv);s.collection.objects.link(o);o.parent=p;o.location.z=z;o.scale.z=.012;cv.materials.append(mat(k));o.hide_select=True
def shape(p,k,d,w=0):
 draw(p,k,d)
 if w:draw(p,ink,d,w)
def line(p,k,w,*d):draw(p,k,d,w,False)
def oval(p,k,x,y,a,h,w=0):
 u=a*.552285;t=h*.552285
 shape(p,k,[(x+a,y),(x+a,y+t,x+u,y+h,x,y+h),(x-u,y+h,x-a,y+t,x-a,y),(x-a,y-t,x-u,y-h,x,y-h),(x+u,y-h,x+a,y-t,x+a,y)],w)
for k,w in [(ink,98),(fox,70)]:
 line(tail,k,w,(545,795),(723,936,834,725,751,757))
 oval(tail,k,751,757,w/2,w/2)
line(tail,'EB8041',18,(713,793),(751,827))
for x in [372,549]:
 oval(root,milk,x,864,67,49,14)
 for j in [-12,11]:line(root,ink,6,(x+j,911),(x+j,894))
shape(root,'FF9568',[(324,577),(308,671,209,797,333,851),(376,872,556,873,597,847),(696,791,607,628,563,578)],15)
oval(root,'FFCF8B',458,780,105,74)
shape(root,'F46E50',[(301,614),(279,699,354,716,459,700),(595,724,654,670,604,606)],12)
oval(root,'FFDA58',458,710,35,34,10)
line(root,ink,7,(439,712),(477,712));oval(root,ink,458,714,8,8)
oval(root,milk,301,728,49,58,13)
line(root,ink,6,(276,769),(286,755))
oval(root,milk,615,728,49,58,13)
line(root,ink,6,(640,769),(630,755))
h=head
d=[(143,338),(126,268,147,135,190,122),(229,108,307,161,335,190),(388,172,519,168,584,187),(631,142,688,107,724,124),(774,148,783,279,767,332),(899,546,758,659,457,657),(155,659,11,555,143,338)]
shape(h,milk,d)
shape(h,fox,[*d[:3],(373,180,423,177,460,176),(399,225,451,297,336,321),(219,343,193,303,121,381),(127,365,136,346,143,338)])
shape(h,fox,[(584,187),*d[4:6],(787,366),(642,364,608,280,584,187)])
for x in (315,362):shape(h,'EC8141',[(x,186),(x+2,263,x+36,248,x+29,187)])
shape(h,'FFE2B7',[(98,495),(147,666,756,664,813,493),(801,605,661,657,457,657),(249,657,121,604,98,495)])
draw(h,ink,d,17)
lids=control('Smile eyes',467,536,h)
for i in [-1,1]:
 def X(v):return 457+i*v
 shape(h,'FF998D',[(X(261),257),(X(266),230,X(275),171,X(245),179),(X(216),185,X(202),203,X(185),220),(X(219),228,X(242),241,X(261),257)])
 x=X(147)
 oval(look,ink,x,434,29,40);oval(look,'FFFDF7',x-8,419,9,11);oval(look,'AD6550',x+5,455,11,6)
 line(lids,ink,14,(x-30,441),(x-13,406,x+13,406,x+30,441))
 line(h,ink,11,(X(121),348),(X(132),339,X(145),339,X(160),345))
 oval(h,'FFB0A0',X(215),503,62,34)
 for j in [-18,0,18]:line(h,'FF766A',7,(X(215)+j-4,512),(X(215)+j+4,493))
 for j in [0,1]:line(h,ink,10,(X(314),467+31*j),(X(391),450+65*j))
line(h,ink,11,(414,465),(418,490,450,491,457,465),(464,491,496,490,500,465))
oval(h,ink,457,454,13,9)
# little shoot
line(h,ink,14,(462,178),(460,138,474,113,482,96))
shape(h,'A6D973',[(471,129),(447,56,365,66,376,94),(383,122,425,141,471,129)],11)
shape(h,'C5EC75',[(470,128),(480,55,559,47,561,78),(562,108,525,132,470,128)],11)
# daisy
for j in range(5):
 a=j*2*pi/5;oval(h,'FFFBF0',681+30*sin(a),302-30*cos(a),23,23,7)
oval(h,'FFDA58',681,302,19,19,6)
def rot(o,seq):
 for f,a in seq:o.rotation_euler.z=math.radians(a);o.keyframe_insert('rotation_euler',frame=f)
for o,lo,hi in [(head,-8,8),(tail,-12,12)]:
 c=o.constraints.new('LIMIT_ROTATION');c.owner_space='LOCAL';c.use_limit_z=True;c.min_z=math.radians(lo);c.max_z=math.radians(hi)
rot(head,[(1,-3),(289,-3)])
look.location.x=.17
look.location.y=.07
rot(tail,[(1,0),(160,0),(168,12),(180,-8),(191,4),(202,0),(289,0)])
for f,closed in [(1,False),(51,False),(52,True),(54,True),(55,False),(243,False),(244,True),(246,True),(247,False),(289,False)]:
 for o in (lids,eyes):
  o.location.z=-30 if (o==eyes)==closed else 0;o.keyframe_insert('location',frame=f)
for f,n in [(1,'Idle'),(52,'Blink'),(160,'Tail flick'),(244,'Blink')]:s.timeline_markers.new(n,frame=f)
for a in b.context.screen.areas:
 if a.type=='VIEW_3D':
  v=a.spaces.active;v.region_3d.view_perspective='CAMERA';v.overlay.show_overlays=False;v.shading.type='SOLID';v.shading.light='FLAT';v.shading.color_type='MATERIAL';v.shading.show_specular_highlight=False
s.frame_set(55);s.render.filepath='//frames/';b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Dot.blend'))
s.render.resolution_percentage=200;s.render.filepath=os.path.abspath('Dot.png');b.ops.render.render(write_still=True)
