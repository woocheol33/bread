"""A desk at night with a monitor. Separate light passes, so that the picture on the screen can light the room.  desk3d.py <pass>..."""
import sys, os, math
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','product_tumbler_film','src'))
import render3d as R; from render3d import bpy, mat, box, light, cam, lathe, lin, Vector
R.OUT=os.path.join(HERE,'..','desk'); FONT=os.path.join(HERE,'BlackHanSans-Regular.ttf'); DZ=-3.08; MW,MH=23.2,13.05; MZ=DZ+3.6+MH/2; MY=3.0
def label(t,x,y,z,s,m):
    c=bpy.data.curves.new('t','FONT'); c.body=t; c.size=s; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.002; o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); o.location=(x,y,z); c.materials.append(m); return o
def keyboard(x0,y0,press=0):
    al=mat((.50,.51,.54),1,.35); wh=mat('E9EAEC',0,.45,.1); dk=mat('30333C',0,.5); ink=mat('2A2D36',0,.6); ink2=mat('EDEFF4',0,.6); hot=mat('D9481C',0,.4,.2)
    box((x0,y0,DZ+.16),(15.6,5.6,.32),al,.14); P=1.0; keys=[]
    rows=[[('esc',1)]+[(f'F{i}',1) for i in range(1,13)]+[('del',1.35)],[(c,1) for c in '`1234567890-=']+[('back',1.35)],[('tab',1.35)]+[(c,1) for c in 'QWERTYUIOP[]\\'],[('caps',1.7)]+[(c,1) for c in "ASDFGHJKL;'"]+[('enter',1.65)],[('shift',2.2)]+[(c,1) for c in 'ZXCVBNM,./']+[('shift',2.15)],[('ctrl',1.3),('win',1.1),('alt',1.2),('',6.1),('alt',1.2),('fn',1.1),('ctrl',1.35)]]
    for r,row in enumerate(rows):
        tot=sum(w for _,w in row); k=14.9/tot; x=x0-7.45; y=y0+2.28-r*.915
        for t,w in row:
            w*=k; f5=t=='F5'; dz=-.13*press if f5 else 0; d=.80 if r else .70; box((x+w/2,y,DZ+.44+dz),(w-.13,d,.26),hot if f5 else dk if r==0 or w>1.2*k else wh,.07)
            if t: label(t,x+w/2,y,DZ+.575+dz,.30 if len(t)<3 else .2,ink2 if f5 or r==0 or w>1.2*k else ink)
            x+=w
def scene(mode):
    close=mode.startswith('key'); s=R.reset(1920,1080,40 if not close else 64,(.55,.65,1),.0,False); s.view_settings.view_transform='Standard'; s.view_settings.look='None'
    w=mat((.16,.075,.035),0,.32,.25); nt=w.node_tree; n=nt.nodes.new('ShaderNodeTexNoise'); mp=nt.nodes.new('ShaderNodeMapping'); co=nt.nodes.new('ShaderNodeTexCoord'); mp.inputs['Scale'].default_value=(.06,1.1,1); n.inputs['Scale'].default_value=1.6; n.inputs['Detail'].default_value=10; r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.3; e[1].position=.7; e[0].color=(.055,.024,.012,1); e[1].color=(.20,.095,.045,1); nt.links.new(co.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector']); nt.links.new(n.outputs[0],r.inputs[0]); nt.links.new(r.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
    box((0,-1,DZ-.3),(64,26,.6),w,.08); wall=mat('2E3B4A',0,.9,0,.2,4); box((0,12.5,10),(90,.4,60),wall,.01)
    bz=mat('0D0E11',0,.4,.2); box((0,MY+.35,MZ),(MW+.55,.6,MH+.55),bz,.16); st=mat((.55,.56,.6),1,.3); box((0,MY+1.0,DZ+2.6),(2.4,.5,5.4),st,.1); box((0,MY+.6,DZ+.1),(8,5.2,.2),st,.09)
    gl=mode.startswith('glow')
    for i in range(3):
        m=mat('050506',0,.25); 
        if gl and int(mode[4])==i: b=m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=2.2
        R.obj([(x,MY+.02,z) for x,z in ((-MW/2+i*MW/3,MZ-MH/2),(-MW/2+(i+1)*MW/3,MZ-MH/2),(-MW/2+(i+1)*MW/3,MZ+MH/2),(-MW/2+i*MW/3,MZ+MH/2))],[(0,1,2,3)],m,sm=False)
    keyboard(-1.4,-7.2,1 if mode=='key1' else 0)
    b0=set(bpy.data.objects); mo=mat('E9EAEC',0,.35,.3); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=64,ring_count=32,location=(9.3,-7.2,DZ+.05)); o=bpy.context.object; o.scale=(1.05,1.75,.72); o.data.materials.append(mo); bpy.ops.object.shade_smooth(); box((9.3,-6.2,DZ+.72),(.16,.6,.16),mat('30333C',0,.5),.06)
    b0=set(bpy.data.objects); R.P_base(); R.P_shell('terra',False); R.P_ring(); R.P_lid(); E=bpy.data.objects.new('E',None); bpy.context.collection.objects.link(E); [setattr(o,'parent',E) for o in bpy.data.objects if o not in b0 and o is not E]; E.location=(15.6,-1.5,0); E.rotation_euler=(0,0,-.35)
    lathe([(0,674),(170,674),(178,680),(178,688),(0,688)],mat((.5,.38,.2),1,.3),.04).location=(-16.6,1.5,0); sh=lathe([(120,-250),(190,30)],mat('FFD9A0',0,.8,0,0,300,0,None,0,'FF9A3C'),.02); sh.location=(-16.6,1.5,0); sh.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=0 if mode.startswith('glow') else .55; R.tube([(-16.6,1.5,-3.0),(-16.6,1.5,0),(-16.6,1.5,3.9)],.12,mat((.5,.38,.2),1,.3))
    if not gl:
        l=bpy.data.lights.new('b','POINT'); l.energy=3000 if not close else 1500; l.color=(1,.62,.30); l.shadow_soft_size=.7; o=bpy.data.objects.new('b',l); bpy.context.collection.objects.link(o); o.location=(-16.6,1.5,5.2)
        light((8,-16,22),(0,0,0),10,10,1900 if not close else 1500,(.55,.68,1))
        if close: light((-1,2,9),(-3,-7,DZ),12,5,900,(1,.93,.86))
    if close: cam((-5.4,-14.2,5.2),(-3.05,-5.3,DZ+.3),None,50,.35,12.6)
    else: cam((0,-46,10.2),(0,0,4.9),None,46,1.6,49)
    if mode=='lamp':
        from bpy_extras.object_utils import world_to_camera_view as wv
        import json; sc=bpy.context.scene; bpy.context.view_layer.update(); Q=[wv(sc,sc.camera,Vector((x*MW/2,MY+.02,MZ+z*MH/2))) for x,z in ((-1,1),(1,1),(1,-1),(-1,-1))]; json.dump([[q.x*1920,(1-q.y)*1080] for q in Q],open(R.OUT+'/quad.json','w'))
    R.save(mode)
if __name__=='__main__':
    for m in sys.argv[1:]: scene(m); print('OK',m,flush=True)
