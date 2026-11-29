"""part5_scene.py: "Cheers, Biscuit" Part 5, "Hi Mum, new number". Blender 5 / bpy, Cycles CPU. Same characters, faces
and lip sync as Parts 1-4 (shared helpers in rig.py), timed to Part 5's own voice timeline (drafts/phoneverse-hi-mum-part5/
audio/out). Global frame numbers from 0.

Sets (far apart in one Blender scene):
  KITCHEN (origin)  Mum's kitchen on a bright December morning: units under the window, the kettle, a tray of mince pies,
                    cards on the fridge, fairy lights round the window, a back door on the left wall, a garden path outside.
  DEN     (x=200)   Parts 2-4's den: Biscuit on his stool, a cheap burner phone, Jess's old tablet (still syncing her
                    messages), and a tag on his ankle (he's out on bail after Part 4).
The camera dives into the "Mumsie" text on Mum's phone and comes out of the burner's screen in the den (compose_part5.py
hides the cut with the bubble zoom). compose_part5.py also adds the phone inserts, the £ ASKED counter, the label, the tag.

  .venv/bin/python render/part5_scene.py --test                 # one still per shot -> build/p5_test/
  .venv/bin/python render/part5_scene.py --frames 0 900         # a range (resumable) -> build/p5/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-hi-mum-part5", "audio", "out")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403  (resets Blender to an empty scene)
import part5_ui as UI

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--one", type=int); ap.add_argument("--frames", nargs=2, type=int)
ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--step", type=int, default=1); ap.add_argument("--out", default="build/p5"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TL = {r["id"]: r for r in json.load(open(os.path.join(EP, "timeline.json")))}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def W(line, word, nth=0, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    hits = [x for x in WORDS if x["line"] == line and k(x) == word]
    if not hits: return S[line] if not end else E[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
T_BLACK = max(E["L23"], E["L23b"]) + 0.05
T_END = T_BLACK + 0.3
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)

EXPR.update({
    "dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
    "proud": {"mouthSmileLeft": 0.45, "mouthSmileRight": 0.45, "browOuterUpLeft": 0.3, "browOuterUpRight": 0.3, "cheekSquintLeft": 0.2},
    "worried": {"browInnerUp": 0.75, "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25, "mouthPressLeft": 0.2, "mouthPressRight": 0.2},
    "puzzled": {"browInnerUp": 0.3, "browDownRight": 0.4, "browOuterUpLeft": 0.5, "mouthPucker": 0.3, "mouthLeft": 0.2},
    "suspicious": {"browDownLeft": 0.55, "browOuterUpRight": 0.45, "eyeSquintLeft": 0.5, "eyeSquintRight": 0.2, "mouthPressLeft": 0.3},
    "excited": {"mouthSmileLeft": 0.7, "mouthSmileRight": 0.7, "browInnerUp": 0.5, "browOuterUpLeft": 0.5, "browOuterUpRight": 0.5, "eyeWideLeft": 0.4, "eyeWideRight": 0.4, "jawOpen": 0.15},
})
AU_ADD.update({
    "dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
    "proud": {"AU_12_LipCornerPuller": 0.5, "AU_06_CheekRaiser": 0.3},
    "worried": {"AU_01_InnerBrowRaiser": 0.9, "AU_15_LipCornerDepressor": 0.3, "AU_24_LipPressor": 0.3},
    "puzzled": {"AU_02_L_OuterBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3},
    "suspicious": {"AU_04_BrowLowerer": 0.6, "AU_44_Squint": 0.5, "AU_02_R_OuterBrowRaiser": 0.6},
    "excited": {"AU_06_CheekRaiser": 0.6, "AU_12_LipCornerPuller": 0.8, "AU_01_InnerBrowRaiser": 0.5, "AU_02_OuterBrowRaiser": 0.5},
})

# =====================================================================================================================
# props and helpers (as in part4_scene.py)
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
SCREEN_KEY = {}
def show(tx, key, make, size=(540, 960)):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "p5_" + key.replace(" ", "_") + ".png")
    if not os.path.exists(p):
        im = make(); im.resize(size).save(p)
    tx.image = bpy.data.images.load(p, check_existing=True); SCREEN_KEY[tx.name] = key
def make_phone(name, case_rgb, w=0.074, h=0.152):
    body = box(name, (w, h, 0.009), (0, 0, -80), mat(name + "_case", case_rgb, 0.45), bevel=0.003)
    m, tx = img_mat(name + "_scr"); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0047)); s = bpy.context.active_object
    s.name = name + "_screen"; s.scale = (w - 0.008, h - 0.009, 1); bpy.ops.object.transform_apply(scale=True); s.data.materials.append(m); s.parent = body
    return body, tx
def aim_screen(phone, at):
    n = (Vector(at) - phone.location).normalized(); phone.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
def lamp(name, kind, loc, energy, color, size=0.5, aim=None, shadow=True):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color; d.use_shadow = shadow
    if kind == "AREA": d.size = size
    elif kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); col.objects.link(o); o.location = loc
    if aim is not None: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o

MPH, MPH_TX = make_phone("mumphone", (0.85, 0.45, 0.55))        # Mum's phone (rose case)
BURN, BURN_TX = make_phone("burner", (0.08, 0.08, 0.09))          # Biscuit's cheap burner
PAD, PAD_TX = make_phone("tablet", (0.75, 0.76, 0.78), w=0.245, h=0.185)   # Jess's old tablet (landscape)

# =====================================================================================================================
# KITCHEN: back wall (y=+2.5) with the window over the sink, units along it (worktop front edge y=1.88, top z=0.92);
# back door in the left wall (x=-2.5) at y=0.6; fridge on the right wall; a little table front-left. Bright morning.
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.62, 0.74, 0.95, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.2; sun.color = (1.0, 0.93, 0.82); sun.angle = math.radians(2)
so = bpy.data.objects.new("sun", sun); col.objects.link(so); so.rotation_euler = Euler((math.radians(58), 0, math.radians(160)))
KX, KY, KZ = 5.0, 5.0, 2.55
wallm = mat("k_wall", (0.86, 0.79, 0.66), 0.85); tile = brick_mat("k_floor", (0.78, 0.74, 0.68), (0.62, 0.55, 0.48), (0.4, 0.37, 0.33), scale=7.0, rough=0.5)
box("k_floor", (KX, KY, 0.1), (0, 0, -0.05), tile); box("k_ceil", (KX, KY, 0.1), (0, 0, KZ + 0.05), mat("k_ceilm", (0.95, 0.94, 0.9), 0.9))
box("k_wall_r", (0.1, KY, KZ), (KX / 2, 0, KZ / 2), wallm); box("k_wall_f", (KX, 0.1, KZ), (0, -KY / 2, KZ / 2), wallm)
# back wall round the window (x -0.7..0.7, z 1.05..2.05)
yb = KY / 2
box("k_wb_l", ((KX - 1.4) / 2, 0.1, KZ), (-(KX + 1.4) / 4, yb, KZ / 2), wallm); box("k_wb_r", ((KX - 1.4) / 2, 0.1, KZ), ((KX + 1.4) / 4, yb, KZ / 2), wallm)
box("k_wb_lo", (1.4, 0.1, 1.05), (0, yb, 0.525), wallm); box("k_wb_hi", (1.4, 0.1, KZ - 2.05), (0, yb, 2.05 + (KZ - 2.05) / 2), wallm)
framem = mat("k_frame", (0.95, 0.95, 0.93), 0.5)
for x_ in (-0.7, 0.7): box("k_wf", (0.06, 0.14, 1.0), (x_, yb - 0.02, 1.55), framem)
for z_ in (1.05, 2.05): box("k_wf", (1.46, 0.14, 0.06), (0, yb - 0.02, z_), framem)
box("k_wf_mid", (0.04, 0.1, 1.0), (0, yb - 0.02, 1.55), framem)
box("k_sill", (1.6, 0.2, 0.04), (0, yb - 0.12, 1.02), framem)
# left wall with the back door opening (y 0.15..1.05, z 0..2.05)
xl = -KX / 2
box("k_wl_a", (0.1, 2.35, KZ), (xl, -1.325, KZ / 2), wallm); box("k_wl_b", (0.1, 1.45, KZ), (xl, 1.775, KZ / 2), wallm)
box("k_wl_top", (0.1, 0.9, KZ - 2.05), (xl, 0.6, 2.05 + (KZ - 2.05) / 2), wallm)
DOOR = empty("door", (xl, 0.15, 0)); doorm = mat("k_door", (0.25, 0.42, 0.36), 0.6)
box("k_door_leaf", (0.05, 0.9, 2.03), (0.0, 0.45, 1.015), doorm, parent=DOOR)
box("k_door_glass", (0.06, 0.5, 0.6), (0.0, 0.45, 1.55), glass_mat("k_door_g"), parent=DOOR)
cyl("k_door_knob", 0.03, 0.08, (0.06, 0.8, 1.0), mat("brass", (0.8, 0.6, 0.25), 0.3, 1.0), rot=(0, math.radians(90), 0), parent=DOOR)
# units under the window, wall cupboards either side, the sink, the kettle, mince pies, a mug
unitm = mat("k_unit", (0.36, 0.52, 0.45), 0.55); topm = mat("k_top", (0.55, 0.38, 0.22), 0.45)
box("k_units", (4.8, 0.6, 0.86), (0, 2.19, 0.43), unitm, bevel=0.01); box("k_worktop", (4.9, 0.66, 0.05), (0, 2.17, 0.895), topm)
for i in range(8): box(f"k_door{i}", (0.55, 0.01, 0.7), (-2.1 + i * 0.6, 1.885, 0.45), mat("k_udoor", (0.4, 0.57, 0.5), 0.5), bevel=0.01)
for x_ in (-1.6, 1.6): box("k_wallcup", (1.6, 0.36, 0.75), (x_, 2.3, 1.85), unitm, bevel=0.01)
box("k_sink", (0.6, 0.42, 0.02), (0, 2.18, 0.92), mat("steel", (0.75, 0.76, 0.78), 0.25, 1.0))
tube("k_tap", (0, 2.4, 0.92), (0, 2.4, 1.15), 0.015, mat("steel2", (0.8, 0.8, 0.82), 0.2, 1.0)); tube("k_tap2", (0, 2.4, 1.15), (0, 2.28, 1.12), 0.015, mat("steel3", (0.8, 0.8, 0.82), 0.2, 1.0))
KETTLE = Vector((0.75, 2.15, 0.92))
cyl("k_kettle", 0.095, 0.2, KETTLE + Vector((0, 0, 0.1)), mat("kettle", (0.85, 0.15, 0.15), 0.3), verts=24)
cyl("k_kettle_base", 0.11, 0.02, KETTLE + Vector((0, 0, 0.01)), mat("kbase", (0.1, 0.1, 0.1), 0.4), verts=24)
tube("k_kettle_sp", KETTLE + Vector((-0.08, 0, 0.12)), KETTLE + Vector((-0.16, 0, 0.19)), 0.018, mat("kettle2", (0.85, 0.15, 0.15), 0.3))
KLIGHT = sphere("k_kettle_led", 0.012, KETTLE + Vector((0, -0.095, 0.03)), emit_mat("kled", (0.2, 0.6, 1.0), 8), seg=8)
TRAY = Vector((-0.75, 2.12, 0.92)); box("k_tray", (0.5, 0.36, 0.02), TRAY + Vector((0, 0, 0.01)), mat("tray", (0.3, 0.3, 0.32), 0.4, 0.8))
pastry = mat("pastry", (0.82, 0.56, 0.26), 0.7); star = mat("pstar", (0.95, 0.82, 0.55), 0.6)
for i in range(6):
    p_ = TRAY + Vector((-0.16 + 0.16 * (i % 3), -0.08 + 0.16 * (i // 3), 0.04)); cyl(f"k_pie{i}", 0.05, 0.035, p_, pastry, verts=14)
    cyl(f"k_pies{i}", 0.03, 0.006, p_ + Vector((0, 0, 0.02)), star, verts=5)
PIE = empty("mum_pie", (0, 0, -80)); cyl("mpie_b", 0.05, 0.035, (0, 0, 0), pastry, verts=14, parent=PIE)
cyl("mug_k", 0.042, 0.1, (1.25, 2.1, 0.97), mat("mugk", (0.95, 0.85, 0.3), 0.4), verts=16)
# fairy lights round the window, cards on a string across the left of the back wall, the fridge with cards
bulb = emit_mat("bulb", (1.0, 0.8, 0.42), 14); bulb_r = emit_mat("bulb_r", (1.0, 0.25, 0.2), 10); bulb_g = emit_mat("bulb_g", (0.3, 1.0, 0.45), 9)
for i in range(46):
    u = i / 45
    if u < 0.33: p_ = (-0.82, yb - 0.1, lerp(1.0, 2.15, u / 0.33))
    elif u < 0.67: p_ = (lerp(-0.82, 0.82, (u - 0.33) / 0.34), yb - 0.1, 2.15 + 0.04 * math.sin(u * 40))
    else: p_ = (0.82, yb - 0.1, lerp(2.15, 1.0, (u - 0.67) / 0.33))
    bsphere(0.018, p_, [bulb, bulb_r, bulb, bulb_g][i % 4], seg=6)
cardc = [(0.8, 0.1, 0.12), (0.1, 0.45, 0.25), (0.95, 0.85, 0.3), (0.2, 0.35, 0.7), (0.95, 0.95, 0.95)]
CARDM = [mat(f"card{i}", c, 0.6) for i, c in enumerate(cardc)]
for i in range(9): bbox((0.14, 0.01, 0.19), (-2.3 + 0.2 * i, yb - 0.06, 2.25 - 0.04 * math.sin(i * 0.7)), CARDM[i % 5])
box("k_fridge", (0.7, 0.68, 1.85), (2.1, 1.0, 0.925), mat("fridge", (0.93, 0.93, 0.92), 0.3), bevel=0.03)
for i in range(7): bbox((0.01, 0.13, 0.17), (1.745, 0.75 + 0.15 * (i % 3), 1.2 + 0.22 * (i // 3)), CARDM[(i + 2) % 5])
# a little table and two chairs front-left; a small Christmas tree in the front-left corner
tabm = mat("k_table", (0.6, 0.45, 0.3), 0.5)
box("k_table", (1.0, 0.8, 0.04), (-1.35, -1.1, 0.74), tabm)
for dx in (-0.45, 0.45):
    for dy in (-0.35, 0.35): box("k_tleg", (0.04, 0.04, 0.74), (-1.35 + dx, -1.1 + dy, 0.37), tabm)
for cy in (-1.75, -0.45):
    box("k_chair", (0.42, 0.42, 0.04), (-1.35, cy, 0.45), tabm); box("k_chairb", (0.42, 0.04, 0.5), (-1.35, cy + (0.2 if cy > -1 else -0.2), 0.72), tabm)
treem = mat("tree", (0.06, 0.28, 0.1), 0.85)
for r_, z_ in ((0.45, 0.45), (0.35, 0.85), (0.22, 1.2)):
    bpy.ops.mesh.primitive_cone_add(radius1=r_, depth=0.6, location=(-2.05, -2.05, z_), vertices=16); bpy.context.active_object.data.materials.append(treem)
for i in range(20):
    h_ = rnd.uniform(0.25, 1.35); r_ = 0.45 * (1 - h_ / 1.6) + 0.04; a_ = rnd.uniform(0, 6.28)
    bsphere(0.03, (-2.05 + r_ * math.cos(a_), -2.05 + r_ * math.sin(a_), h_), [bulb, bulb_r, CARDM[0], CARDM[2]][i % 4], seg=6)
# outside: the garden path (Jess and You walk past the window), grass, a fence, the houses over the road
box("k_grass", (40, 30, 0.1), (0, 15, -0.06), mat("grass", (0.2, 0.4, 0.15), 0.9))
box("k_path", (12, 1.2, 0.02), (0, 4.2, 0.01), mat("path", (0.55, 0.5, 0.45), 0.8))
box("k_side_path", (1.4, 8, 0.02), (-3.4, 1.0, 0.012), mat("path2", (0.55, 0.5, 0.45), 0.8))
for i in range(30): bbox((0.08, 0.04, 1.2), (-8 + i * 0.55, 6.8, 0.6), mat("fence", (0.45, 0.3, 0.18), 0.8))
box("k_fence_rail", (17, 0.05, 0.08), (0, 6.82, 0.9), mat("fence2", (0.45, 0.3, 0.18), 0.8))
for i, x_ in enumerate((-9, -3, 3, 9)):
    box(f"k_house{i}", (5, 4, 6), (x_, 14, 3), brick_mat(f"hb{i}", (0.55, 0.28, 0.2), (0.48, 0.24, 0.18), (0.7, 0.68, 0.64), 5.0))
    for wx in (-1.2, 1.2):
        for wz in (2.0, 4.3): bbox((0.9, 0.05, 1.1), (x_ + wx, 11.97, wz), mat("hwin", (0.15, 0.2, 0.28), 0.1, 0.4))
flush_batches()
# light: the window sun + a warm ceiling light + a soft fill from the room side
lamp("k_ceil_light", "AREA", (0, 0.4, KZ - 0.05), 160, (1.0, 0.86, 0.68), 1.4, (0, 0.4, 0))
lamp("k_window_glow", "AREA", (0, yb - 0.2, 1.55), 120, (0.85, 0.92, 1.0), 1.3, (0, 0.5, 1.2))
lamp("k_fill", "AREA", (0.5, -2.2, 1.8), 60, (1.0, 0.9, 0.8), 2.0, (0, 1.2, 1.2))
box("k_pendant", (0.5, 0.5, 0.04), (0, 0.4, KZ - 0.03), emit_mat("pend", (1.0, 0.92, 0.8), 3))

# =====================================================================================================================
# DEN (x=200): Parts 2-4's den. Tonight: a burner phone, Jess's old tablet on a stand, a tag on his ankle
OD = Vector((200, 0, 0))
def den_room(c, sx, sy, sz, wall_m, floor_m):
    cx, cy, cz = c
    box("floor", (sx, sy, 0.1), (cx, cy, cz - 0.05), floor_m); box("ceil", (sx, sy, 0.1), (cx, cy, cz + sz + 0.05), wall_m)
    for dx, dy, w_, d_ in ((sx / 2, 0, 0.1, sy), (-sx / 2, 0, 0.1, sy), (0, -sy / 2, sx, 0.1), (0, sy / 2, sx, 0.1)):
        box("wall", (w_, d_, sz), (cx + dx, cy + dy, cz + sz / 2), wall_m)
den_room((200, 0, 0), 7, 7, 3.2, mat("dn_wall", (0.09, 0.085, 0.09), 0.95), noise_mat("dn_floor", (0.06, 0.06, 0.065), (0.11, 0.11, 0.115), 20))
wood = mat("dn_bench", (0.16, 0.11, 0.07), 0.7)
box("dn_bench", (2.6, 0.8, 0.05), OD + Vector((0, -0.75, 0.76)), wood)
for dx in (-1.2, 1.2):
    for dy in (-1.05, -0.45): box("dn_leg", (0.05, 0.05, 0.76), OD + Vector((dx, dy, 0.38)), wood)
cardb = mat("dn_card", (0.62, 0.45, 0.28), 0.9)
for i in range(14):
    box(f"dn_shelfbox{i}", (rnd.uniform(0.4, 0.7), 0.4, rnd.uniform(0.3, 0.5)), OD + Vector((-2.5 + (i % 7) * 0.78, -2.95, 0.95 + (i // 7) * 0.75)), cardb, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
for j in range(2): box("dn_shelf", (6, 0.5, 0.04), OD + Vector((0, -2.9, 0.72 + j * 0.75)), mat("dn_shelfm", (0.2, 0.2, 0.22), 0.5, 0.6))
cyl("dn_stool", 0.2, 0.5, OD + Vector((0, 0.15, 0.25)), mat("dn_stoolm", (0.04, 0.04, 0.045), 0.5), verts=20)
PAD_AT = OD + Vector((-0.42, -0.62, 0.86))          # the tablet on a little stand, leaning back, facing him
box("dn_stand", (0.12, 0.08, 0.02), OD + Vector((-0.42, -0.6, 0.79)), mat("standm", (0.2, 0.2, 0.22), 0.5))
phm = mat("dn_phones", (0.1, 0.1, 0.11), 0.4)
for i in range(5): box(f"dn_oldphone{i}", (0.07, 0.15, 0.01), OD + Vector((0.5 + 0.09 * i, -0.85 + 0.03 * (i % 2), 0.79 + 0.011 * i)), phm, rot=(0, 0, rnd.uniform(-0.4, 0.4)))
lamp("dn_tube", "AREA", OD + Vector((0, 0.6, 3.0)), 320, (0.75, 0.9, 1.0), 1.4, OD + Vector((0, -0.6, 0.8)))
box("dn_tube_glow", (1.2, 0.08, 0.04), OD + Vector((0, 0.6, 3.12)), emit_mat("dn_tubem", (0.8, 0.95, 1.0), 6))
lamp("dn_rim", "AREA", OD + Vector((1.4, 1.6, 2.0)), 90, (0.5, 0.6, 1.0), 0.8, OD + Vector((0, 0, 1.2)))
lamp("dn_key", "AREA", OD + Vector((1.6, -2.2, 1.4)), 140, (0.7, 0.8, 1.0), 1.2, OD + Vector((0, -0.2, 0.5)))
pad_glow = lamp("pad_glow", "POINT", PAD_AT + Vector((0, 0.15, 0.05)), 3.0, (0.8, 0.9, 1.0), 0.1, shadow=False); pad_glow.visible_camera = False
burn_glow = lamp("burn_glow", "POINT", OD, 1.2, (0.7, 0.85, 1.0), 0.05, shadow=False); burn_glow.visible_camera = False

HOOD = load_char("Male_Adult_06", False, "tex")
hood_m = mat("hood_fabric", (0.035, 0.035, 0.04), 0.95)
for m_ in HOOD["meshes"]:
    for sl in m_.material_slots: sl.material = hood_m
hood = sphere("hood", 0.14, (0, 0, -60), hood_m, seg=32)
for f_ in hood.data.polygons: f_.use_smooth = True
# the ankle tag: a chunky black box on a strap, a green LED that blinks (red on the beep)
TAG = empty("tag"); TAG_SCALE = 1.5; box("tag_body", (0.075, 0.05, 0.045), (0, 0.04, 0), mat("tagm", (0.03, 0.03, 0.035), 0.4), bevel=0.008, parent=TAG)
bpy.ops.mesh.primitive_torus_add(major_radius=0.055, minor_radius=0.01, location=(0, 0, 0)); o_ = bpy.context.active_object
o_.data.materials.append(mat("tag_strap", (0.05, 0.05, 0.06), 0.6)); o_.parent = TAG
tag_led_m = bpy.data.materials.new("tag_led"); tag_led_m.use_nodes = True
_tl = tag_led_m.node_tree.nodes.new("ShaderNodeEmission"); tag_led_m.node_tree.links.new(_tl.outputs[0], tag_led_m.node_tree.nodes["Material Output"].inputs[0])
TAG_LED = _tl; sphere("tag_ledb", 0.008, (0, 0.067, 0.012), tag_led_m, seg=8, parent=TAG)

# =====================================================================================================================
# cast
C = {"MUM": load_char("Female_Adult_02", True, "tex"), "YOU": load_char("Female_Adult_01", True, "tex"), "JESS": load_char("Female_Adult_15", True, "tex")}
hatm = mat("bobble", (0.1, 0.25, 0.6), 0.95); pomm = mat("pom", (0.95, 0.95, 0.95), 0.95)
BOBBLE = empty("bobble"); s_ = sphere("bob_hat", 0.105, (0, 0, 0), hatm, seg=20, parent=BOBBLE); s_.scale = (1.0, 1.05, 0.75)
sphere("bob_pom", 0.04, (0, 0, 0.085), pomm, seg=12, parent=BOBBLE)
GIFT = empty("gift"); box("gift_box", (0.34, 0.26, 0.22), (0, 0, 0), mat("giftm", (0.75, 0.08, 0.1), 0.5), parent=GIFT)
box("gift_rib1", (0.05, 0.27, 0.225), (0, 0, 0), mat("ribbon", (0.95, 0.8, 0.25), 0.4), parent=GIFT); box("gift_rib2", (0.35, 0.05, 0.225), (0, 0, 0), mat("ribbon2", (0.95, 0.8, 0.25), 0.4), parent=GIFT)
GBAG = empty("giftbag"); box("gbag_body", (0.26, 0.12, 0.3), (0, 0, -0.17), mat("gbagm", (0.1, 0.45, 0.3), 0.6), parent=GBAG)
tube("gbag_h", (-0.06, 0, 0.0), (0.06, 0, 0.0), 0.008, mat("gbagh", (0.9, 0.8, 0.3), 0.5), parent=GBAG)
OFFSTAGE = Vector((0, 0, -200))
SIT = "m_sit_chair_idle_neutral_01"
def head_of(who): return bone_world((C[who] if who in C else HOOD)["arm"], "Bip01 Head")

# =====================================================================================================================
# choreography: key times (all from the voice timeline; the same anchors as compose_part5.py and sfx_part5.py)
T_P1 = S["L02"] - 1.05; T_P2 = S["L04"] - 1.15; T_P3 = S["L05"] - 1.25; T_P4 = S["L07"] - 1.25   # pings 1-4
INS1 = (T_P1, S["L02"] - 0.15); INS2 = (T_P2, S["L04"] - 0.1); INS3 = (T_P3, S["L05"] - 0.1)
INS4 = (T_P4, S["L08"] - 0.1)                      # the 4th text, then the bank app's SEND bar filling under her thumb
T_BANK = S["L07"] - 0.15
T_WALK0, T_WALK1 = S["L09"] - 0.6, E["L09"] + 1.0  # Jess and You pass the window behind her
DIVE = E["L10"] + 0.1; T_DEN = S["L11"] - 0.45; ZOOM = (DIVE + 0.1, T_DEN)
T_BEEP = E["L12"] - 0.08                           # his own tag beeps over "Bisc-"
T_BACK = S["L13"] - 0.45                           # hard cut back: SEND frozen at 99%
FROZEN = (T_BACK, S["L13"] + 0.7)
T_CALL = E["L13"] + 0.1; CALL = (T_CALL, T_CALL + 1.05)
DECL = (CALL[1], CALL[1] + 0.65)                   # the den: the burner buzzes in his glove; he declines in a panic
INS5 = (DECL[1], S["L14"] - 0.05)                  # "camera's broken mum x"
CANCEL = (E["L14"] + 0.05, S["L15"] - 0.05)        # CANCELLED: the bar cracks; the counter greys out
FWD = (S["L16"] - 0.15, S["L17"] - 0.65)           # forward to 7726
T_DOOR = S["L17"] - 0.35                           # the back door bursts open
T_DROP = S["L17"] + 0.45                           # Jess drops the present
T_CLICK = E["L18"] - 0.25                          # the kettle clicks off; You flinches
T_BITE = S["L19"] + 0.05
COLD_INS = (-1, 2.0)                               # the burner, full screen: a gloved thumb types "Hi Mumsie!"
INSERT_SPANS = [COLD_INS, INS1, INS2, INS3, INS4, (ZOOM[0], ZOOM[1]), FROZEN, CALL, INS5, CANCEL, FWD]
MUM_P = Vector((0.15, 1.42, 0))
H_MUM_TURN = (S["L02"] - 0.4, S["L02"] + 0.4)
JESS_IN, YOU_IN = Vector((-1.15, 0.3, 0)), Vector((-0.62, 1.48, 0))
def hdg(v): return math.degrees(math.atan2(v.x, -v.y))

def cam_of(loc, tgt, lens, foc=None, roll=0.0): return Vector(loc), Vector(tgt), lens, Vector(foc if foc is not None else tgt), roll
def phone_nup(ph):
    M = ph.matrix_world.to_3x3(); return ph.matrix_world.translation.copy(), (M @ Vector((0, 0, 1))).normalized(), (M @ Vector((0, 1, 0))).normalized()
def hd_m(): return head_of("MUM")

# ---------------------------------------------------------------- den shots
def sh_cold(t):     # (0-2 s the full-screen burner insert) then pull back from the burner over his shoulder, down to the tag
    p, n, up = phone_nup(BURN); u = ease(clamp((t - COLD_INS[1]) / 1.9))
    start = p + n * 0.22 + up * 0.03 + Vector((0.08, 0, 0)); end = OD + Vector((1.15, -1.55, 0.72))
    tgt = p.lerp(OD + Vector((0.05, -0.15, 0.55)), u)
    return cam_of(start.lerp(end, u), tgt, lerp(30, 24, u), tgt)
def sh_pad(t):      # over his shoulder onto Jess's tablet: a gloved finger scrolls her chats with "Mumsie"
    u = ramp(t, S["L06"] - 0.1, T_P4); p = PAD.matrix_world.translation; n = (PAD.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
    return cam_of(p + n * lerp(0.62, 0.48, u) + Vector((0.1, 0, 0.12)), p, 30, p)
def sh_den(t):      # out of the burner's screen, rising and pulling back past him: hunched over the burner; the tag blinks
    u = ease(clamp((t - T_DEN) / 1.8)); p, n, up = phone_nup(BURN)
    start = p + n * 0.05; side = OD + Vector((1.05, -1.6, 0.85))
    tgt = p.lerp(OD + Vector((0.05, -0.2, 0.6)), u)
    return cam_of(start.lerp(side, u), tgt, lerp(20, 25, u), tgt)
def sh_decl(t):     # close: the burner buzzing in his glove, the thumb jabs Decline
    p, n, up = phone_nup(BURN); return cam_of(p + n * 0.3 + up * -0.08 + Vector((0.12, 0, 0.05)), p, 32, p)
# ---------------------------------------------------------------- kitchen shots
def sh_crane(t):    # crane down past the fairy lights to Mum turning from the window with her phone
    u = ease(ramp(t, INS1[1], S["L03"])); h = hd_m()
    eye = Vector((lerp(0.9, 0.55, u), lerp(-1.6, -0.35, u), lerp(2.35, 1.62, u)))
    return cam_of(eye, h + Vector((0, 0, lerp(-0.45, -0.12, u))), lerp(22, 30, u), h)
def sh_mumsie(t):   # push-in on her face: puzzled, then the soft smile
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, S["L03"], INS2[0])
    return cam_of(h + F * lerp(0.95, 0.7, u) + Rt * 0.18 + Vector((0, 0, -0.04)), h + Vector((0, 0, -0.05)), 40, h)
def sh_proud(t):    # medium, a slow orbit from her right: "I know how phones work"
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, INS2[1], INS3[0]); a_ = math.radians(lerp(32, 8, u))
    d_ = (F * math.cos(a_) + Rt * math.sin(a_)) * 1.35
    return cam_of(h + d_ + Vector((0, 0, -0.12)), h + Vector((0, 0, -0.22)), 30, h)
def sh_market(t):   # close push-in: hand on her chest, "She told me about the market"
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, INS3[1], S["L06"])
    return cam_of(h + F * lerp(0.9, 0.62, u) - Rt * 0.15 + Vector((0, 0, -0.08)), h + Vector((0, 0, -0.1)), 42, h)
def sh_window(t):   # medium on Mum with the window behind her: the thumb on SEND; Jess and You pass outside; slow push
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, INS4[1], S["L10"])
    return cam_of(h + F * lerp(1.65, 1.2, u) - Rt * 0.35 + Vector((0, 0, -0.08)), h + Vector((0, 0.3, -0.12)), 30, h)
def sh_oi(t):       # Mum glares straight down the lens, over her glasses
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, S["L10"], DIVE)
    return cam_of(h + F * lerp(0.85, 0.6, u) + Rt * 0.08 + Vector((0, 0, -0.03)), h + Vector((0, 0, -0.03)), 40, h)
def sh_tap(t):      # Mum close: the thumb lifts off SEND; "If it's Jess, she'll pick up"; she taps video call
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, FROZEN[1], CALL[0])
    return cam_of(h + F * lerp(0.75, 0.9, u) + Rt * 0.3 + Vector((0, 0, -0.1)), h + Vector((0, 0, -0.16)), 38, h)
def sh_count(t):    # medium close: counting the red flags on her fingers, deadlier each time
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, INS5[1], CANCEL[0])
    return cam_of(h + F * lerp(1.15, 0.85, u) - Rt * 0.2 + Vector((0, 0, -0.14)), h + Vector((0, 0, -0.2)), 34, h)
def sh_teach(t):    # straight down the lens, teacher mode: slow push
    h = hd_m(); F, Rt = body_frame(C["MUM"]); u = ramp(t, CANCEL[1], FWD[0])
    return cam_of(h + F * lerp(1.0, 0.72, u) + Vector((0, 0, -0.05)), h + Vector((0, 0, -0.08)), 38, h)
def sh_burst(t):    # wide from the fridge side: the back door bursts open, presents everywhere; the kettle clicks
    u = ramp(t, FWD[1], S["L19"]); return cam_of(Vector((lerp(1.55, 1.35, u), lerp(-1.75, -1.5, u), 1.55)), Vector((-0.8, 0.75, 1.15)), 21, Vector((-0.6, 0.8, 1.3)))
def sh_sorted(t):   # Mum close, biting a mince pie, smug; "Code word, Jessica."
    h = hd_m(); u = ramp(t, S["L19"] - 0.1, S["L21"] - 0.1); tj = head_of("JESS")
    d_ = (tj - h); d_.z = 0; d_.normalize(); Rt = d_.cross(Vector((0, 0, 1)))
    return cam_of(h + d_ * lerp(1.0, 0.8, u) - Rt * 0.3 + Vector((0, 0, -0.05)), h + Vector((0, 0, -0.06)), 40, h)
def sh_jess(t):     # Jess, from Mum's side: tiny voice, frozen mid-step; then she brightens: "Can it be Biscuit?"
    hj = head_of("JESS"); u = ramp(t, S["L21"] - 0.1, S["L23"] - 0.1); d_ = hd_m() - hj; d_.z = 0; d_.normalize()
    pr = Vector((d_.y, -d_.x, 0))
    return cam_of(hj + d_ * lerp(1.0, 0.8, u) + pr * 0.25 + Vector((0, 0, -0.02)), hj + Vector((0, 0, -0.07)), 40, hj)
def sh_nooo(t):     # Mum and You side by side, flat then dragged, at Jess; over Jess's bobble hat; hard cut
    m_ = (hd_m() + head_of("YOU")) / 2; u = ramp(t, S["L23"] - 0.1, T_BLACK); d_ = head_of("JESS") - m_; d_.z = 0; d_.normalize()
    pr = Vector((d_.y, -d_.x, 0))
    return cam_of(m_ + d_ * lerp(1.75, 1.5, u) + pr * 0.35 + Vector((0, 0, -0.02)), m_ + Vector((0, 0, -0.12)), 28, m_)

SHOTS = [("cold", -1, INS1[0], sh_cold), ("ins1", INS1[0], INS1[1], sh_crane), ("crane", INS1[1], S["L03"], sh_crane),
         ("mumsie", S["L03"], INS2[0], sh_mumsie), ("ins2", INS2[0], INS2[1], sh_mumsie), ("proud", INS2[1], INS3[0], sh_proud),
         ("ins3", INS3[0], INS3[1], sh_proud), ("market", INS3[1], S["L06"] - 0.1, sh_market), ("pad", S["L06"] - 0.1, INS4[0], sh_pad),
         ("ins4", INS4[0], INS4[1], sh_window), ("window", INS4[1], S["L10"], sh_window), ("oi", S["L10"], DIVE, sh_oi),
         ("dive", DIVE, T_DEN, sh_oi), ("den", T_DEN, T_BACK, sh_den), ("frozen", FROZEN[0], FROZEN[1], sh_tap),
         ("tap", FROZEN[1], CALL[0], sh_tap), ("call", CALL[0], CALL[1], sh_tap), ("decl", DECL[0], DECL[1], sh_decl),
         ("ins5", INS5[0], INS5[1], sh_count), ("count", INS5[1], CANCEL[0], sh_count), ("cancel", CANCEL[0], CANCEL[1], sh_teach),
         ("teach", CANCEL[1], FWD[0], sh_teach), ("fwd", FWD[0], FWD[1], sh_teach), ("burst", FWD[1], S["L19"] - 0.1, sh_burst),
         ("sorted", S["L19"] - 0.1, S["L21"] - 0.1, sh_sorted), ("jess", S["L21"] - 0.1, S["L23"] - 0.1, sh_jess),
         ("nooo", S["L23"] - 0.1, T_END + 5, sh_nooo)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[0] if t < SHOTS[0][1] else SHOTS[-1]
DEN_SHOTS = ("cold", "pad", "den", "decl")
CLOSE = ("cold", "pad", "decl")
def in_den(t): return shot_at(t)[0] in DEN_SHOTS or (ZOOM[1] - 0.01 <= t < T_BACK)

# =====================================================================================================================
# screens
def n_msgs(t):
    return 1 if t < T_P2 + 0.25 else 2 if t < T_P3 + 0.25 else 3 if t < T_P4 + 0.25 else 4 if t < INS5[0] + 0.2 else 5
def send_p(t):
    if t < T_BANK: return 0.0
    if t < T_BACK: return min(0.95, 0.99 * ease(clamp((t - T_BANK) / (ZOOM[0] - T_BANK))))
    return 0.99
def screen_mum(t):
    if T_BANK <= t < T_CALL - 0.05:
        p = round(send_p(t), 2); fz = t >= E["L09"]
        return f"bank_{p}_{int(fz)}", lambda: UI.bank_send(p, fz)
    if CALL[0] - 0.05 <= t < CALL[1] + 0.3: return "vcall", lambda: UI.video_call("calling", 1)
    if t >= CANCEL[0] and t < FWD[0]: return "cancel", lambda: UI.bank_send(0.99, True, 1.0)
    if FWD[0] <= t < FWD[1] + 0.5: return "fwd", lambda: UI.forward_7726(1.0, t > FWD[1] - 0.4)
    n = n_msgs(t); return f"mchat_{n}", lambda: UI.chat(n)
def screen_burner(t):
    if t < 2.0: ty = round(clamp(t / 1.9), 2); return f"bt0_{ty}", lambda: UI.chat(0, who="burner", typing=ty)
    n = n_msgs(t); return f"bchat_{n}", lambda: UI.chat(n, who="burner")

# =====================================================================================================================
# per-frame action
THIGH, CALF = 28.0, -12.0
def sit_legs(c):
    for s_ in "LR":
        rot_bone(c["arm"], f"Bip01 {s_} Thigh", (0, 0, THIGH)); rot_bone(c["arm"], f"Bip01 {s_} Calf", (0, 0, CALF))
    bpy.context.view_layer.update()
def phone_frame(ph):
    R3 = ph.rotation_euler.to_matrix(); return R3 @ Vector((0, 0, 1)), R3 @ Vector((0, 1, 0)), R3 @ Vector((1, 0, 0))
def hold(c, side, ph, p, aim):
    ph.location = p; aim_screen(ph, aim); n, up, axR = phone_frame(ph); s_ = 1 if side == "R" else -1
    hand_to(c, side, p + axR * 0.05 * s_ - n * 0.025 - up * 0.04, (0, 0, -0.6), fingers=-axR * 0.7 * s_ - n * 0.7 + up * 0.2, across=-up)
def flat(ph, p, yaw=0.0):
    ph.location = p; ph.rotation_euler = (0, 0, math.radians(yaw))
def osc(t, f, t0, t1, a=1.0): return math.sin((t - t0) * f) * a * ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.15, t1))
def wear(obj, c, bone, off, scale=1.0):
    F, Rt = body_frame(c); p = bone_world(c["arm"], bone)
    obj.location = p + Rt * off[0] + F * off[1] + Vector((0, 0, off[2])); obj.rotation_euler = (0, 0, math.atan2(F.y, F.x) - math.pi / 2)
    obj.scale = (scale,) * 3
def wear_head(obj, c, along):
    hd = bone_world(c["arm"], "Bip01 Head"); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); obj.location = hd + up * along
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler(); obj.scale = (1, 1, 1)
def walk_path(t, t0, p0, p1, speed):
    """position along p0->p1 at `speed` m/s from t0 (clamped), the heading, and whether still walking"""
    v = p1 - p0; L_ = v.length; d_ = clamp((t - t0) * speed / L_) if L_ > 0 else 1.0
    return p0.lerp(p1, d_), hdg(v), 0 < d_ < 1

def den_frame(t, camp):
    drive(HOOD, "HOOD_DEN", OD + Vector((0, 0.16, -0.3)), 0, SIT, t)
    sit_legs(HOOD)
    lean = 9 + (8 * ramp(t, S["L11"] - 0.2, S["L11"] + 0.4) if t < T_BACK else 0)
    rot_bone(HOOD["arm"], "Bip01 Spine2", (0, 0, lean)); bpy.context.view_layer.update()
    hc = head_of("HOOD"); hm = HOOD["arm"].matrix_world @ HOOD["arm"].pose.bones["Bip01 Head"].matrix
    hood.matrix_world = Matrix.Translation(hc + hm.to_3x3() @ Vector((0.04, 0, 0)) + Vector((0, 0.03, 0.06))) @ Matrix.Diagonal((0.95, 1.22, 1.12, 1.0))
    FH, RH = body_frame(HOOD); chH = bone_world(HOOD["arm"], "Bip01 Spine2")
    # the tablet on its stand, leaning back toward him
    PAD.location = PAD_AT; PAD.rotation_euler = (math.radians(70), 0, 0)
    show(PAD_TX, "pad", lambda: UI.tablet(0.0, 0.0), size=(800, 600))
    scrolling = S["L06"] - 0.2 <= t < T_P4
    if scrolling:
        sc_ = round(clamp((t - S["L06"]) / 2.2), 1); gl = 1.0 if t > W("L06", "messages") else 0.0
        show(PAD_TX, f"pad_{sc_}_{int(gl)}", lambda: UI.tablet(sc_, gl), size=(800, 600))
    # the burner: in his left hand at chest height; buzzes on the video call; the right thumb types / jabs / scrolls
    buzz = 0.006 * math.sin(t * 90) if DECL[0] - 0.3 <= t < DECL[0] + 0.35 else 0.0
    hold(HOOD, "L", BURN, chH + FH * 0.36 + RH * 0.04 + Vector((buzz, 0, -0.02)), hc + Vector((0, 0, 0.02)))
    p, n, up = phone_nup(BURN)
    if scrolling:
        k = osc(t, 7, S["L06"], T_P4, 1); fin = PAD_AT + Vector((0.02, -0.03, 0.04 + 0.03 * k)) + (PAD.matrix_world.to_3x3() @ Vector((0, 0, 1))) * 0.02
        hand_to(HOOD, "R", fin, (0, 0, -0.5))
    elif DECL[0] <= t < DECL[1]:
        jab = 0.02 * max(0.0, 1 - abs(t - DECL[0] - 0.3) / 0.1); hand_to(HOOD, "R", p - up * 0.04 + n * (0.025 - jab), (0, 0, -0.5))
    else:
        typ = 0.008 * math.sin(t * 38) if (t < 4.0 or S["L11"] - 0.3 <= t < E["L11"]) else 0.0
        hand_to(HOOD, "R", p + up * (-0.02 + typ) + n * 0.025 + Vector((0.01, 0, 0)), (0, 0, -0.5))
    look_at(HOOD, PAD_AT if scrolling else p, 0.8)
    burn_glow.location = p + n * 0.12
    show(BURN_TX, *screen_burner(t))
    # the tag on his right ankle: blinks green every second, flashes red on the beep
    ft = bone_world(HOOD["arm"], "Bip01 R Foot"); TAG.location = ft + Vector((0, 0, 0.09)); TAG.rotation_euler = (0, 0, math.atan2(FH.y, FH.x) - math.pi / 2); TAG.scale = (TAG_SCALE,) * 3
    beep = T_BEEP <= t < T_BEEP + 0.5
    on = beep or ((t % 1.0) < 0.12)
    TAG_LED.inputs["Color"].default_value = (1.0, 0.08, 0.05, 1) if beep else (0.15, 1.0, 0.3, 1); TAG_LED.inputs["Strength"].default_value = 40 if on else 0.5
    for k_ in ("MUM", "YOU", "JESS"): place_arm(C[k_], OFFSTAGE, 0)
    for o_ in (MPH, BOBBLE, GIFT, GBAG, PIE): o_.location = OFFSTAGE
    bpy.context.view_layer.update()

def set_frame(t, cam_loc=None):
    rig.T_NOW = t
    camp = cam_loc
    if in_den(t):
        den_frame(t, camp); return
    drive(HOOD, "HOOD", OFFSTAGE, 0, "m_idle_neutral_01", t); TAG.location = OFFSTAGE
    for o_ in (BURN, PAD): o_.location = OFFSTAGE
    M_, Y, J = C["MUM"], C["YOU"], C["JESS"]
    # ---------------- Mum: turns from the window with her phone; then faces the room; turns to the door on the burst
    turn = ramp(t, *H_MUM_TURN)
    h_ = lerp(195, 360, turn)
    if t >= T_DOOR - 0.1: h_ = lerp(360, 360 - 52, ramp(t, T_DOOR - 0.1, T_DOOR + 0.5))
    clip = "f_idle_neutral_01"
    if S["L14"] <= t < E["L15"] or S["L20"] <= t < E["L20"]: clip = "f_gestic_talk_angry_02"
    elif S["L04"] <= t < E["L04"]: clip = "f_idle_breathe_01"
    drive(M_, "MUM", MUM_P, h_ % 360, clip, t)
    hM = head_of("MUM"); FM, RM = body_frame(M_); chM = bone_world(M_["arm"], "Bip01 Spine2")
    # ---------------- Jess and You: past the window during L09, then in through the back door on the burst
    if T_WALK0 <= t < T_WALK1:
        pj, hj, _ = walk_path(t, T_WALK0, Vector((2.8, 4.2, 0)), Vector((-3.4, 4.2, 0)), 1.35)
        py, hy, _ = walk_path(t, T_WALK0 - 0.5, Vector((2.8, 4.35, 0)), Vector((-3.4, 4.35, 0)), 1.35)
        drive(J, "JESS", pj, hj, "f_walk_neutral_01", t); drive(Y, "YOU", py, hy, "f_walk_neutral_01", t + 0.4)
        walking_out = True
    elif t >= T_DOOR - 0.15:
        pj, hj, wj = walk_path(t, T_DOOR - 0.15, Vector((-3.3, 0.6, 0)), JESS_IN, 2.4)
        py, hy, wy = walk_path(t, T_DOOR + 0.25, Vector((-3.6, 0.1, 0)), YOU_IN, 2.0)
        hjm = hdg(hM - pj); hym = hdg(JESS_IN - py)
        drive(J, "JESS", pj, hj if wj else hjm, "f_walk_fast_01" if wj else ("f_gestic_talk_excited_01" if S["L22"] <= t < E["L22"] else ("f_idle_nervous_01" if S["L21"] <= t < E["L21"] + 0.3 else "f_idle_neutral_01")), t)
        drive(Y, "YOU", py, hy if wy else hym, "f_walk_fast_01" if wy else "f_idle_nervous_01", t + 0.7)
        walking_out = False
    else:
        place_arm(J, OFFSTAGE, 0); place_arm(Y, OFFSTAGE, 0); walking_out = None
    flinch = ramp(t, T_CLICK, T_CLICK + 0.12) * (1 - ramp(t, T_CLICK + 0.45, T_CLICK + 0.9))
    if flinch > 0: rot_bone(Y["arm"], "Bip01 Spine1", (0, 0, -10 * flinch)); bpy.context.view_layer.update()
    # ---------------- looks
    if walking_out is None:
        lookM = MPH.matrix_world.translation if t >= H_MUM_TURN[0] else KETTLE + Vector((0, 0, 0.2))
    else:
        lookM = MPH.matrix_world.translation
    if S["L10"] <= t < DIVE + 0.3 and camp is not None: lookM = camp                                # "Oi, camera"
    elif S["L15"] <= t < E["L15"] and camp is not None: lookM = camp                                # teacher mode, down the lens
    elif t >= T_DOOR: lookM = head_of("JESS") if t >= T_DOOR + 0.3 else Vector((-2.5, 0.6, 1.5))
    if S["L23"] <= t: lookM = head_of("JESS")
    look_at(M_, lookM, 0.85); hM = head_of("MUM")
    if walking_out is not None:
        hJ, hY = head_of("JESS"), head_of("YOU")
        if walking_out: look_at(J, hJ + Vector((-2, 0, 0)), 0.5); look_at(Y, hJ, 0.6)
        else:
            look_at(J, hM, 0.85); look_at(Y, hJ if not (T_CLICK <= t < T_CLICK + 0.8) else KETTLE + Vector((0, 0, 0.15)), 0.85)
        wear_head(BOBBLE, J, 0.2); BOBBLE.scale = (0.9, 0.9, 0.9)
        chJ = bone_world(J["arm"], "Bip01 Spine2"); FJ, RJ = body_frame(J)
        # Jess: the present in both hands; drops it on "MUM!"; then hands on hips / pointing / clapping
        if t < T_DROP:
            gp = chJ + FJ * 0.3 + Vector((0, 0, -0.12)); GIFT.location = gp; GIFT.rotation_euler = (0, 0, math.atan2(FJ.y, FJ.x))
            hand_to(J, "L", gp - RJ * 0.17, (0, 0, -0.5)); hand_to(J, "R", gp + RJ * 0.17, (0, 0, -0.5))
        else:
            k = clamp((t - T_DROP) / 0.35); gp0 = chJ + FJ * 0.3 + Vector((0, 0, -0.12))
            GIFT.location = Vector((gp0.x + FJ.x * 0.25 * k, gp0.y + FJ.y * 0.25 * k, max(0.11, gp0.z - 4.9 * (t - T_DROP) ** 2)))
            GIFT.rotation_euler = (0, math.radians(18 * k), math.atan2(FJ.y, FJ.x))
            if S["L22"] <= t < E["L22"] + 0.2:
                hand_to(J, "R", chJ + FJ * 0.25 + RJ * 0.06 + Vector((0, 0, -0.08 + 0.03 * math.sin(t * 20))), (0, 0, -0.5))
                hand_to(J, "L", chJ + FJ * 0.25 - RJ * 0.06 + Vector((0, 0, -0.08 + 0.03 * math.sin(t * 20))), (0, 0, -0.5))
            elif S["L17"] <= t < E["L17"]:
                hand_to(J, "R", chJ + FJ * 0.45 + RJ * 0.1 + Vector((0, 0, 0.18)), (0, 0, -0.5))
        # You: the gift bag in her right hand
        chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y)
        bp = chY + RY * 0.22 + FY * 0.05 + Vector((0, 0, -0.36)); hand_to(Y, "R", bp, (0, 0, -0.4)); GBAG.location = bp + Vector((0, 0, -0.04))
        GBAG.rotation_euler = (0, 0, math.atan2(FY.y, FY.x))
    else:
        for o_ in (BOBBLE, GIFT, GBAG): o_.location = OFFSTAGE
    # ---------------- Mum's hands: the phone in her left hand; the right hand acts every beat
    read_p = chM + FM * 0.32 + RM * 0.02 + Vector((0, 0, 0.06))
    if t < H_MUM_TURN[0]:
        hold(M_, "L", MPH, chM + FM * 0.3 + Vector((0, 0, 0.05)), hM + Vector((0, 0, 0.02)))
    elif S["L19"] - 0.3 <= t:
        hold(M_, "L", MPH, chM + FM * 0.14 - RM * 0.16 + Vector((0, 0, -0.18)), hM + Vector((0, 0, 0.6)))   # lowered: she's done
    else:
        hold(M_, "L", MPH, read_p, hM + Vector((0, 0, 0.02)))
    p, n, up = phone_nup(MPH)
    thumb = p + RM * 0.035 + n * 0.025 - up * 0.03
    rest = chM + RM * 0.2 + FM * 0.03 + Vector((0, 0, -0.38))
    if S["L04"] - 0.2 <= t < E["L04"]:           # tapping the screen: "I know how phones work"
        hand_to(M_, "R", thumb + n * (0.012 * max(0.0, math.sin(t * 14))), (0, 0, -0.5))
    elif S["L05"] - 0.1 <= t < E["L05"] + 0.4:  # hand on her chest
        hand_to(M_, "R", chM + FM * 0.13 + RM * 0.03 + Vector((0, 0, 0.04)), (0, 0, -0.5))
    elif T_BANK - 0.3 <= t < FROZEN[1] + 0.2:     # thumb held on SEND
        hand_to(M_, "R", thumb, (0, 0, -0.5))
    elif S["L10"] <= t < DIVE and camp is not None:   # points at the lens
        hand_to(M_, "R", chM + (camp - chM).normalized() * 0.5 + Vector((0, 0, 0.08)), (0, 0, -0.5))
    elif FROZEN[1] + 0.2 <= t < CALL[1]:          # the thumb lifts... and taps video call
        tap = max(0.0, 1 - abs(t - (CALL[0] - 0.15)) / 0.12)
        hand_to(M_, "R", thumb + n * (0.06 - 0.04 * tap), (0, 0, -0.5))
    elif S["L14"] - 0.1 <= t < E["L14"] + 0.3:    # counting the red flags on her fingers
        k = 0
        for wd in ("broken", "lost", "urgent"):
            if t >= W("L14", wd) - 0.1: k += 1
        hand_to(M_, "R", chM + FM * 0.32 + RM * 0.12 + Vector((0, 0, 0.12 + 0.03 * k)), (0, 0, -0.5)); curl(M_["arm"], 70 - 20 * k, ("R",))
    elif S["L15"] <= t < E["L15"]:                # teacher: a wagging finger
        hand_to(M_, "R", chM + FM * 0.3 + RM * 0.14 + Vector((0, 0, 0.2 + 0.03 * math.sin(t * 16))), (0, 0, -0.5))
    elif S["L16"] - 0.2 <= t < FWD[1]:            # forwards the text
        hand_to(M_, "R", thumb + n * 0.01, (0, 0, -0.5))
    elif S["L19"] - 0.3 <= t:                     # a mince pie: up to her mouth on "Sorted it", then points at Jess on "Jessica"
        mouth = hM + FM * 0.1 + Vector((0, 0, -0.1))
        if t < E["L19"] + 0.2:
            k = ramp(t, S["L19"] - 0.3, T_BITE); pp = (chM + FM * 0.3 + RM * 0.1 + Vector((0, 0, -0.1))).lerp(mouth, k * (1 - ramp(t, T_BITE + 0.3, E["L19"])))
        else:
            pp = chM + FM * 0.3 + RM * 0.15 + Vector((0, 0, -0.08))
        if S["L20"] <= t < E["L20"] + 0.4:
            pp = chM + (head_of("JESS") - chM).normalized() * 0.48 + Vector((0, 0, 0.06))
        PIE.location = pp + Vector((0, 0, 0.02)); hand_to(M_, "R", pp, (0, 0, -0.5))
    else:
        hand_to(M_, "R", rest, (0, 0, -0.4))
    if not (S["L19"] - 0.3 <= t): PIE.location = OFFSTAGE
    # ---------------- the back door, the kettle light
    DOOR.rotation_euler = (0, 0, math.radians(-100 * (ease(ramp(t, T_DOOR, T_DOOR + 0.18)) - 0.1 * math.sin(clamp((t - T_DOOR - 0.18) / 0.4) * math.pi) * (t > T_DOOR + 0.18))))
    KLIGHT.hide_render = t >= T_CLICK
    # ---------------- screens + faces
    show(MPH_TX, *screen_mum(t))
    set_face(M_, t, "MUM", [[0, "happy", 0.5], [S["L02"], "happy", 0.8], [S["L03"], "puzzled", 0.9], [W("L03", "mumsie", end=True), "sweet", 1],
                            [S["L04"], "proud", 1], [S["L05"], "worried", 1], [S["L07"], "shock", 0.9], [S["L08"], "worried", 0.8],
                            [S["L09"], "suspicious", 1], [S["L10"], "angry", 0.8], [T_BACK, "suspicious", 1], [S["L13"] + 0.6, "focused", 1],
                            [S["L14"], "angry", 0.7], [S["L15"], "helpful", 0.9], [T_DOOR, "surprised", 0.7], [S["L19"], "smug", 1],
                            [S["L20"], "suspicious", 1], [S["L23"], "incredulous", 0.9]], lips=True)
    if walking_out is not None:
        set_face(J, t, "JESS", [[0, "happy", 0.6], [T_DOOR, "panic", 1], [S["L19"], "surprised", 0.9], [S["L21"], "dread", 1],
                                [S["L22"], "excited", 1], [S["L23"], "incredulous", 0.8]], lips=True)
        set_face(Y, t, "YOU", [[0, "happy", 0.5], [T_DOOR, "panic", 0.9], [T_CLICK, "shock", 1], [T_CLICK + 0.6, "surprised", 0.7],
                               [S["L21"], "smug", 0.6], [S["L23"], "incredulous", 0.9]], lips=True)
    bpy.context.view_layer.update()

# =====================================================================================================================
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8; cam.data.clip_start = 0.01
cam.data.clip_end = 300.0
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 70; fill_d.size = 2.0; fill_d.color = (1.0, 0.9, 0.8); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
MIN_HEAD = 0.17
def clear_of_heads(p, tg, who):
    for w in who:
        h = head_of(w)
        if (p - h).length >= MIN_HEAD: continue
        lo, hi = 0.15, 1.0
        for _ in range(24):
            mid = (lo + hi) / 2
            if (tg + (p - tg) * mid - h).length >= MIN_HEAD: lo = mid
            else: hi = mid
        p = tg + (p - tg) * lo
    return p
def set_cam(t):
    name, t0, t1, fn = shot_at(t); r = fn(t); p, tg, lens, foc = r[:4]
    p0 = p
    if name not in CLOSE:
        p = clear_of_heads(p, tg, ("HOOD",) if name in DEN_SHOTS else ("MUM", "YOU", "JESS"))
    k = (p - tg).length / max(1e-4, (p0 - tg).length); lens *= k ** 0.8
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = 5.6 if name in CLOSE else 2.8
    fill_d.energy = 22 if name in DEN_SHOTS else 70
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
for clip in ("f_idle_neutral_01", "f_idle_nervous_01", "f_idle_breathe_01", "f_gestic_talk_angry_02", "f_gestic_talk_excited_01",
             "f_walk_neutral_01", "f_walk_fast_01", "m_idle_neutral_01", SIT): bake(clip)
sc.frame_set(1)

def hidden_span(t): return next((s for s in INSERT_SPANS if s[0] <= t < s[1]), None)
def render_frame(f, path, samples=None):
    t = f / FPS
    set_frame(t); set_cam(t); set_frame(t, cam.location.copy()); shot = set_cam(t)    # pass 2: looks that aim at the lens
    sc.render.filepath = os.path.abspath(path)
    sc.cycles.samples = samples or a.samples
    if hidden_span(t): sc.cycles.samples = 4                                           # covered by the 2D inserts
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = "build/p5_test"; os.makedirs(od, exist_ok=True)
    for name, t0, t1, fn in SHOTS:
        if a.shots and name not in a.shots: continue
        if name in ("ins1", "ins2", "ins3", "ins4", "dive", "frozen", "call", "ins5", "cancel", "fwd") and not a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    os.makedirs(a.out, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(a.out, f"{f:04d}.png"))
elif a.one is not None:
    os.makedirs(a.out, exist_ok=True); render_frame(a.one, os.path.join(a.out, f"{a.one:04d}.png"))
else:
    os.makedirs(a.out, exist_ok=True); f0, f1 = a.frames
    print(f"Part 5: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    import shutil
    for f in range(max(f0, 0), min(f1, F_END), a.step):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        hs = hidden_span(f / FPS)
        if hs and f % 12 and f - 1 >= 0 and hidden_span((f - 1) / FPS) == hs and os.path.exists(os.path.join(a.out, f"{f - 1:04d}.png")):
            shutil.copyfile(os.path.join(a.out, f"{f - 1:04d}.png"), p); continue     # a still is enough under an insert
        render_frame(f, p)
