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
    m = bpy.data.materials.new("Gulv lys grålig eg"); m.use_nodes = True; nt = m.node_tree
    b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.45
    tc = nt.nodes.new("ShaderNodeTexCoord")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (*srgb('#C4B7A2'), 1); br.inputs["Color2"].default_value = (*srgb('#B9AA93'), 1)
    br.inputs["Mortar"].default_value = (*srgb('#8E8270'), 1); br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.002; br.inputs["Brick Width"].default_value = 1.2; br.inputs["Row Height"].default_value = 0.2
    br.offset = 0.5
    w = nt.nodes.new("ShaderNodeTexWave"); w.inputs["Scale"].default_value = 3.0; w.inputs["Distortion"].default_value = 6.0
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 0.12
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"]); nt.links.new(tc.outputs["Object"], w.inputs["Vector"])
    nt.links.new(br.outputs["Color"], mx.inputs[6]); nt.links.new(w.outputs["Color"], mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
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
add_bump(M['white']); add_bump(M['sage'])

H = 2.435; T = 0.1   # loft 243,5 (karm-overkant 214 + 29,5)
TOP = 2.14          # overkant af glasparti og nyt vindue
# Gulv
box('Gulv', -0.1, 4.2, -0.2, 4.25, -0.02, 0, M['floor'])
# Okkervæg (ny farve grågrøn) med nyt skovvindue 70 cm fra sengevæg-hjørnet
box('Okkervæg A', -T, 0, -0.07, 2.41, 0, H, M['sage'])
box('Okkervæg B', -T, 0, 3.41, 4.11, 0, H, M['sage'])
box('Over skovvindue', -T, 0, 2.41, 3.41, TOP, H, M['sage'])
box('Skovvindue glas', -0.06, -0.04, 2.45, 3.37, 0.04, TOP - 0.04, M['glass'])
M['dark'] = mat('Mørk vinduesramme', srgb('#2B2D2F'), 0.4)
for n, (a, b_, c, d) in {'karm v': (2.41, 2.47, 0, TOP), 'karm h': (3.35, 3.41, 0, TOP), 'karm top': (2.41, 3.41, TOP - 0.06, TOP), 'karm bund': (2.41, 3.41, 0, 0.06), 'tværpost': (2.41, 3.41, 1.0, 1.06)}.items():
    box('Skovvindue ' + n, -0.08, 0.0, a, b_, c, d, M['dark'])
# Skab med skydedøre (7 cm bag glaslinjen)
box('Skabslåger', 0, 1.85, -0.09, -0.07, 0, H, M['door'])
box('Skab bagvæg', -0.1, 1.85, -0.7, -0.6, 0, H, M['white'])
# Pille 40 cm, 22 cm frem på glassiden / 29 cm på skabssiden
box('Pille', 1.85, 2.25, -0.2, 0.22, 0, H, M['white'])
# Glasparti: altandør 101 + fast felt 62, overvindue
box('Glasparti', 2.25, 3.88, -0.02, 0.0, 0, TOP, M['glass'])
for n, x in {'karm 1': 2.25, 'karm 2': 3.24, 'karm 3': 3.83}.items():
    box('Glas ' + n, x, x + 0.05, -0.07, 0.02, 0, TOP, M['frame'])
box('Glas overkarm', 2.25, 3.88, -0.07, 0.02, TOP - 0.05, TOP, M['frame'])
box('Glas tværpost overlys', 2.25, 3.88, -0.07, 0.02, TOP - 0.61, TOP - 0.56, M['frame'])
box('Glas bundkarm', 2.25, 3.88, -0.07, 0.02, 0, 0.03, M['frame'])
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
box('Indhak ved dør', 3.35, 3.45, 3.47, 4.21, 0, H, M['white'])
box('Sengevæg', -T, 3.45, 4.11, 4.21, 0, H, M['sage'])

# Stikkontakter (målt 12/12)
for n, x in {'seng 1': 0.47, 'seng 2': 3.35 - 0.22}.items():
    box('Stikkontakt ' + n, x - 0.04, x + 0.04, 4.1, 4.11, 0.26, 0.34, M['socket'])
box('Stikkontakt okkervæg', 0, 0.01, -0.07 + 1.50 - 0.04, -0.07 + 1.50 + 0.04, 0.26, 0.34, M['socket'])
# Planter der vil have meget lys: plantebænk foran det faste glasparti
box('Plantebænk', 3.3, 3.86, 0.03, 0.27, 0.42, 0.45, M['pine'])
for xx in (3.3, 3.82):
    box('Plantebænk ben', xx, xx + 0.04, 0.05, 0.25, 0, 0.42, M['black'])
for i, px in enumerate((3.4, 3.58, 3.76)):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.07, depth=0.12, location=(px, 0.15, 0.51))
    bpy.context.active_object.data.materials.append(M['pot'])
    bpy.ops.mesh.primitive_ico_sphere_add(radius=0.11, subdivisions=2, location=(px, 0.15, 0.66))
    bpy.context.active_object.data.materials.append(M['green'])
# 1 Arbejdsbord 200 x 70 + hulplader
box('1 Arbejdsbord plade', 0, 0.7, 0.15, 2.15, 0.72, 0.75, M['wood'])
for yy in (0.18, 1.15, 2.12):
    box('1 Bordben', 0.6, 0.64, yy - 0.02, yy + 0.02, 0, 0.72, M['black'])
for i, (a, b_) in enumerate([(0.25, 0.81), (0.86, 1.42), (1.47, 2.03)]):
    box(f'1 Hulplade {i+1}', 0, 0.015, a, b_, 1.0, 1.56, M['peg'])
    for k in range(3):
        box(f'1 Kurv {i}-{k}', 0.015, 0.1, a + 0.08 + k * 0.17, a + 0.2 + k * 0.17, 1.15 + (k % 2) * 0.2, 1.25 + (k % 2) * 0.2, M['wood'])
box('1 Hylde over hulplader', 0, 0.25, 0.25, 2.03, 1.75, 1.77, M['wood'])
# 2 Planter ved skovvinduet + lænestol
for i, (px, py, s) in enumerate([(0.3, 2.6, 0.32), (0.25, 3.25, 0.4), (0.7, 3.5, 0.25)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=s * 0.45, depth=s * 0.8, location=(px, py, s * 0.4))
    bpy.context.active_object.data.materials.append(M['pot']); bpy.context.active_object.name = f'2 Krukke {i+1}'
    bpy.ops.mesh.primitive_ico_sphere_add(radius=s * 1.1, subdivisions=2, location=(px, py, s * 0.8 + s * 1.0))
    bpy.context.active_object.data.materials.append(M['green']); bpy.context.active_object.name = f'2 Plante {i+1}'
box('2 Lænestol sæde', 0.75, 1.4, 2.6, 3.2, 0.2, 0.45, M['sage'])
box('2 Lænestol ryg', 1.3, 1.4, 2.6, 3.2, 0.45, 0.85, M['sage'])
bpy.ops.mesh.primitive_cylinder_add(radius=0.15, depth=0.4, location=(2.05, 0.4, 0.2))
bpy.context.active_object.data.materials.append(M['pot'])
bpy.ops.mesh.primitive_ico_sphere_add(radius=0.35, subdivisions=2, location=(2.05, 0.4, 0.75))
bpy.context.active_object.data.materials.append(M['green'])
# 3 Ler- og malebord 150 x 90 midt i rummet + skamler
box('3 Lerbord plade', 1.5, 3.0, 1.5, 2.4, 0.72, 0.75, M['wood'])
for xx in (1.55, 2.95):
    for yy in (1.55, 2.35):
        box('3 Ben', xx - 0.02, xx + 0.02, yy - 0.02, yy + 0.02, 0, 0.72, M['black'])
box('3 Ler', 2.0, 2.3, 1.8, 2.05, 0.75, 0.85, M['clay'])
for i, (sx, sy) in enumerate([(1.9, 1.25), (2.6, 1.25), (1.9, 2.65), (2.6, 2.65)]):
    bpy.ops.mesh.primitive_cylinder_add(radius=0.17, depth=0.04, location=(sx, sy, 0.6))
    bpy.context.active_object.data.materials.append(M['pine'])
    box(f'3 Skammel ben {i}', sx - 0.02, sx + 0.02, sy - 0.02, sy + 0.02, 0, 0.58, M['black'])
# 4 3D-printer ved fast glasparti
box('4 Printerbord', 3.4, 4.0, 0.35, 0.95, 0.72, 0.75, M['wood'])
box('4 Printerbord ben', 3.42, 3.98, 0.37, 0.93, 0.0, 0.72, M['shelfw'])
box('4 3D-printer', 3.5, 3.9, 0.45, 0.85, 0.75, 1.15, M['grey'])
# 5 Symaskine på kommodevæggen
box('5 Sybord', 3.46, 4.06, 1.0, 2.1, 0.72, 0.75, M['wood'])
for yy in (1.03, 2.07):
    box('5 Ben', 3.48, 3.52, yy - 0.02, yy + 0.02, 0, 0.72, M['black'])
box('5 Symaskine', 3.7, 3.95, 1.35, 1.8, 0.75, 1.05, M['door'])
box('5 Stol', 3.0, 3.35, 1.4, 1.75, 0.42, 0.46, M['pine'])
# 6 Reoler langs sengevæggen med klare kasser
def ladder(name, x0):
    box(name + ' stolpe v', x0, x0 + 0.04, 3.72, 3.76, 0, 1.6, M['pine'])
    box(name + ' stolpe h', x0 + 0.56, x0 + 0.6, 3.72, 3.76, 0, 1.6, M['pine'])
    for z in (0.1, 0.45, 0.8, 1.15, 1.5):
        box(name + f' hylde {z}', x0, x0 + 0.6, 3.72, 4.1, z, z + 0.02, M['shelfw'])
        if z < 1.4:
            box(name + f' kasse {z}', x0 + 0.06, x0 + 0.54, 3.78, 4.06, z + 0.02, z + 0.25, M['box'])
ladder('6 Reol A', 0.35)
ladder('6 Reol B', 2.6)
box('6 Kallax', 1.05, 2.52, 3.72, 4.11, 0, 1.47, M['shelfw'])
for c in range(3):
    for r in range(3):
        x0 = 1.08 + c * 0.48; z0 = 0.03 + r * 0.48
        box(f'6 Kallax kasse {c}{r}', x0 + 0.03, x0 + 0.42, 3.69, 4.0, z0 + 0.03, z0 + 0.38, M['box'])
# Gul rullevogn ved arbejdsbordet
for z in (0.15, 0.45, 0.75):
    box(f'Rullevogn {z}', 0.75, 1.2, 0.2, 0.55, z, z + 0.12, M['yellow'])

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
# Lys og kamera
world = bpy.data.worlds.new('World'); sc.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (0.75, 0.82, 0.95, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
# Kompas (spejlvendt model): glasfacaden (-y) vender mod SØ, skovvinduet (+x) mod NØ.
bpy.ops.object.light_add(type='SUN', location=(4, -4, 2))
sun = bpy.context.active_object; sun.data.energy = 4.0; sun.data.angle = math.radians(2)
sun.rotation_euler = (Vector((-2.0, 2.0, 0.0)) - Vector((4, -4, 2.2))).to_track_quat('-Z', 'Y').to_euler()
bpy.ops.object.light_add(type='AREA', location=(-2.0, 2.0, 2.4))
a = bpy.context.active_object; a.data.energy = 250; a.data.size = 3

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

top = cam('Kamera ovenfra', (-2.0, 2.05, 9.0), (-2.0, 2.0501, 0), ortho=4.75)
top.rotation_euler = (0, 0, math.pi)
persp = cam('Kamera fra døren', (-3.05, 3.5, 1.6), (-1.2, 0.5, 0.9), lens=16)
persp2 = cam('Kamera mod skovvindue', (-3.6, 0.5, 1.6), (-0.3, 3.0, 0.9), lens=16)

bpy.ops.wm.save_as_mainfile(filepath=f"{OUT}/model.blend")
for c, fn in [(top, 'ovenfra'), (persp, 'fra-doeren'), (persp2, 'mod-skovvindue')]:
    sc.camera = c
    sc.render.filepath = f"{OUT}/billeder/{fn}.png"
    bpy.ops.render.render(write_still=True)
    print('rendered', fn)
