"""Acciones por tiempo físico, apoyo de pie y expresión; sin dependencias."""
import math

ACTIONS={'idle','walk','nod','explain','inspect','work','react','listen'}
# Los interiores no tienen rutas de marcha verificadas. Los exteriores no
# ofrecen una mesa de trabajo. No se promete manipulación/contacto con objetos.
SCENE_ACTIONS={
    'lighthouse':ACTIONS-{'work'},
    'watermill':ACTIONS-{'work'},
    'lantern_room':ACTIONS-{'walk'},
    'mill_room':ACTIONS-{'walk'},
}
WALK_SPEED=.49
PERIOD=.84
STANCE=.64

def smooth(x):
    x=max(0,min(1,x));return x*x*(3-2*x)

def envelope(t,duration):
    return smooth(t/.32)*smooth((duration-t)/.30)

def step(t,side):
    """Pie relativo a la raíz: compensa su velocidad durante la fase de apoyo."""
    u=(t/PERIOD+(0 if side=='L' else .5))%1
    span=WALK_SPEED*PERIOD*STANCE
    if u<STANCE:return -span/2+span*u/STANCE,0.0
    a=(u-STANCE)/(1-STANCE)
    return span/2-span*smooth(a),.115*math.sin(math.pi*a)

def blink_at(t,offset=0):
    phase=(t+offset)%3.4
    return 1-.94*max(0,1-abs(phase-.72)/.095)

def wrist(action,side,rest,t,duration):
    sign=-1 if side=='L' else 1
    g=envelope(t,duration);p=math.tau*t
    if action=='walk':return (rest[0],rest[1]+.12*math.cos(p/PERIOD+(0 if side=='L' else math.pi)),rest[2]+.03)
    targets={'explain':(.52,-.22,1.36),'inspect':(.28,-.38,1.30),
             'work':(.30,-.32,1.16+.08*math.sin(p*1.2)),'react':(.34,-.23,1.46),
             'nod':(.31,-.12,1.05),'listen':(.23,-.15,1.03)}
    if action not in targets:return rest
    x,y,z=targets[action]
    if action=='explain' and side=='L':x,y,z=.24,-.21,1.14
    return tuple(a+(b-a)*g for a,b in zip(rest,(sign*x,y,z)))
