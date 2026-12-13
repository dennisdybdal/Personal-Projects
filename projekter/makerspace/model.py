from pathlib import Path
import bpy, math, sys
from mathutils import Vector

import pathlib
OUT = str(pathlib.Path(__file__).resolve().parent)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.unit_settings.system = 'METRIC'

def mat(name, rgb, rough=0.6, glass=False, alpha=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if glass:
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["Roughness"].default_value = 0.02
        b.inputs["IOR"].default_value = 1.45
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    return m

def srgb(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(((x+0.055)/1.055)**2.4 if x > 0.04045 else x/12.92 for x in c)

M = {
 'white': mat('Hvid væg', srgb('#F2F0EB')),
 'sage': mat('Varm grågrøn væg', srgb('#B7B49A')),
 'coral': mat('Coral væg (Silvanol 5 Cappuccino Bombe PPG1061-5)', srgb('#B4897D')),
 'coral_dark': mat('Brun highlight kontraststreg', srgb('#71493E')),
 'beige': mat('Silvanol 5 Early Evening PPG1006-3 (væg)', srgb('#CAC7BF')),
 'brandon': mat('Brun highlight (Kallax, bukke, kanter)', srgb('#71493E'), 0.45),
 'socket': mat('Stikkontakt', srgb('#F4F4F2'), 0.3),
 'handle': mat('Gråt greb', srgb('#8C9096'), 0.35),
 'glass': mat('Glas', (0.9, 0.95, 1.0), glass=True),
 'frame': mat('Karm', srgb('#FAFAFA'), 0.4),
 'door': mat('Dør', srgb('#FFFFFF'), 0.4),
 'wood': mat('Bordplade birk', srgb('#D8C3A0'), 0.5),
 'pine': mat('Fyr', srgb('#E3CFA8'), 0.6),
 'shelfw': mat('Hvid hylde', srgb('#F7F7F5'), 0.5),
 'peg': mat('Hulplade', srgb('#EDEDED'), 0.5),
 'box': mat('Klar kasse', (0.85, 0.9, 0.95), glass=True),
 'green': mat('Plante', srgb('#4E7A3A'), 0.7),
 'pot': mat('Terrakotta', srgb('#C46A3E'), 0.7),
 'yellow': mat('Gul vogn', srgb('#E3C35A'), 0.5),
 'grey': mat('Maskine', srgb('#7A7F86'), 0.4),
 'black': mat('Sort', srgb('#2A2A2A'), 0.5),
 'clay': mat('Ler', srgb('#B98B6A'), 0.8),
}

def add_bump(m, scale=60.0, strength=0.15):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    n = nt.nodes.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 8
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength
    nt.links.new(n.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])

def floor_mat():
    # Lyst, gråligt egetræ: planker 20 cm brede, 1-1,6 m lange, med årer og knaster (tex/gulv-eg.png = 2,4 x 2,4 m)
    m = bpy.data.materials.new("Gulv lys grålig eg"); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.5
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1/2.4, 1/2.4, 1.0)
    im = nt.nodes.new("ShaderNodeTexImage")
    im.image = bpy.data.images.load(str(Path(__file__).resolve().parent / 'tex' / 'gulv-eg.png'))
    L(tc.outputs["Object"], mp.inputs["Vector"]); L(mp.outputs["Vector"], im.inputs["Vector"])
    L(im.outputs["Color"], b.inputs["Base Color"])
    return m

def box(name, x0, x1, y0, y1, z0, z1, m):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object; o.name = name
    o.location = ((x0+x1)/2, (y0+y1)/2, (z0+z1)/2)
    o.scale = (abs(x1-x0), abs(y1-y0), abs(z1-z0))
    bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(m)
    return o

M['floor'] = floor_mat()
add_bump(M['white']); add_bump(M['sage']); add_bump(M['coral']); add_bump(M['beige'])

H = 2.435; T = 0.1   # loft 243,5 (karm-overkant 214 + 29,5)
TOP = 2.14          # overkant af glasparti og nyt vindue
# Gulv
box('Gulv', -0.4, 4.2, -0.2, 4.25, -0.02, 0, M['floor'])
# Okkervæg (ydervæg) med nyt skovvindue 70 cm fra sengevæg-hjørnet.
# Karmen sidder ca. 15 cm inde i væggen, så der er en lysning på 15 cm.
TW = 0.35           # vægtykkelse ved skovvinduet (antaget)
# Farver (12. december): coral på hele sengevæggen og 170 cm ind på okkervæggen (til skovvinduets fjerne kant),
# en 4 cm mørk terracotta-streg som overgang, derefter Hazy Skies resten af okkervæggen.
STRIPE = 0.04
# To varianter (BO_FARVE=nische eller trekant):
#  nische:  coral 70 cm ind på okkervæggen (til skovvinduets nære kant) + 70 cm bånd på loftet langs langbordet
#  trekant: coral 170 cm ind (til vinduets fjerne kant) + trekant på loftet fra den kant til hjørnet ved døren
import os
VARIANT = os.environ.get('BO_FARVE', 'nische')
if VARIANT == 'trekant':
    box('Okkervæg A beige', -TW, 0, -0.07, 2.41 - STRIPE, 0, H, M['beige'])
    box('Okkervæg kontraststreg', -TW, 0, 2.41 - STRIPE, 2.41, 0, H, M['coral_dark'])
    box('Okkervæg B coral', -TW, 0, 3.41, 4.11, 0, H, M['coral'])
    box('Over skovvindue coral', -TW, 0, 2.41, 3.41, TOP, H, M['coral'])
else:
    box('Okkervæg A beige', -TW, 0, -0.07, 2.41, 0, H, M['beige'])
    box('Over skovvindue beige', -TW, 0, 2.41, 3.41, TOP, H, M['beige'])
    box('Okkervæg kontraststreg', -TW, 0, 3.41, 3.41 + STRIPE, 0, H, M['coral_dark'])
    box('Okkervæg B coral', -TW, 0, 3.41 + STRIPE, 4.11, 0, H, M['coral'])

def loftfelt(name, pts, m):
    me = bpy.data.meshes.new(name)
    n = len(pts)
    verts = [(x, y, H - 0.012) for x, y in pts] + [(x, y, H - 0.002) for x, y in pts]
    faces = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    me.from_pydata(verts, [], faces); me.validate(); me.update()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(m)
    return o
def lysloft(m, col, strength):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength
M['loft'] = mat('Loft hvid', srgb('#F1EEE8')); lysloft(M['loft'], srgb('#F1EEE8'), 0.55)
M['coral_loft'] = mat('Loft coral', srgb('#B4897D')); lysloft(M['coral_loft'], srgb('#B4897D'), 0.45)
loftfelt('Loft hvid', [(-0.4, -0.2), (-0.4, 4.25), (4.2, 4.25), (4.2, -0.2)], M['loft']).location.z = 0.012
if VARIANT == 'trekant':
    loftfelt('Loft coral trekant', [(0, 2.41), (0, 4.11), (3.35, 4.11)], M['coral_loft'])
else:
    loftfelt('Loft coral bånd', [(0, 3.41), (0, 4.11), (3.35, 4.11), (3.35, 3.41)], M['coral_loft'])
box('Skovvindue glas', -0.21, -0.19, 2.45, 3.37, 0.04, TOP - 0.04, M['glass'])
M['dark'] = mat('Mørk vinduesramme', srgb('#2B2D2F'), 0.4)
for n, (a, b_, c, d) in {'karm v': (2.41, 2.47, 0, TOP), 'karm h': (3.35, 3.41, 0, TOP), 'karm top': (2.41, 3.41, TOP - 0.06, TOP), 'karm bund': (2.41, 3.41, 0, 0.06), 'tværpost': (2.41, 3.41, 1.0, 1.06)}.items():
    inset = 0.005 if n in ('karm top', 'karm bund', 'tværpost') else 0.0
    box('Skovvindue ' + n, -0.23 + inset, -0.15 - inset, a, b_, c, d, M['dark'])
box('Lysning gulv', -0.15, 0, 2.41, 3.41, -0.02, 0.0, M['white'])
# Skab med skydedøre (7 cm bag glaslinjen)
box('Skabslåger', 0, 1.85, -0.09, -0.07, 0, H, M['door'])
box('Skab bagvæg', -0.1, 1.85, -0.7, -0.6, 0, H, M['white'])
# Pille 40 cm, 22 cm frem på glassiden / 29 cm på skabssiden
box('Pille', 1.85, 2.25, -0.2, 0.22, 0, H, M['white'])
# Glasparti: altandør 101 + fast felt 62, overvindue
box('Glasparti', 2.25, 3.88, -0.02, 0.0, 0, TOP, M['glass'])
for n, x in {'karm 1': 2.25, 'karm 2': 3.24, 'karm 3': 3.83}.items():
    box('Glas ' + n, x, x + 0.05, -0.07, 0.02, 0, TOP, M['frame'])
box('Glas overkarm', 2.25, 3.88, -0.065, 0.015, TOP - 0.05, TOP, M['frame'])
box('Glas tværpost overlys', 2.25, 3.88, -0.065, 0.015, TOP - 0.61, TOP - 0.56, M['frame'])
box('Glas bundkarm', 2.25, 3.88, -0.065, 0.015, 0, 0.03, M['frame'])
box('Væg over glasparti', 2.25, 3.88, -0.1, 0.0, TOP, H, M['white'])
box('Altandør greb', 3.17, 3.2, 0.02, 0.06, 0.95, 1.12, M['handle'])
# Hjørnekant 18 x 22
box('Hjørnekant', 3.88, 4.16, -0.2, 0.22, 0, H, M['white'])
# Kommodevæg 254 cm
box('Kommodevæg', 4.06, 4.16, 0.22, 2.76, 0, H, M['white'])
# Skrå dør 45 grader
bpy.ops.mesh.primitive_cube_add(size=1)
d = bpy.context.active_object; d.name = 'Dørvæg skrå'
L = math.hypot(0.71, 0.71)
d.scale = (L, 0.1, H); d.location = (3.705 + 0.035, 3.115 + 0.035, H/2)
d.rotation_euler = (0, 0, math.radians(-45 + 90 + 90))
bpy.ops.object.transform_apply(scale=True)
d.data.materials.append(M['white'])
bpy.ops.mesh.primitive_cube_add(size=1)
dd = bpy.context.active_object; dd.name = 'Dør'
dd.scale = (0.9, 0.02, 2.05); dd.location = (3.705 - 0.02, 3.115 - 0.02, 1.025)
dd.rotation_euler = d.rotation_euler
bpy.ops.object.transform_apply(scale=True)
dd.data.materials.append(M['door'])
# Indhak 64 cm og sengevæg
box('Indhak ved dør coral', 3.35, 3.45, 3.47, 4.21, 0, H, M['coral'])  # samme coral som langbordsvæggen
box('Sengevæg coral', -T, 3.45, 4.11, 4.21, 0, H, M['coral'])

# Stikkontakter (målt 12/12)
for n, x in {'seng 1': 0.47, 'seng 2': 3.35 - 0.22}.items():
    box('Stikkontakt ' + n, x - 0.04, x + 0.04, 4.1, 4.11, 0.26, 0.34, M['socket'])
box('Stikkontakt okkervæg', 0, 0.01, -0.07 + 1.50 - 0.04, -0.07 + 1.50 + 0.04, 0.26, 0.34, M['socket'])
# Planter der vil have meget lys: IKEA SATSUMAS plantestativ (bambus/hvid, 78 cm, 3 plateauer à 19 cm) foran det faste glasparti
for xx in (3.40, 3.76):
    for yy in (0.08, 0.28):
        box('SATSUMAS ben', xx - 0.012, xx + 0.012, yy - 0.012, yy + 0.012, 0, 0.78, M.setdefault('bambusben', mat('Bambus ben', srgb('#C9A46A'), 0.5)))
for i, (px, pz) in enumerate(((3.48, 0.30), (3.68, 0.54), (3.50, 0.78))):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.095, depth=0.015, location=(px, 0.18, pz))
    bpy.context.active_object.data.materials.append(M['white'])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.12, location=(px, 0.18, pz + 0.07))
    bpy.context.active_object.data.materials.append(M['pot'])
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.11, subdivisions=2, location=(px, 0.18, pz + 0.22))
    bpy.context.active_object.data.materials.append(M['green'])
M['white_shelf'] = mat('Hvid hylde (MOSSLANDA/BERGSHULT)', srgb('#F5F5F2'), 0.4)
M['jar'] = mat('Glas', (0.9, 0.95, 1.0), glass=True)
def mosslanda_x(name, x0, length, z, wall_y=4.11):
    # langs sengevæggen (y = wall_y), dybde mod rummet
    box(name, x0, x0 + length, wall_y - 0.12, wall_y, z, z + 0.02, M['white_shelf'])
    box(name + ' kant', x0, x0 + length, wall_y - 0.12, wall_y - 0.11, z + 0.02, z + 0.04, M['white_shelf'])
    for k in range(int(length / 0.18)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.1, location=(x0 + 0.1 + k * 0.18, wall_y - 0.06, z + 0.07))
        bpy.context.active_object.data.materials.append(M['jar'])
def mosslanda_y(name, y0, length, z):
    # langs okkervæggen (x = 0)
    box(name, 0, 0.12, y0, y0 + length, z, z + 0.02, M['white_shelf'])
    box(name + ' kant', 0.11, 0.12, y0, y0 + length, z + 0.02, z + 0.04, M['white_shelf'])
    for k in range(int(length / 0.18)):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.1, location=(0.06, y0 + 0.1 + k * 0.18, z + 0.07))
        bpy.context.active_object.data.materials.append(M['jar'])
# 1 Langbord 60 cm dybt langs sengevæggen med hulplader over (fra kl. 14:56)
# Væghængt langbord fra okkervæggen til indhakket ved døren (ca. 335 cm), 61 cm dybt,
# dobbelt krydsfiner 2 x 18 mm, lægter i tre vægge (beton), to justerbare ben på forkanten (ved 1/3 og 2/3).
LB_Y0, LB_TOP = 4.11 - 0.61, 0.75
box('1 Langbord plade (2 x 18 mm)', 0.0, 3.35, LB_Y0, 4.11, LB_TOP - 0.036, LB_TOP, M['pine'])
box('1 Langbord forkant brun', 0.0, 3.35, LB_Y0 - 0.003, LB_Y0, LB_TOP - 0.036, LB_TOP, M['brandon'])
box('1 Lægte sengevæg', 0.0, 3.35, 4.065, 4.11, LB_TOP - 0.036 - 0.045, LB_TOP - 0.036, M['wood'])
box('1 Lægte okkervæg', 0.0, 0.045, LB_Y0, 4.065, LB_TOP - 0.036 - 0.045, LB_TOP - 0.036, M['wood'])
box('1 Lægte indhak', 3.305, 3.35, LB_Y0, 4.065, LB_TOP - 0.036 - 0.045, LB_TOP - 0.036, M['wood'])
for i, lx in enumerate((1.10, 2.22)):
    box(f'1 Justerbart ben {i+1} (fx OLOV)', lx, lx + 0.04, LB_Y0 + 0.04, LB_Y0 + 0.08, 0, LB_TOP - 0.036, M['shelfw'])
for i, (a, b_) in enumerate([(0.95, 1.51), (1.56, 2.12), (2.17, 2.73)]):
    box(f'1 Hulplade {i+1}', a, b_, 4.095, 4.11, 1.0, 1.56, M['peg'])
    # mest små SKÅDIS-hylder (aflægning af blyanter og små ting), lidt kroge/bægre
    for k, (ox, z) in enumerate([(0.03, 1.10), (0.17, 1.34), (0.03, 1.48)]):
        box(f'1 SKÅDIS hylde {i}-{k}', a + ox, a + ox + 0.36, 4.0, 4.095, z, z + 0.012, M['shelfw'])
        box(f'1 SKÅDIS hyldekant {i}-{k}', a + ox, a + ox + 0.36, 4.0, 4.006, z, z + 0.03, M['shelfw'])
    box(f'1 Blyantsbæger {i}', b_ - 0.12, b_ - 0.05, 4.02, 4.09, 1.20, 1.29, M['wood'])
mosslanda_x('1 MOSSLANDA 115', 0.95, 1.15, 1.7)
mosslanda_x('1 MOSSLANDA 55', 2.18, 0.55, 1.7)
# 2 To skyggeplanter ved skovvinduet - gulvet holdes frit
for i, (px, py, sz) in enumerate([(-0.08, 2.56, 0.2), (-0.08, 3.26, 0.22)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=sz * 0.45, depth=sz * 0.8, location=(px, py, sz * 0.4))
    bpy.context.active_object.data.materials.append(M['pot'])
    bpy.ops.mesh.primitive_ico_sphere_add(radius=sz * 0.9, subdivisions=2, location=(px, py, sz * 0.8 + sz * 0.8))
    bpy.context.active_object.data.materials.append(M['green'])
# 3 Midterbord: den gamle Kallax 3x3 (114 x 114 x 35) savet over, to halvdele ryg mod ryg (114 x 70),
#   bundplade 18 mm (5 cm inde), eksisterende hjul 8 cm, samleplade + bordplade i krydsfiner 134 x 90. Overflade ca. 72 cm.
CX, CY = 2.15, 1.70
WH, BP, KH, SP, TP = 0.08, 0.018, 0.57, 0.018, 0.02
z0 = WH + BP
for sx in (-1, 1):
    for sy in (-1, 1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=0.05, location=(CX + sx * 0.27, CY + sy * 0.47, 0.035))
        bpy.context.active_object.data.materials.append(M['black'])
        box('3 Hjulbeslag', CX + sx * 0.27 - 0.03, CX + sx * 0.27 + 0.03, CY + sy * 0.47 - 0.03, CY + sy * 0.47 + 0.03, 0.06, WH, M['grey'])
box('3 Bundplade', CX - 0.30, CX + 0.30, CY - 0.52, CY + 0.52, WH, z0, M['pine'])
box('3 Kallax-halvdele', CX - 0.35, CX + 0.35, CY - 0.57, CY + 0.57, z0, z0 + KH, M['brandon'])
for side in (-1, 1):
    xf = CX + side * 0.35
    for k in range(3):
        yc = CY - 0.38 + k * 0.38
        box('3 Rum', xf - side * 0.001 - 0.004, xf - side * 0.001 + 0.004, yc - 0.165, yc + 0.165, z0 + 0.04, z0 + 0.37, M['box'])
        box('3 Lavt rum', xf - side * 0.001 - 0.004, xf - side * 0.001 + 0.004, yc - 0.165, yc + 0.165, z0 + 0.41, z0 + 0.54, M['box'])
box('3 Samleplade', CX - 0.35, CX + 0.35, CY - 0.57, CY + 0.57, z0 + KH, z0 + KH + SP, M['pine'])
box('3 Bordplade krydsfiner', CX - 0.45, CX + 0.45, CY - 0.67, CY + 0.67, z0 + KH + SP, z0 + KH + SP + TP, M['pine'])
# Kanter i brun highlight (13. december)
_zt0, _zt1 = z0 + KH + SP, z0 + KH + SP + TP
box('3 Kant brun forside', CX - 0.453, CX + 0.453, CY - 0.673, CY - 0.67, _zt0, _zt1, M['brandon'])
box('3 Kant brun bagside', CX - 0.453, CX + 0.453, CY + 0.67, CY + 0.673, _zt0, _zt1, M['brandon'])
box('3 Kant brun ende 1', CX - 0.453, CX - 0.45, CY - 0.67, CY + 0.67, _zt0, _zt1, M['brandon'])
box('3 Kant brun ende 2', CX + 0.45, CX + 0.453, CY - 0.67, CY + 0.67, _zt0, _zt1, M['brandon'])
# (SKÅDIS på bordets ender droppet 12. december - enderne males Brandon Beige som resten)
# Gulvtæppe fra IKEA, 220 x 160, meget bleg lyserød (tæt på Peach Cooler 022), under midterbordet
box('3 Gulvtæppe bleg lyserød', CX - 0.80, CX + 0.80, CY - 1.10, CY + 1.10, 0.0, 0.012, mat('Tæppe bleg lyserød', srgb('#F0DCCD'), 0.95))
box('3 Ler', CX - 0.15, CX + 0.15, CY - 0.12, CY + 0.12, z0 + KH + SP + TP, z0 + KH + SP + TP + 0.1, M['clay'])
# 2 x SINNERLIG pendel over midterbordet (flyttes fra nuværende kroge), bund ca. 65 cm over bordet
M['bamboo'] = mat('Bambus', srgb('#D9A066'), 0.6)
bpy.ops.mesh.primitive_cylinder_add(radius=0.05, depth=0.05, location=(2.0, 2.05, H - 0.025))
bpy.context.active_object.data.materials.append(M['black'])
for py in (1.35, 2.05):
    bottom = 0.75 + 0.65
    bpy.ops.mesh.primitive_cylinder_add(radius=0.2, depth=0.22, location=(CX, py, bottom + 0.15))
    bpy.context.active_object.data.materials.append(M['bamboo'])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.12, location=(CX, py, bottom + 0.06))
    bpy.context.active_object.data.materials.append(M['bamboo'])
    bpy.ops.mesh.primitive_cylinder_add(radius=0.14, depth=0.08, location=(CX, py, bottom + 0.3))
    bpy.context.active_object.data.materials.append(M['bamboo'])
    box('Lampeledning', CX - 0.004, CX + 0.004, py - 0.004, py + 0.004, bottom + 0.34, H, M['black'])
    bpy.ops.object.light_add(type='POINT', location=(CX, py, bottom + 0.15))
    bpy.context.active_object.data.energy = 25; bpy.context.active_object.data.color = (1.0, 0.8, 0.55)
# Kontorstol (2 stk.)
def office_chair(name, x, y, facing):
    import math as _m
    box(name + ' sæde', x - 0.24, x + 0.24, y - 0.24, y + 0.24, 0.45, 0.52, M['black'])
    bx, by = x - _m.cos(facing) * 0.24, y - _m.sin(facing) * 0.24
    dx, dy = abs(_m.sin(facing)) * 0.22 + 0.02, abs(_m.cos(facing)) * 0.22 + 0.02
    box(name + ' ryg', bx - dx, bx + dx, by - dy, by + dy, 0.55, 1.0, M['black'])
    box(name + ' stamme', x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0.1, 0.45, M['grey'])
    box(name + ' fod', x - 0.3, x + 0.3, y - 0.3, y + 0.3, 0.05, 0.08, M['grey'])
office_chair('Kontorstol 1', 1.25, 3.15, math.pi / 2)  # ved langbordet
office_chair('Kontorstol 2', 0.95, 1.33, math.pi)  # ved sybordet
# 4 3D-printer + AMS lite på langbordet i hjørnet ved okkervæggen (pladen hviler på to vægge her)
box('4 3D-printer (A1)', 0.05, 0.47, 3.62, 4.06, LB_TOP, LB_TOP + 0.42, M['grey'])
box('4 AMS lite', 0.52, 0.8, 3.75, 4.05, LB_TOP, LB_TOP + 0.3, M['grey'])
# 5 Syplads på okkervæggen: bord 120 x 60 ved stikkontakten (150 fra skabet) + hyldesystem på væggen
# Sybord: genbrugt skrivebord i massiv eg 186 x 62,5 på skrå metalbukke (omvendt V), sprøjtemales
SY0, SY1 = 0.40, 2.26
box('5 Sybord eg 186 x 62,5', 0.0, 0.625, SY0, SY1, 0.70, 0.73, M['wood'])
def rod(name, p0, p1, r, m):
    # firkantet metalrør mellem to punkter
    a, b = Vector(p0), Vector(p1); d = b - a
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.active_object; o.name = name
    o.scale = (r * 2, r * 2, d.length)
    o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    o.location = (a + b) / 2
    bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
    o.data.materials.append(m)
    return o
# Bukke som på foto 12. december: A-form set forfra (skrå ben ud mod enderne), tværstang lavt, mørkegrå
for i, yy in enumerate((SY0 + 0.22, SY1 - 0.22)):
    for xx in (0.07, 0.555):
        rod('5 Bukkeben', (xx, yy - 0.05, 0.70), (xx, yy - 0.22, 0.0), 0.013, M['brandon'])
        rod('5 Bukkeben', (xx, yy + 0.05, 0.70), (xx, yy + 0.22, 0.0), 0.013, M['brandon'])
        rod('5 Bukke tværstang', (xx, yy - 0.18, 0.15), (xx, yy + 0.18, 0.15), 0.01, M['brandon'])
    box('5 Bukketop', 0.055, 0.57, yy - 0.06, yy + 0.06, 0.685, 0.70, M['brandon'])
box('5 Symaskine', 0.15, 0.4, 1.1, 1.55, 0.73, 1.03, M['door'])
# Over sybordet: BERGSHULT 120 cm (hvid, dybde antaget 20 cm) øverst + 2 x MOSSLANDA 115 cm
box('5 BERGSHULT 120', 0, 0.2, 1.0, 2.2, 1.85, 1.87, M['white_shelf'])
for yy in (1.15, 2.03):
    box('5 BERGSHULT konsol', 0, 0.16, yy, yy + 0.02, 1.72, 1.85, M['pine'])
for k in range(4):
    box(f'5 Kasse {k}', 0.03, 0.18, 1.06 + k * 0.28, 1.3 + k * 0.28, 1.87, 2.02, M['box'])
mosslanda_y('5 MOSSLANDA 115 nederst', 1.02, 1.15, 1.2)
mosslanda_y('5 MOSSLANDA 115 øverst', 1.02, 1.15, 1.48)
# 6 Reoler langs kommodevæggen (målt): høj 70x35x153, lav 70x35x85, RÅSKOG ca. 35x45x78.
#   Tæt mod glasset, høj reol længst fra døren. Ben - der bores ikke i gulvet.
def shelf(name, y0, height, levels):
    x0, x1 = 4.06 - 0.35, 4.06
    # EKENABBEN: åben ramme af tynde stolper (3 x 3 cm) i hjørnerne, hvide hylder imellem - ingen sider eller bagplade
    for xx in (x0, x1 - 0.03):
        for yy in (y0, y0 + 0.67):
            box(name + ' stolpe', xx, xx + 0.03, yy, yy + 0.03, 0, height, M['pine'])
    for k in range(levels):
        z = 0.08 + k * (height - 0.12) / (levels - 1)
        box(name + f' hylde {k}', x0, x1, y0 + 0.03, y0 + 0.67, z, z + 0.02, M['shelfw'])
        if z < height - 0.2:
            box(name + f' kasse {k}', x0 + 0.04, x1 - 0.04, y0 + 0.07, y0 + 0.63, z + 0.02, z + 0.24, M['box'])
shelf('6 Høj reol', 0.32, 1.53, 5)
shelf('6 Lav reol', 1.06, 0.85, 3)
box('6 Hulplade over lav reol', 4.045, 4.06, 1.08, 1.74, 1.0, 1.56, M['peg'])
for k in range(3):
    box(f'6 Kurv {k}', 3.96, 4.045, 1.16 + k * 0.17, 1.28 + k * 0.17, 1.15 + (k % 2) * 0.2, 1.25 + (k % 2) * 0.2, M['wood'])
shelf('6 Høj reol 2', 1.80, 1.53, 5)
# RÅSKOG rullevogn ved sybordet (mellem skabshjørnet og sybordet)
for z in (0.15, 0.42, 0.68):
    box(f'6 RÅSKOG {z}', 0.025, 0.375, 0.005, 0.355, z, z + 0.1, M['yellow'])
for i, (px, py) in enumerate([(0.02, 0.0), (0.36, 0.0), (0.02, 0.34), (0.36, 0.34)]):
    box(f'6 RÅSKOG stolpe {i}', px, px + 0.02, py, py + 0.02, 0.05, 0.78, M['yellow'])
    box(f'6 RÅSKOG hjul {i}', px - 0.01, px + 0.03, py - 0.01, py + 0.03, 0.0, 0.05, M['black'])

# Spejlvend modellen, så den matcher rummet (okkervæg til venstre set fra døren)
import bmesh
from mathutils import Matrix
S = Matrix.Scale(-1, 4, (1, 0, 0))
for o in list(bpy.data.objects):
    if o.type == 'MESH':
        o.data.transform(S @ o.matrix_world)
        o.matrix_world = Matrix.Identity(4)
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:]); bm.to_mesh(o.data); bm.free()
# Lys, der blev lavet før spejlingen (pendlerne), flyttes med over
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' and o.location.x > 0:
        o.location.x = -o.location.x

# Belysning uden elektriker (12. december, variant B): alt med stik.
#  Grundlys: LED-lister oven på de to høje EKENABBEN, BERGSHULT og MOSSLANDA over langbordet, der lyser op mod loftet.
#  Arbejdslys: LED-liste under nederste MOSSLANDA over sybordet + 2 TERTIAL-klemlamper ved langbordet.
#  (Koordinater herunder er efter spejlingen: x er negativ.)
VARM = (1.0, 0.84, 0.68); NEUTRAL = (1.0, 0.93, 0.86)
M['led'] = mat('LED-liste', srgb('#FFF4E0'))
nt = M['led'].node_tree; bb = nt.nodes["Principled BSDF"]
bb.inputs["Emission Color"].default_value = (1, 0.92, 0.8, 1); bb.inputs["Emission Strength"].default_value = 6
def lys(name, loc, sx, sy, watt, col, op=True):
    bpy.ops.object.light_add(type='AREA', location=loc)
    L = bpy.context.active_object; L.name = name
    L.data.shape = 'RECTANGLE'; L.data.size = sx; L.data.size_y = sy
    L.data.energy = watt; L.data.color = col
    if op: L.rotation_euler = (math.pi, 0, 0)
    return L
def liste(name, x0, x1, y0, y1, z):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0+x1)/2, (y0+y1)/2, z))
    o = bpy.context.active_object; o.name = name; o.scale = (abs(x1-x0), abs(y1-y0), 0.01)
    o.data.materials.append(M['led'])
# op-lys oven på de høje reoler
for i, yc in enumerate((0.67, 2.15)):
    liste(f'LED-liste reol {i+1}', -3.98, -3.80, yc - 0.32, yc + 0.32, 1.545)
    lys(f'Oplys reol {i+1}', (-3.89, yc, 1.56), 0.62, 0.18, 22, VARM)
# op-lys på BERGSHULT over sybordet og MOSSLANDA over langbordet
liste('LED-liste BERGSHULT', -0.17, -0.05, 1.02, 2.18, 1.875)
lys('Oplys BERGSHULT', (-0.11, 1.6, 1.89), 1.15, 0.1, 30, VARM)
liste('LED-liste MOSSLANDA 115', -2.08, -0.97, 4.03, 4.07, 1.72)
lys('Oplys MOSSLANDA 115', (-1.52, 4.05, 1.735), 1.1, 0.06, 26, VARM)
liste('LED-liste MOSSLANDA 55', -2.71, -2.20, 4.03, 4.07, 1.72)
lys('Oplys MOSSLANDA 55', (-2.455, 4.05, 1.735), 0.5, 0.06, 13, VARM)
# arbejdslys: under nederste MOSSLANDA over sybordet (peger ned)
liste('LED-liste under MOSSLANDA sybord', -0.10, -0.03, 1.05, 2.15, 1.185)
lys('Arbejdslys sybord', (-0.07, 1.6, 1.18), 1.1, 0.05, 28, NEUTRAL, op=False)
# 2 TERTIAL klemlamper ved langbordet (hoved ca. 45 cm over bordet)
for i, tx in enumerate((-1.25, -2.45)):
    box(f'TERTIAL {i+1} arm', tx - 0.01, tx + 0.01, 4.05, 4.07, 0.75, 1.2, M['grey'])
    box(f'TERTIAL {i+1} skærm', tx - 0.07, tx + 0.07, 3.82, 3.98, 1.14, 1.22, M['grey'])
    bpy.ops.object.light_add(type='SPOT', location=(tx, 3.9, 1.13))
    T = bpy.context.active_object; T.name = f'TERTIAL {i+1} lys'
    T.data.energy = 30; T.data.color = NEUTRAL; T.data.spot_size = math.radians(80); T.data.spot_blend = 0.4

AFTEN = os.environ.get('BO_AFTEN') == '1'
# Pendlerne: skærmen gløder, og et spot under hver lyser ned på midterbordet (stærk pære, 1500-2000 lm)
bn = M['bamboo'].node_tree.nodes["Principled BSDF"]
bn.inputs["Emission Color"].default_value = (1.0, 0.75, 0.45, 1); bn.inputs["Emission Strength"].default_value = 0.35 if AFTEN else 0.0
for o in list(bpy.data.objects):
    if o.type == 'LIGHT' and o.data.type == 'POINT':
        bpy.ops.object.light_add(type='SPOT', location=(o.location.x, o.location.y, o.location.z - 0.17))
        S2 = bpy.context.active_object; S2.name = 'Pendel ned'
        S2.data.energy = 60; S2.data.color = (1.0, 0.85, 0.65); S2.data.spot_size = math.radians(110); S2.data.spot_blend = 0.6
# Lys og kamera
world = bpy.data.worlds.new('World'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.75, 0.82, 0.95, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
# Kompas (spejlvendt model): glasfacaden (-y) vender mod SØ, skovvinduet (+x) mod NØ.
bpy.ops.object.light_add(type='SUN', location=(4, -4, 2))
sun = bpy.context.active_object; sun.data.energy = 0.0 if AFTEN else 4.0; sun.data.angle = math.radians(2)
sun.rotation_euler = (Vector((-2.0, 2.0, 0.0)) - Vector((4, -4, 2.2))).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-2.0, 2.0, 2.4))
a = bpy.context.active_object; a.data.energy = 0 if AFTEN else 250; a.data.size = 3
if AFTEN:
    world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.03
    world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.1, 0.12, 0.2, 1)

sc.render.engine = 'CYCLES'
sc.cycles.device = 'CPU'
sc.cycles.samples = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 24
sc.cycles.use_denoising = True
sc.render.resolution_x = 1400; sc.render.resolution_y = 1000
sc.render.image_settings.file_format = 'PNG'

def cam(name, loc, target, lens=18, ortho=None):
    bpy.ops.object.camera_add(location=loc)
    c = bpy.context.active_object; c.name = name
    direction = Vector(target) - Vector(loc)
    c.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
    c.data.lens = lens
    if ortho:
        c.data.type = 'ORTHO'; c.data.ortho_scale = ortho
    return c

top = cam('Kamera ovenfra', (-2.0, 2.05, 9.0), (-2.0, 2.0501, 0), ortho=4.8)
top.rotation_euler = (0, 0, math.pi)
persp = cam('Kamera fra døren', (-3.05, 3.5, 1.6), (-1.2, 0.5, 0.9), lens=16)
persp2 = cam('Kamera mod skovvindue', (-3.6, 0.5, 1.6), (-0.3, 3.0, 0.9), lens=16)
persp3 = cam('Kamera mod langbordet', (-2.9, 0.4, 1.45), (-0.9, 3.9, 2.05), lens=15)
# Vægopstalter: ortografisk set lige på hver væg; clip_start skærer alt væk, der står mere end ca. 0,9 m fra væggen
def vaeg(name, loc, target, dist):
    c = cam(name, loc, target, ortho=4.5)
    c.data.clip_start = dist - 0.95; c.data.clip_end = dist + 0.5
    return c
v_okker = vaeg('Væg okkervæg', (-3.95, 2.02, 1.22), (0.0, 2.02, 1.22), 3.95)
v_seng = vaeg('Væg sengevæg', (-1.95, 0.05, 1.22), (-1.95, 4.11, 1.22), 4.06)
v_glas = vaeg('Væg glasvæg', (-1.95, 4.05, 1.22), (-1.95, 0.0, 1.22), 4.05)
v_kommode = vaeg('Væg kommodevæg', (-0.05, 1.9, 1.22), (-4.06, 1.9, 1.22), 4.01)

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/model.blend")
VIEWS = [(top, 'ovenfra'), (persp, 'fra-doeren'), (persp2, 'mod-skovvindue'), (persp3, 'mod-langbordet'),
         (v_okker, 'vaeg-okkervaeg'), (v_seng, 'vaeg-sengevaeg'), (v_glas, 'vaeg-glasvaeg'), (v_kommode, 'vaeg-kommodevaeg')]
WALLS = {v_okker, v_seng, v_glas, v_kommode}
if os.environ.get('BO_ONLY'): VIEWS = [v for v in VIEWS if v[1] in os.environ['BO_ONLY'].split(',')]
for c, fn in VIEWS:
    sc.camera = c
    for o in bpy.data.objects:   # loftsmaling skjules set ovenfra, så man kan se langbordet
        if o.name.startswith('Loft'):
            o.hide_render = (c is top)
            o.visible_shadow = False; o.visible_diffuse = False; o.visible_glossy = False
    sc.render.resolution_x, sc.render.resolution_y = (1100, 1100) if c is top else ((1400, 780) if c in WALLS else (1400, 1000))
    sc.render.filepath = f"{OUT}/billeder/{fn}{'-aften' if AFTEN else ''}.png"
    bpy.ops.render.render(write_still=True)
    print('rendered', fn)
