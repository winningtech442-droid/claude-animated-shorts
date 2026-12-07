"""parcel_scene.py: the Phoneverse standalone "Never a Parcel" (8 Dec). Blender 5 / bpy, Cycles CPU. Same rig, faces and lip
sync as the series (rig.py), timed to this video's voice timeline (drafts/phoneverse-never-a-parcel/audio/out).
Global frame numbers from 0. Cast: You (the page), the Texter (new face, Male_Adult_05), a delivery driver, her neighbour.

Sets (far apart in one Blender scene):
  DOOR    (origin)    a terraced street on a grey December morning. Her front door at x=0 in the house front (y=0), the hall
                      behind it (+y), the step and the front path in front (-y), the pavement at y -3.6..-5.6, the road
                      beyond. The neighbour's door at x=5.
  KITCHEN (200, 0)    her kitchen: the counter along the back wall (y=+0.85), the window over the sink, the back door at x=+2.3
                      with her boots beside it (they came on Friday), the kettle.
  BOXROOM (0, 200)    the Texter's box room: a desk with a laptop, a row of cheap phones, a mug of tea, fairy lights.

v8 cold open: frame 1, the front door is already flying open; she sprints down the hall at the lens and skids on the wet
step; her phone flies out of her hand at the camera in slow motion, "Sorry we missed you" on it; she snatches it back out of
the air and looks up an empty street. There was never a parcel.

  .venv/bin/python render/parcel_scene.py --test                 # one still per shot -> build/parcel_test/
  .venv/bin/python render/parcel_scene.py --frames 0 1600        # a range (resumable) -> build/parcel/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-never-a-parcel", "audio", "out")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403  (resets Blender to an empty scene)
import parcel_ui as UI

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--one", type=int); ap.add_argument("--frames", nargs=2, type=int)
ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=12); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--step", type=int, default=1); ap.add_argument("--out", default="build/parcel"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json")))
TL = {r["id"]: r for r in TLR}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def W(line, word, nth=0, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–:")
    hits = [x for x in WORDS if x["line"] == line and k(x) == word]
    if not hits: return S[line] if not end else E[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
T_END = E["L21"] + 0.45
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)

EXPR.update({
    "worried": {"browInnerUp": 0.75, "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25, "mouthPressLeft": 0.2, "mouthPressRight": 0.2},
    "deflated": {"browInnerUp": 0.55, "eyeSquintLeft": 0.2, "eyeSquintRight": 0.2, "mouthFrownLeft": 0.5, "mouthFrownRight": 0.5, "mouthRollLower": 0.2},
    "grin": {"mouthSmileLeft": 0.45, "mouthSmileRight": 0.45, "cheekSquintLeft": 0.25, "cheekSquintRight": 0.25, "browDownLeft": 0.15, "browDownRight": 0.15},
    "flat": {"mouthPressLeft": 0.5, "mouthPressRight": 0.5, "eyeSquintLeft": 0.25, "eyeSquintRight": 0.25, "browDownLeft": 0.2, "browDownRight": 0.2},
    "delight": {"mouthSmileLeft": 0.8, "mouthSmileRight": 0.8, "browInnerUp": 0.4, "cheekSquintLeft": 0.35, "cheekSquintRight": 0.35},
    "dawning": {"browInnerUp": 0.8, "eyeWideLeft": 0.4, "eyeWideRight": 0.4, "jawOpen": 0.08, "mouthFrownLeft": 0.2, "mouthFrownRight": 0.2},
})
AU_ADD.update({
    "worried": {"AU_01_InnerBrowRaiser": 0.9, "AU_15_LipCornerDepressor": 0.3, "AU_24_LipPressor": 0.3},
    "deflated": {"AU_01_InnerBrowRaiser": 0.7, "AU_15_LipCornerDepressor": 0.8, "AU_43_EyesClosed": 0.2},
    "grin": {"AU_12_LipCornerPuller": 0.45, "AU_06_CheekRaiser": 0.35},
    "flat": {"AU_24_LipPressor": 0.6, "AU_04_BrowLowerer": 0.3},
    "delight": {"AU_12_LipCornerPuller": 0.9, "AU_06_CheekRaiser": 0.6, "AU_01_InnerBrowRaiser": 0.3},
    "dawning": {"AU_01_InnerBrowRaiser": 0.9, "AU_05_UpperLidRaiser": 0.5, "AU_26_JawDrop": 0.15},
})

# =====================================================================================================================
# props and helpers (as in tm_scene.py)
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
    p = os.path.join(UIC, "pc_" + key.replace(" ", "_") + ".png")
    if not os.path.exists(p):
        im = make().convert("RGB"); im.resize(size).save(p)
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
def black_screen(tx): show(tx, "off", lambda: Image.new("RGB", (54, 96), (4, 4, 6)), size=(54, 96))
from PIL import Image

YPH, YPH_TX = make_phone("youphone", (0.15, 0.55, 0.6))          # her phone (teal case)
TPH, TPH_TX = make_phone("tphone", (0.75, 0.75, 0.78))           # the cheap phone he jabs at
CARDP = box("bankcard", (0.0856, 0.054, 0.0015), (0, 0, -80), mat("cardm", (0.08, 0.25, 0.65), 0.35, 0.2), bevel=0.002)
box("card_strip", (0.0856, 0.012, 0.0005), (0, 0.012, -0.0009), mat("card_strip", (0.02, 0.02, 0.02), 0.4), parent=CARDP)
box("card_chip", (0.012, 0.01, 0.0005), (-0.025, -0.005, 0.0009), mat("card_chip", (0.85, 0.7, 0.3), 0.3, 0.9), parent=CARDP)
PARCEL = box("parcel", (0.34, 0.26, 0.22), (0, 0, -80), mat("parcelm", (0.55, 0.38, 0.2), 0.85), bevel=0.01)
box("parcel_tape", (0.345, 0.06, 0.225), (0, 0, 0), mat("tapem", (0.8, 0.72, 0.5), 0.5), parent=PARCEL)

Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.55, 0.63, 0.78, 1); bg.inputs[1].default_value = 0.9
metal = mat("metal", (0.08, 0.08, 0.08), 0.4, 0.9)
white = mat("white", (0.85, 0.85, 0.82), 0.6)

# =====================================================================================================================
# DOOR (origin): house front in the plane y=0 (facing -y), her door at x=0, the neighbour's at x=5
FZ = 0.16                                   # the step and the hall floor level
brick = noise_mat("d_brick", (0.42, 0.2, 0.15), (0.5, 0.26, 0.19), 60, 0.85)
box("d_front_l", (6.45, 0.3, 7.0), (-3.775, 0.15, 3.5), brick)
box("d_front_r", (8.45, 0.3, 7.0), (4.775, 0.15, 3.5), brick)
box("d_front_top", (1.1, 0.3, 4.85), (0, 0.15, 2.175 + 2.425), brick)
for x_ in (-0.52, 0.52): box("d_jamb", (0.06, 0.32, 2.16), (x_, 0.15, 1.08 + 0.05), white)
box("d_lintel", (1.16, 0.32, 0.08), (0, 0.15, 2.2), white)
box("d_fanlight", (0.8, 0.04, 0.2), (0, -0.01, 2.42), emit_mat("d_fan", (0.45, 0.35, 0.22), 0.5))
# her door: hinged at x=-0.45 on the hall side, opens inward (+y) as the angle goes up
DOOR = empty("door_hinge", (-0.45, 0.06, FZ))
doorm = mat("d_doorm", (0.07, 0.16, 0.28), 0.35)
box("d_door", (0.9, 0.05, 1.98), (0.45, 0, 0.99), doorm, bevel=0.01, parent=DOOR)
for zz in (0.55, 1.35):
    box("d_panel", (0.62, 0.012, 0.55), (0.45, -0.03, zz), mat("d_panm", (0.06, 0.14, 0.25), 0.35), parent=DOOR)
box("d_letterbox", (0.26, 0.015, 0.06), (0.45, -0.035, 1.0), mat("d_brass", (0.75, 0.55, 0.2), 0.25, 0.9), parent=DOOR)
cyl("d_knob", 0.035, 0.05, (0.78, -0.05, 1.0), mat("d_brass2", (0.75, 0.55, 0.2), 0.25, 0.9), rot=(math.radians(90), 0, 0), parent=DOOR)
box("d_number", (0.12, 0.012, 0.16), (0.45, -0.035, 1.68), mat("d_brass3", (0.75, 0.55, 0.2), 0.25, 0.9), parent=DOOR)
def door_angle(deg): DOOR.rotation_euler = (0, 0, math.radians(deg))
# the step (wet), the mat, the path, the front gardens, the low walls
wet = noise_mat("d_wet", (0.28, 0.27, 0.27), (0.34, 0.33, 0.33), 18, 0.12)
box("d_step", (1.3, 0.55, FZ), (0, -0.275, FZ / 2), wet)
box("d_mat", (0.7, 0.4, 0.02), (0, -0.3, FZ + 0.01), noise_mat("d_matm", (0.35, 0.24, 0.12), (0.45, 0.32, 0.16), 60, 0.95))
box("d_path", (1.1, 3.05, 0.04), (0, -2.07, 0.02), noise_mat("d_pathm", (0.32, 0.3, 0.3), (0.4, 0.38, 0.37), 10, 0.25))
box("d_garden", (14, 3.05, 0.02), (1.5, -2.07, 0.01), noise_mat("d_gardm", (0.16, 0.22, 0.12), (0.22, 0.28, 0.15), 30, 0.9))
wallm = noise_mat("d_wallm", (0.4, 0.19, 0.14), (0.47, 0.24, 0.18), 60, 0.85)
for x0, x1 in ((-6.5, -0.6), (0.6, 4.4), (5.6, 9.0)):
    box("d_lowwall", (x1 - x0, 0.22, 0.7), ((x0 + x1) / 2, -3.6, 0.35), wallm)
box("d_hedge", (0.5, 3.0, 0.8), (2.5, -2.05, 0.4), noise_mat("d_hedgem", (0.06, 0.14, 0.05), (0.1, 0.2, 0.08), 25, 0.9))
box("d_bin", (0.6, 0.6, 1.05), (-1.6, -1.2, 0.52), mat("d_binm", (0.12, 0.16, 0.12), 0.6), bevel=0.03)
# the neighbour's door, step and path
box("n_door", (0.9, 0.06, 1.98), (5.0, -0.02, FZ + 0.99), mat("n_doorm", (0.45, 0.06, 0.08), 0.35), bevel=0.01)
box("n_step", (1.3, 0.55, FZ), (5.0, -0.275, FZ / 2), wet)
box("n_path", (1.1, 3.05, 0.04), (5.0, -2.07, 0.02), noise_mat("n_pathm", (0.32, 0.3, 0.3), (0.4, 0.38, 0.37), 10, 0.25))
box("n_wreath_o", (0.34, 0.04, 0.34), (5.0, -0.06, FZ + 1.5), mat("n_wreath", (0.06, 0.2, 0.08), 0.9), bevel=0.12)
# windows: the bays downstairs, sash windows upstairs (dim; a little warm light inside)
winm = glass_mat("d_win", (0.45, 0.5, 0.58)); innerw = emit_mat("d_inner", (1.0, 0.82, 0.6), 0.6)
for x_ in (-2.2, 2.2 + 0.4, 7.2):
    box("d_bay_in", (1.6, 0.05, 1.4), (x_, 0.02, 1.55), innerw); box("d_bay", (1.7, 0.1, 1.5), (x_, -0.03, 1.55), winm)
    box("d_sill", (1.8, 0.2, 0.08), (x_, -0.08, 0.8), white)
for x_ in (-2.2, 0.0, 2.6, 5.0, 7.2):
    box("d_up_in", (0.9, 0.05, 1.3), (x_, 0.02, 4.4), innerw); box("d_up", (1.0, 0.1, 1.4), (x_, -0.03, 4.4), winm)
# pavement, kerb, road, parked cars, the terrace opposite
PV = 0.12
box("p_pave", (40, 2.0, PV), (2, -4.6, PV / 2), noise_mat("p_pavem", (0.3, 0.3, 0.31), (0.38, 0.38, 0.39), 14, 0.3))
box("p_kerb", (40, 0.15, PV + 0.02), (2, -5.6, (PV + 0.02) / 2), mat("p_kerbm", (0.5, 0.5, 0.5), 0.6))
box("p_road", (40, 10, 0.05), (2, -10.6, -0.025), mat("p_roadm", (0.07, 0.07, 0.08), 0.2))
carc = [(0.08, 0.12, 0.2), (0.4, 0.4, 0.42), (0.5, 0.06, 0.06), (0.9, 0.9, 0.9), (0.05, 0.05, 0.05)]
for i, x_ in enumerate((-9, -4.0, 9.5, 14.0)):
    box(f"p_car{i}", (4.2, 1.85, 1.0), (x_, -6.7, 0.55), mat(f"p_carm{i}", carc[i % 5], 0.2, 0.5), bevel=0.18)
    box(f"p_carroof{i}", (2.2, 1.6, 0.5), (x_ - 0.2, -6.7, 1.25), glass_mat(f"p_carg{i}", (0.2, 0.25, 0.3)), bevel=0.12)
box("o_pave", (40, 2.0, PV), (2, -16.6, PV / 2), noise_mat("o_pavem", (0.3, 0.3, 0.31), (0.38, 0.38, 0.39), 14, 0.3))
for i in range(9):
    x_ = -16 + i * 5.0; box("o_house", (5.0, 2.0, 7.5), (x_, -18.6, 3.75), [brick, mat(f"o_paint{i % 3}", [(0.85, 0.82, 0.74), (0.62, 0.7, 0.72), (0.8, 0.72, 0.6)][i % 3], 0.8)][i % 2])
    for (wx, wz, ww, wh) in ((x_ - 1.2, 1.6, 1.6, 1.4), (x_ - 1.2, 4.6, 1.0, 1.3), (x_ + 1.2, 4.6, 1.0, 1.3)):
        bbox((ww + 0.14, 0.05, wh + 0.14), (wx, -17.57, wz), white)
        bbox((ww, 0.06, wh), (wx, -17.55, wz), innerw if (i + int(wz)) % 3 == 0 else mat("o_glass", (0.12, 0.14, 0.18), 0.1))
    bbox((0.9, 0.06, 2.0), (x_ + 1.2, -17.58, 1.15), mat(f"o_door{i % 4}", [(0.1, 0.1, 0.12), (0.4, 0.06, 0.08), (0.06, 0.2, 0.12), (0.2, 0.2, 0.35)][i % 4], 0.4))
flush_batches()
SUN = bpy.data.lights.new("sun", "SUN"); SUN.energy = 2.2; SUN.color = (1.0, 0.86, 0.7); SUN.angle = math.radians(3)
so = bpy.data.objects.new("sun", SUN); col.objects.link(so); so.rotation_euler = (math.radians(62), 0, math.radians(-35))
lamp("d_fill", "AREA", (1, -9, 4), 400, (0.7, 0.78, 1.0), 10.0, (0, 0, 1))
# the hall behind the door
box("h_floor", (1.0, 3.6, 0.04), (0, 1.9, FZ - 0.02), noise_mat("h_floorm", (0.35, 0.22, 0.12), (0.42, 0.27, 0.15), 8, 0.4))
for x_ in (-0.52, 0.52): box("h_wall", (0.04, 3.6, 2.6), (x_, 1.9, FZ + 1.3), mat("h_wallm", (0.7, 0.66, 0.58), 0.9))
box("h_ceil", (1.1, 3.6, 0.05), (0, 1.9, FZ + 2.4), white); box("h_back", (1.1, 0.05, 2.6), (0, 3.7, FZ + 1.3), mat("h_backm", (0.55, 0.5, 0.42), 0.9))
for i in range(6): box("h_stair", (0.5, 0.26, 0.18), (0.24, 2.0 + 0.26 * i, FZ + 0.09 + 0.18 * i), mat("h_stairm", (0.45, 0.32, 0.2), 0.6))
lamp("h_light", "POINT", (0, 1.6, FZ + 2.2), 60, (1.0, 0.78, 0.5), 0.15)
box("h_coat", (0.35, 0.12, 0.8), (-0.45, 1.2, FZ + 1.3), mat("h_coatm", (0.25, 0.1, 0.08), 0.95))

# =====================================================================================================================
# KITCHEN (200, 0): counter along the back wall; she stands at y~0.25 facing +y (the counter) or -y (the lens)
OK = Vector((200, 0, 0))
box("k_floor", (6, 5, 0.1), OK + Vector((0, 0, -0.05)), brick_mat("k_floorm", (0.75, 0.72, 0.68), (0.7, 0.67, 0.62), (0.5, 0.48, 0.45), 4.0, 0.4))
box("k_back", (6, 0.1, 2.8), OK + Vector((0, 1.25, 1.4)), mat("k_backm", (0.78, 0.76, 0.7), 0.9))
box("k_tiles", (3.4, 0.03, 0.6), OK + Vector((0, 1.19, 1.25)), brick_mat("k_tilem", (0.85, 0.88, 0.86), (0.8, 0.84, 0.82), (0.6, 0.6, 0.6), 12.0, 0.25))
box("k_side", (0.1, 5, 2.8), OK + Vector((2.4, 0, 1.4)), mat("k_sidem", (0.72, 0.7, 0.64), 0.9))
box("k_side2", (0.1, 5, 2.8), OK + Vector((-2.6, 0, 1.4)), mat("k_sidem2", (0.7, 0.68, 0.62), 0.9))
box("k_ceil", (6, 5, 0.1), OK + Vector((0, 0, 2.85)), white)
box("k_window", (1.3, 0.06, 0.9), OK + Vector((0, 1.2, 1.85)), emit_mat("k_winm", (0.75, 0.82, 0.95), 2.2))
box("k_counter", (3.4, 0.6, 0.88), OK + Vector((0, 0.9, 0.44)), mat("k_counterm", (0.2, 0.32, 0.3), 0.5), bevel=0.01)
box("k_top", (3.5, 0.66, 0.04), OK + Vector((0, 0.88, 0.9)), noise_mat("k_topm", (0.75, 0.72, 0.66), (0.82, 0.8, 0.74), 25, 0.3))
box("k_sink", (0.6, 0.4, 0.02), OK + Vector((0, 0.9, 0.925)), mat("k_sinkm", (0.7, 0.7, 0.72), 0.2, 0.9))
box("k_upper", (3.4, 0.35, 0.7), OK + Vector((0, 1.02, 2.35)), mat("k_upperm", (0.2, 0.32, 0.3), 0.5), bevel=0.01)
KETTLE = cyl("k_kettle", 0.09, 0.22, OK + Vector((0.85, 0.95, 1.03)), mat("k_kettlem", (0.75, 0.75, 0.78), 0.2, 0.9), verts=20)
cyl("k_mugk", 0.045, 0.1, OK + Vector((-0.6, 0.8, 0.97)), mat("k_mugkm", (0.85, 0.25, 0.2), 0.4), verts=16)
box("k_fridge", (0.7, 0.65, 1.8), OK + Vector((-2.15, 0.85, 0.9)), mat("k_fridgem", (0.88, 0.88, 0.86), 0.3), bevel=0.02)
box("k_backdoor", (0.06, 0.9, 2.0), OK + Vector((2.33, -0.3, 1.0)), mat("k_bdoorm", (0.85, 0.85, 0.82), 0.5))
box("k_bdglass", (0.07, 0.5, 0.8), OK + Vector((2.32, -0.3, 1.5)), emit_mat("k_bdg", (0.75, 0.82, 0.95), 1.5))
BOOTS_AT = OK + Vector((2.0, 0.45, 0))
for dy in (-0.07, 0.07):   # her new boots by the back door (they came on Friday): sole, foot, shaft
    b = BOOTS_AT + Vector((0, dy, 0)); bm = mat("k_bootm", (0.3, 0.17, 0.08), 0.5)
    box("k_boot_sole", (0.27, 0.1, 0.03), b + Vector((0.03, 0, 0.015)), mat("k_solem", (0.05, 0.04, 0.03), 0.7))
    box("k_boot_foot", (0.25, 0.095, 0.08), b + Vector((0.03, 0, 0.07)), bm, bevel=0.03)
    box("k_boot_shaft", (0.11, 0.1, 0.26), b + Vector((-0.05, 0, 0.21)), bm, bevel=0.03)
box("k_bootbox", (0.4, 0.28, 0.14), OK + Vector((1.95, 0.85, 0.07)), mat("k_bbox", (0.55, 0.38, 0.2), 0.85))   # its box, opened
lamp("k_winlight", "AREA", OK + Vector((0, 1.0, 1.9)), 120, (0.8, 0.86, 1.0), 1.2, OK + Vector((0, -0.5, 1.2)))
lamp("k_front", "AREA", OK + Vector((0, -2.0, 2.3)), 110, (1.0, 0.92, 0.82), 3.0, OK + Vector((0, 0.4, 1.2)))
lamp("k_ceilinglight", "POINT", OK + Vector((0, 0, 2.6)), 80, (1.0, 0.85, 0.65), 0.3)
PH_COUNTER = OK + Vector((0.25, 0.72, 0.925))

# =====================================================================================================================
# BOXROOM (0, 200): the Texter sits facing +x at the desk; the window behind the desk (x=+1.7)
OB = Vector((0, 200, 0))
box("b_floor", (5, 5, 0.1), OB + Vector((0, 0, -0.05)), noise_mat("b_floorm", (0.25, 0.22, 0.2), (0.3, 0.27, 0.24), 30, 0.95))
box("b_wall_x", (0.1, 5, 2.6), OB + Vector((1.75, 0, 1.3)), mat("b_wallm", (0.55, 0.5, 0.44), 0.9))
box("b_wall_y", (5, 0.1, 2.6), OB + Vector((0, 1.6, 1.3)), mat("b_wallm2", (0.5, 0.46, 0.4), 0.9))
box("b_ceil", (5, 5, 0.1), OB + Vector((0, 0, 2.65)), mat("b_ceilm", (0.6, 0.58, 0.54), 0.9))
box("b_window", (0.05, 1.2, 1.0), OB + Vector((1.69, 0.55, 1.55)), emit_mat("b_winm", (0.7, 0.78, 0.92), 2.0))
for dy in (-0.15, 1.25): box("b_curtain", (0.06, 0.32, 1.5), OB + Vector((1.62, dy, 1.5)), mat("b_curtm", (0.2, 0.3, 0.2), 0.95))
FAIRY = [emit_mat(f"b_fairy{i}", c, 6) for i, c in enumerate(((1.0, 0.3, 0.3), (0.3, 1.0, 0.4), (1.0, 0.85, 0.3), (0.4, 0.6, 1.0)))]
for i in range(16): bsphere(0.018, OB + Vector((1.68, -0.4 + 0.12 * i, 2.15 + 0.06 * math.sin(i * 0.9))), FAIRY[i % 4], seg=6)
flush_batches()
DESK_X = 1.0; DZ = 0.75
box("b_desk", (0.7, 1.3, 0.04), OB + Vector((DESK_X, 0.2, DZ - 0.02)), mat("b_deskm", (0.5, 0.36, 0.22), 0.5))
for dx, dy in ((-0.3, -0.4), (0.3, -0.4), (-0.3, 0.8), (0.3, 0.8)): tube("b_dleg", OB + Vector((DESK_X + dx, dy, 0)), OB + Vector((DESK_X + dx, dy, DZ - 0.04)), 0.02, metal)
LAP = OB + Vector((DESK_X - 0.05, 0.1, DZ))
box("b_lapbase", (0.24, 0.34, 0.016), LAP + Vector((0, 0, 0.008)), mat("b_lapm", (0.2, 0.2, 0.22), 0.3, 0.7), bevel=0.004)
LAPSCR_M, LAPSCR_TX = img_mat("lapscr", 1.4)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); LS = bpy.context.active_object; LS.name = "lapscr"; LS.scale = (0.33, 0.206, 1)
bpy.ops.object.transform_apply(scale=True); LS.data.materials.append(LAPSCR_M)
LS.location = LAP + Vector((0.12, 0, 0.11)); LS.rotation_euler = (math.radians(90), 0, math.radians(-90)); LS.rotation_euler.rotate_axis("X", math.radians(-12))
bk = box("b_lapback", (0.33, 0.206, 0.008), (0, 0, 0), mat("b_lapbm", (0.2, 0.2, 0.22), 0.3, 0.7)); bk.parent = LS; bk.location = (0, 0, -0.007)
lamp("b_lapglow", "AREA", LAP + Vector((-0.05, 0, 0.2)), 6, (0.55, 0.7, 1.0), 0.3, LAP + Vector((-0.6, 0, 0.45)), shadow=False)
# the row of cheap sender phones, screens up, on the desk to his left (+y)
ROW = []
for i in range(6):
    ph, tx = make_phone(f"rowph{i}", [(0.1, 0.1, 0.12), (0.8, 0.8, 0.82), (0.3, 0.3, 0.35)][i % 3])
    ph.location = OB + Vector((DESK_X - 0.24 + 0.1 * (i % 3), 0.48 + 0.19 * (i // 3), DZ + 0.006)); ph.rotation_euler = (0, 0, math.radians(4 * (i - 2)))
    ROW.append((ph, tx))
TPH_DESK = OB + Vector((DESK_X - 0.25, -0.3, DZ + 0.006))
MUG = cyl("b_mug", 0.045, 0.1, (0, 0, 0), mat("b_mugm", (0.92, 0.92, 0.9), 0.4), verts=16)
MUG_DESK = OB + Vector((DESK_X + 0.05, -0.38, DZ + 0.05))
tube("b_lamppost", OB + Vector((DESK_X + 0.25, -0.5, DZ)), OB + Vector((DESK_X + 0.2, -0.45, DZ + 0.45)), 0.012, metal)
cyl("b_lampshade", 0.08, 0.1, OB + Vector((DESK_X + 0.12, -0.4, DZ + 0.45)), emit_mat("b_shade", (1.0, 0.72, 0.4), 3), verts=16)
lamp("b_desklamp", "POINT", OB + Vector((DESK_X + 0.1, -0.37, DZ + 0.38)), 40, (1.0, 0.7, 0.42), 0.1)
box("b_bed", (2.0, 0.95, 0.45), OB + Vector((-1.0, 1.05, 0.225)), mat("b_bedm", (0.3, 0.2, 0.18), 0.9), bevel=0.06)
box("b_duvet", (1.6, 0.98, 0.12), OB + Vector((-1.2, 1.05, 0.5)), mat("b_duvm", (0.55, 0.15, 0.15), 0.95), bevel=0.05)
CHAIR = OB + Vector((DESK_X - 0.6, 0.1, 0))
box("b_chseat", (0.45, 0.45, 0.05), CHAIR + Vector((0, 0, 0.47)), mat("b_chm", (0.05, 0.05, 0.06), 0.6))
box("b_chback", (0.05, 0.42, 0.5), CHAIR + Vector((-0.23, 0, 0.78)), mat("b_chm2", (0.05, 0.05, 0.06), 0.6))
cyl("b_chpost", 0.03, 0.45, CHAIR + Vector((0, 0, 0.225)), metal)
lamp("b_fill", "AREA", OB + Vector((-1.2, -1.6, 2.0)), 80, (0.8, 0.82, 1.0), 2.0, OB + Vector((0.4, 0.1, 1.0)))
lamp("b_winlight", "AREA", OB + Vector((1.5, 0.55, 1.55)), 60, (0.75, 0.82, 1.0), 1.0, OB + Vector((0.4, 0.1, 1.1)))

# =====================================================================================================================
# cast
C = {"YOU": load_char("Female_Adult_01", True, "tex"), "TEXTER": load_char("Male_Adult_05", True, "tex")}
DRIVER = load_char("Male_Adult_09", False, "tex"); NEIGH = load_char("Female_Adult_12", False, "tex")
OFFSTAGE = Vector((0, 0, -200))
def head_of(who): return bone_world(C[who]["arm"], "Bip01 Head")
def hdg(v): return math.degrees(math.atan2(v.x, -v.y))
def seat_on(c, key, loc, heading, clip, t, seat):
    drive(c, key, loc, heading, clip, t); pv = bone_world(c["arm"], "Bip01 Pelvis")
    place_arm(c, loc + (seat - pv), heading); bpy.context.view_layer.update()
def hold(c, side, ph, p, aim):
    ph.location = p; aim_screen(ph, aim); R3 = ph.rotation_euler.to_matrix(); n, up, axR = R3 @ Vector((0, 0, 1)), R3 @ Vector((0, 1, 0)), R3 @ Vector((1, 0, 0))
    s_ = 1 if side == "R" else -1
    hand_to(c, side, p + axR * 0.05 * s_ - n * 0.025 - up * 0.04, (0, 0, -0.6), fingers=-axR * 0.7 * s_ - n * 0.7 + up * 0.2, across=-up)
def flat(ph, p, yaw=0.0):
    ph.location = p; ph.rotation_euler = (0, 0, math.radians(yaw))
def lips_on(who, t):
    for r in TLR:
        if r["who"] == who and r["start"] - 0.1 <= t <= r["end"] + 0.1: return r["lips"] == "ON"
    return True
def walk_path(t, t0, p0, p1, speed):
    v = p1 - p0; L_ = v.length; d_ = clamp((t - t0) * speed / L_) if L_ > 0 else 1.0
    return p0.lerp(p1, d_), hdg(v), 0 < d_ < 1

# =====================================================================================================================
# the cold open. eff(t): real time, slow motion (x0.35) from 0.4 s to 1.4 s (the phone in the air), then real time
SLO0, SLO_T = 0.4, 1.4
def eff(t):
    if t < SLO0: return t
    if t < SLO_T: return SLO0 + (t - SLO0) * 0.35
    return SLO0 + (SLO_T - SLO0) * 0.35 + (t - SLO_T)
H_OUT = hdg(Vector((0, -1, 0)))                       # facing the street (and the open-shot lens)
TE_SKID0, TE_STOP = 0.42, 0.62                        # she skids from the threshold to the front of the step
TE_FLY0, TE_FLY1 = 0.45, 0.72                         # the phone in the air: out of her hand -> back into it
STEP_AT = Vector((0, -0.3, FZ))
def you_run(te):
    if te < TE_SKID0: return Vector((0, 1.75 - 3.6 * te, FZ))
    y0 = 1.75 - 3.6 * TE_SKID0; u = clamp((te - TE_SKID0) / (TE_STOP - TE_SKID0))
    return Vector((0, lerp(y0, STEP_AT.y, 1 - (1 - u) ** 2), FZ))
def door_deg(t):
    return 105 if t > 0.16 else lerp(28, 105, ease(t / 0.16))       # already moving in frame 1; bangs the wall by 0.16 s
def phone_hand(p): return p + Vector((-0.2, -0.28, 1.05))           # her right hand (-x when she faces -y), out in front
def phone_fly(te, p_catch):
    """(position, tumble angle deg) of the phone while it is in the air"""
    u = clamp((te - TE_FLY0) / (TE_FLY1 - TE_FLY0)); p0 = phone_hand(you_run(TE_FLY0))
    p = p0.lerp(p_catch, u) + Vector((0.08 * math.sin(math.pi * u), -0.55 * math.sin(math.pi * u), 0.12 * math.sin(math.pi * u)))
    return p, 320 * (u - 0.5) + (-360 if u < 0.2 else 0) * (1 - u / 0.2)

# key times (all from the voice timeline; the same anchors as compose_parcel.py and sfx_parcel.py)
T_CARD = W("L02", "card")                                                   # the fee page: card fields filling
T_REW = E["L03"] - 0.05                                                     # rewind to Sunday 9:14 (compose)
T_SEND = W("L04", "phones") - 0.05                                          # he hits send on 10,000
T_BUZZ = S["L05"] - 0.45                                                    # her phone buzzes on the counter
T_GRAB = W("L05", "that'll") - 0.05                                         # she grabs it
T_INS_ZOOM = (S["L06"] - 0.05, E["L06"] + 0.05)                             # insert: snap zoom to "Reply Y"
T_INS_Y = (S["L08"] - 0.25, S["L09"] - 0.1)                                 # insert: typing Y, send
T_INS_SHIELD = (S["L09"] - 0.1, E["L09"] + 0.1)                             # insert: the shield cracks off the link
T_YARRIVES = S["L08"] + 0.2
T_BOOTS = W("L11", "boots") - 0.1                                           # the pan to the boots
T_BUY = W("L12b", "spent") - 0.1
T_REW2 = S["L15"] - 0.2                                                     # rewind to 9:14 for fix 1 (compose)
T_INS_FIX1 = (W("L15", "never") - 0.05, E["L15"] + 0.1)                     # inserts: thumb backs off; the tracking app
T_INS_FWD = (S["L17"] - 0.05, E["L17"] + 0.1)                               # inserts: forward on iPhone, then Android
T_DARK = (S["L18"] + 0.3, E["L18"] + 0.1)                                   # the sender phones go dark one by one
T_FLIP = W("L19b", "back") - 0.25                                           # she turns her card over
INSERT_SPANS = [(T_INS_ZOOM[0] + 0.1, T_INS_ZOOM[1] - 0.05), (T_INS_Y[0] + 0.1, T_INS_Y[1]), (T_INS_SHIELD[0], T_INS_SHIELD[1] - 0.05),
                (T_INS_FIX1[0] + 0.1, T_INS_FIX1[1] - 0.05), (T_INS_FWD[0] + 0.1, T_INS_FWD[1] - 0.05)]
T_TILT = E["L21"] - 0.95                                                    # the last shot cranes down to the doormat (= frame 1)
DRV0, DRV1 = Vector((5.0, -4.6, PV)), Vector((5.0, -0.85, 0.02))            # the driver walks up the neighbour's path
NEIGH_AT = Vector((5.0, -0.25, FZ))
T_DRV = S["L20"] - 1.2; T_HAND = S["L20"] + 1.7                             # starts up the path; hands the parcel over

def cam_of(loc, tgt, lens, foc=None): return Vector(loc), Vector(tgt), lens, Vector(foc if foc is not None else tgt)

# ---------------------------------------------------------------- shots
def sh_open1(t):   # frame 1: low on the path, pulling back and rising; the door flies open, she sprints down the hall at the lens
    u = ramp(t, 0, SLO0)
    return cam_of((0.32, lerp(-1.55, -2.05, u), lerp(0.3, 0.55, u)), (0, 0.6, lerp(1.05, 1.15, u)), 24, you_run(eff(t)) + Vector((0, 0, 1.3)))
def sh_open2(t):   # slow motion: the phone flies out of her hand at the lens, tumbling, "Sorry we missed you" on it
    te = eff(t); p = YPH.matrix_world.translation; u = ramp(t, SLO0, SLO_T)
    return cam_of(Vector((0.02, -1.12 - 0.05 * u, 1.42)), p.lerp(head_of("YOU"), 0.22), 26, p)
def sh_open3(t):   # she has it; over her shoulder down the empty street: no van
    u = ease(ramp(t, SLO_T + 0.15, SLO_T + 0.7)); h = head_of("YOU")
    eye = Vector((0.3, 0.3, 1.72)); tg = h.lerp(Vector((-5.0, -8.0, 1.0)), 0.45 + 0.25 * u)
    return cam_of(eye, tg, 24, h)
def sh_fee(t):     # over her right shoulder, pushing into the phone: the fee page, her thumb typing the card in
    h = head_of("YOU"); p = YPH.matrix_world.translation; u = ease(ramp(t, S["L02"] - 0.1, E["L02"]))
    return cam_of(h + Vector((-0.2, 0.28, 0.05)), p.lerp(h, 0.05), lerp(32, 62, u), p)
def sh_rew(t):     # she turns to the lens on the step, deadpan
    h = head_of("YOU"); return cam_of(h + Vector((0.12, -lerp(1.15, 0.95, ramp(t, S["L03"] - 0.2, E["L03"])), -0.08)), h + Vector((0, 0, -0.08)), 34, h)
def sh_send(t):    # box room, from the window side: the Texter, the laptop, the row of phones; he hits send
    h = head_of("TEXTER"); u = ramp(t, S["L04"] - 0.2, E["L04"])
    return cam_of(h + Vector((lerp(1.0, 0.92, u), -0.62, 0.05)), h + Vector((0.3, 0.15, -0.3)), 24, h)
def sh_buzz(t):    # kitchen, counter level: her phone buzzing; she comes in and grabs it, delighted
    p = PH_COUNTER; h = head_of("YOU"); u = ease(ramp(t, T_GRAB - 0.1, T_GRAB + 0.5))
    tg = p.lerp(h + Vector((0, 0, -0.15)), u)
    return cam_of(p + Vector((0.55, -0.35, lerp(0.06, 0.25, u))), tg, lerp(30, 32, u), tg)
def sh_read(t):    # kitchen: over her shoulder on the text (the inserts cover most of it)
    h = head_of("YOU"); p = YPH.matrix_world.translation
    return cam_of(h + Vector((-0.25, -0.35, 0.05)), p, 40, p)
def sh_thread(t):  # box room: over his shoulder on her thread, the link greyed out; then he looks up, smug
    h = head_of("TEXTER"); sc_ = LS.matrix_world.translation; u = ease(ramp(t, W("L07", "so") - 0.1, W("L07", "so") + 0.4))
    eye = h + Vector((-0.42, -0.32, 0.12)); tg = sc_.lerp(h, 0.15)
    eye2 = h + Vector((0.85, -0.3, -0.05)); tg2 = h + Vector((0, 0, -0.06))
    return cam_of(eye.lerp(eye2, u), tg.lerp(tg2, u), lerp(34, 34, u), sc_.lerp(h, u))
def sh_face(t):    # kitchen: close on her face lit by the phone (under the Y / shield inserts)
    h = head_of("YOU"); return cam_of(h + Vector((0.3, 0.55, -0.08)), h + Vector((0, 0, -0.06)), 38, h)
def sh_card(t):    # box room: over his shoulder, her card landing on his laptop as she types it
    h = head_of("TEXTER"); sc_ = LS.matrix_world.translation; u = ramp(t, S["L10"], E["L10"])
    return cam_of(h + Vector((-0.4 + 0.08 * u, -0.3, 0.12)), sc_.lerp(h, 0.12), 34, sc_)
def sh_boots(t):   # kitchen: she freezes; the camera pans to the boots by the back door
    h = head_of("YOU"); u = ease(ramp(t, T_BOOTS, T_BOOTS + 0.55))
    eye = OK + Vector((-0.6, -1.4, 1.45)); tg = (h + Vector((0, 0, -0.1))).lerp(BOOTS_AT + Vector((0, 0, 0.2)), u)
    return cam_of(eye, tg, lerp(32, 44, u), tg)
def sh_slump(t):   # kitchen, side-on: she slumps onto the counter
    h = head_of("YOU"); return cam_of(h + Vector((0.35, 0.75, -0.05)), h + Vector((0, 0, -0.25)), 30, h)
def sh_gift(t):    # box room, from behind the laptop: he buys the gift cards, sips his tea
    h = head_of("TEXTER"); u = ramp(t, S["L12b"], E["L12b"])
    return cam_of(h + Vector((lerp(0.95, 0.82, u), -0.25, -0.08)), h + Vector((0, 0, -0.1)), 34, h)
def sh_follow(t):  # kitchen: straight down the lens, close; pushes in on "here's how to stop it"
    h = head_of("YOU"); u = ramp(t, S["L13"], E["L14"])
    return cam_of(h + Vector((0.1, -lerp(0.95, 0.62, u), -0.05)), h + Vector((0, 0, -0.07)), 36, h)
def sh_fix1(t):    # kitchen, 9:14 again: medium on her with the phone (the inserts cover most of it)
    h = head_of("YOU"); return cam_of(h + Vector((0.55, -0.85, -0.1)), h + Vector((0, 0.1, -0.25)), 32, h)
def sh_why(t):     # box room, from behind the laptop: waiting, the tea going cold
    h = head_of("TEXTER"); u = ramp(t, S["L16"] - 0.1, E["L16"])
    return cam_of(h + Vector((0.9, 0.22, -0.1)), h + Vector((0, -0.05, -0.12)), lerp(30, 36, u), h)
def sh_dark(t):    # box room: close on the row of sender phones going dark one by one
    c_ = OB + Vector((DESK_X - 0.12, 0.58, DZ)); u = ramp(t, S["L18"], E["L18"])
    return cam_of(c_ + Vector((-0.12 - 0.05 * u, 0.5, 0.42)), c_ + Vector((0, 0.02, 0)), 32, c_)
def sh_nono(t):    # box room: he jabs at a dead phone
    h = head_of("TEXTER"); return cam_of(h + Vector((0.8, 0.35, -0.12)), h + Vector((0.1, -0.15, -0.25)), 30, h)
def sh_bank(t):    # kitchen: down the lens, urgent; she turns her card over
    h = head_of("YOU"); u = ramp(t, S["L19b"], E["L19b"])
    return cam_of(h + Vector((-0.12, -lerp(1.05, 0.85, u), -0.12)), h + Vector((0, 0, -0.18)), 34, h)
def sh_driver(t):  # the street: wide from the pavement, her step left, the neighbour's right; the real driver, the real parcel
    u = ramp(t, S["L20"] - 0.2, E["L20"]); tg = Vector((2.6, -0.6, 1.15)).lerp(Vector((2.2, -0.5, 1.2)), u)
    return cam_of(Vector((lerp(6.5, 6.3, u), lerp(-3.0, -2.8, u), 1.55)), tg, 22, Vector((4.6, -1.0, 1.2)))
def sh_end(t):     # on the step, talking to the lens; crane down to the doormat and the door (= frame 1)
    h = head_of("YOU"); u = ease(ramp(t, T_TILT, T_TILT + 0.9))
    eye0 = h + Vector((0.15, -1.05, -0.05)); tg0 = h + Vector((0, 0, -0.1))
    eye1 = Vector((0.32, -1.55, 0.3)); tg1 = Vector((0, 0.6, 1.05))
    return cam_of(eye0.lerp(eye1, u), tg0.lerp(tg1, u), lerp(32, 24, u), tg0.lerp(Vector((0, 0.5, 1.2)), u))

SHOTS = [("open1", -1, SLO0, sh_open1), ("open2", SLO0, SLO_T, sh_open2), ("open3", SLO_T, S["L02"] - 0.1, sh_open3),
         ("fee", S["L02"] - 0.1, S["L03"] - 0.1, sh_fee), ("rew", S["L03"] - 0.1, S["L04"] - 0.2, sh_rew),
         ("send", S["L04"] - 0.2, T_BUZZ - 0.05, sh_send), ("buzz", T_BUZZ - 0.05, S["L06"] - 0.05, sh_buzz),
         ("read", S["L06"] - 0.05, S["L07"] - 0.1, sh_read), ("thread", S["L07"] - 0.1, T_INS_Y[0], sh_thread),
         ("face", T_INS_Y[0], S["L10"] - 0.1, sh_face), ("card", S["L10"] - 0.1, S["L11"] - 0.2, sh_card),
         ("boots", S["L11"] - 0.2, S["L12"] - 0.1, sh_boots), ("slump", S["L12"] - 0.1, S["L12b"] - 0.15, sh_slump),
         ("gift", S["L12b"] - 0.15, S["L13"] - 0.1, sh_gift), ("follow", S["L13"] - 0.1, T_REW2, sh_follow),
         ("fix1", T_REW2, S["L16"] - 0.1, sh_fix1), ("why", S["L16"] - 0.1, S["L17"] - 0.1, sh_why),
         ("fwd", S["L17"] - 0.1, S["L18"] - 0.1, sh_fix1), ("dark", S["L18"] - 0.1, S["L19"] - 0.15, sh_dark),
         ("nono", S["L19"] - 0.15, S["L19b"] - 0.15, sh_nono), ("bank", S["L19b"] - 0.15, S["L20"] - 0.2, sh_bank),
         ("driver", S["L20"] - 0.2, S["L21"] - 0.1, sh_driver), ("end", S["L21"] - 0.1, T_END + 5, sh_end)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[0] if t < SHOTS[0][1] else SHOTS[-1]
SET_OF = {"open1": "door", "open2": "door", "open3": "door", "fee": "door", "rew": "door", "driver": "door", "end": "door",
          "send": "box", "thread": "box", "card": "box", "gift": "box", "why": "box", "dark": "box", "nono": "box",
          "buzz": "kitchen", "read": "kitchen", "face": "kitchen", "boots": "kitchen", "slump": "kitchen", "follow": "kitchen",
          "fix1": "kitchen", "fwd": "kitchen", "bank": "kitchen"}
CLOSE = ("open2", "fee", "dark", "buzz")

# =====================================================================================================================
# per-frame action
def hide_props(keep):
    for o_ in (YPH, TPH, CARDP, PARCEL):
        if o_ not in keep: o_.location = OFFSTAGE
    for c in (DRIVER, NEIGH):
        if c not in keep: place_arm(c, OFFSTAGE, 0)

def door_frame(t, camp, name):
    Y, T = C["YOU"], C["TEXTER"]; place_arm(T, OFFSTAGE, 0)
    hide_props((YPH, DRIVER, NEIGH, PARCEL))
    show(YPH_TX, "lock_missed", UI.lock_missed)
    if name in ("open1", "open2", "open3", "fee", "rew"):
        te = eff(t); rig.T_NOW = te; door_angle(door_deg(t))
        place_arm(DRIVER, OFFSTAGE, 0); place_arm(NEIGH, OFFSTAGE, 0); PARCEL.location = OFFSTAGE
        p = you_run(min(te, TE_STOP + 0.5))
        clip = "f_walk_fast_01" if te < TE_SKID0 + 0.05 else "f_idle_look_around_01" if name == "open3" else "f_idle_neutral_01"
        if name in ("fee",): clip = "f_idle_nervous_02"
        if name == "rew": clip = "f_idle_breathe_01"
        drive(Y, "YOU_D", p, H_OUT, clip, te * (1.6 if te < TE_SKID0 + 0.05 else 1.0))
        bpy.context.view_layer.update()
        chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y); hY = head_of("YOU")
        p_catch = chY + FY * 0.32 + Vector((0, 0, 0.05))
        if te < TE_FLY0:                                                     # running, phone out in her right hand
            hold(Y, "R", YPH, phone_hand(p) + Vector((0, 0, 0.05 * math.sin(te * 20))), hY)
            hand_to(Y, "L", chY - RY * 0.25 + Vector((0, 0, -0.25 + 0.08 * math.sin(te * 20 + 2))), (0, 0, -0.4))
        elif te < TE_FLY1:                                                   # in the air, tumbling at the lens; arms flung out
            pp, ang = phone_fly(te, p_catch); YPH.location = pp; aim_screen(YPH, pp + Vector((0.05, -1.0, 0.1)))
            YPH.rotation_euler.rotate_axis("X", math.radians(ang)); u = clamp((te - TE_FLY0) / (TE_FLY1 - TE_FLY0))
            reach = ease(clamp((u - 0.55) / 0.45))
            hand_to(Y, "R", (chY + RY * 0.45 + Vector((0, 0, 0.2))).lerp(pp + Vector((0, 0.03, -0.04)), reach), (0, 0, -0.5))
            hand_to(Y, "L", (chY - RY * 0.5 + Vector((0, 0, 0.25))).lerp(pp + Vector((0, 0.03, -0.06)) - RY * 0.06, reach), (0, 0, -0.5))
        else:                                                                # caught: in both hands, then reading
            ph = p_catch if name != "fee" else chY + FY * 0.3 + Vector((0, 0, 0.0))
            if name == "rew": ph = chY + FY * 0.12 + RY * 0.15 + Vector((0, 0, -0.25))
            hold(Y, "R", YPH, ph, hY); hand_to(Y, "L", ph - RY * 0.05 + Vector((0, 0, -0.04)), (0, 0, -0.5))
            if name == "fee": show(YPH_TX, f"fee_{int(clamp((t - T_CARD + 0.4) / 1.2) * 10)}", lambda: UI.fee_page(clamp((t - T_CARD + 0.4) / 1.2)))
        if name in ("open1", "open2"): look_at(Y, YPH.matrix_world.translation, 0.8)
        elif name == "open3":
            k = ramp(t, SLO_T + 0.2, SLO_T + 0.8); look_at(Y, Vector((-6, -7, 1.4)).lerp(Vector((9, -7, 1.4)), ramp(t, SLO_T + 0.9, S["L02"] - 0.2)) if k >= 1 else YPH.matrix_world.translation.lerp(Vector((-6, -7, 1.4)), k), 0.85)
        elif name == "fee": look_at(Y, YPH.matrix_world.translation, 0.85)
        elif camp is not None: look_at(Y, camp, 0.85)
        set_face(Y, t, "YOU", [[0, "panic", 0.9], [SLO0 + 0.2, "shock", 1], [SLO_T + 0.1, "worried", 0.9], [S["L02"] - 0.1, "focused", 0.8],
                               [S["L03"] - 0.1, "flat", 1]], lips=lips_on("YOU", t))
        return
    # the late door shots: the driver and the neighbour, then the end
    rig.T_NOW = t; door_angle(8)
    drive(Y, "YOU_D2", STEP_AT, hdg(Vector((0.25, -1, 0))) if name == "end" else hdg(Vector((0.6, -1, 0))),
          "f_gestic_talk_excited_01" if name == "end" and t < E["L21"] - 0.3 else "f_idle_neutral_01", t)
    drive(NEIGH, "NEIGH", NEIGH_AT, hdg(Vector((0, -1, 0))), "f_idle_neutral_01", t + 3)
    p_d, h_d, walking = walk_path(t, T_DRV, DRV0, DRV1, 1.3)
    if t >= T_HAND + 0.8: p_d, h_d, walking = DRV1.lerp(DRV0, clamp((t - T_HAND - 0.8) * 1.3 / (DRV1 - DRV0).length)), hdg(DRV0 - DRV1), True
    drive(DRIVER, "DRIVER", p_d, h_d if walking else hdg(Vector((0, 1, 0))), "m_walk_neutral" if walking else "m_idle_neutral_01", t)
    bpy.context.view_layer.update()
    chD = bone_world(DRIVER["arm"], "Bip01 Spine2"); FD, RD = body_frame(DRIVER); chN = bone_world(NEIGH["arm"], "Bip01 Spine2"); FN, RN = body_frame(NEIGH)
    k = ramp(t, T_HAND, T_HAND + 0.5)
    pb = (chD + FD * 0.35 + Vector((0, 0, -0.12))).lerp(chN + FN * 0.32 + Vector((0, 0, -0.1)), k)
    if t < T_HAND + 0.6 or True:
        PARCEL.location = pb; PARCEL.rotation_euler = (0, 0, math.radians(h_d if k < 0.5 else 0))
    if k < 0.9: hand_to(DRIVER, "R", pb + RD * 0.15, (0, 0, -0.5)); hand_to(DRIVER, "L", pb - RD * 0.15, (0, 0, -0.5))
    else: hand_to(DRIVER, "R", chD + RD * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4)); hand_to(DRIVER, "L", chD - RD * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    if k > 0.3: hand_to(NEIGH, "R", pb + RN * 0.15, (0, 0, -0.5)); hand_to(NEIGH, "L", pb - RN * 0.15, (0, 0, -0.5))
    else: hand_to(NEIGH, "R", chN + RN * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4)); hand_to(NEIGH, "L", chN - RN * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    look_at(DRIVER, bone_world(NEIGH["arm"], "Bip01 Head"), 0.7); look_at(NEIGH, bone_world(DRIVER["arm"], "Bip01 Head"), 0.7)
    chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y)
    YPH.location = OFFSTAGE
    if name == "end" and camp is not None and t < T_TILT:
        hand_to(Y, "R", chY + FY * 0.22 + RY * 0.16 + Vector((0, 0, -0.06 + 0.03 * math.sin(t * 7))), (0, 0, -0.5)); look_at(Y, camp, 0.85)
    else:
        hand_to(Y, "R", chY + RY * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
        nod = 0.08 * math.sin(math.pi * clamp((t - (T_HAND + 0.6)) / 0.5))
        look_at(Y, bone_world(DRIVER["arm"], "Bip01 Head") + Vector((0, 0, -nod)) if name == "driver" else Vector((0.5, -6, 1.5)), 0.8)
    hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    set_face(Y, t, "YOU", [[0, "helpful", 0.9], [T_HAND + 0.5, "happy", 0.7], [S["L21"], "cheeky", 0.9]], lips=lips_on("YOU", t))
    bpy.context.view_layer.update()

YOU_K = OK + Vector((0.1, 0.12, 0))
def kitchen_frame(t, camp, name):
    rig.T_NOW = t
    Y, T = C["YOU"], C["TEXTER"]; place_arm(T, OFFSTAGE, 0); hide_props((YPH, CARDP))
    to_cam = name in ("follow", "bank") or (name == "fix1" and t < T_INS_FIX1[0])
    face = hdg(Vector((0.1, -1, 0))) if to_cam else hdg(Vector((0.05, 1, 0)))
    if name == "boots": face = hdg(Vector((0.3, 1, 0)))
    clip = "f_gestic_talk_excited_01" if to_cam and name != "bank" else "f_idle_neutral_01"
    if name == "bank": clip = "f_idle_nervous_01"
    if name == "buzz": clip = "f_walk_neutral_01" if t < T_GRAB - 0.25 else "f_idle_breathe_01"
    if name == "slump": clip = "f_idle_breathe_01"
    pos = YOU_K if name != "buzz" else (YOU_K + Vector((-1.2, -0.4, 0))).lerp(YOU_K, clamp((t - (T_BUZZ - 0.3)) / 0.75))
    if name == "buzz" and t < T_GRAB - 0.25: face = hdg(YOU_K - (YOU_K + Vector((-1.2, -0.4, 0))))
    drive(Y, "YOU_K", pos, face, clip, t)
    bpy.context.view_layer.update()
    hY = head_of("YOU"); chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y)
    restR, restL = chY + RY * 0.2 + Vector((0, 0, -0.38)), chY - RY * 0.2 + Vector((0, 0, -0.38))
    if name == "slump":     # hands flat on the counter edge, head down
        k = ease(ramp(t, S["L12"] - 0.05, S["L12"] + 0.5))
        rot_bone(Y["arm"], "Bip01 Spine1", (0, 0, -22 * k)); bpy.context.view_layer.update(); chY = bone_world(Y["arm"], "Bip01 Spine2")
        hand_to(Y, "R", OK + Vector((0.3, 0.6, 0.94)), (0, 0, -0.5)); hand_to(Y, "L", OK + Vector((-0.12, 0.6, 0.94)), (0, 0, -0.5))
        YPH.location = OK + Vector((0.05, 0.72, 0.925)); YPH.rotation_euler = (0, 0, math.radians(10)); show(YPH_TX, "fee_10", lambda: UI.fee_page(1.0))
        look_at(Y, OK + Vector((0.1, 0.5, 0.2)), 0.9)
    elif name == "buzz" and t < T_GRAB:   # on the counter, buzzing
        jit = 0.002 * math.sin(t * 90) if t > T_BUZZ else 0.0
        YPH.location = PH_COUNTER + Vector((jit, 0, 0)); YPH.rotation_euler = (0, 0, math.radians(-15 + 3 * math.sin(t * 40) * (t > T_BUZZ)))
        show(YPH_TX, "lock_missed", UI.lock_missed) if t > T_BUZZ else black_screen(YPH_TX)
        k = ramp(t, T_GRAB - 0.45, T_GRAB); hand_to(Y, "R", restR.lerp(PH_COUNTER + Vector((0, 0, 0.03)), k), (0, 0, -0.5)); hand_to(Y, "L", restL, (0, 0, -0.4))
        look_at(Y, PH_COUNTER, 0.8)
    elif name == "bank":    # the card in her right hand; turned over on "back"
        p = chY + FY * 0.3 + RY * 0.08 + Vector((0, 0, 0.12)); flip = 180 * ease(clamp((t - T_FLIP) / 0.3))
        CARDP.location = p; aim_screen(CARDP, p + (FY * -1) + Vector((0, 0, 0.1)) if False else (camp if camp is not None else p - FY)); CARDP.rotation_euler.rotate_axis("Y", math.radians(flip))
        hand_to(Y, "R", p + RY * 0.03 + Vector((0, 0, -0.03)), (0, 0, -0.5)); hand_to(Y, "L", restL, (0, 0, -0.4)); YPH.location = OFFSTAGE
        if camp is not None: look_at(Y, camp if t < T_FLIP or t > T_FLIP + 0.6 else p, 0.85)
    elif name in ("follow",) or (name == "fix1" and to_cam):
        YPH.location = OFFSTAGE
        if camp is not None: hand_to(Y, "R", chY + FY * 0.22 + RY * 0.16 + Vector((0, 0, -0.06 + 0.03 * math.sin(t * 7))), (0, 0, -0.5)); look_at(Y, camp, 0.85)
        else: hand_to(Y, "R", restR, (0, 0, -0.4))
        hand_to(Y, "L", restL, (0, 0, -0.4))
    else:                   # reading the phone in both hands
        p = chY + FY * 0.3 + Vector((0, 0, 0.02)); hold(Y, "R", YPH, p, hY); hand_to(Y, "L", p - RY * 0.05 + Vector((0, 0, -0.04)), (0, 0, -0.5))
        if name in ("read", "fix1", "fwd") or (name == "buzz"): show(YPH_TX, "missed_grey", lambda: UI.missed_text("grey"))
        else: show(YPH_TX, "missed_sent", lambda: UI.missed_text("sent"))
        if name == "boots":
            look_at(Y, YPH.matrix_world.translation if t < T_BOOTS - 0.2 else BOOTS_AT + Vector((0, 0, 0.2)), 0.9)
        else: look_at(Y, YPH.matrix_world.translation, 0.85)
    set_face(Y, t, "YOU", [[0, "happy", 0.5], [T_GRAB, "delight", 1], [S["L06"], "happy", 0.8], [S["L08"], "delight", 0.8],
                           [S["L11"] - 0.1, "dawning", 1], [W("L11", "friday"), "shock", 0.9], [S["L12"], "deflated", 1],
                           [S["L13"], "helpful", 0.9], [S["L14"], "cheeky", 0.8], [S["L15"], "focused", 1], [S["L19b"], "worried", 0.9],
                           [W("L19b", "now"), "focused", 1]], lips=lips_on("YOU", t))
    bpy.context.view_layer.update()

def box_frame(t, camp, name):
    rig.T_NOW = t
    Y, T = C["YOU"], C["TEXTER"]; place_arm(Y, OFFSTAGE, 0); hide_props((TPH, MUG))
    seat_on(T, "TEX_DESK", CHAIR, hdg(Vector((1, 0, 0))), "m_sit_chair_idle_neutral_01", t, CHAIR + Vector((0.02, 0, 0.55)))
    bpy.context.view_layer.update()
    kb = LAP + Vector((-0.05, 0, 0.03)); FR, RR = body_frame(T); hT = head_of("TEXTER")
    # the laptop
    if name == "send": p = clamp((t - T_SEND) / 1.4); show(LAPSCR_TX, f"blast_{int(p * 20)}", lambda: UI.laptop("blast", p), size=(800, 500))
    elif name == "thread": show(LAPSCR_TX, "thread_0", lambda: UI.laptop("thread", 0.0), size=(800, 500))
    elif name == "card":
        p = clamp((t - S["L10"] + 0.1) / (W("L10", "lovely") - S["L10"])); q = int(p * 12)
        show(LAPSCR_TX, f"card_{q}", lambda: UI.laptop("card", q / 12), size=(800, 500))
    elif name == "gift": p = 1.0 if t > T_BUY + 0.2 else 0.0; show(LAPSCR_TX, f"gift_{int(p)}", lambda: UI.laptop("gift", p), size=(800, 500))
    elif name == "why": show(LAPSCR_TX, "thread_0", lambda: UI.laptop("thread", 0.0), size=(800, 500))
    else:
        p = clamp((t - T_DARK[0]) / (T_DARK[1] - T_DARK[0])) if name == "dark" else 1.0; q = int(p * 6)
        show(LAPSCR_TX, f"dead_{q}", lambda: UI.laptop("dead", q / 6), size=(800, 500))
    # the row of sender phones: lit, then dark one by one
    for i, (ph, tx) in enumerate(ROW):
        dead = (name == "dark" and t > T_DARK[0] + (T_DARK[1] - T_DARK[0]) * (i + 0.5) / 6) or name == "nono"
        show(tx, "row_dead" if dead else "row_on", (lambda: UI.tray_phone("dead")) if dead else (lambda: UI.tray_phone("on")), size=(54, 96) if dead else (540, 960))
    # the mug of tea and the dead phone he jabs at
    MUG.location = MUG_DESK; MUG.rotation_euler = (0, 0, 0)
    if name == "nono":
        TPH.location = TPH_DESK.lerp(hT + FR * 0.35 + Vector((0, 0, -0.32)), 1.0); aim_screen(TPH, hT); black_screen(TPH_TX)
    else: flat(TPH, TPH_DESK, 75); show(TPH_TX, "row_on", lambda: UI.tray_phone("on"))
    # hands
    sip = name == "gift" and t > T_BUY + 0.5
    if name == "send" and abs(t - T_SEND) < 0.3:
        k = max(0.0, 1 - abs(t - T_SEND) / 0.15); hand_to(T, "R", kb + RR * 0.06 + Vector((0, 0, 0.02 + 0.14 * (1 - k))), (0, 0, -0.5))
    elif name == "gift" and abs(t - T_BUY) < 0.3:
        k = max(0.0, 1 - abs(t - T_BUY) / 0.15); hand_to(T, "R", kb + RR * 0.06 + Vector((0, 0, 0.02 + 0.14 * (1 - k))), (0, 0, -0.5))
    elif name == "nono":
        hand_to(T, "L", TPH.location + Vector((0, 0, -0.02)), (0, 0, -0.5))
        hand_to(T, "R", TPH.location + FR * -0.02 + Vector((0, 0, 0.03 + 0.05 * abs(math.sin(t * 10)))), (0, 0, -0.5))
    elif not sip:
        hand_to(T, "R", kb + RR * 0.08 + Vector((0.02 * math.sin(t * 23), 0, 0.02 + 0.015 * abs(math.sin(t * 17)))), (0, 0, -0.5))
    if sip:
        k = ease(ramp(t, T_BUY + 0.5, T_BUY + 0.9)); mp = MUG_DESK.lerp(hT + FR * 0.2 + RR * 0.04 + Vector((0, 0, -0.17)), k)
        MUG.location = mp; MUG.rotation_euler = (0, 0, 0); hand_to(T, "R", mp + RR * 0.05 + Vector((0, 0, -0.01)), (0, 0, -0.5))
    if name != "nono":
        hand_to(T, "L", kb - RR * 0.08 + Vector((0.02 * math.sin(t * 19 + 1), 0, 0.02 + 0.015 * abs(math.sin(t * 21)))), (0, 0, -0.5))
    if name == "dark": look_at(T, ROW[4][0].location, 0.8)
    elif name == "nono": look_at(T, TPH.location, 0.9)
    elif camp is not None and ((name == "thread" and t > W("L07", "so") + 0.2) or (name == "gift" and t > T_BUY + 0.3) or (name == "send" and t > T_SEND + 0.3)):
        look_at(T, camp, 0.75)
    else: look_at(T, LS.matrix_world.translation, 0.9)
    set_face(T, t, "TEXTER", [[0, "focused", 0.8], [T_SEND + 0.1, "grin", 0.9], [S["L07"], "smug", 1], [S["L10"], "focused", 0.9],
                              [W("L10", "lovely"), "grin", 1], [S["L12b"], "smug", 1], [S["L16"], "incredulous", 1],
                              [S["L18"], "worried", 0.9], [S["L19"], "panic", 0.9]], lips=lips_on("TEXTER", t))
    bpy.context.view_layer.update()

def set_frame(t, cam_loc=None):
    rig.T_NOW = t
    name = shot_at(t)[0]; where = SET_OF[name]
    if where == "door": door_frame(t, cam_loc, name)
    elif where == "box": box_frame(t, cam_loc, name)
    else: kitchen_frame(t, cam_loc, name)

# =====================================================================================================================
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8; cam.data.clip_start = 0.01
cam.data.clip_end = 300.0
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 60; fill_d.size = 2.0; fill_d.color = (1.0, 0.9, 0.8); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
def set_cam(t):
    name, t0, t1, fn = shot_at(t); p, tg, lens, foc = fn(t)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    if name == "open1": cam.rotation_euler.rotate_axis("Z", math.radians(-7 * (1 - ramp(t, 0, SLO0))))   # a little roll settling out
    cam.data.lens = lens; cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = 5.6 if name in CLOSE else 2.8
    where = SET_OF[name]
    fill_d.energy = 70 if where == "door" else 30 if where == "box" else 50
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
for clip in ("f_idle_neutral_01", "f_idle_nervous_01", "f_idle_nervous_02", "f_idle_breathe_01", "f_idle_look_around_01", "f_gestic_talk_excited_01",
             "f_walk_neutral_01", "f_walk_fast_01", "m_idle_neutral_01", "m_walk_neutral", "m_sit_chair_idle_neutral_01"): bake(clip)
sc.frame_set(1)

def hidden_span(t): return next((s for s in INSERT_SPANS if s[0] <= t < s[1]), None)
def render_frame(f, path, samples=None):
    t = f / FPS
    set_frame(t); set_cam(t); set_frame(t, cam.location.copy()); shot = set_cam(t)    # pass 2: looks that aim at the lens
    sc.render.filepath = os.path.abspath(path)
    sc.cycles.samples = samples or a.samples
    if hidden_span(t): sc.cycles.samples = 4
    from bpy_extras.object_utils import world_to_camera_view
    pv = world_to_camera_view(sc, cam, YPH.matrix_world.translation)
    json.dump({"phone": [round(pv.x, 4), round(pv.y, 4)] if YPH.location.z > -10 else None, "shot": shot}, open(os.path.splitext(path)[0] + ".json", "w"))
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = "build/parcel_test"; os.makedirs(od, exist_ok=True)
    for name, t0, t1, fn in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    os.makedirs(a.out, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(a.out, f"{f:04d}.png"))
elif a.one is not None:
    os.makedirs(a.out, exist_ok=True); render_frame(a.one, os.path.join(a.out, f"{a.one:04d}.png"))
else:
    os.makedirs(a.out, exist_ok=True); f0, f1 = a.frames
    print(f"Never a Parcel: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    import shutil
    for f in range(max(f0, 0), min(f1, F_END), a.step):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        hs = hidden_span(f / FPS)
        if hs and f % 12 and f - 1 >= 0 and hidden_span((f - 1) / FPS) == hs and os.path.exists(os.path.join(a.out, f"{f - 1:04d}.png")):
            shutil.copyfile(os.path.join(a.out, f"{f - 1:04d}.png"), p); continue
        render_frame(f, p)
