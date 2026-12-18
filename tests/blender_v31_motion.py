"""Mide apoyo, IK y deformación de dedos con la escena evaluada de Blender."""
import math,sys
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'engines/blender'))
from v22_character import actor
import v24_motion as motion

bpy.ops.wm.read_factory_settings(use_empty=True)
fps=24
rig=actor('mara',(0,0,0),60,'walk',facing=math.pi/2,scale=.82,advanced=True,fps=fps)
scene=bpy.context.scene
anchors={};drift=0.;ankle_error=0.;supported=0
for f in range(1,61):
    scene.frame_set(f);bpy.context.view_layer.update()
    t=min((f-1)/fps,2*motion.PERIOD)
    for side in ('L','R'):
        phase=(t/motion.PERIOD+(0 if side=='L' else .5))%1
        foot=bpy.data.objects['Mara | semelle '+side].matrix_world.translation.copy()
        target=bpy.data.objects['Mara_FOOT_'+side].matrix_world.translation
        tail=rig.matrix_world@rig.pose.bones['shin.'+side].tail
        ankle_error=max(ankle_error,(tail-target).length)
        if phase<motion.STANCE:
            if side not in anchors:anchors[side]=foot
            drift=max(drift,(foot-anchors[side]).length);supported+=1
        else:anchors.pop(side,None)
assert supported>60
print('WALK', 'support_frames',supported,'max_world_sole_drift_m',round(drift,6),'max_ankle_error_m',round(ankle_error,6),flush=True)
assert drift<.002,drift
assert ankle_error<.09,ankle_error

bpy.ops.wm.read_factory_settings(use_empty=True)
rig=actor('mara',(0,0,0),48,'work',advanced=True,fps=fps)
scene=bpy.context.scene
def pose(f):
    scene.frame_set(f);bpy.context.view_layer.update()
    result={}
    for side in ('L','R'):
        hand_inv=rig.pose.bones['hand.'+side].matrix.inverted()
        for j in range(5):
            key=f'finger{j}.'+side
            tip=rig.pose.bones[key+'.tip']
            # Relative to hand, excluding gross hand motion.
            result[key]=hand_inv@tip.tail
            mesh=bpy.data.objects['Mara | Articulation '+key+'.tip']
            assert any(m.type=='ARMATURE' and m.object==rig for m in mesh.modifiers)
            assert mesh.vertex_groups.get(key+'.tip') is not None
            # Measure actual evaluated mesh in hand coordinates, not just bone count.
            evaluated=mesh.evaluated_get(bpy.context.evaluated_depsgraph_get())
            verts=evaluated.data.vertices
            centroid=sum((rig.matrix_world.inverted()@evaluated.matrix_world@v.co for v in verts),Vector((0,0,0)))/len(verts)
            result[key+'.mesh']=hand_inv@centroid
    return result
a=pose(1);b=pose(24)
bone_delta=min((a[k]-b[k]).length for k in a if not k.endswith('.mesh'))
mesh_delta=min((a[k]-b[k]).length for k in a if k.endswith('.mesh'))
print('FINGERS','min_tip_motion_m',round(bone_delta,6),'min_deformed_mesh_motion_m',round(mesh_delta,6),flush=True)
assert bone_delta>.014,(bone_delta,mesh_delta)
assert mesh_delta>.014,(bone_delta,mesh_delta)
print('PASS V3.1 evaluated walk and fingers',flush=True)
