"""Comprueba el perfil real importado por Blender, sin depender de bpy."""
import math,unittest
from engines.blender.v31_gear import pair,LARGE_TEETH

def orientation(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])

def intersects(a,b,c,d):
    for axis in (0,1):
        if max(a[axis],b[axis])<min(c[axis],d[axis]) or max(c[axis],d[axis])<min(a[axis],b[axis]):return False
    return orientation(a,b,c)*orientation(a,b,d)<=0 and orientation(c,d,a)*orientation(c,d,b)<=0

class GearTests(unittest.TestCase):
    def test_no_tooth_crossing_over_sampled_period(self):
        # El patrón vuelve a repetirse tras un paso angular del engranaje grande.
        for step in range(181):
            a,b=pair(math.tau/LARGE_TEETH*step/180)
            self.assertFalse(any(intersects(p,q,r,s)
                for p,q in zip(a,a[1:]+a[:1]) for r,s in zip(b,b[1:]+b[:1])),step)
