"""Prueba real de Blender, ejecutar con --python-exit-code 1 --python tests/blender_v2_smoke.py."""
import sys
import json
from pathlib import Path
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"engines/blender"))
from v2_scenes import build

data=json.loads((root/"projects/v2_optics/project.json").read_text())
for shot in data["shots"]:
    scene=build(shot,9)
    rig=bpy.data.objects["Atlas_RIG"]
    assert rig.type=="ARMATURE" and len(rig.data.bones)==12
    assert len([c for b in rig.pose.bones for c in b.constraints if c.type=="IK"])==2
    assert any(len(v.groups)>1 for v in bpy.data.objects["Manga L"].data.vertices)
    assert any(m.type=="ARMATURE" for m in bpy.data.objects["Manga L"].modifiers)
    scene.frame_set(1);start=scene.camera.location.copy()
    scene.frame_set(5)
    for side in ("L","R"):
        target=bpy.data.objects["Atlas_IK_"+side]
        tail=rig.matrix_world @ rig.pose.bones["shin."+side].tail
        error=(tail-target.matrix_world.translation).length
        assert error < .08,(side,error)
    scene.frame_set(9);assert (scene.camera.location-start).length>.2
    print("PASS",shot["id"],shot["scene"],shot["camera"])
