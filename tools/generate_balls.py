import bpy, math, os, json, random
from mathutils import Vector

OUT = os.environ.get("OUTPUT_DIR", "output")
os.makedirs(OUT, exist_ok=True)
N = 50
PALETTES = [
    ((0.96,0.96,0.92),(0.05,0.08,0.13),(0.88,0.12,0.10)),
    ((0.08,0.10,0.16),(0.95,0.95,0.88),(0.15,0.55,0.95)),
    ((0.95,0.72,0.08),(0.08,0.08,0.08),(0.92,0.25,0.05)),
    ((0.10,0.55,0.35),(0.95,0.95,0.90),(0.92,0.78,0.12)),
    ((0.22,0.16,0.48),(0.92,0.90,0.98),(0.12,0.78,0.82)),
    ((0.85,0.10,0.30),(0.98,0.82,0.12),(0.10,0.12,0.20)),
    ((0.02,0.36,0.62),(0.95,0.95,0.95),(0.95,0.35,0.08)),
    ((0.12,0.12,0.12),(0.88,0.88,0.88),(0.30,0.85,0.42)),
    ((0.90,0.88,0.78),(0.28,0.24,0.20),(0.70,0.18,0.65)),
    ((0.02,0.02,0.02),(0.96,0.40,0.06),(0.96,0.88,0.12)),
]
def clamp(x): return max(0.0,min(1.0,x))
def make_texture(idx, seed, palette, path):
    w,h=512,256
    c1,c2,c3=palette
    pixels=[]
    for y in range(h):
        v=y/h
        for x in range(w):
            u=x/w
            a=math.sin((u*(5+(seed%7))+v*(3+(seed%5)))*math.tau + seed*.37)
            b=math.cos((u*(9+(seed%4))-v*(6+(seed%3)))*math.tau)
            mode=seed%5
            if mode==0: q=math.sin(u*math.tau*(3+seed%5))*math.cos(v*math.tau*4)
            elif mode==1: q=math.sin((u+v)*math.tau*(4+seed%4))
            elif mode==2: q=math.cos(u*math.tau*6+math.sin(v*math.tau*3))
            elif mode==3: q=math.sin(u*math.tau*8)*math.sin(v*math.tau*5)
            else: q=math.sin((u*7+v*5)*math.tau)
            col=c1 if q>.30 else (c2 if q<-.35 else c3)
            accent=0.90+0.10*(0.5+0.5*a*b)
            pixels.extend((clamp(col[0]*accent),clamp(col[1]*accent),clamp(col[2]*accent),1.0))
    img=bpy.data.images.new("BallTexture_%03d"%idx,width=w,height=h,alpha=True)
    img.pixels.foreach_set(pixels)
    img.filepath_raw=path
    img.file_format='PNG'
    img.save()
    return img
def add_seam(name, points, radius, material):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.resolution_u=2
    cu.bevel_depth=radius; cu.bevel_resolution=2
    sp=cu.splines.new('POLY'); sp.points.add(len(points)-1)
    for p,co in zip(sp.points,points): p.co=(co.x,co.y,co.z,1)
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(material)
    return ob
def sphere_point(theta, phi, r=1.006):
    return Vector((r*math.sin(theta)*math.cos(phi),r*math.sin(theta)*math.sin(phi),r*math.cos(theta)))

def solid(name, color, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    if bs:
        bs.inputs["Base Color"].default_value=(*color,1); bs.inputs["Metallic"].default_value=metallic
    return m
def detail_sphere(name, loc, scale, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1,location=loc)
    ob=bpy.context.object; ob.name=name; ob.scale=scale; ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth=True
    return ob
def detail_cone(name, loc, radius, depth, mat, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_cone_add(vertices=12,radius1=radius,radius2=0.01,depth=depth,location=loc,rotation=rotation)
    ob=bpy.context.object; ob.name=name; ob.data.materials.append(mat); return ob
def detail_torus(name, major, minor, loc, mat, rotation=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_segments=48,minor_segments=8,major_radius=major,minor_radius=minor,location=loc,rotation=rotation)
    ob=bpy.context.object; ob.name=name; ob.data.materials.append(mat); return ob
def design_dragon(idx, mat, accent):
    turns=1.35+(idx%4)*0.22; phase=(idx%9)*0.19; pts=[]
    for j in range(241):
        t=j/240; a=t*math.tau*turns+phase; z=-0.82+1.64*t
        r=1.05+0.035*math.sin(t*math.tau*3+phase)
        pts.append(Vector((r*math.cos(a),r*math.sin(a),z)))
    add_seam("Dragon_Coiled_Body",pts,0.075,mat)
    end=pts[-1]; detail_sphere("Dragon_Head",end,(0.17,0.13,0.13),mat)
    for side in (-1,1):
        detail_cone("Dragon_Horn",(end.x+side*0.10,end.y,end.z+0.13),0.055,0.22,accent,(0,side*0.55,0))
        detail_sphere("Dragon_Eye",(end.x+side*0.12,end.y-0.105,end.z+0.015),(0.035,0.025,0.035),accent)
    for j in range(2,19):
        t=j/20; a=t*math.tau*turns+phase; z=-0.82+1.64*t; rr=1.10
        detail_cone("Dragon_Spine_%02d"%j,(rr*math.cos(a),rr*math.sin(a),z+0.055),0.045,0.16,accent,(0.25*math.cos(a),0.25*math.sin(a),0))
def design_wings(mat):
    for side in (-1,1):
        verts=[(side*.86,0,.12),(side*1.5,0,.58),(side*1.34,0,-.12),(side*.94,0,-.58)]
        me=bpy.data.meshes.new("WingMesh"); me.from_pydata(verts,[],[(0,1,2,3)]); me.materials.append(mat)
        ob=bpy.data.objects.new("Wing_%s"%side,me); bpy.context.collection.objects.link(ob)
        ob.modifiers.new("WingThickness","SOLIDIFY").thickness=.045
        ob.modifiers.new("WingEdges","BEVEL").width=.035
def add_design(idx):
    gold=solid("Gold_Ornament",(.95,.62,.08),.72); gem=solid("Gem",(.05,.72,.95),.35)
    green=solid("Dragon_Scale",(.08,.34,.18),.25); red=solid("Dragon_Fire",(.95,.18,.04),.35)
    metal=solid("Dark_Metal",(.12,.16,.22),.85); crystal=solid("Crystal",(.18,.58,.95),.35)
    flame=solid("Flame",(.98,.20,.025),.15); wing=solid("Wing",(.72,.82,.98),.15)
    kind=(idx-1)%10
    if kind==0:
        detail_torus("Crown_Base",.48,.055,(0,0,.86),gold)
        for j in range(7):
            a=math.tau*j/7+(idx%7)*.13; x=.48*math.cos(a); y=.48*math.sin(a)
            detail_cone("Crown_Peak_%02d"%j,(x,y,1.12),.105,.48,gold,(.18*math.cos(a),.18*math.sin(a),0))
            detail_sphere("Crown_Gem_%02d"%j,(x*.94,y*.94,.94),(.075,.075,.10),gem)
        detail_sphere("Crown_Center_Gem",(0,0,1.12),(.13,.13,.17),gem)
    elif kind==1: design_dragon(idx,green,red)
    elif kind==2:
        design_dragon(idx,solid("Ice_Dragon",(.12,.68,.86),.3),gem); design_wings(wing)
    elif kind==3:
        design_wings(wing); detail_torus("Royal_Circlet",.52,.05,(0,0,.82),gold)
        for j in range(5):
            a=math.tau*j/5; detail_cone("Circlet_Peak",(0.52*math.cos(a),.52*math.sin(a),1.0),.08,.32,gold)
    elif kind==4:
        detail_torus("Orbit_Ring_1",1.12,.055,(0,0,0),metal,(math.radians(28+idx%30),0,0))
        detail_torus("Orbit_Ring_2",1.16,.035,(0,0,0),gem,(0,math.radians(48+idx%25),0))
        for j in range(8):
            a=math.tau*j/8; detail_sphere("Gear_Node_%02d"%j,(1.14*math.cos(a),1.14*math.sin(a),0),(.12,.12,.12),metal)
    elif kind==5:
        for j in range(9+idx%5):
            a=math.tau*j/(9+idx%5); rr=.92
            detail_cone("Crystal_Shard_%02d"%j,(rr*math.cos(a),rr*math.sin(a),.18*math.sin(2*a)),.16,.56,crystal,(.4*math.cos(a),.4*math.sin(a),0))
        detail_cone("Crystal_Crown",(0,0,1.17),.22,.58,gem)
    elif kind==6:
        for j in range(12+idx%6):
            a=math.tau*j/(12+idx%6); rr=.94
            detail_cone("Armor_Spike_%02d"%j,(rr*math.cos(a),rr*math.sin(a),.65*math.sin(3*a)),.12,.38,metal,(.55*math.cos(a),.55*math.sin(a),0))
    elif kind==7:
        for strand in range(3):
            pts=[]
            for j in range(121):
                t=j/120; a=t*math.tau*(1+strand*.18)+strand*math.tau/3+(idx%8)*.12
                rr=1.06+.12*math.sin(t*math.tau*2+strand)
                pts.append(Vector((rr*math.cos(a),rr*math.sin(a),-.95+1.9*t)))
            add_seam("Flame_Ribbon_%d"%strand,pts,.04,flame if strand%2==0 else gold)
    elif kind==8:
        bone=solid("Skull_Bone",(.88,.82,.65))
        detail_sphere("Skull_Face",(0,-.98,.02),(.30,.12,.26),bone)
        for side in (-1,1): detail_sphere("Skull_Eye",(side*.12,-1.09,.08),(.075,.035,.09),flame)
        detail_cone("Skull_Fang_L",(-.12,-1.03,-.20),.055,.16,bone,(math.pi,0,0))
        detail_cone("Skull_Fang_R",(.12,-1.03,-.20),.055,.16,bone,(math.pi,0,0))
    else:
        design_dragon(idx,solid("Shadow_Dragon",(.07,.07,.10),.6),solid("Shadow_Glow",(.55,.05,.82),.4))
        detail_torus("Shadow_Ring",1.12,.06,(0,0,0),metal,(.5,.3,.1))

def build(idx):
    seed=idx*37+11; random.seed(seed)
    palette=PALETTES[(idx-1)%len(PALETTES)]
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.images):
        for d in list(datablocks):
            if d.users==0: datablocks.remove(d)
    name="SoccerBall_%03d"%idx
    tex_path=os.path.join(OUT,name+".png")
    img=make_texture(idx,seed,palette,tex_path)
    mat=bpy.data.materials.new(name+"_Material"); mat.use_nodes=True
    nodes=mat.node_tree.nodes; nodes.clear()
    out=nodes.new("ShaderNodeOutputMaterial"); bs=nodes.new("ShaderNodeBsdfPrincipled"); tex=nodes.new("ShaderNodeTexImage"); tex.image=img
    mat.node_tree.links.new(tex.outputs["Color"],bs.inputs["Base Color"])
    mat.node_tree.links.new(bs.outputs["BSDF"],out.inputs["Surface"])
    bs.inputs["Roughness"].default_value=0.34
    seg=32+(idx%5)*8; rings=16+(idx%4)*4
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1.0)
    ball=bpy.context.object; ball.name=name; ball.data.name=name+"_Mesh"; ball.data.materials.append(mat)
    for p in ball.data.polygons: p.use_smooth=True
    seam_mat=bpy.data.materials.new(name+"_Seams"); seam_mat.diffuse_color=(*palette[1],1)
    # Each model gets a different seam layout: changing meridian count, latitude count and phase.
    meridians=3+(idx%6); latitudes=1+(idx%4); phase=(idx%13)*0.11
    for m in range(meridians):
        phi0=phase+m*math.tau/meridians
        pts=[sphere_point(math.pi*j/80,phi0+0.10*math.sin(j/80*math.tau*(1+idx%3))) for j in range(81)]
        add_seam(name+"_Meridian_%02d"%m,pts,0.006+(idx%3)*0.001,seam_mat)
    for k in range(1,latitudes+1):
        theta=math.pi*k/(latitudes+1)
        pts=[sphere_point(theta+0.025*math.sin(t*math.tau*(1+idx%4)+phase),t*math.tau/128) for t in range(129)]
        add_seam(name+"_Latitude_%02d"%k,pts,0.0055,seam_mat)
    # Add raised panel accents on selected designs for real geometry variation.
    if idx%3==0:
        for side in range(5):
            theta=math.pi*(0.25+0.10*math.sin(side*math.tau/5+phase))
            phi=side*math.tau/5+phase
            pts=[sphere_point(theta+0.10*math.sin(t*math.pi/40),phi+0.12*math.cos(t*math.pi/40)) for t in range(41)]
            add_seam(name+"_PanelAccent_%02d"%side,pts,0.009,seam_mat)
    # Add distinct raised 3D designs: ten archetypes, five color/geometry variants each.
    add_design(idx)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in bpy.context.scene.objects:
        ob.select_set(True)
    bpy.context.view_layer.objects.active=ball
    # glTF has no native curve primitive; convert bevelled seam curves to mesh geometry.
    bpy.ops.object.convert(target="MESH")
    glb=os.path.join(OUT,name+".glb")
    bpy.ops.export_scene.gltf(filepath=glb,export_format='GLB',use_selection=True,export_apply=True)
    return {"name":name,"glb":name+".glb","texture":name+".png","segments":seg,"rings":rings,"meridians":meridians,"latitudes":latitudes,"palette":(idx-1)%len(PALETTES),"seed":seed}
manifest=[]
for i in range(1,N+1):
    print("Generating %d/%d"%(i,N),flush=True)
    manifest.append(build(i))
with open(os.path.join(OUT,"manifest.json"),"w") as f: json.dump({"count":len(manifest),"assets":manifest},f,indent=2)
