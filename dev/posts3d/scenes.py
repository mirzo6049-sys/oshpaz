#!/usr/bin/env python3
"""3D "photo shoots" for Instagram, rendered with Blender Cycles (pip install bpy): python3 scenes.py badge|four [samples] [scale%]"""
import bpy, bmesh, math, os, sys
from mathutils import Vector
D = os.path.dirname(os.path.abspath(__file__)); B = os.path.join(D, 'build')
R = math.radians
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 8
    s.render.resolution_x, s.render.resolution_y = 1080, 1350; s.view_settings.view_transform = 'Khronos PBR Neutral'
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; return s
def srgb(h): c = [int(h[i:i+2], 16) / 255 for i in (1, 3, 5)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c) + (1,)
def mat(name, col='#ffffff', rough=.5, metal=0, img=None, bump=0, bscale=40, coat=0, sheen=0, trans=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; n = m.node_tree; p = n.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = srgb(col); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat; p.inputs['Sheen Weight'].default_value = sheen; p.inputs['Transmission Weight'].default_value = trans
    if img: t = n.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(os.path.join(B, img)); t.extension = 'REPEAT'; n.links.new(t.outputs[0], p.inputs['Base Color'])
    if bump:
        z = n.nodes.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = bscale; z.inputs['Detail'].default_value = 8; b = n.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = .02
        co = n.nodes.new('ShaderNodeTexCoord'); n.links.new(co.outputs['Object'], z.inputs['Vector']); n.links.new(z.outputs[0], b.inputs['Height']); n.links.new(b.outputs[0], p.inputs['Normal'])
    return m
def add(o, m, smooth=True):
    o.data.materials.clear(); o.data.materials.append(m)
    if smooth and hasattr(o.data, 'polygons'):
        for f in o.data.polygons: f.use_smooth = True
    return o
def mesh(name, verts, faces, m, uvs=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    if uvs:
        l = me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices: l.data[li].uv = uvs[me.loops[li].vertex_index]
    return add(o, m)
def cyl(r, h, loc, m, rot=(0, 0, 0), r2=None, bev=.02, seg=96):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=h, location=loc, rotation=rot); o = add(bpy.context.object, m)
    if bev: x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 5; x.limit_method = 'ANGLE'
    return o
def rbox(size, r, loc, m, rot=(0, 0, 0), bev=.03):
    """box with rounded silhouette in XZ, thickness along Y"""
    w, t, h = size; v = []; n = 12
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n + 1): a = R(a0 + 90 * i / n); v.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    k = len(v); vs = [(x, -t/2, z) for x, z in v] + [(x, t/2, z) for x, z in v]
    o = mesh('rb', vs, [list(range(k)), list(range(2*k-1, k-1, -1))] + [[(i+1) % k, i, i+k, (i+1) % k + k] for i in range(k)], m); o.location = loc; o.rotation_euler = rot
    bpy.context.view_layer.objects.active = o; x = o.modifiers.new('b', 'BEVEL'); x.width = bev; x.segments = 5; x.limit_method = 'ANGLE'; x.angle_limit = R(50); return o
def lathe(prof, loc, m, seg=96):
    vs = [(r * math.cos(2*math.pi*j/seg), r * math.sin(2*math.pi*j/seg), z) for r, z in prof for j in range(seg)]
    fs = [[i*seg+j, i*seg+(j+1) % seg, (i+1)*seg+(j+1) % seg, (i+1)*seg+j] for i in range(len(prof)-1) for j in range(seg)]
    o = mesh('l', vs, fs, m); o.location = loc; x = o.modifiers.new('s', 'SUBSURF'); x.levels = x.render_levels = 1; return o
def light(kind, loc, energy, size=1, col='#ffffff', target=(0, 0, 0), size_y=None, angle=None):
    d = bpy.data.lights.new('l', kind); d.energy = energy; d.color = srgb(col)[:3]
    if kind == 'AREA':
        d.size = size
        if size_y: d.shape = 'RECTANGLE'; d.size_y = size_y
    if angle is not None: d.angle = R(angle)
    o = bpy.data.objects.new('l', d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def camera(loc, target, lens, fstop=None, focus=None):
    d = bpy.data.cameras.new('c'); d.lens = lens; o = bpy.data.objects.new('c', d); bpy.context.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.scene.camera = o
    if fstop: d.dof.use_dof = True; d.dof.aperture_fstop = fstop; d.dof.focus_distance = (Vector(focus or target) - Vector(loc)).length
def ribbon(path, w, m, rep=9, tw=None):
    """flat band along a path in the XZ plane; the texture runs along it"""
    P = [Vector(p) for p in path]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    vs, uv = [], []
    for i, p in enumerate(P):
        t = (P[min(i+1, len(P)-1)] - P[max(i-1, 0)]).normalized(); s = t.cross(Vector((0, 1, 0))).normalized() if tw is None else tw(i / (len(P)-1), t)
        vs += [p - s * w/2, p + s * w/2]; uv += [(L[i] * rep / 3, 0), (L[i] * rep / 3, 1)]
    o = mesh('r', [tuple(v) for v in vs], [[2*i, 2*i+1, 2*i+3, 2*i+2] for i in range(len(P)-1)], m, uv); x = o.modifiers.new('t', 'SOLIDIFY'); x.thickness = .008; return o

def badge():
    s = reset(); s.world.node_tree.nodes['Background'].inputs[0].default_value = srgb('#f4f6fa'); s.world.node_tree.nodes['Background'].inputs[1].default_value = .46
    wall = mat('wall', '#f3f2f0', .88, bump=.4, bscale=9); bpy.ops.mesh.primitive_plane_add(size=12, location=(0, .16, 0), rotation=(R(90), 0, 0)); add(bpy.context.object, wall, False)
    brass = mat('brass', '#d9a441', .24, 1); steel = mat('steel', '#c9ccd0', .22, 1)
    # hook
    cyl(.105, .035, (0, .135, 1.06), brass, (R(90), 0, 0), bev=.01)
    cu = bpy.data.curves.new('h', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .024; cu.bevel_resolution = 8; sp = cu.splines.new('BEZIER'); pts = [(0, .13, 1.06), (0, -.03, 1.03), (0, -.10, 1.05), (0, -.115, 1.13)]; sp.bezier_points.add(3)
    for p, c in zip(sp.bezier_points, pts): p.co = c; p.handle_left_type = p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new('h', cu); bpy.context.collection.objects.link(o); cu.materials.append(brass)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.036, location=(0, -.115, 1.14)); add(bpy.context.object, brass)
    # hanging part turns a little, as if somebody has just touched it
    piv = bpy.data.objects.new('piv', None); bpy.context.collection.objects.link(piv); piv.location = (0, -.05, 1.07); hang = []
    rib = mat('rib', '#ffffff', .75, img='tex_ribbon.png', sheen=.4)
    def strand(sx, y):
        P = []
        for i in range(41): t = i / 40; P.append((sx * (.03 + .115 * math.sin(math.pi * t ** .8) * (1 - t * .25)) * (1 - t ** 6), y + .012 * math.sin(t * 5), 1.075 - t * .50))
        return ribbon(P, .085, rib, 2.35)
    hang += [strand(-1, -.045), strand(1, -.062)]
    hang.append(rbox((.12, .03, .075), .012, (0, -.053, .565), steel, bev=.006))
    bpy.ops.mesh.primitive_torus_add(major_radius=.036, minor_radius=.0085, location=(0, -.053, .505), rotation=(R(90), 0, 0)); hang.append(add(bpy.context.object, steel))
    hang.append(rbox((.05, .018, .11), .02, (0, -.055, .435), steel, bev=.005))
    # card + clear holder
    card = mat('edge', '#ffffff', .35); hang.append(rbox((1.0, .022, 1.42), .07, (0, -.05, -.33), card, bev=.006))
    n = 12; r = .064; w, h = .988, 1.408; v = []
    for cx, cz, a0 in ((w/2-r, h/2-r, 0), (-w/2+r, h/2-r, 90), (-w/2+r, -h/2+r, 180), (w/2-r, -h/2+r, 270)):
        for i in range(n + 1): a = R(a0 + 90 * i / n); v.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    face = mesh('face', [(x, -.0625, z - .33) for x, z in v], [list(range(len(v)))], mat('print', '#ffffff', .28, img='tex_badge.png', coat=.55), [(x / 1.0 + .5, z / 1.42 + .5) for x, z in v]); hang.append(face)
    hang.append(rbox((.17, .012, .038), .018, (0, -.0605, .325), mat('slot', '#8f8a82', .6), bev=.002))
    for o in hang: o.parent = piv; o.matrix_parent_inverse = piv.matrix_basis.inverted() if False else __import__('mathutils').Matrix.Translation(-piv.location)
    piv.rotation_euler = (R(-1.5), R(3.2), R(-5))
    # morning light through a window: a frame between the lamp and the wall
    light('SUN', (-3.2, -4.2, 3.4), 3.3, col='#fffaf2', target=(0, 0, -.1), angle=2.0); g = mat('gobo', '#111111', 1); d = (Vector((0, 0, -.1)) - Vector((-3.2, -4.2, 3.4))).normalized(); c = Vector((0, 0, -.1)) - d * 3.2; q = d.to_track_quat('-Z', 'Y')
    for x, y, a, b in ((-.95, 0, .13, 6), (.62, 0, .13, 6), (0, .92, 6, .13), (0, -1.05, 6, .13), (-3.1, 0, 2.2, 6), (3.2, 0, 3.0, 6), (0, 3.2, 6, 2.4), (0, -3.4, 6, 2.4)):
        bpy.ops.mesh.primitive_plane_add(size=1); o = add(bpy.context.object, g, False); o.scale = (a, b, 1); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = q; o.location = c + q @ Vector((x, y, 0)); o.visible_camera = o.visible_glossy = o.visible_diffuse = False
    light('AREA', (2.6, -3.2, 1.2), 12, 2.2, '#ffffff'); camera((.0, -6.4, .02), (0, 0, -.02), 88, 5.6, (0, -.06, 0)); return s

def four():
    s = reset(); s.world.node_tree.nodes['Background'].inputs[0].default_value = srgb('#f6f8fc'); s.world.node_tree.nodes['Background'].inputs[1].default_value = .29
    bg = mat('bg', '#e4e4e6', .85); P = [(-3.2, 0)]; pr = [(-7, 0), (1.2, 0)] + [(1.2 + 1.4 * math.sin(R(a)), 1.4 - 1.4 * math.cos(R(a))) for a in range(6, 91, 6)] + [(2.6, 9)]
    mesh('sweep', [(x, y, z) for y, z in pr for x in (-9, 9)], [[2*i, 2*i+1, 2*i+3, 2*i+2] for i in range(len(pr)-1)], bg)
    cream = mat('cream', '#ffffff', .5); wht = mat('white', '#ffffff', .85, sheen=.5, bump=.12, bscale=30); bur = mat('bur', '#fbfaf7', .25, coat=.7); gold = mat('gold', '#e3a92f', .22, 1); cr2 = mat('cr2', '#ffffff', .3, coat=.6); green = mat('gr', '#3a332e', .3, coat=.5); ink = mat('ink', '#3a332e', .35)
    pod = [(-.72, .45, 1.34, .56), (.64, .45, 1.16, .56), (-.66, -.80, .30, .60), (.74, -.85, .34, .60)]
    for x, y, h, r in pod: cyl(r, h, (x, y, h/2), cream, bev=.025)
    # 1 toque
    x, y, h, _ = pod[0]; cyl(.27, .30, (x, y, h + .15), wht, r2=.285, bev=.02); balls = [(0, 0, .47, .30)] + [(.23 * math.cos(R(a)), .23 * math.sin(R(a)), .42 + .03 * (i % 2), .19) for i, a in enumerate(range(0, 360, 45))] + [(.12 * math.cos(R(a)), .12 * math.sin(R(a)), .60, .17) for a in range(20, 380, 72)]
    ob = []
    for bx, by, bz, br in balls: bpy.ops.mesh.primitive_uv_sphere_add(radius=br, location=(x + bx, y + by, h + bz), segments=48, ring_count=24); ob.append(bpy.context.object)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in ob]; bpy.context.view_layer.objects.active = ob[0]; bpy.ops.object.join(); o = bpy.context.object; m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = .012; m.use_smooth_shade = True; k = o.modifiers.new('s', 'SMOOTH'); k.factor = .5; k.iterations = 14; add(o, wht)
    # 2 spray bottle
    x, y, h, _ = pod[1]; lathe([(0, 0), (.20, 0), (.235, .02), (.24, .06), (.24, .30), (.225, .38), (.15, .47), (.085, .52), (.08, .56), (0, .56)], (x, y, h), bur); cyl(.095, .085, (x, y, h + .60), cr2, bev=.012); rbox((.34, .13, .13), .045, (x - .06, y, h + .715), cr2, bev=.03); cyl(.035, .07, (x - .265, y, h + .725), gold, (0, R(90), 0), bev=.008); rbox((.045, .06, .20), .02, (x - .135, y, h + .575), gold, (0, R(24), 0), bev=.015); lb = mat('lb', '#ffffff', .4, img='tex_logo.png'); K = 24
    mesh('label', [(x + .2405 * math.sin(R(-42 + 84 * i / K)), y - .2405 * math.cos(R(-42 + 84 * i / K)), h + .015 + .335 * j) for i in range(K + 1) for j in (0, 1)], [[2*i, 2*i+2, 2*i+3, 2*i+1] for i in range(K)], lb, [(i / K, j) for i in range(K + 1) for j in (0, 1)])
    # 3 compass
    x, y, h, _ = pod[2]; piv = bpy.data.objects.new('p', None); bpy.context.collection.objects.link(piv); L = []
    L.append(cyl(.36, .11, (0, 0, 0), gold, bev=.03)); L.append(cyl(.315, .02, (0, 0, .052), cr2, bev=.004)); bpy.ops.mesh.primitive_torus_add(major_radius=.33, minor_radius=.028, location=(0, 0, .058), major_segments=96); L.append(add(bpy.context.object, gold))
    for a in range(0, 360, 30): t = cyl(.011 if a % 90 else .02, .006, (.265 * math.cos(R(a)), .265 * math.sin(R(a)), .064), ink, bev=0, seg=24); L.append(t)
    def tri(sg, m): return mesh('n', [(0, sg * .22, .085), (-.05, 0, .085), (.05, 0, .085), (0, 0, .115)], [[0, 1, 3], [0, 3, 2], [1, 2, 3], [0, 2, 1]], m)
    for q in (tri(1, gold), tri(-1, green)):
        for f in q.data.polygons: f.use_smooth = False
        q.rotation_euler = (0, 0, R(-32)); L.append(q)
    L.append(cyl(.03, .05, (0, 0, .10), gold, bev=.01)); L.append(cyl(.045, .09, (0, .40, 0), gold, (R(90), 0, 0), bev=.012)); bpy.ops.mesh.primitive_torus_add(major_radius=.075, minor_radius=.014, location=(0, .50, 0)); L.append(add(bpy.context.object, gold))
    for o in L: o.parent = piv
    piv.location = (x, y, h + .365); piv.rotation_euler = (R(72), 0, R(-8)); rbox((.5, .16, .05), .02, (x, y + .06, h + .025), cream, bev=.01)
    # 4 speech bubbles
    x, y, h, _ = pod[3]
    def bub(cx, cy, cz, w, hh, m, side, ch, tm, rot):
        p = bpy.data.objects.new('p', None); bpy.context.collection.objects.link(p); a = rbox((w, .15, hh), .13, (0, 0, 0), m, bev=.045); b = mesh('t', [(side * .05, -.055, -hh/2 + .04), (side * .20, -.055, -hh/2 + .04), (side * .21, -.055, -hh/2 - .13), (side * .05, .055, -hh/2 + .04), (side * .20, .055, -hh/2 + .04), (side * .21, .055, -hh/2 - .13)], [[0, 1, 2], [5, 4, 3], [0, 3, 4, 1], [1, 4, 5, 2], [2, 5, 3, 0]], m); z = b.modifiers.new('b', 'BEVEL'); z.width = .018; z.segments = 4
        t = bpy.data.curves.new('t', 'FONT'); t.body = ch; t.font = bpy.data.fonts.load(os.path.join(B, 'm850.ttf')); t.size = .40; t.extrude = .018; t.bevel_depth = .002; t.align_x = 'CENTER'; t.align_y = 'CENTER'; to = bpy.data.objects.new('t', t); bpy.context.collection.objects.link(to); t.materials.append(tm); to.location = (0, -.088, 0); to.rotation_euler = (R(90), 0, 0)
        for o in (a, b, to): o.parent = p
        p.location = (cx, cy, cz); p.rotation_euler = rot
    bub(x - .13, y - .10, h + .33, .58, .46, bur, -1, 'Ҷ', gold, (0, 0, R(8))); bub(x + .19, y + .16, h + .58, .52, .42, cr2, 1, 'A', ink, (0, 0, R(-6)))
    light('SUN', (-3.4, -4.4, 5.4), 2.9, col='#fffaf3', target=(0, 0, .6), angle=2.2); light('AREA', (3.4, -3.6, 3.2), 16, 3, '#ffffff', (0, 0, .8)); light('AREA', (0, -5, .8), 14, 3, '#ffffff', (0, 0, .8))
    camera((0, -9.6, 2.9), (0.02, 0, 1.10), 81, 9, (0, -.4, 1.0)); return s
if __name__ == '__main__':
    n = sys.argv[1]; s = globals()[n](); s.cycles.samples = int(sys.argv[2]) if len(sys.argv) > 2 else 128; s.render.resolution_percentage = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    s.render.filepath = os.path.join(B, 'r_' + n + '.png'); bpy.ops.render.render(write_still=True)
