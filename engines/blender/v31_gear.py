"""Pareja de engranajes ilustrativa: perfiles planos con holgura comprobable."""
import math

LARGE_TEETH=18
SMALL_TEETH=9
LARGE_PITCH=.66
SMALL_PITCH=.33
CENTER_DISTANCE=LARGE_PITCH+SMALL_PITCH
ADDENDUM=.040
DEDENDUM=.055
# Diente pequeño apunta al hueco del grande en el instante inicial.
SMALL_OFFSET=math.pi/6

def outline(pitch,teeth,angle=0):
    """Contorno radial de dientes trapezoidales; no es un perfil de ingeniería."""
    return [((pitch+dr)*math.sin(angle+math.tau*(i+f)/teeth),
             (pitch+dr)*math.cos(angle+math.tau*(i+f)/teeth))
            for i in range(teeth)
            for f,dr in ((-.5,-DEDENDUM),(-.245,-DEDENDUM),(-.19,ADDENDUM),
                         (.19,ADDENDUM),(.245,-DEDENDUM))]

def pair(angle):
    first=outline(LARGE_PITCH,LARGE_TEETH,angle)
    second=[(x+CENTER_DISTANCE,z) for x,z in
            outline(SMALL_PITCH,SMALL_TEETH,SMALL_OFFSET-angle*LARGE_TEETH/SMALL_TEETH)]
    return first,second
