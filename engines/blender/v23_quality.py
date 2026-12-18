"""Configuración cinematográfica V2.3; importable fuera de Blender."""
import math

PROFILES={'preview':(24,.07,1.5),'review':(96,.025,1.25),'final':(192,.012,1.25)}
LOOKS={'natural':('None',0),'cinematic':('AgX - Medium High Contrast',.15),
       'soft':('AgX - Medium Low Contrast',.15),'night':('AgX - Medium High Contrast',-.6)}

def number(value, low, high, label):
    if type(value) not in (int,float) or not math.isfinite(value) or not low<=value<=high:
        raise ValueError(f'{label}: esperado {low}–{high}')

def validate(shot):
    if shot.get('look','cinematic') not in LOOKS: raise ValueError('look inválido')
    for key,low,high in [('lens_mm',25,100),('fstop',2.8,16),('exposure',-2,2),('samples',8,256)]:
        if key in shot: number(shot[key],low,high,key)
    if 'samples' in shot and type(shot['samples']) is not int: raise ValueError('samples entero')
    if 'seed' in shot and not 0<=shot['seed']<=2147483647: raise ValueError('seed V2.3 inválida')

def configure(scene,shot,quality):
    """Ajustes nativos; sin reescalado, sin enfoque artificial."""
    samples,threshold,filter_width=PROFILES[quality]
    samples=shot.get('samples',samples)
    scene.cycles.samples=samples
    scene.cycles.adaptive_threshold=threshold
    scene.cycles.filter_width=filter_width
    scene.cycles.seed=shot['seed']
    scene.cycles.max_bounces=8
    scene.cycles.diffuse_bounces=3
    scene.cycles.glossy_bounces=4
    scene.cycles.transmission_bounces=6
    scene.cycles.sample_clamp_indirect=4
    look,exposure=LOOKS[shot.get('look','cinematic')]
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look=look
    scene.view_settings.exposure=shot.get('exposure',exposure)
    cam=scene.camera.data
    if 'lens_mm' in shot:cam.lens=shot['lens_mm']
    cam.dof.use_dof=shot.get('dof',False)
    cam.dof.aperture_fstop=shot.get('fstop',8)
    return samples,threshold
