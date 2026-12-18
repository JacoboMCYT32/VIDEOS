"""Mara y Elías: figuras originales, vestuario, rig 20 huesos, IK y mirada/blink."""
import math
import bpy
from mathutils import Vector
from mountain_station import box, sphere, rod, material, empty
from v2_character import rigid, limb
import v24_motion as motion

CAST={
 "mara":{"skin":(.56,.31,.16),"jacket":(.065,.29,.29),"pants":(.075,.15,.19),"hair":(.052,.022,.012),"accent":(.76,.39,.10),"hair_style":"bun"},
 "elias":{"skin":(.38,.20,.12),"jacket":(.35,.105,.07),"pants":(.085,.095,.12),"hair":(.026,.018,.014),"accent":(.70,.55,.31),"hair_style":"crop"},
}

def smoothstep(x):
    x=max(0,min(1,x));return x*x*(3-2*x)

def gesture(t):
    return smoothstep(t/.24)*(1-smoothstep((t-.72)/.28))

def actor(name, location, count, action, facing=0, scale=1, advanced=False, fps=24, voice_energy=None):
    palette=CAST[name];label=name.capitalize()
    skin=material(label+' | piel',palette["skin"],.58)
    jacket=material(label+' | gabardina',palette["jacket"],.59)
    pants=material(label+' | tela',palette["pants"],.77)
    dark=material(label+' | cuero',(.045,.029,.018),.40)
    accent=material(label+' | tejido',palette["accent"],.68)
    hair=material(label+' | pelo',palette["hair"],.76)
    white=material(label+' | ojos',(.9,.88,.78),.26)
    iris=material(label+' | iris',(.09,.14,.11),.32)
    pupil=material(label+' | pupila',(.011,.014,.018),.21)
    lips=material(label+' | boca',(.15,.046,.035),.6)
    metal=material(label+' | herrajes',(.38,.22,.075),.28,.65)
    arm=bpy.data.armatures.new(label+' | Skeleton')
    rig=bpy.data.objects.new(label+'_RIG',arm);bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    def bone(n,a,b,parent=None,deform=True):
        e=arm.edit_bones.new(n);e.head=a;e.tail=b;e.use_deform=deform
        if parent:e.parent=arm.edit_bones[parent]
    bone('root',(0,0,0),(0,0,.25),deform=False)
    bone('pelvis',(0,0,.88),(0,0,1.05),'root')
    bone('spine',(0,0,1.05),(0,0,1.27),'pelvis')
    bone('chest',(0,0,1.27),(0,0,1.47),'spine')
    bone('neck',(0,0,1.47),(0,0,1.59),'chest')
    bone('head',(0,0,1.59),(0,0,1.91),'neck')
    limbs={}
    for side,sgn in (('L',-1),('R',1)):
        hip=(sgn*.13,0,.90);knee=(sgn*.13,-.055,.52);ankle=(sgn*.13,0,.145)
        clav=(sgn*.105,0,1.44);sh=(sgn*.245,0,1.43);el=(sgn*.32,-.045,1.16);wr=(sgn*.34,-.09,.96)
        bone('clavicle.'+side,clav,sh,'chest')
        bone('upper.'+side,sh,el,'clavicle.'+side);bone('forearm.'+side,el,wr,'upper.'+side)
        bone('hand.'+side,wr,(wr[0],wr[1]-.01,wr[2]-.12),'forearm.'+side)
        if advanced:
            for j in range(5):
                x=wr[0]+(j-1.5)*.018 if j<4 else wr[0]-sgn*.044
                y=wr[1]-.005 if j<4 else wr[1]-.024
                z=wr[2]-.087 if j<4 else wr[2]-.047
                length=.055-abs(j-1.5)*.004 if j<4 else .044
                key=f'finger{j}.'+side
                bone(key,(x,y,z),(x,y,z-length*.52),'hand.'+side)
                bone(key+'.tip',(x,y,z-length*.52),(x,y,z-length),key)
        bone('thigh.'+side,hip,knee,'pelvis');bone('shin.'+side,knee,ankle,'thigh.'+side)
        bone('foot.'+side,ankle,(ankle[0],-.17,.09),'shin.'+side)
        limbs[side]=(hip,knee,ankle,sh,el,wr)
    bpy.ops.object.mode_set(mode='OBJECT')
    def part(obj,b):obj.name=label+' | '+obj.name;return rigid(obj,rig,b)
    # Silhouette humaine stylisée, couches de tissus, col, coutures et ceinture.
    part(sphere('Haut veste',(0,0,1.31),(.255,.151,.19),jacket),'chest')
    part(sphere('Bas veste',(0,0,1.10),(.205,.137,.20),jacket),'spine')
    part(sphere('Hanches',(0,0,.91),(.219,.136,.13),pants),'pelvis')
    part(box('Ceinture',(0,-.006,.99),(.39,.26,.065),dark,.025),'pelvis')
    part(box('Boucle',(0,-.145,.99),(.078,.027,.052),metal,.009),'pelvis')
    part(rod('Cou',(0,0,1.45),(0,0,1.63),.075,skin),'neck')
    # Les deux pans du col, boutons et poches en relief.
    for s in (-1,1):
        o=box('Col',(s*.083,-.109,1.415),(.108,.055,.153),accent,.02);o.rotation_euler.y=s*.36;part(o,'chest')
        part(box('Poche poitrine',(s*.135,-.144,1.265),(.104,.028,.105),jacket,.012),'chest')
        part(box('Rabat poche',(s*.135,-.162,1.309),(.115,.025,.035),accent,.008),'chest')
        part(rod('Couture veste',(s*.14,-.13,1.08),(s*.15,-.135,1.19),.006,accent),'spine')
    for z in (1.065,1.155,1.25,1.345):
        part(sphere('Bouton',(0,-.151,z),(.014,.010,.014),metal),'spine' if z<1.23 else 'chest')
    # Visage sculptural: joues, menton, nez, oreilles, cheveux et yeux avec reflets.
    part(sphere('Tête',(0,-.012,1.74),(.204,.175,.223),skin),'head')
    part(sphere('Menton',(0,-.045,1.61),(.131,.127,.09),skin),'head')
    part(sphere('Chevelure',(0,.025,1.865),(.210,.169,.107),hair),'head')
    if palette["hair_style"]=='bun':
        part(sphere('Chignon',(0,.157,1.85),(.115,.098,.11),hair),'head')
        for j in range(5):
            ob=sphere('Mèche',(-.135+j*.051,-.094,1.865+.015*math.sin(j)),(.063,.055,.072),hair)
            ob.rotation_euler.y=-.35;part(ob,'head')
    else:
        for j in range(6):
            part(sphere('Mèche courte',(-.123+j*.048,-.068,1.882),(.056,.071,.054),hair),'head')
    eyes=[];brows=[]
    for side,s in (('L',-1),('R',1)):
        part(sphere('Oreille '+side,(s*.197,-.002,1.72),(.048,.038,.066),skin),'head')
        part(sphere('Creux oreille '+side,(s*.212,-.028,1.72),(.018,.013,.035),lips),'head')
        if name=='mara':part(sphere('Boucle '+side,(s*.212,-.027,1.67),(.018,.012,.018),metal),'head')
        part(sphere('Joue '+side,(s*.105,-.139,1.679),(.056,.024,.045),skin),'head')
        for ob in (
            sphere('Blanc '+side,(s*.079,-.165,1.768),(.043,.025,.035),white),
            sphere('Iris '+side,(s*.079,-.186,1.769),(.024,.010,.025),iris),
            sphere('Pupille '+side,(s*.079,-.194,1.769),(.013,.005,.015),pupil),
            sphere('Reflet '+side,(s*.079-.007,-.199,1.780),(.006,.004,.006),white)):
            eyes.append((part(ob,'head'),ob.scale.z))
        brow=rod('Sourcil '+side,(s*.124,-.158,1.822),(s*.037,-.174,1.827),.011,hair)
        brows.append((part(brow,'head'),brow.location.z))
    part(sphere('Nez',(0,-.186,1.712),(.035,.045,.045),skin),'head')
    mouth=part(sphere('Bouche',(0,-.161,1.644),(.050,.014,.013),lips),'head')
    wrists={};feet={}
    for side,s in (('L',-1),('R',1)):
        hip,knee,ankle,sh,el,wr=limbs[side]
        limb(label+' | jambe '+side,(hip,knee,ankle),(.091,.078,.062),rig,('thigh.'+side,'shin.'+side),pants)
        limb(label+' | manche '+side,(sh,el,wr),(.086,.066,.059),rig,('upper.'+side,'forearm.'+side),jacket)
        # Calota sobre la unión rotatoria: evita una separación visible en gestos amplios.
        part(sphere('Hombrera '+side,sh,(.103,.093,.103),jacket),'upper.'+side)
        part(sphere('Poignet '+side,wr,(.060,.056,.053),accent),'forearm.'+side)
        part(sphere('Paume '+side,(wr[0],wr[1],wr[2]-.060),(.049,.034,.062),skin),'hand.'+side)
        if advanced:
            for j in range(5):
                key=f'finger{j}.'+side
                for k in (key,key+'.tip'):
                    b=rig.data.bones[k];a=Vector(b.head_local);end=Vector(b.tail_local)
                    part(sphere('Articulation '+k,(a+end)/2,(.012,.015,(end-a).length*.65),skin),k)
        else:
            for j in range(4):
                x=wr[0]+(j-1.5)*.018
                part(sphere('Doigt '+side+str(j),(x,wr[1]-.005,wr[2]-.112),(.013,.018,.038-abs(j-1.5)*.004),skin),'hand.'+side)
            part(sphere('Pouce '+side,(wr[0]-s*.044,wr[1]-.025,wr[2]-.052),(.019,.022,.035),skin),'hand.'+side)
        # Cibles IK pour pieds/bras. Pieds joints aux chevilles, semelles plates.
        target=empty(label+'_FOOT_'+side,ankle,rig);feet[side]=target
        ik=rig.pose.bones['shin.'+side].constraints.new('IK');ik.target=target;ik.chain_count=2;ik.use_stretch=False
        for b in ('thigh.','shin.'):rig.pose.bones[b+side].ik_stretch=0
        b=box(label+' | semelle '+side,(0,-.062,-.113),(.173,.277,.046),dark,.024);b.parent=target
        o=sphere(label+' | botte '+side,(0,-.052,-.053),(.087,.14,.077),dark);o.parent=target
        c=sphere(label+' | cheville '+side,(0,.005,-.012),(.071,.073,.083),dark);c.parent=target
        for j in range(3):
            o=rod(label+' | lacet '+side,( -.047,-.08+j*.026,-.014),(.047,-.08+j*.026,-.014),.006,accent);o.parent=target
        wrist=empty(label+'_HAND_'+side,wr,rig);wrists[side]=wrist
        ik=rig.pose.bones['forearm.'+side].constraints.new('IK');ik.target=wrist;ik.chain_count=2;ik.use_stretch=False
        for b in ('upper.','forearm.'):rig.pose.bones[b+side].ik_stretch=0
    rig.scale=(scale,)*3;rig.rotation_euler.z=facing
    for p in rig.pose.bones:p.rotation_mode='XYZ'
    origin=Vector(location)
    for frame in range(1,count+1):
        t=(frame-1)/max(1,count-1);g=gesture(t);phase=math.tau*t
        seconds=(frame-1)/fps;duration=max(1/fps,(count-1)/fps)
        if advanced:
            g=motion.envelope(seconds,duration);phase=math.tau*seconds
        walk_seconds=min(seconds,2*motion.PERIOD)
        travel=motion.WALK_SPEED*walk_seconds*scale if advanced else .65*t
        rig.location=origin + Vector((math.sin(facing)*travel,-math.cos(facing)*travel,0)) if action=='walk' else origin
        rig.keyframe_insert('location',frame=frame)
        pelvis=rig.pose.bones['pelvis'];pelvis.location=(0,.022*(1-math.cos(2*phase))/2 if action=='walk' else .012*math.sin(phase),0);pelvis.keyframe_insert('location',frame=frame)
        chest=rig.pose.bones['chest'];chest.rotation_euler=(.04*math.sin(phase),.035*math.sin(phase),-.14*g if action=='explain' else .04*math.sin(phase));chest.keyframe_insert('rotation_euler',frame=frame)
        head=rig.pose.bones['head'];head.rotation_euler=(.16*g if action in ('nod','explain') else .06*math.sin(phase),0,-.16*g if action=='explain' else .06*math.sin(phase));head.keyframe_insert('rotation_euler',frame=frame)
        # Parpadeo breve con cierre y apertura, independientemente de la pose.
        blink=motion.blink_at(seconds,0 if name=='mara' else .43) if advanced else 1-.93*max(0,1-abs(t-.54)/.07)
        for ob,z in eyes:ob.scale.z=z*blink;ob.keyframe_insert('scale',frame=frame)
        for ob,z in brows:ob.location.z=z+.024*g if action in ('explain','nod') else z;ob.keyframe_insert('location',frame=frame)
        mouth.scale.z=.013*(1+1.65*g*(.6+.4*math.sin(phase*3))) if action=='explain' else .013
        if advanced:
            openness=voice_energy[frame-1] if voice_energy is not None and frame<=len(voice_energy) else (g*(.5+.4*math.sin(phase*3)) if action=='explain' else 0)
            mouth.scale.z=.012+.022*openness
            mouth.scale.x=.050-.012*openness
            head.rotation_euler.x+=.12*g if action in ('inspect','work') else -.10*g if action=='react' else 0
            head.rotation_euler.z+=.16*g if action=='listen' else 0
            head.keyframe_insert('rotation_euler',frame=frame)
        mouth.keyframe_insert('scale',frame=frame)
        for side,s in (('L',-1),('R',1)):
            hip,knee,ankle,sh,el,wr=limbs[side]
            if advanced:
                y,z=motion.step(walk_seconds,side) if action=='walk' else (0,0)
                feet[side].location=(ankle[0],y,ankle[2]+z)
                wrists[side].location=motion.wrist('idle' if action=='walk' and seconds>=2*motion.PERIOD else action,side,wr,seconds,duration)
                for j in range(5):
                    key=f'finger{j}.'+side
                    curl=.18+.75*g if action in ('work','inspect') else .17+.13*math.sin(phase+j*.35)
                    for k,weight in ((key,1),(key+'.tip',.75)):
                        finger=rig.pose.bones[k];finger.rotation_euler.x=curl*weight
                        finger.keyframe_insert('rotation_euler',frame=frame)
            elif action=='walk':
                u=(t+(0 if side=='L' else .5))%1
                if u<.60:y=-.20+.4*u/.60;z=0
                else:y=.20-.4*(u-.60)/.40;z=.13*math.sin(math.pi*(u-.60)/.40)
                feet[side].location=(ankle[0],y,ankle[2]+z)
                wrists[side].location=(wr[0],wr[1]+.16*math.cos(phase+(0 if side=='L' else math.pi)),wr[2]+.035)
            elif action=='explain':
                if side=='R': wrists[side].location=Vector(wr).lerp(Vector((.64,-.10,1.38)),g)
                else: wrists[side].location=Vector(wr).lerp(Vector((-.23,-.23,1.19)),g*.7)
            elif action=='nod':
                wrists[side].location=Vector(wr).lerp(Vector((s*.31,-.12,1.05)),g*.4)
            feet[side].keyframe_insert('location',frame=frame)
            wrists[side].keyframe_insert('location',frame=frame)
    rig['asset_id']=name+('_v24' if advanced else '_v22');rig['animation']=action;return rig
