"""Pruebas reales de las escenas, actuación, mecanismos y óptica V3."""
import json,sys
from pathlib import Path
import bpy
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root/'engines/blender'))
from v25_scenes import build
from v23_quality import configure
d=json.loads((root/'projects/v3_watermill/project.json').read_text())
for shot in d['shots']:
    scene=build(shot,24,12)
    scene.render.engine='CYCLES';configure(scene,shot,'review')
    rig=bpy.data.objects['Mara_RIG']
    assert len(rig.data.bones)==40, len(rig.data.bones)
    assert len([c for b in rig.pose.bones for c in b.constraints if c.type=='IK'])==4
    scene.frame_set(1);start=scene.camera.location.copy()
    mechanism=bpy.data.objects.get('Rueda hidráulica') or bpy.data.objects['Engranaje motriz']
    rot=mechanism.rotation_euler.y
    scene.frame_set(12)
    for side in ('L','R'):
        for bone,target in [('shin.','FOOT_'),('forearm.','HAND_')]:
            error=(rig.matrix_world@rig.pose.bones[bone+side].tail-bpy.data.objects['Mara_'+target+side].matrix_world.translation).length
            assert error<.14,(shot['id'],bone,side,error)
    scene.frame_set(24)
    assert (scene.camera.location-start).length>.15
    assert abs(mechanism.rotation_euler.y-rot)>1
    assert len(scene.objects)>200
    assert scene.cycles.samples==96 and not scene.camera.data.dof.use_dof
    print('PASS',shot['id'],len(scene.objects),'objects',len(rig.data.bones),'bones',flush=True)
