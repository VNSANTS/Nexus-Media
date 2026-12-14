"""Lia, rig em unidades do cenário. Matrizes atuam sobre vetores coluna."""
from math import sin, cos, pi
import numpy as np


def rx(a):
    c, s = cos(a), sin(a)
    return np.array(((1, 0, 0), (0, c, -s), (0, s, c)))


def ry(a):
    c, s = cos(a), sin(a)
    return np.array(((c, 0, s), (0, 1, 0), (-s, 0, c)))


def rz(a):
    c, s = cos(a), sin(a)
    return np.array(((c, -s, 0), (s, c, 0), (0, 0, 1)))


def draw(box, glow, t, x, y, z, yaw, run, lift):
    """run e lift são pesos contínuos de corrida e resposta com a luz."""
    phase = 2*pi*1.58*t
    breath = sin(3.6*t)
    bob = .009*breath + .075*run*sin(phase)**2
    base = np.array((x, y+bob, z))
    body = ry(yaw)
    ink, hair, lock = '#20182b', '#342336', '#59333b'
    skin, cheek, cream = '#f4ab74', '#e37857', '#fff1cb'
    coat, amber, hem = '#ffb622', '#cf6416', '#ffe27e'
    scarf, red = '#fb4939', '#aa253b'
    navy, boot = '#273049', '#492d34'

    def group(origin, matrix):
        def part(a,b,c, w,h,d, color, rot=None):
            box(*(origin + matrix @ (a,b,c)), w,h,d, color,
                matrix if rot is None else matrix @ rot)
        return part

    # Joelho dobra na recuperação do passo. A bota acompanha o tornozelo.
    for side in (-1,1):
        stride = side*sin(phase)*run
        hip = base + body @ (.164*side, .733, 0)
        thigh = body @ rx(-.86*stride-.18*run)
        group(hip, thigh)(0,-.16,0, .251,.36,.27, navy)
        knee = hip + thigh @ (0,-.303,0)
        shin = thigh @ rx(run*(.18+.86*max(0.,side*cos(phase))))
        foot = group(knee, shin)
        foot(0,-.139,0,.24,.31,.245, navy)
        foot(0,-.256,0,.28,.24,.29, boot)
        foot(0,-.165,0,.3,.068,.31, '#a35635')
        foot(0,-.324,.059,.288,.124,.411, boot)
        foot(0,-.397,.059,.298,.066,.42, ink)

    chest = body @ rx(.145*run) @ ry(.091*run*sin(phase))
    waist = base + body @ (0,.72,0)
    torso = group(waist, chest)
    torso(0,.342,0,.65,.72,.437, coat)
    torso(0,.034,0,.72,.229,.486, amber)
    torso(0,-.068,0,.734,.056,.495, hem)
    torso(0,.292,.228,.046,.37,.025, amber)
    torso(0,.14,0,.695,.091,.483, boot)
    torso(0,.14,.246,.122,.104,.035, hem)
    for side in (-1,1):
        torso(side*.201,.303,.231,.161,.092,.043, '#ee8b19')
    flutter = .13*breath + .65*run + .13*run*sin(phase*2)
    cape = group(waist+chest @ (0,.644,-.236),chest @ rx(.165+flutter))
    cape(0,-.37,0,.765,.771,.104,amber)
    cape(0,-.658,0,.871,.305,.124,coat)
    cape(0,-.791,0,.883,.065,.13,hem)
    torso(0,.685,0,.818,.156,.599, red)
    torso(0,.74,.022,.866,.133,.632, scarf)
    torso(-.295,.589,.243,.165,.235,.119,scarf,rz(-.202))
    tail = group(waist+chest @ (-.32,.732,-.296), chest @ ry(.31) @ rx(-.18+flutter*.38))
    tail(0,0,-.38,.175,.109,.792,scarf)
    tail(0,-.027,-.764,.19,.132,.072,cream)

    head_pos = waist + chest @ (0,1.17,0)
    head = body @ ry(.063*sin(2.1*t)+.14*lift) @ rx(.03*breath+.053*run*cos(phase*2)-.055*lift) @ rz(.043*sin(t*2.5)-.057*lift)
    face = group(head_pos,head)
    face(0,.008,0,.945,.841,.843,skin)
    face(0,.064,-.232,1.062,.863,.596,hair)
    face(0,.385,0,1.075,.248,.99,hair)
    face(-.126,.496,.011,.695,.072,.776,lock)
    face(-.257,.244,.428,.502,.172,.113,hair)
    face(.193,.267,.427,.42,.125,.123,lock)
    face(-.079,.178,.445,.168,.135,.092,hair)
    face(.409,.195,.419,.172,.254,.12,hair)
    face(-.473,.023,.342,.124,.555,.225,lock)
    face(-.484,.104,.465,.126,.058,.04,hem)
    face(-.483,.025,.465,.121,.033,.04,scarf)
    blink = min(1.,abs((t+.7)%3.37-1.685)*13)
    gaze = .035*lift+.016*sin(2*t)
    for side in (-1,1):
        face(side*.493,-.123,.121,.144,.193,.167,skin)
        face(side*.474,.047,.153,.14,.407,.241,hair)
        face(side*.268,-.135,.428,.163,.058,.027,cheek)
        eye = side*.214
        if blink > .23:
            face(eye,-.019,.435,.159,.183*blink,.036,cream)
            face(eye+gaze,-.018,.457,.105,.182*blink,.024,ink)
            face(eye+gaze,.012*blink-.072,.473,.087,.042*blink,.013,'#167a76')
            face(eye+gaze-.023,.036*blink,.477,.044,.044*blink,.018,'#ffffff')
        face(eye,.092*blink-.024,.468,.188,.029,.029,ink)
        face(eye,.129+.042*lift+.014*side*breath,.451,.189,.04,.035,hair,rz(-side*(.085+.17*lift)))
    face(0,-.225,.429,.131,.028+.041*lift,.025,'#83383c')
    # Trança segmentada, presa atrás da cabeça.
    braid = group(head_pos+head @ (.21,.122,-.517),head @ rx(.16+flutter*.74))
    for i in range(3):
        braid(.036*(-1)**i,-.188*i,-.092,.233,.239,.229,lock if i==1 else hair)
    braid(0,-.505,-.092,.197,.074,.207,scarf)

    for side in (-1,1):
        shoulder = waist + chest @ (.452*side+.07*lift*(side==1),.572,.012)
        swing = side*.88*run*sin(phase)
        if side == 1:
            swing = -.42-.35*run+.264*swing-1.44*lift
        upper = chest @ ry(.40 if side==1 else 0) @ rz(.085*side*(1-lift)) @ rx(swing)
        arm = group(shoulder,upper)
        arm(0,-.131,0,.245,.343,.289,coat)
        elbow = shoulder + upper @ (0,-.285,0)
        fore = upper @ rx(-.41-.32*run-.13*lift)
        hand = group(elbow,fore)
        hand(0,-.142,0,.239,.298,.26,coat)
        hand(0,-.237,0,.252,.078,.274,hem)
        hand(0,-.34,0,.203,.191,.208,skin)
        if side == 1:
            grip = elbow + fore @ (0,-.345,.056) + body @ (.054*lift,0,.103*lift)
            hanger = body @ rx(.162*run*cos(phase)+.04*breath)
            lamp = group(grip,hanger)
            lamp(0,-.119,0,.037,.262,.048,boot)
            lamp(0,-.217,0,.322,.065,.312,ink)
            lamp(0,-.167,0,.193,.051,.185,amber)
            lamp(0,-.37,0,.249,.271,.24,'#fffabe')
            lamp(0,-.517,0,.31,.064,.31,ink)
            for a in (-.13,.13):
                for b in (-.126,.126):
                    lamp(a,-.37,b,.027,.269,.027,boot)
            glow(*(grip+hanger @ (0,-.37,.04)),'#ffb534',.74+.12*lift+.032*sin(17*t))
