"""Pruebas de escena real: huesos, IK, deformación, gesto, giro, cámaras."""
import json
import sys
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'engines/blender'))
from v22_scenes import build

data=json.loads((root/'projects/v22_lighthouse/project.json').read_text())
for shot in data['shots']:
    scene=build(shot,24)
    rigs=[bpy.data.objects['Mara_RIG']]
    if shot['scene']=='lantern_room':rigs.append(bpy.data.objects['Elias_RIG'])
    for rig in rigs:
        assert len(rig.data.bones)==20, len(rig.data.bones)
        assert len([c for b in rig.pose.bones for c in b.constraints if c.type=='IK'])==4
        assert any(len(v.groups)>1 for v in bpy.data.objects[rig.name.split('_')[0]+' | manche L'].data.vertices)
        assert any(m.type=='ARMATURE' for m in bpy.data.objects[rig.name.split('_')[0]+' | manche L'].modifiers)
    scene.frame_set(1);start_cam=scene.camera.location.copy();start_rig=rigs[0].location.copy()
    eye=bpy.data.objects['Mara | Blanc L'];eye_open=eye.scale.z
    rotor=bpy.data.objects.get('Lente_Rotor')
    start_rot=rotor.rotation_euler.z if rotor else None
    scene.frame_set(13)
    assert eye.scale.z<eye_open*.55, (shot['id'],eye.scale.z,eye_open)
    for rig in rigs:
        prefix=rig.name.split('_')[0]
        for side in ('L','R'):
            for bone,target in [('shin.','FOOT_'),('forearm.','HAND_')]:
                tail=rig.matrix_world@rig.pose.bones[bone+side].tail
                pos=bpy.data.objects[prefix+'_'+target+side].matrix_world.translation
                error=(tail-pos).length
                assert error<.11,(shot['id'],prefix,bone,side,error)
    scene.frame_set(24)
    assert (scene.camera.location-start_cam).length>.20
    if shot['action']=='walk':assert (rigs[0].location-start_rig).length>.50
    if rotor:assert abs(rotor.rotation_euler.z-start_rot)>1.5
    assert len(scene.objects)>140, (shot['id'],len(scene.objects))
    print('PASS',shot['id'],shot['scene'],shot['camera'],len(scene.objects),'objects',len(rigs),'rigs',flush=True)
