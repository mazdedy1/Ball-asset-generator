import bpy, math, os, json, random
from mathutils import Vector

OUT = os.environ.get("OUTPUT_DIR", "output")
FBX_DIR = os.path.join(OUT, "fbx")
SCREEN_DIR = os.path.join(OUT, "screenshot")
TMP_DIR = os.path.join("/tmp", "soccer-ball-textures")
for folder in (OUT, FBX_DIR, SCREEN_DIR, TMP_DIR):
    os.makedirs(folder, exist_ok=True)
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
            if idx==1:
                # Classic black-and-white football panel pattern.
                gx=(u*10)%1.0; gy=(v*5)%1.0
                dx=abs(gx-.5); dy=abs(gy-.5)
                edge=max(dx*1.15+dy*.85, dy*1.95)
                col=(0.035,0.045,0.06) if edge<0.25 and ((int(u*10)+int(v*5))%2==0) else (0.96,0.96,0.91)
            elif idx==2:
                # Watermelon rind: green bands with dark seeds.
                stripe=math.sin(u*math.tau*18 + 0.8*math.sin(v*math.tau*2))
                base=(0.08,0.38,0.12) if stripe>0.12 else (0.18,0.62,0.20)
                seed_hit=False
                for k in range(7):
                    su=(k*0.137+0.045*(int(v*9)%2))%1.0
                    sv=(k*0.137+0.07)%1.0
                    du=min(abs(u-su),1-abs(u-su)); dv=abs(v-sv)
                    if (du/0.009)**2+(dv/0.018)**2<1: seed_hit=True; break
                col=(0.035,0.025,0.018) if seed_hit else base
            else:
                a=math.sin((u*(5+(seed%7))+v*(3+(seed%5)))*math.tau+seed*.37)
                b=math.cos((u*(9+(seed%4))-v*(6+(seed%3)))*math.tau)
                mode=seed%5
                if mode==0: q=math.sin(u*math.tau*(3+seed%5))*math.cos(v*math.tau*4)
                elif mode==1: q=math.sin((u+v)*math.tau*(4+seed%4))
                elif mode==2: q=math.cos(u*math.tau*6+math.sin(v*math.tau*3))
                elif mode==3: q=math.sin(u*math.tau*8)*math.sin(v*math.tau*5)
                else: q=math.sin((u*7+v*5)*math.tau)
                col=c1 if q>.30 else (c2 if q<-.35 else c3)
                accent=0.90+0.10*(0.5+0.5*a*b)
                col=(col[0]*accent,col[1]*accent,col[2]*accent)
            pixels.extend((clamp(col[0]),clamp(col[1]),clamp(col[2]),1.0))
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
    # Designs are ordered by rarity: complexity and ornament count increase with index.
    if idx<=5: return
    gold=solid("Gold_Ornament",(.95,.62,.08),.72)
    gem=solid("Gem",(.05,.72,.95),.35)
    green=solid("Dragon_Scale",(.08,.34,.18),.25)
    red=solid("Dragon_Fire",(.95,.18,.04),.35)
    metal=solid("Dark_Metal",(.12,.16,.22),.85)
    crystal=solid("Crystal",(.18,.58,.95),.35)
    flame=solid("Flame",(.98,.20,.025),.15)
    wing=solid("Wing",(.72,.82,.98),.15)
    # #6 starts the first accessory stage: a simple crown.
    if idx>=6:
        detail_torus("Crown_Base",.48,.055,(0,0,.86),gold)
        peaks=3+min(7,(idx-3)//5)
        for j in range(peaks):
            a=math.tau*j/peaks+(idx%7)*.13; x=.48*math.cos(a); y=.48*math.sin(a)
            detail_cone("Crown_Peak_%02d"%j,(x,y,1.08+.04*(j%2)),.08+.005*(idx//10),.34+.02*(idx//5),gold,(.18*math.cos(a),.18*math.sin(a),0))
        detail_sphere("Crown_Gem",(0,0,1.08),(.10,.10,.14),gem)
    if idx>=6:
        detail_wing=wing
        design_wings(detail_wing)
    if idx>=9:
        detail_torus("Royal_Orbit",1.10,.035,(0,0,0),gold,(math.radians(25+idx%30),0,0))
    if idx>=12:
        design_dragon(idx,green,red)
    if idx>=15:
        for j in range(5+idx//5):
            a=math.tau*j/(5+idx//5)
            detail_cone("Dragon_Scale_Spike_%02d"%j,(1.04*math.cos(a),1.04*math.sin(a),.55*math.sin(3*a)),.055,.18,green,(.35*math.cos(a),.35*math.sin(a),0))
    if idx>=18:
        for j in range(6+idx//6):
            a=math.tau*j/(6+idx//6)
            detail_cone("Crystal_Shard_%02d"%j,(.96*math.cos(a),.96*math.sin(a),.25*math.sin(2*a)),.13,.42,crystal,(.4*math.cos(a),.4*math.sin(a),0))
    if idx>=21:
        detail_torus("Second_Orbit",1.18,.04,(0,0,0),gem,(0,math.radians(55+idx%20),0))
    if idx>=24:
        for strand in range(2+(idx//15)):
            pts=[]
            for j in range(121):
                t=j/120; a=t*math.tau*(1+strand*.16)+strand*math.tau/(2+idx//15)
                rr=1.08+.10*math.sin(t*math.tau*2+strand)
                pts.append(Vector((rr*math.cos(a),rr*math.sin(a),-.94+1.88*t)))
            add_seam("Element_Ribbon_%d"%strand,pts,.025+.004*(idx//10),flame if strand%2==0 else gold)
    if idx>=27:
        for j in range(8+idx//3):
            a=math.tau*j/(8+idx//3)
            detail_cone("Outer_Spike_%02d"%j,(1.03*math.cos(a),1.03*math.sin(a),.5*math.sin(4*a)),.09,.28,metal,(.5*math.cos(a),.5*math.sin(a),0))
    if idx>=30:
        detail_sphere("Skull_Emblem",(0,-1.02,.02),(.25,.10,.22),gold)
        for side in (-1,1):
            detail_sphere("Emblem_Eye",(side*.10,-1.11,.06),(.05,.025,.06),flame)
    if idx>=33:
        # A second smaller dragon head on the opposite side.
        detail_sphere("Twin_Dragon_Head",(0,1.03,.12),(.16,.13,.13),green)
        for side in (-1,1):
            detail_cone("Twin_Dragon_Horn",(side*.10,1.05,.25),.05,.18,red,(0,side*.5,0))
    if idx>=36:
        detail_torus("Triple_Orbit",1.24,.045,(0,0,0),gold,(math.radians(65),math.radians(25),math.radians(15)))
    if idx>=39:
        design_dragon(idx+3,solid("Second_Dragon",(.15,.12,.38),.55),gem)
    if idx>=42:
        for j in range(12):
            a=math.tau*j/12
            detail_sphere("Floating_Gem_%02d"%j,(1.22*math.cos(a),1.22*math.sin(a),.35*math.sin(2*a)),(.09,.09,.13),gem)
    if idx>=45:
        design_wings(gold)
        for j in range(10):
            a=math.tau*j/10
            detail_cone("Heavenly_Feather_%02d"%j,(1.20*math.cos(a),1.20*math.sin(a),.2),.07,.30,gold,(.4*math.cos(a),.4*math.sin(a),0))
    if idx>=48:
        detail_torus("Legendary_Halo",1.34,.065,(0,0,0),gem,(math.radians(72),math.radians(32),0))
        for j in range(16):
            a=math.tau*j/16
            detail_cone("Legendary_Ray_%02d"%j,(1.34*math.cos(a),1.34*math.sin(a),0),.06,.26,gold,(.4*math.cos(a),.4*math.sin(a),0))

def render_preview(name, output_path):
    scene=bpy.context.scene
    try:
        scene.render.engine='BLENDER_EEVEE_NEXT'
    except Exception:
        scene.render.engine='BLENDER_EEVEE'
    if hasattr(scene,'eevee'):
        scene.eevee.taa_render_samples=32
    scene.render.resolution_x=768
    scene.render.resolution_y=768
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.image_settings.color_mode='RGBA'
    scene.render.film_transparent=True
    scene.render.filepath=output_path
    scene.camera=None
    bpy.ops.object.camera_add(location=(4.2,-6.0,3.6))
    camera=bpy.context.object
    camera.name="PreviewCamera"
    direction=Vector((0,0,0))-camera.location
    camera.rotation_euler=direction.to_track_quat('-Z','Y').to_euler()
    camera.data.type='ORTHO'
    camera.data.ortho_scale=4.1
    scene.camera=camera
    for name_light,loc,power,size in [
        ("KeyLight",(4,-4,6),850,5.0),
        ("FillLight",(-4,-2,2),500,4.0),
        ("RimLight",(1,4,4),1000,3.0)
    ]:
        bpy.ops.object.light_add(type='AREA',location=loc)
        light=bpy.context.object
        light.name=name_light
        light.data.energy=power
        light.data.shape='DISK'
        light.data.size=size
        light.rotation_euler=(Vector((0,0,0))-light.location).to_track_quat('-Z','Y').to_euler()
    scene.view_settings.view_transform='Standard'
    scene.render.image_settings.color_mode='RGBA'
    bpy.ops.render.render(write_still=True)

def build(idx):
    seed=idx*37+11; random.seed(seed)
    palette=PALETTES[min(len(PALETTES)-1,(idx-1)//5)]
    bpy.ops.object.select_all(action='SELECT'); bpy.ops.object.delete(use_global=False)
    for datablocks in (bpy.data.meshes,bpy.data.curves,bpy.data.materials,bpy.data.images):
        for d in list(datablocks):
            if d.users==0: datablocks.remove(d)
    name="SoccerBall_%03d"%idx
    tex_path=os.path.join(TMP_DIR,name+".png")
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
    # Add progressively rarer raised 3D designs.
    add_design(idx)
    # Convert bevelled seam and dragon curves into exportable mesh geometry.
    bpy.ops.object.select_all(action='DESELECT')
    asset_objects=[ob for ob in bpy.context.scene.objects if ob.type in {'MESH','CURVE'}]
    for ob in asset_objects: ob.select_set(True)
    bpy.context.view_layer.objects.active=ball
    bpy.ops.object.convert(target="MESH")
    # Pack the generated image so the FBX exporter can embed/copy its texture.
    img.pack()
    fbx_path=os.path.join(FBX_DIR,name+".fbx")
    bpy.ops.export_scene.fbx(
        filepath=fbx_path, use_selection=True, object_types={'MESH'},
        path_mode='COPY', embed_textures=True, bake_anim=False,
        apply_scale_options='FBX_SCALE_ALL'
    )
    preview_path=os.path.join(SCREEN_DIR,name+".png")
    render_preview(name,preview_path)
    # Texture is an internal build input, not a separate deliverable.
    if os.path.exists(tex_path): os.remove(tex_path)
    stage=(idx-1)//5+1
    rarity_names=["Basic","Uncommon","Rare","Epic","Legendary","Mythic","Divine","Celestial","Cosmic","Ultimate"]
    design_desc=("Procedural soccer ball with a unique panel pattern and no accessories." if idx<=5 else "Soccer ball with progressively elaborate ornaments and a distinctive visual theme.")
    return {"number":idx,"name":"Soccer Ball %03d"%idx,"rarity_stage":stage,"rarity_name":rarity_names[stage-1],"fbx":name+".fbx","screenshot":name+".png","design":design_desc}
manifest=[]
for i in range(1,N+1):
    print("Generating %d/%d"%(i,N),flush=True)
    manifest.append(build(i))
with open(os.path.join(OUT,"manifest.json"),"w") as f:
    json.dump({"total":len(manifest),"rarity_order":"ascending","balls":manifest},f,indent=2)
