"""Personaje original Atlas: armadura deformable, brazos FK y piernas IK."""
import math
import bpy
from mathutils import Vector
from mountain_station import box, sphere, rod, material, empty


def skin(obj, rig, weights):
    """Vértices ponderados en coordenadas de reposo; armadura editable."""
    for bone, vertices in weights.items():
        group=obj.vertex_groups.new(name=bone)
        for index, weight in vertices:
            if weight > 0: group.add([index], weight, "REPLACE")
    mod=obj.modifiers.new("Atlas | deformación", "ARMATURE")
    mod.object=rig
    obj.parent=rig
    return obj


def rigid(obj, rig, bone):
    return skin(obj, rig, {bone:[(v.index,1.0) for v in obj.data.vertices]})


def limb(name, points, radii, rig, bones, mat):
    """Malla continua de anillos con pesos interpolados en el codo/rodilla."""
    a,b,c=map(Vector,points)
    path=[(a, radii[0],1),(a.lerp(b,.5),radii[0],1),
          (a.lerp(b,.87),radii[1],.85),(b,radii[1],.5),
          (b.lerp(c,.13),radii[1],.15),(b.lerp(c,.55),radii[2],0),(c,radii[2],0)]
    verts=[]; faces=[]; assignments={k:[] for k in bones}; n=16
    axis=(c-a).normalized(); u=axis.cross(Vector((0,1,0))).normalized(); v=axis.cross(u).normalized()
    for center,r,w in path:
        for j in range(n):
            theta=j*math.tau/n
            idx=len(verts); verts.append(center+r*(math.cos(theta)*u+math.sin(theta)*v))
            assignments[bones[0]].append((idx,w));assignments[bones[1]].append((idx,1-w))
    for i in range(len(path)-1):
        for j in range(n):
            faces.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    faces.extend([tuple(reversed(range(n))),tuple((len(path)-1)*n+j for j in range(n))])
    mesh=bpy.data.meshes.new(name);mesh.from_pydata(verts,[],faces);mesh.update()
    obj=bpy.data.objects.new(name,mesh);bpy.context.collection.objects.link(obj);mesh.materials.append(mat)
    for p in mesh.polygons:p.use_smooth=True
    skin(obj,rig,assignments);sub=obj.modifiers.new("Suavizado", "SUBSURF");sub.levels=1;sub.render_levels=1
    return obj


def make_character(location, count, action):
    shirt=material("Atlas | chaqueta verde petróleo",(.035,.24,.23),.68)
    skin_mat=material("Atlas | piel cálida",(.68,.37,.19),.63)
    trouser=material("Atlas | pantalón grafito",(.055,.085,.105),.72)
    boot=material("Atlas | cuero",(.042,.024,.016),.38)
    cream=material("Atlas | detalles crema",(.8,.65,.39),.6)
    hair=material("Atlas | cabello",(.055,.022,.012),.75)
    white=material("Atlas | ojos",(.94,.92,.80),.27)
    pupil=material("Atlas | pupilas",(.015,.021,.025),.31)
    rigdata=bpy.data.armatures.new("Atlas | esqueleto 16")
    rig=bpy.data.objects.new("Atlas_RIG",rigdata);bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode="EDIT")
    def bone(name,a,b,parent=None,deform=True):
        eb=rigdata.edit_bones.new(name);eb.head=a;eb.tail=b;eb.use_deform=deform
        if parent:eb.parent=rigdata.edit_bones[parent]
    bone("root",(0,0,0),(0,0,.25),deform=False)
    bone("pelvis",(0,0,.89),(0,0,1.04),"root")
    bone("spine",(0,0,1.04),(0,0,1.38),"pelvis")
    bone("head",(0,0,1.38),(0,0,1.75),"spine")
    legs={};arms={}
    for side,sgn in (("L",-1),("R",1)):
        h=(sgn*.125,0,.91);k=(sgn*.125,-.045,.52);a=(sgn*.125,0,.14)
        shoulder=(sgn*.24,0,1.34);elbow=(sgn*.34,-.015,1.09);wrist=(sgn*.38,-.06,.88)
        bone("thigh."+side,h,k,"pelvis");bone("shin."+side,k,a,"thigh."+side)
        bone("upper."+side,shoulder,elbow,"spine");bone("forearm."+side,elbow,wrist,"upper."+side)
        legs[side]=(h,k,a);arms[side]=(shoulder,elbow,wrist)
    bpy.ops.object.mode_set(mode="OBJECT")
    # Torso y rostro: piezas de estilo escultórico, ponderadas al rig.
    rigid(sphere("Chaqueta",(0,0,1.15),(.265,.164,.28),shirt),rig,"spine")
    rigid(sphere("Cintura",(0,0,.96),(.22,.135,.13),trouser),rig,"pelvis")
    rigid(rod("Cuello",(0,0,1.31),(0,0,1.48),.085,skin_mat),rig,"head")
    rigid(sphere("Cabeza",(0,-.012,1.63),(.215,.181,.235),skin_mat),rig,"head")
    rigid(sphere("Cabello",(0,.028,1.76),(.211,.17,.125),hair),rig,"head")
    for i in (-1,1):
        rigid(sphere("Oreja",(i*.204,0,1.62),(.046,.046,.074),skin_mat),rig,"head")
        rigid(sphere("Ojo",(i*.077,-.175,1.66),(.045,.027,.040),white),rig,"head")
        rigid(sphere("Pupila",(i*.077,-.197,1.66),(.020,.012,.025),pupil),rig,"head")
        rigid(rod("Ceja",(i*.12,-.17,1.73),(i*.045,-.183,1.735),.012,hair),rig,"head")
    rigid(sphere("Nariz",(0,-.19,1.60),(.038,.048,.046),skin_mat),rig,"head")
    rigid(sphere("Sonrisa",(0,-.169,1.527),(.052,.015,.012),hair),rig,"head")
    rigid(box("Bolsillo",(.11,-.151,1.13),(.10,.025,.11),cream,.015),rig,"spine")
    for z in (1.1,1.22,1.31):rigid(sphere("Botón",(0,-.165,z),(.013,.012,.013),cream),rig,"spine")
    targets={}
    for side in ("L","R"):
        h,k,a=legs[side]
        limb("Pantalón "+side,(h,k,a),(.081,.070,.052),rig,("thigh."+side,"shin."+side),trouser)
        sh,e,w=arms[side]
        limb("Manga "+side,(sh,e,w),(.073,.058,.045),rig,("upper."+side,"forearm."+side),shirt)
        rigid(sphere("Mano "+side,w,(.061,.056,.073),skin_mat),rig,"forearm."+side)
        # Control externo del tobillo en coordenadas del personaje.
        target=empty("Atlas_IK_"+side,a,rig);target.empty_display_size=.10
        ik=rig.pose.bones["shin."+side].constraints.new("IK");ik.name="Pie plantado";ik.target=target;ik.chain_count=2;ik.use_stretch=False
        rig.pose.bones["thigh."+side].ik_stretch=0;rig.pose.bones["shin."+side].ik_stretch=0
        # Los pies se desplazan junto a sus objetivos, sin rotación impuesta por la tibia.
        shoe=sphere("Zapato "+side,(0,-.055,-.065),(.09,.155,.068),boot);shoe.parent=target
        targets[side]=target
    rig.location=location
    for p in rig.pose.bones:p.rotation_mode="XYZ"
    for f in range(1,count+1):
        t=(f-1)/max(1,count-1); wave=math.sin(t*math.pi)
        root=rig.pose.bones["pelvis"];root.location=(0,.016*wave,0);root.keyframe_insert("location",frame=f)
        head=rig.pose.bones["head"];head.rotation_euler=(.10+.13*wave,0,-.10+.12*wave)
        head.keyframe_insert("rotation_euler",frame=f)
        spine=rig.pose.bones["spine"];spine.rotation_euler=(.04*wave,0,.04*wave);spine.keyframe_insert("rotation_euler",frame=f)
        for side,sgn in (("L",-1),("R",1)):
            upper=rig.pose.bones["upper."+side];lower=rig.pose.bones["forearm."+side]
            if action=="point" and side=="R":
                upper.rotation_euler=(-.36*wave,0,-1.0*wave);lower.rotation_euler=(-.3*wave,0,-.22*wave)
            elif action=="inspect":
                upper.rotation_euler=(-.22*wave,0,sgn*.12*wave);lower.rotation_euler=(-.48*wave,0,0)
            else:
                upper.rotation_euler=(.08*sgn*wave,0,0);lower.rotation_euler=(-.12*wave,0,0)
            upper.keyframe_insert("rotation_euler",frame=f);lower.keyframe_insert("rotation_euler",frame=f)
            targets[side].keyframe_insert("location",frame=f)
    rig["asset_id"]="atlas_v2";rig["animation"]=action
    return rig
