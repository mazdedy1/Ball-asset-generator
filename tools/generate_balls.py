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
