"""tm_scene.py: the Phoneverse standalone "The Ten Minutes" (7 Dec). Blender 5 / bpy, Cycles CPU. Same rig, faces and lip
sync as the series (rig.py), timed to this video's voice timeline (drafts/phoneverse-ten-minutes/audio/out).
Global frame numbers from 0. Cast: You (the page), the Rider (e-bike thief, helmet), the Barista, a passer-by.

Sets (far apart in one Blender scene):
  STREET (origin)    a London high street at 16:12 in December: blue dusk, shop windows lit, streetlights on. Road along X,
                     kerb at y=0, pavement y 0..3.4 (top z=0.12), shop fronts at y=3.4. Corner Cafe front at x=CAFE_X.
  BEDSIT (0, 200)    the Rider's room: a desk with a laptop and a tray of other people's phones, a lamp, a bed, the window.
  CAFE   (200, 0)    the cafe counter: the Barista, the coffee machine, a cake case, pendant lamps, the dusk window.
compose_tm.py adds the inserts (fake text, fake sign-in and its peel, the browser steps, the calls), STEP and fix labels,
the time card, the rewind, the follow pill, captions.

  .venv/bin/python render/tm_scene.py --test                 # one still per shot -> build/tm_test/
  .venv/bin/python render/tm_scene.py --frames 0 1600        # a range (resumable) -> build/tm/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-ten-minutes", "audio", "out")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403  (resets Blender to an empty scene)
import tm_ui as UI

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--one", type=int); ap.add_argument("--frames", nargs=2, type=int)
ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--step", type=int, default=1); ap.add_argument("--out", default="build/tm"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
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
T_END = E["L19"] + 0.35
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)

EXPR.update({
    "dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
    "worried": {"browInnerUp": 0.75, "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25, "mouthPressLeft": 0.2, "mouthPressRight": 0.2},
    "deflated": {"browInnerUp": 0.55, "eyeSquintLeft": 0.2, "eyeSquintRight": 0.2, "mouthFrownLeft": 0.5, "mouthFrownRight": 0.5, "mouthRollLower": 0.2},
    "grin": {"mouthSmileLeft": 0.55, "mouthSmileRight": 0.55, "cheekSquintLeft": 0.3, "cheekSquintRight": 0.3, "browDownLeft": 0.2, "browDownRight": 0.2, "eyeSquintLeft": 0.15, "eyeSquintRight": 0.15},
    "flat": {"mouthPressLeft": 0.5, "mouthPressRight": 0.5, "eyeSquintLeft": 0.25, "eyeSquintRight": 0.25, "browDownLeft": 0.2, "browDownRight": 0.2},
    "relief": {"mouthSmileLeft": 0.8, "mouthSmileRight": 0.8, "browInnerUp": 0.6, "eyeWideLeft": 0.2, "eyeWideRight": 0.2},
})
AU_ADD.update({
    "dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
    "worried": {"AU_01_InnerBrowRaiser": 0.9, "AU_15_LipCornerDepressor": 0.3, "AU_24_LipPressor": 0.3},
    "deflated": {"AU_01_InnerBrowRaiser": 0.7, "AU_15_LipCornerDepressor": 0.8, "AU_43_EyesClosed": 0.2},
    "grin": {"AU_12_LipCornerPuller": 0.5, "AU_06_CheekRaiser": 0.4, "AU_04_BrowLowerer": 0.2},
    "flat": {"AU_24_LipPressor": 0.6, "AU_04_BrowLowerer": 0.3},
    "relief": {"AU_12_LipCornerPuller": 0.8, "AU_01_InnerBrowRaiser": 0.6},
})

# =====================================================================================================================
# props and helpers (as in menu_scene.py)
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
    p = os.path.join(UIC, "tm_" + key.replace(" ", "_") + ".png")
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
def black_screen(tx):
    show(tx, "off", lambda: Image.new("RGB", (54, 96), (4, 4, 6)), size=(54, 96))
from PIL import Image

YPH, YPH_TX = make_phone("youphone", (0.15, 0.55, 0.6))          # You's phone (teal case): stolen
BPH, BPH_TX = make_phone("bphone", (0.06, 0.06, 0.07))           # the borrowed phone (black case)

Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.05, 0.08, 0.2, 1); bg.inputs[1].default_value = 0.55
bulb = emit_mat("bulb", (1.0, 0.75, 0.38), 16); bulb_r = emit_mat("bulb_r", (1.0, 0.22, 0.18), 12); bulb_g = emit_mat("bulb_g", (0.3, 1.0, 0.45), 10)
metal = mat("metal", (0.08, 0.08, 0.08), 0.4, 0.9)

# =====================================================================================================================
# STREET (origin): road along X, kerb at y=0, pavement to y=3.4, shop fronts at y=3.4
PV = 0.12
CAFE_X = 14.0
box("s_pave", (90, 3.4, PV), (15, 1.7, PV / 2), noise_mat("s_pavem", (0.16, 0.16, 0.18), (0.24, 0.24, 0.26), 14, 0.35))   # wet: low roughness
box("s_kerb", (90, 0.15, PV + 0.02), (15, 0.07, (PV + 0.02) / 2), mat("s_kerbm", (0.4, 0.4, 0.42), 0.6))
box("s_road", (90, 12, 0.05), (15, -6.0, -0.025), mat("s_roadm", (0.035, 0.035, 0.04), 0.18))
linem = emit_mat("s_line", (0.85, 0.85, 0.8), 0.25)
for i in range(30): bbox((1.6, 0.12, 0.004), (-28 + i * 3.2, -3.6, 0.002), linem)
box("s_far_pave", (90, 3, PV), (15, -13.5, PV / 2), mat("s_fpm", (0.2, 0.2, 0.22), 0.5))
SHOPC = [(1.0, 0.7, 0.4), (0.9, 0.9, 1.0), (1.0, 0.55, 0.3), (0.6, 0.85, 1.0), (1.0, 0.8, 0.6), (1.0, 0.45, 0.5)]
SHOPM = [emit_mat(f"s_shop{i}", c, 2.2) for i, c in enumerate(SHOPC)]
brick = brick_mat("s_brick", (0.42, 0.2, 0.15), (0.36, 0.17, 0.13), (0.55, 0.52, 0.48), 6.0)
fasc = [mat(f"s_fasc{i}", c, 0.5) for i, c in enumerate(((0.08, 0.1, 0.18), (0.35, 0.05, 0.06), (0.05, 0.2, 0.12), (0.12, 0.12, 0.12)))]
for i in range(18):
    x_ = -28 + i * 5.0
    box("s_bld", (5.0, 2.0, 9.0), (x_, 4.4, 4.5), brick)
    if abs(x_ - CAFE_X) < 0.1: continue
    bbox((4.0, 0.05, 2.2), (x_, 3.42, 1.5), SHOPM[i % 6]); bbox((4.6, 0.25, 0.55), (x_, 3.35, 2.95), fasc[i % 4])
    for j in range(3):
        bbox((1.0, 0.05, 1.3), (x_ - 1.5 + 1.5 * j, 3.42, 5.0), SHOPM[(i + j) % 6] if (i + j) % 3 else mat("s_dark", (0.03, 0.03, 0.05), 0.2))
for i in range(18):   # the far side: dark terraces with a few lit windows
    x_ = -28 + i * 5.0; box("s_fbld", (5.0, 2.0, 10.0), (x_, -16.0, 5.0), brick)
    for j in range(2): bbox((1.2, 0.05, 1.4), (x_ - 1 + 2 * j, -14.98, 1.6 + 3.2 * ((i + j) % 2)), SHOPM[(i * 2 + j) % 6] if (i + j) % 2 else mat("s_dark2", (0.03, 0.03, 0.05), 0.2))
flush_batches()
# the Corner Cafe front: big warm window, a green fascia, the door
box("c_front_win", (2.6, 0.05, 2.2), (CAFE_X - 0.6, 3.42, 1.5), emit_mat("c_frontwin", (1.0, 0.72, 0.42), 3.0))
box("c_door", (1.0, 0.06, 2.3), (CAFE_X + 1.4, 3.41, 1.27), mat("c_doorm", (0.06, 0.2, 0.14), 0.5))
box("c_doorglass", (0.6, 0.07, 1.2), (CAFE_X + 1.4, 3.4, 1.6), emit_mat("c_dglass", (1.0, 0.7, 0.4), 1.8))
box("c_fascia", (4.6, 0.25, 0.55), (CAFE_X, 3.35, 2.95), mat("c_fasciam", (0.05, 0.22, 0.14), 0.5))
txm = emit_mat("c_sign", (1.0, 0.92, 0.75), 3.0)
t_ = text("CORNER CAFE", (CAFE_X, 3.2, 2.95), 0.32, txm, rot=(math.radians(90), 0, 0))
# streetlights every 12 m along the kerb
for i in range(8):
    lx = -24 + i * 12.0; L0 = Vector((lx, 0.45, PV))
    tube("s_post", L0, L0 + Vector((0, 0, 5.0)), 0.06, mat("s_postm", (0.15, 0.17, 0.16), 0.5, 0.6))
    tube("s_arm", L0 + Vector((0, 0, 4.9)), L0 + Vector((0, -0.8, 5.0)), 0.04, mat("s_postm2", (0.15, 0.17, 0.16), 0.5, 0.6))
    box("s_head", (0.4, 0.25, 0.08), L0 + Vector((0, -0.85, 4.95)), emit_mat(f"s_headm{i}", (1.0, 0.8, 0.5), 18))
    lamp(f"s_light{i}", "SPOT", L0 + Vector((0, -0.85, 4.85)), 1100, (1.0, 0.75, 0.45), 0.25, L0 + Vector((0, -0.5, 0)))
    bpy.data.lights[f"s_light{i}"].spot_size = math.radians(100); bpy.data.lights[f"s_light{i}"].spot_blend = 0.7
# parked cars along the kerb (gaps where the action crosses), a bus stop, bins
carc = [(0.08, 0.12, 0.2), (0.4, 0.4, 0.42), (0.5, 0.06, 0.06), (0.9, 0.9, 0.9), (0.05, 0.05, 0.05)]
for i, x_ in enumerate((-20, -12, 40, 20, 26, 34)):
    box(f"s_car{i}", (4.2, 1.85, 1.0), (x_, -1.15, 0.55), mat(f"s_carm{i}", carc[i % 5], 0.2, 0.5), bevel=0.18)
    box(f"s_carroof{i}", (2.2, 1.6, 0.5), (x_ - 0.2, -1.15, 1.25), glass_mat(f"s_carg{i}", (0.2, 0.25, 0.3)), bevel=0.12)
    for dx in (-1.4, 1.4):
        bbox((0.05, 0.2, 0.1), (x_ + 2.1 * (1 if dx > 0 else -1), -0.55, 0.65), emit_mat(f"s_cl{i}{dx}", (1.0, 0.2, 0.15) if dx < 0 else (1.0, 0.9, 0.7), 2))
flush_batches()
box("s_shelter", (3.0, 1.2, 0.06), (24, 2.4, 2.5), glass_mat("s_shg", (0.7, 0.75, 0.8)))
tube("s_sh1", Vector((22.6, 1.9, PV)), Vector((22.6, 1.9, 2.5)), 0.04, metal); tube("s_sh2", Vector((25.4, 1.9, PV)), Vector((25.4, 1.9, 2.5)), 0.04, metal)
box("s_shad", (1.2, 0.05, 1.8), (25.4, 2.4, 1.3), emit_mat("s_ad", (0.9, 0.85, 1.0), 2.5))
lamp("s_moon", "AREA", (10, -12, 9), 600, (0.45, 0.55, 0.95), 14.0, (10, 1.5, 0))
lamp("s_glow", "AREA", (10, 2.5, 3.2), 260, (1.0, 0.7, 0.45), 30.0, (10, 0, 0))    # the spill from the shop windows

# =====================================================================================================================
# the e-bike (the root's +x is forward)
def make_bike(name):
    B = empty(name, (0, 0, -80)); frm = mat(name + "_frm", (0.04, 0.04, 0.05), 0.35, 0.6); tyre = mat(name + "_tyre", (0.015, 0.015, 0.015), 0.8)
    for x_ in (-0.55, 0.55):
        bpy.ops.mesh.primitive_torus_add(major_radius=0.31, minor_radius=0.04, location=(x_, 0, 0.35), rotation=(math.radians(90), 0, 0), major_segments=28, minor_segments=8)
        o = bpy.context.active_object; o.data.materials.append(tyre); o.parent = B
        cyl(name + "_hub", 0.07, 0.06, (x_, 0, 0.35), metal, rot=(math.radians(90), 0, 0), parent=B)
        for k in range(6):
            ang = k * math.pi / 3; tube(name + "_spk", Vector((x_, 0, 0.35)), Vector((x_ + 0.28 * math.cos(ang), 0, 0.35 + 0.28 * math.sin(ang))), 0.004, metal, parent=B)
    pts = dict(rh=(-0.55, 0, 0.35), bb=(-0.05, 0, 0.3), st=(-0.22, 0, 0.82), ht=(0.4, 0, 0.88), fh=(0.55, 0, 0.35))
    for p0, p1 in (("rh", "bb"), ("bb", "st"), ("rh", "st"), ("st", "ht"), ("bb", "ht"), ("ht", "fh")):
        tube(name + "_t", Vector(pts[p0]), Vector(pts[p1]), 0.028, frm, parent=B)
    box(name + "_batt", (0.42, 0.1, 0.13), (0.17, 0, 0.6), mat(name + "_battm", (0.08, 0.08, 0.09), 0.3), rot=(0, math.radians(-30), 0), bevel=0.02, parent=B)
    box(name + "_seat", (0.26, 0.15, 0.07), (-0.25, 0, 0.9), mat(name + "_seatm", (0.02, 0.02, 0.02), 0.7), bevel=0.02, parent=B)
    tube(name + "_stem", Vector((0.4, 0, 0.88)), Vector((0.36, 0, 1.07)), 0.022, frm, parent=B)
    tube(name + "_bar", Vector((0.36, -0.32, 1.07)), Vector((0.36, 0.32, 1.07)), 0.016, frm, parent=B)
    box(name + "_lightf", (0.05, 0.09, 0.06), (0.46, 0, 0.95), emit_mat(name + "_lf", (1.0, 0.97, 0.9), 30), parent=B)
    box(name + "_lightr", (0.03, 0.06, 0.04), (-0.62, 0, 0.72), emit_mat(name + "_lr", (1.0, 0.08, 0.05), 12), parent=B)
    box(name + "_mot", (0.1, 0.1, 0.1), (-0.55, 0, 0.35), mat(name + "_motm", (0.1, 0.1, 0.12), 0.4, 0.5), parent=B)
    return B
BIKE = make_bike("bike"); BIKE2 = make_bike("bike2")      # BIKE2: the one passing behind her at the end
SEAT_L = Vector((-0.27, 0, 0.93)); GRIP_L = Vector((0.36, 0.28, 1.07)); GRIP_R = Vector((0.36, -0.28, 1.07))
def bike_set(B, p, yaw_deg, lean_deg=0.0):
    B.location = p; B.rotation_euler = (math.radians(lean_deg), 0, math.radians(yaw_deg))
def on_bike(B, v): return B.matrix_world @ v

# the Rider's helmet (a skate-style shell that sits on the crown, the face shows) and his helmet on the bedsit desk
def make_helmet(name):
    Hm = empty(name, (0, 0, -80)); shell = mat(name + "_m", (0.02, 0.02, 0.025), 0.25, 0.1); stripe = mat(name + "_s", (0.75, 0.6, 0.05), 0.4)
    sphere(name + "_cap", 0.142, (0, 0, 0.0), shell, seg=32, parent=Hm); Hm.children[0].scale = (1.0, 1.08, 0.86)
    for ch in Hm.children:
        for f_ in ch.data.polygons: f_.use_smooth = True
    bpy.ops.mesh.primitive_torus_add(major_radius=0.138, minor_radius=0.012, location=(0, 0, -0.02)); o = bpy.context.active_object
    for f_ in o.data.polygons: f_.use_smooth = True
    o.data.materials.append(stripe); o.parent = Hm; o.scale = (1.0, 1.08, 1.0)
    return Hm
HELMET = make_helmet("helmet"); HELMET2 = make_helmet("helmet_desk")

# =====================================================================================================================
# BEDSIT (0, 200): the Rider sits facing +x at the desk; the window is in the wall behind the desk (x=+1.7)
OB = Vector((0, 200, 0))
box("b_floor", (5, 5, 0.1), OB + Vector((0, 0, -0.05)), noise_mat("b_floorm", (0.13, 0.1, 0.08), (0.18, 0.14, 0.1), 7))
box("b_wall_x", (0.1, 5, 2.6), OB + Vector((1.75, 0, 1.3)), mat("b_wallm", (0.34, 0.33, 0.3), 0.9))
box("b_wall_y", (5, 0.1, 2.6), OB + Vector((0, 1.6, 1.3)), mat("b_wallm2", (0.3, 0.29, 0.27), 0.9))
box("b_ceil", (5, 5, 0.1), OB + Vector((0, 0, 2.65)), mat("b_ceilm", (0.4, 0.38, 0.35), 0.9))
box("b_window", (0.05, 1.2, 1.0), OB + Vector((1.69, 0.55, 1.55)), emit_mat("b_winm", (0.12, 0.2, 0.45), 1.6))
for dy in (-0.15, 1.25):
    box("b_curtain", (0.06, 0.32, 1.5), OB + Vector((1.62, dy, 1.5)), mat("b_curtm", (0.18, 0.06, 0.06), 0.95))
DESK_X = 1.0; DZ = 0.75
box("b_desk", (0.7, 1.3, 0.04), OB + Vector((DESK_X, 0.2, DZ - 0.02)), mat("b_deskm", (0.12, 0.08, 0.05), 0.5))
for dx, dy in ((-0.3, -0.4), (0.3, -0.4), (-0.3, 0.8), (0.3, 0.8)): tube("b_dleg", OB + Vector((DESK_X + dx, dy, 0)), OB + Vector((DESK_X + dx, dy, DZ - 0.04)), 0.02, metal)
# laptop: base on the desk, screen facing -x (toward him)
LAP = OB + Vector((DESK_X - 0.05, 0.1, DZ))
box("b_lapbase", (0.24, 0.34, 0.016), LAP + Vector((0, 0, 0.008)), mat("b_lapm", (0.2, 0.2, 0.22), 0.3, 0.7), bevel=0.004)
LAPSCR_M, LAPSCR_TX = img_mat("lapscr", 1.4)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); LS = bpy.context.active_object; LS.name = "lapscr"; LS.scale = (0.33, 0.206, 1)
bpy.ops.object.transform_apply(scale=True); LS.data.materials.append(LAPSCR_M)
LS.location = LAP + Vector((0.12, 0, 0.11)); LS.rotation_euler = (math.radians(90), 0, math.radians(-90)); LS.rotation_euler.rotate_axis("X", math.radians(-12))
bk = box("b_lapback", (0.33, 0.206, 0.008), (0, 0, 0), mat("b_lapbm", (0.2, 0.2, 0.22), 0.3, 0.7)); bk.parent = LS; bk.location = (0, 0, -0.007)
lamp("b_lapglow", "AREA", LAP + Vector((-0.05, 0, 0.2)), 6, (0.55, 0.7, 1.0), 0.3, LAP + Vector((-0.6, 0, 0.45)), shadow=False)
# the tray of other people's phones (screens dark), her teal phone sits apart on the desk
CASEC = [(0.8, 0.2, 0.4), (0.9, 0.85, 0.8), (0.1, 0.1, 0.12), (0.3, 0.5, 0.9), (0.85, 0.6, 0.2), (0.4, 0.4, 0.45)]
box("b_tray", (0.32, 0.26, 0.03), OB + Vector((DESK_X + 0.05, 0.62, DZ + 0.015)), mat("b_traym", (0.15, 0.15, 0.17), 0.5))
for i, c_ in enumerate(CASEC):
    box(f"b_tph{i}", (0.074, 0.152, 0.01), OB + Vector((DESK_X - 0.05 + 0.065 * (i % 3) + 0.01 * i, 0.55 + 0.12 * (i // 3), DZ + 0.035 + 0.011 * i)),
        mat(f"b_tphm{i}", c_, 0.4), rot=(0, 0, math.radians(15 * (i - 2))), bevel=0.003)
YPH_DESK = OB + Vector((DESK_X - 0.2, -0.3, DZ + 0.006))
TRAY_AT = OB + Vector((DESK_X + 0.05, 0.62, DZ + 0.12))
T_TOSS = W("L17b", "opened") - 0.1
HELMET_DESK = OB + Vector((DESK_X + 0.1, -0.35, DZ + 0.1))
# desk lamp, bed, a chair
tube("b_lamppost", OB + Vector((DESK_X + 0.25, -0.35, DZ)), OB + Vector((DESK_X + 0.2, -0.3, DZ + 0.45)), 0.012, metal)
cyl("b_lampshade", 0.08, 0.1, OB + Vector((DESK_X + 0.12, -0.25, DZ + 0.45)), emit_mat("b_shade", (1.0, 0.72, 0.4), 3), verts=16)
lamp("b_desklamp", "POINT", OB + Vector((DESK_X + 0.1, -0.22, DZ + 0.38)), 40, (1.0, 0.7, 0.42), 0.1)
box("b_bed", (2.0, 0.95, 0.45), OB + Vector((-1.0, 1.05, 0.225)), mat("b_bedm", (0.2, 0.22, 0.28), 0.9), bevel=0.06)
box("b_duvet", (1.6, 0.98, 0.12), OB + Vector((-1.2, 1.05, 0.5)), mat("b_duvm", (0.32, 0.36, 0.45), 0.95), bevel=0.05)
box("b_poster", (0.6, 0.02, 0.85), OB + Vector((-0.8, 1.54, 1.6)), mat("b_postm", (0.6, 0.25, 0.1), 0.8))
CHAIR = OB + Vector((DESK_X - 0.6, 0.1, 0))
box("b_chseat", (0.45, 0.45, 0.05), CHAIR + Vector((0, 0, 0.47)), mat("b_chm", (0.05, 0.05, 0.06), 0.6))
box("b_chback", (0.05, 0.42, 0.5), CHAIR + Vector((-0.23, 0, 0.78)), mat("b_chm2", (0.05, 0.05, 0.06), 0.6))
cyl("b_chpost", 0.03, 0.45, CHAIR + Vector((0, 0, 0.225)), metal)
lamp("b_fill", "AREA", OB + Vector((-1.2, -1.6, 2.0)), 70, (0.55, 0.65, 1.0), 2.0, OB + Vector((0.4, 0.1, 1.0)))

# =====================================================================================================================
# CAFE (200, 0): counter along X at y=+0.75; the Barista behind it facing -y; You in front facing +y
OC = Vector((200, 0, 0))
box("k_floor", (8, 7, 0.1), OC + Vector((0, 0, -0.05)), noise_mat("k_floorm", (0.5, 0.45, 0.38), (0.6, 0.55, 0.46), 10, 0.4))
box("k_back", (8, 0.1, 3.0), OC + Vector((0, 2.6, 1.5)), mat("k_backm", (0.55, 0.47, 0.36), 0.85))
box("k_tile", (6, 0.05, 1.2), OC + Vector((0, 2.53, 1.9)), brick_mat("k_tilem", (0.9, 0.9, 0.86), (0.85, 0.85, 0.8), (0.55, 0.55, 0.52), 9.0, 0.3))
box("k_side", (0.1, 7, 3.0), OC + Vector((3.2, 0, 1.5)), mat("k_sidem", (0.5, 0.42, 0.32), 0.85))
box("k_window", (0.1, 4.0, 2.2), OC + Vector((-3.2, -0.5, 1.4)), emit_mat("k_winm", (0.12, 0.2, 0.45), 1.3))   # the dusk outside
box("k_ceil", (8, 7, 0.1), OC + Vector((0, 0, 3.05)), mat("k_ceilm", (0.3, 0.26, 0.22), 0.9))
box("k_counter", (3.6, 0.6, 1.0), OC + Vector((0.2, 0.75, 0.5)), mat("k_counterm", (0.25, 0.14, 0.07), 0.45), bevel=0.02)
box("k_top", (3.7, 0.7, 0.04), OC + Vector((0.2, 0.72, 1.02)), mat("k_topm", (0.85, 0.85, 0.82), 0.15))
box("k_machine", (0.7, 0.45, 0.5), OC + Vector((1.2, 1.0, 1.29)), mat("k_machm", (0.7, 0.7, 0.72), 0.2, 0.9), bevel=0.03)
box("k_case", (0.9, 0.4, 0.35), OC + Vector((-0.9, 0.75, 1.22)), glass_mat("k_caseg", (0.85, 0.9, 0.92)))
cakec = [(0.55, 0.3, 0.12), (0.9, 0.75, 0.5), (0.7, 0.15, 0.2), (0.95, 0.9, 0.8)]
for i in range(8): bsphere(0.05, OC + Vector((-1.25 + 0.1 * i, 0.75 + 0.06 * (i % 2), 1.11)), mat(f"k_cake{i}", cakec[i % 4], 0.7), seg=10)
box("k_menu", (1.8, 0.04, 0.8), OC + Vector((0.2, 2.5, 2.4)), mat("k_menum", (0.05, 0.06, 0.05), 0.8))
for i in range(5): bbox((1.2 - 0.15 * (i % 2), 0.01, 0.04), OC + Vector((0.2, 2.47, 2.65 - 0.12 * i)), emit_mat("k_chalk", (0.95, 0.95, 0.9), 0.8))
for i in range(6): bsphere(0.025, OC + Vector((-1.6 + 0.6 * i, 2.45, 2.9)), [bulb, bulb_r, bulb_g][i % 3], seg=6)
flush_batches()
for x_ in (-0.7, 0.6, 1.8):
    lamp("k_pend", "POINT", OC + Vector((x_, 0.6, 2.3)), 70, (1.0, 0.72, 0.42), 0.2)
    cyl("k_shade", 0.14, 0.18, OC + Vector((x_, 0.6, 2.42)), emit_mat(f"k_shadem{x_}", (1.0, 0.7, 0.4), 3), verts=16)
    tube("k_flex", OC + Vector((x_, 0.6, 2.5)), OC + Vector((x_, 0.6, 3.0)), 0.006, metal)
lamp("k_front", "AREA", OC + Vector((0.2, -2.6, 2.2)), 90, (1.0, 0.82, 0.65), 3.0, OC + Vector((0, 0.5, 1.2)))
lamp("k_winfill", "AREA", OC + Vector((-3.0, -0.5, 1.6)), 60, (0.5, 0.6, 1.0), 3.0, OC + Vector((0, 0.3, 1.2)))
MUG = cyl("k_mug", 0.045, 0.1, OC + Vector((0.55, 0.62, 1.09)), mat("k_mugm", (0.95, 0.95, 0.93), 0.4), verts=16)

# =====================================================================================================================
# cast
C = {"YOU": load_char("Female_Adult_01", True, "tex"), "RIDER": load_char("Male_Adult_07", True, "tex")}
BARISTA = load_char("Female_Adult_08", False, "tex"); PASSER = load_char("Male_Adult_09", False, "tex")
WALKER = load_char("Female_Adult_12", False, "tex")
OFFSTAGE = Vector((0, 0, -200))
def head_of(who): return bone_world(C[who]["arm"], "Bip01 Head")
def hdg(v): return math.degrees(math.atan2(v.x, -v.y))
def wear_head(obj, c, along):
    hd = bone_world(c["arm"], "Bip01 Head"); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); obj.location = hd + up * along
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler(); obj.scale = (1, 1, 1)
def seat_on(c, key, loc, heading, clip, t, seat):
    """drive a sitting clip, then shift the whole armature so the pelvis sits on the seat point"""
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
# choreography. The cold open (street): she walks +x along the pavement scrolling; the e-bike comes up the pavement edge
# behind her, his left hand takes the phone. eff(t): real time, slow motion (x0.35) through the grab, then real time.
GX = 0.0
TE_GRAB = 0.5
SLO0, SLO_T = 0.4, 1.4                 # slow motion from 0.4 s to 1.4 s (real); choreography time 0.4 .. 0.75
def eff(t):
    if t < SLO0: return t
    if t < SLO_T: return SLO0 + (t - SLO0) * 0.35
    return SLO0 + (SLO_T - SLO0) * 0.35 + (t - SLO_T)
YOU_V = 1.3
def you_sn(te): return Vector((GX - YOU_V * (TE_GRAB - te), 0.85, PV))
H_X = hdg(Vector((1, 0, 0)))
def phone_you(te): return you_sn(te) + Vector((0.2, -0.2, 1.05))     # her right hand (the kerb side), screen up to her face
def bike_x(te):
    v0, v1 = 7.0, 5.5
    return GX - 0.2 + (v0 * (te - TE_GRAB) if te < 1.5 else v0 * (1.5 - TE_GRAB) + v1 * (te - 1.5))
def bike_state(te):
    """(position of the bike root, yaw deg, lean deg): up the pavement edge, off the kerb into the road, then weaving"""
    x_ = bike_x(te)
    if te < 0.75: y_ = 0.25
    elif te < 1.6: y_ = lerp(0.25, -2.4, ease((te - 0.75) / 0.85))
    else: y_ = -2.4 + 0.45 * math.sin((te - 1.6) * 2.2)
    dy = (bike_state_y(te + 0.02) - bike_state_y(te - 0.02)) / 0.04; vx = 7.0 if te < 1.5 else 5.5
    yaw = math.degrees(math.atan2(dy, vx)); z_ = PV if y_ > 0.05 else 0.0
    return Vector((x_, y_, z_)), yaw, -yaw * 0.6
def bike_state_y(te):
    if te < 0.75: return 0.25
    if te < 1.6: return lerp(0.25, -2.4, ease((te - 0.75) / 0.85))
    return -2.4 + 0.45 * math.sin((te - 1.6) * 2.2)

# key times (all from the voice timeline; the same anchors as compose_tm.py)
T_PEEL = (W("L08", "that") - 0.15, W("L08", "that") + 0.45)                # the fake page peels off the grin
T_TAP_SEND = W("L06", "found") - 0.05                                      # he hits send
T_REMOVE = (S["L09"] - 0.1, W("L09", "gone") + 0.1); T_SOLD = W("L09", "sold") - 0.15
T_LOST = S["L15"] - 0.35                                                   # her phone on his desk goes into Lost Mode
T_REW = S["L12"] + 0.2                                                      # rewind to the pavement (compose)
T_INS_FOUND = (W("L07", "thank") - 0.1, T_PEEL[0])                          # insert: the found text, then the fake sign-in
T_INS_WEB = (W("L13", "phone") + 0.25, E["L14"] + 0.1)                      # inserts: the browser steps
T_INS_CALL = (W("L16", "call") - 0.05, E["L16"] + 0.05)                      # inserts: the calls
T_INS_X = (S["L17"] - 0.05, W("L17", "never") - 0.05)                       # insert: the found text, crossed out
INSERT_SPANS = [(T_INS_FOUND[0] + 0.1, T_INS_FOUND[1]), (T_INS_WEB[0] + 0.1, T_INS_WEB[1] - 0.05), (T_INS_CALL[0] + 0.1, T_INS_CALL[1] - 0.1),
                (T_INS_X[0] + 0.1, T_INS_X[1] - 0.1)]
T_BIKE2 = S["L19"] + 0.5                                                    # a bike passes behind her at the end
T_TILT = E["L19"] - 1.0                                                     # the last shot cranes down to kerb level (= frame 1)
YOU_END = Vector((CAFE_X + 2.6, 1.0, PV))                                   # where she stops at the end
CAFE_DOOR = Vector((CAFE_X + 1.4, 3.0, PV))

def cam_of(loc, tgt, lens, foc=None, roll=0.0): return Vector(loc), Vector(tgt), lens, Vector(foc if foc is not None else tgt), roll

# ---------------------------------------------------------------- shots
def sh_sn1(t):     # frame 1: kerb level ahead of her, dollying back fast; the bike bursts up the pavement edge behind her
    te = eff(t); y = you_sn(te); u = ramp(t, 0, SLO0)
    return cam_of(y + Vector((2.3 - 0.9 * t, -0.7 + 0.15 * u, 0.22 + 0.25 * u)), y + Vector((-0.9, -0.25, 0.85 + 0.1 * u)), 24, y + Vector((0, 0, 1.2)))
def sh_sn2(t):     # the grab in slow motion: three-quarter front, a slow arc round the hands
    u = ramp(t, SLO0, SLO_T); g = phone_you(TE_GRAB) + Vector((0.25 * u, 0, 0))
    return cam_of(g + Vector((1.25 - 0.35 * u, -1.0 - 0.3 * u, 0.05 - 0.1 * u)), g, 34, g)
def sh_sn3(t):     # whip-pan off her after the bike
    te = eff(t); y = you_sn(TE_GRAB + 0.12); bp, _, _ = bike_state(te); u = ease(ramp(t, SLO_T, SLO_T + 0.22))
    hd = head_of("YOU") if C["YOU"] else y + Vector((0, 0, 1.6))
    eye = y + Vector((-0.9, 1.0, 1.35)); tg = hd.lerp(bp + Vector((0, 0, 1.2)), u)
    return cam_of(eye, tg, lerp(30, 40, u), tg)
def sh_glove(t):   # riding with the bike: close on her phone at his left grip, the lock screen lighting up
    te = eff(t); p = YPH.matrix_world.translation; F = BIKE.matrix_world.to_3x3() @ Vector((1, 0, 0)); L = BIKE.matrix_world.to_3x3() @ Vector((0, 1, 0))
    return cam_of(p + F * 0.38 + L * 0.3 + Vector((0, 0, 0.22)), p, 30, p)
def sh_ride(t):    # tracking alongside from the road side: him weaving, smug, the shops streaking behind
    h = head_of("RIDER"); bp = BIKE.location
    return cam_of(Vector((bp.x + 0.9, -5.0, 1.25 + 0.04 * math.sin(t * 9))), h + Vector((0, 0, -0.3)), 32, h)
def sh_chase(t):   # her three steps after him, then she stops, hands on hips
    h = head_of("YOU"); u = ramp(t, S["L04"], E["L04"])
    return cam_of(Vector((CHASE_STOP.x + 2.4 - 0.4 * u, 0.05, 1.35)), h + Vector((0, 0, -0.25)), 30, h)
def sh_laptop(t):  # bedsit: snap zoom over his shoulder onto the laptop, the fake 'found' text being typed
    u = ease(clamp((t - S["L05"] + 0.05) / 0.22)); sc_ = LS.matrix_world.translation
    return cam_of(head_of("RIDER") + Vector((-0.45, -0.32, 0.12)), sc_, lerp(28, 62, u), sc_)
def sh_rider(t):   # from behind the laptop: him lit by the screen; send; the grin
    h = head_of("RIDER"); u = ramp(t, S["L06"], E["L06"])
    return cam_of(h + Vector((lerp(0.95, 0.8, u), -0.28, -0.08)), h + Vector((0, 0, -0.08)), 34, h)
def sh_found(t):   # cafe: medium on You at the counter with the borrowed phone; relief
    h = head_of("YOU"); return cam_of(h + Vector((0.85, 0.9, -0.15)), h + Vector((-0.05, -0.05, -0.2)), 34, h)
def sh_grin(t):    # close on the Rider's grin (the fake page peels off it in compose)
    h = head_of("RIDER"); u = ramp(t, S["L08"], S["L09"])
    return cam_of(h + Vector((lerp(0.62, 0.5, u), -0.12, -0.03)), h + Vector((0, 0, -0.03)), 40, h)
def sh_remove(t):  # over his shoulder: Remove this device? then SOLD
    sc_ = LS.matrix_world.translation; h = head_of("RIDER"); u = ramp(t, S["L09"], E["L09"])
    return cam_of(h + Vector((-0.4, 0.28, 0.1)) + Vector((0.1 * u, 0, 0)), sc_.lerp(h, 0.15), 34, sc_)
def sh_joking(t):  # cafe: two-shot from the window side, You flat, the Barista wincing
    m_ = (head_of("YOU") + bone_world(BARISTA["arm"], "Bip01 Head")) / 2
    return cam_of(m_ + Vector((1.1, -1.75, 0.0)), m_ + Vector((0, 0, -0.2)), 28, head_of("YOU"))
def sh_follow(t):  # You straight down the lens, close; pushes in on "here's your ten minutes"
    h = head_of("YOU"); u = ramp(t, S["L11"], E["L12"])
    return cam_of(h + Vector((0.1, -lerp(0.95, 0.62, u), -0.05)), h + Vector((0, 0, -0.07)), 36, h)
def sh_borrow(t):  # rewind to the pavement: a passer-by hands her his phone (the browser inserts cover most of it)
    h = head_of("YOU"); return cam_of(h + Vector((0.6, -1.35, -0.2)), h + Vector((0.3, 0, -0.35)), 30, h)
def sh_locked(t):  # bedsit: close on her phone on his desk going into Lost Mode, then tilt up to his face dropping
    p = YPH_DESK; h = head_of("RIDER"); u = ease(ramp(t, S["L15"] + 0.3, S["L15"] + 1.0))
    eye = p + Vector((-0.25, -0.35, 0.32)); tg = p.lerp(h + Vector((0, 0, -0.05)), u)
    return cam_of(eye.lerp(h + Vector((0.55, -0.55, -0.05)), u), tg, lerp(40, 34, u), tg)
def sh_calls(t):   # cafe: medium on You, the borrowed phone at her ear
    h = head_of("YOU"); return cam_of(h + Vector((0.65, 0.8, 0.03)), h + Vector((0.05, 0, -0.12)), 32, h)
def sh_frozen(t):  # bedsit: from behind the laptop, he jabs at her locked phone; nothing
    h = head_of("RIDER"); u = ramp(t, S["L16b"], E["L16b"])
    return cam_of(h + Vector((0.8, 0.35, -0.12)), h + Vector((0.1, -0.1, -0.2)), lerp(30, 34, u), h)
def sh_toss(t):    # bedsit: side-on wide, he tosses her phone into the tray with the others
    m_ = (head_of("RIDER") + TRAY_AT) / 2
    return cam_of(m_ + Vector((0.2, -1.55, 0.15)), m_ + Vector((0, 0, -0.05)), 30, head_of("RIDER"))
def sh_teacher(t): # cafe: You down the lens, teacher mode
    h = head_of("YOU"); u = ramp(t, S["L17"], E["L17"])
    return cam_of(h + Vector((-0.15, -lerp(0.9, 0.75, u), -0.04)), h + Vector((0, 0, -0.08)), 36, h)
def sh_walkout(t): # street: out of the cafe door, the camera backing up ahead of her
    h = head_of("YOU"); return cam_of(h + Vector((1.7, -0.6, -0.05)), h + Vector((0, 0, -0.2)), 30, h)
def sh_end(t):     # pavement: talking to the lens, a bike rips past behind her; she clutches her pocket; crane down to kerb level
    h = head_of("YOU"); u = ease(ramp(t, T_TILT, T_TILT + 0.95))
    eye0 = h + Vector((1.05, -0.55, -0.05)); tg0 = h + Vector((0, 0, -0.1))
    y = YOU_END; eye1 = y + Vector((2.3, -0.7, 0.22)); tg1 = y + Vector((-0.9, -0.25, 0.85))
    return cam_of(eye0.lerp(eye1, u), tg0.lerp(tg1, u), lerp(32, 24, u), tg0.lerp(y + Vector((0, 0, 1.2)), u))

SHOTS = [("sn1", -1, SLO0, sh_sn1), ("sn2", SLO0, SLO_T, sh_sn2), ("sn3", SLO_T, S["L02"] - 0.05, sh_sn3),
         ("glove", S["L02"] - 0.05, S["L03"] - 0.1, sh_glove), ("ride", S["L03"] - 0.1, S["L04"] - 0.1, sh_ride),
         ("chase", S["L04"] - 0.1, S["L05"] - 0.05, sh_chase), ("laptop", S["L05"] - 0.05, S["L06"] - 0.05, sh_laptop),
         ("rider", S["L06"] - 0.05, S["L07"] - 0.1, sh_rider), ("found", S["L07"] - 0.1, S["L08"] - 0.1, sh_found),
         ("grin", S["L08"] - 0.1, S["L09"] - 0.1, sh_grin), ("remove", S["L09"] - 0.1, S["L10"] - 0.1, sh_remove),
         ("joking", S["L10"] - 0.1, S["L11"] - 0.1, sh_joking), ("follow", S["L11"] - 0.1, T_REW, sh_follow),
         ("borrow", T_REW, S["L15"] - 0.1, sh_borrow), ("locked", S["L15"] - 0.1, S["L16"] - 0.1, sh_locked),
         ("calls", S["L16"] - 0.1, S["L16b"] - 0.1, sh_calls), ("frozen", S["L16b"] - 0.1, S["L17"] - 0.1, sh_frozen),
         ("teacher", S["L17"] - 0.1, S["L17b"] - 0.1, sh_teacher), ("toss", S["L17b"] - 0.1, S["L18"] - 0.1, sh_toss),
         ("walkout", S["L18"] - 0.1, S["L19"] - 0.1, sh_walkout), ("end", S["L19"] - 0.1, T_END + 5, sh_end)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[0] if t < SHOTS[0][1] else SHOTS[-1]
SET_OF = {"sn1": "street", "sn2": "street", "sn3": "street", "glove": "street", "ride": "street", "chase": "street", "borrow": "street",
          "walkout": "street", "end": "street", "laptop": "bedsit", "rider": "bedsit", "grin": "bedsit", "remove": "bedsit",
          "locked": "bedsit", "frozen": "bedsit", "toss": "bedsit", "found": "cafe", "joking": "cafe", "follow": "cafe", "calls": "cafe", "teacher": "cafe"}
CLOSE = ("glove", "laptop", "locked", "sn2")
CHASE_START = you_sn(TE_GRAB + 0.15); CHASE_STOP = CHASE_START + Vector((2.2, 0, 0))

# =====================================================================================================================
# per-frame action
def hide_all_but(keep):
    for o_ in (YPH, BPH, BIKE, BIKE2, HELMET, HELMET2):
        if o_ not in keep: o_.location = OFFSTAGE
    for c in (BARISTA, PASSER, WALKER):
        if c not in keep: place_arm(c, OFFSTAGE, 0)

def rider_on_bike(te, t, B, phone=True):
    R = C["RIDER"]; bp, yaw, lean = bike_state(te); bike_set(B, bp, yaw, lean); bpy.context.view_layer.update()
    seat = on_bike(B, SEAT_L + Vector((0.02, 0, 0.06)))
    seat_on(R, "RIDER_BIKE", bp, hdg(Vector((math.cos(math.radians(yaw)), math.sin(math.radians(yaw)), 0))), "m_sit_chair_idle_neutral_01", t, seat)
    gl, gr = on_bike(B, GRIP_L), on_bike(B, GRIP_R)
    hand_to(R, "R", gr + Vector((0, 0, 0.02)), (0, 0, -0.5))
    return gl, gr

def street_snatch(t, camp):
    te = eff(t); rig.T_NOW = te
    Y, R = C["YOU"], C["RIDER"]; hide_all_but((YPH, BIKE, HELMET, WALKER))
    drive(WALKER, "WALKER", Vector((9.0 - 1.2 * te, 2.6, PV)), hdg(Vector((-1, 0, 0))), "f_walk_neutral_01", te)
    # her: walking and scrolling, then the chase and the stop
    if t < S["L04"] - 0.1:
        yp = you_sn(min(te, TE_GRAB + 0.12)); clip = "f_walk_neutral_01" if te < TE_GRAB + 0.12 else "f_idle_nervous_02"
        drive(Y, "YOU_SN", yp, H_X, clip, te)
    else:
        p_, h_, walking = walk_path(t, S["L04"] - 0.1, CHASE_START, CHASE_STOP, 2.6)
        drive(Y, "YOU_SN", p_, H_X, "f_walk_fast_01" if walking else "f_idle_breathe_01", t)
    gl, gr = rider_on_bike(te, t, BIKE)
    bpy.context.view_layer.update()
    chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y); pel = bone_world(Y["arm"], "Bip01 Pelvis")
    show(YPH_TX, "lock3", lambda: UI.lock(3) if te > 0.9 else UI.lock(1))
    if te > 0.9: show(YPH_TX, "lock3", lambda: UI.lock(3))
    else: show(YPH_TX, "lock1", lambda: UI.lock(1))
    if te < TE_GRAB:                                                   # she scrolls; his left hand reaches out from the bars
        hold(Y, "R", YPH, phone_you(te), phone_you(te) + Vector((-0.25, 0.3, 0.3)))
        reach = ramp(te, TE_GRAB - 0.2, TE_GRAB); hand_to(R, "L", gl.lerp(phone_you(te) + Vector((0, -0.03, 0)), reach), (0, 0, -0.5))
    elif te < TE_GRAB + 0.12:                                          # ripped out of her hand
        k = ramp(te, TE_GRAB, TE_GRAB + 0.12); ph = phone_you(TE_GRAB).lerp(gl + Vector((0, 0, 0.05)), k)
        flat(YPH, ph, 0); YPH.rotation_euler = (math.radians(30 * (1 - k)), math.radians(20 * (1 - k)), math.radians(20 * k))
        hand_to(R, "L", ph + Vector((0, 0, -0.02)), (0, 0, -0.5)); hand_to(Y, "R", ph.lerp(phone_you(te), 0.5), (0, 0, -0.5))
    else:                                                              # on his left grip, screen up to him
        ph = gl + Vector((0, 0, 0.045)); YPH.location = ph; YPH.rotation_euler = BIKE.rotation_euler.copy()
        YPH.rotation_euler.z += math.radians(90); hand_to(R, "L", ph + Vector((0, 0, -0.03)), (0, 0, -0.5))
        if t < S["L04"] - 0.1:
            k = ramp(te, TE_GRAB + 0.12, TE_GRAB + 0.3); hand_to(Y, "R", phone_you(TE_GRAB).lerp(chY + FY * 0.45 + Vector((0, 0, 0.25)), k), (0, 0, -0.5))
        elif t > E["L04"] - 0.6:                                       # hands on hips, out of breath
            hand_to(Y, "R", pel + RY * 0.2 + Vector((0, 0, 0.12)), (0, 0, -0.3)); hand_to(Y, "L", pel - RY * 0.2 + Vector((0, 0, 0.12)), (0, 0, -0.3))
        else:
            hand_to(Y, "R", chY + FY * 0.4 + Vector((0, 0, 0.2 + 0.05 * math.sin(t * 9))), (0, 0, -0.5))
    if not (TE_GRAB <= te < TE_GRAB + 0.12) and te < TE_GRAB: hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
    elif te >= TE_GRAB + 0.12 and not t > E["L04"] - 0.6: hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
    look_at(Y, YPH.matrix_world.translation if te < TE_GRAB + 0.1 else head_of("RIDER"), 0.85)
    if t >= S["L03"] - 0.1 and camp is not None: look_at(R, camp, 0.5)
    else: look_at(R, YPH.matrix_world.translation if te < TE_GRAB + 0.2 else head_of("RIDER") + fwd(hdg(Vector((1, 0, 0)))) * 3, 0.8)
    set_face(Y, t, "YOU", [[0, "happy", 0.4], [0.5, "shock", 1], [S["L04"], "angry", 0.9], [E["L04"] - 0.5, "deflated", 1]], lips=lips_on("YOU", t))
    set_face(R, t, "RIDER", [[0, "focused", 0.8], [0.6, "grin", 0.9], [S["L03"], "smug", 1]], lips=lips_on("RIDER", t))
    bpy.context.view_layer.update(); wear_head(HELMET, R, 0.09); bpy.context.view_layer.update()

def street_late(t, camp, name):
    """L13-L14 (the pavement, borrowing a phone) and L18-L19 (out of the cafe, the end)"""
    rig.T_NOW = t
    Y, R = C["YOU"], C["RIDER"]; hide_all_but((BPH, PASSER, BIKE2, HELMET))
    if name == "borrow":
        yp = you_sn(TE_GRAB + 0.12) + Vector((1.0, 0, 0)); drive(Y, "YOU_B", yp, hdg(Vector((0.3, -1, 0))), "f_idle_nervous_02", t)
        pp = yp + Vector((0.75, 0.15, 0)); drive(PASSER, "PASSER", pp, hdg(yp - pp), "m_idle_neutral_01", t)
        place_arm(R, OFFSTAGE, 0); BIKE2.location = OFFSTAGE; HELMET.location = OFFSTAGE
        bpy.context.view_layer.update(); chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y); hY = head_of("YOU")
        k = ramp(t, T_REW + 0.1, T_REW + 0.6); chP = bone_world(PASSER["arm"], "Bip01 Spine2"); FP, RP = body_frame(PASSER)
        p0 = chP + FP * 0.35 + Vector((0, 0, -0.05)); p1 = chY + FY * 0.3 + Vector((0, 0, 0.0))
        hold(Y, "R", BPH, p0.lerp(p1, k), hY); hand_to(PASSER, "R", p0 + Vector((0, 0, -0.03)) if k < 0.6 else chP + RP * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.5))
        hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
        show(BPH_TX, "bph_web", lambda: UI.find_web(2, 0.0))
        look_at(Y, BPH.matrix_world.translation, 0.85); look_at(PASSER, hY, 0.7)
        set_face(Y, t, "YOU", [[0, "worried", 0.9], [S["L13"] + 0.6, "focused", 1]], lips=lips_on("YOU", t))
        return
    place_arm(PASSER, OFFSTAGE, 0); BPH.location = OFFSTAGE
    if t < S["L19"] - 0.1:
        p_, h_, walking = walk_path(t, S["L18"] - 0.5, CAFE_DOOR, YOU_END, 1.3)
        drive(Y, "YOU_E", p_, h_ if walking else hdg(Vector((0.4, -1, 0))), "f_walk_neutral_01" if walking else "f_gestic_talk_excited_01", t)
    else:
        drive(Y, "YOU_E", YOU_END, hdg(Vector((0.5, -1, 0))), "f_gestic_talk_excited_01" if t < E["L19"] - 0.4 else "f_idle_neutral_01", t)
    # a second bike rips past behind her (road side, +x), the Rider's double in the helmet
    if T_BIKE2 - 1.2 <= t < T_BIKE2 + 1.5:
        te = t - T_BIKE2; bp = Vector((YOU_END.x - 0.6 + 8.0 * te, -2.0, 0)); bike_set(BIKE2, bp, 0, 0); bpy.context.view_layer.update()
        seat_on(R, "RIDER_B2", bp, H_X, "m_sit_chair_idle_neutral_01", t, on_bike(BIKE2, SEAT_L + Vector((0.02, 0, 0.06))))
        hand_to(R, "R", on_bike(BIKE2, GRIP_R) + Vector((0, 0, 0.02)), (0, 0, -0.5)); hand_to(R, "L", on_bike(BIKE2, GRIP_L) + Vector((0, 0, 0.02)), (0, 0, -0.5))
        look_at(R, head_of("YOU"), 0.7); set_face(R, t, "RIDER", [[0, "smug", 1]], lips=False)
        bpy.context.view_layer.update(); wear_head(HELMET, R, 0.09)
    else:
        place_arm(R, OFFSTAGE, 0); BIKE2.location = OFFSTAGE; HELMET.location = OFFSTAGE
    bpy.context.view_layer.update()
    chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y)
    if T_BIKE2 + 0.1 <= t < T_TILT:                                     # she clutches her coat pocket as it passes
        hand_to(Y, "L", chY + FY * 0.12 - RY * 0.08 + Vector((0, 0, -0.12)), (0, 0, -0.5))
    else: hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
    if camp is not None and S["L18"] <= t < T_TILT: hand_to(Y, "R", chY + FY * 0.22 + RY * 0.16 + Vector((0, 0, -0.06 + 0.03 * math.sin(t * 7))), (0, 0, -0.5))
    else: hand_to(Y, "R", chY + RY * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    if camp is not None and t < T_TILT: look_at(Y, camp, 0.85)
    elif T_BIKE2 - 0.1 <= t < T_BIKE2 + 0.5: look_at(Y, head_of("RIDER"), 0.7)
    set_face(Y, t, "YOU", [[0, "helpful", 0.9], [S["L19"], "cheeky", 0.9], [T_BIKE2 + 0.1, "incredulous", 0.8], [T_BIKE2 + 0.8, "cheeky", 0.9]], lips=lips_on("YOU", t))

def bedsit_frame(t, camp, name):
    rig.T_NOW = t
    Y, R = C["YOU"], C["RIDER"]; hide_all_but((YPH, HELMET2)); place_arm(Y, OFFSTAGE, 0)
    HELMET2.location = HELMET_DESK if name != "toss" else OFFSTAGE; HELMET2.rotation_euler = (0, math.radians(20), 0)
    seat_on(R, "RIDER_DESK", CHAIR, H_X, "m_sit_chair_idle_neutral_01", t, CHAIR + Vector((0.02, 0, 0.55)))
    bpy.context.view_layer.update()
    kb = LAP + Vector((-0.05, 0, 0.03)); FR, RR = body_frame(R)
    # the laptop screen
    if name == "toss":
        show(LAPSCR_TX, "lap_send_20", lambda: UI.laptop("send", 1.0), size=(800, 500))
    elif t < S["L08"] - 0.1:
        p = clamp((t - S["L05"] + 0.1) / max(0.5, T_TAP_SEND - S["L05"]))
        show(LAPSCR_TX, f"lap_send_{int(p * 20)}", lambda: UI.laptop("send", p * 0.89 if t < T_TAP_SEND else 1.0), size=(800, 500))
    elif t < T_SOLD:
        p = clamp((t - T_REMOVE[0]) / (T_REMOVE[1] - T_REMOVE[0])); q = int(p * 10)
        show(LAPSCR_TX, f"lap_remove_{q}", lambda: UI.laptop("remove", q / 10), size=(800, 500))
    else:
        p = clamp((t - T_SOLD) / 0.6); q = int(p * 10)
        show(LAPSCR_TX, f"lap_sold_{q}", lambda: UI.laptop("sold", q / 10), size=(800, 500))
    # her phone on the desk: dark, then Lost Mode
    if t >= T_TOSS - 0.5:                                              # picked up, then tossed in an arc into the tray
        k = ramp(t, T_TOSS - 0.5, T_TOSS); u = clamp((t - T_TOSS) / 0.35)
        hold_p = head_of("RIDER") + body_frame(R)[0] * 0.38 + Vector((0, 0, -0.3))
        if u <= 0: flat(YPH, YPH_DESK.lerp(hold_p, k), 75)
        else:
            p_ = hold_p.lerp(TRAY_AT + Vector((0, 0, 0.02)), u) + Vector((0, 0, 0.25 * math.sin(math.pi * u)))
            YPH.location = p_; YPH.rotation_euler = (math.radians(200 * u), math.radians(40 * u), math.radians(75))
    else: flat(YPH, YPH_DESK, 75)
    if t >= T_LOST: show(YPH_TX, "lostmode", lambda: UI.lost_mode(1.0))
    else: black_screen(YPH_TX)
    # hands: typing; the send tap; Remove on the trackpad; reach for the phone when it lights up
    if abs(t - T_TAP_SEND) < 0.3 or abs(t - T_REMOVE[1]) < 0.3:
        tc = T_TAP_SEND if abs(t - T_TAP_SEND) < 0.3 else T_REMOVE[1]; k = max(0.0, 1 - abs(t - tc) / 0.15)
        hand_to(R, "R", kb + RR * 0.06 + Vector((0, 0, 0.02 + 0.12 * (1 - k))), (0, 0, -0.5))
    elif t >= T_TOSS - 0.5 and name == "toss":
        u = clamp((t - T_TOSS) / 0.2); hand_to(R, "R", YPH.matrix_world.translation + Vector((0, 0, 0.03)) if u < 1 else kb + RR * 0.08 + Vector((0, 0, 0.1)), (0, 0, -0.5))
    elif name == "frozen":                                             # jabs at the locked phone
        hand_to(R, "R", YPH_DESK + Vector((0, 0, 0.03 + 0.06 * abs(math.sin(t * 9)))), (0, 0, -0.5))
    elif t >= T_LOST + 0.4 and name == "locked":
        k = ease(ramp(t, T_LOST + 0.4, T_LOST + 1.0)); hand_to(R, "R", (kb + RR * 0.08).lerp(YPH_DESK + Vector((0, 0, 0.04)), k), (0, 0, -0.5))
    else:
        hand_to(R, "R", kb + RR * 0.08 + Vector((0.02 * math.sin(t * 23), 0, 0.02 + 0.015 * abs(math.sin(t * 17)))), (0, 0, -0.5))
    hand_to(R, "L", kb - RR * 0.08 + Vector((0.02 * math.sin(t * 19 + 1), 0, 0.02 + 0.015 * abs(math.sin(t * 21)))), (0, 0, -0.5))
    if name in ("locked", "frozen"): look_at(R, YPH_DESK, 0.9)
    elif name == "toss": look_at(R, TRAY_AT if t > T_TOSS - 0.2 else LS.matrix_world.translation, 0.85)
    elif name == "grin" and camp is not None: look_at(R, camp, 0.8)
    elif name == "rider" and camp is not None and t > T_TAP_SEND + 0.2: look_at(R, camp, 0.7)
    else: look_at(R, LS.matrix_world.translation, 0.9)
    set_face(R, t, "RIDER", [[0, "focused", 0.9], [S["L06"], "smug", 1], [T_TAP_SEND + 0.1, "grin", 1], [S["L09"], "smug", 1],
                             [T_SOLD + 0.1, "grin", 1], [T_LOST - 0.6, "smug", 0.8], [T_LOST + 0.3, "shock", 1], [S["L15"] + 1.0, "deflated", 1],
                             [S["L16b"], "angry", 0.9], [W("L16b", "brilliant"), "deflated", 1], [S["L17b"], "flat", 1], [T_TOSS, "angry", 0.8]],
             lips=lips_on("RIDER", t))
    bpy.context.view_layer.update()

YOU_C = OC + Vector((-0.1, 0.05, 0)); BAR_C = OC + Vector((-0.1, 1.45, 0))
def cafe_frame(t, camp, name):
    rig.T_NOW = t
    Y, R = C["YOU"], C["RIDER"]; hide_all_but((BPH, BARISTA)); place_arm(R, OFFSTAGE, 0)
    to_cam = name in ("follow", "teacher") or (name == "calls" and t > E["L16"] - 0.3)
    h_you = hdg(Vector((0.1, 1, 0))) if not to_cam else hdg(Vector((0.05, -1, 0)))
    clipY = "f_gestic_talk_excited_01" if name in ("follow", "teacher") else "f_idle_neutral_01"
    if name == "found": clipY = "f_idle_nervous_02" if t < W("L07", "found") else "f_idle_breathe_01"
    drive(Y, "YOU_C", YOU_C, h_you, clipY, t)
    drive(BARISTA, "BAR", BAR_C, hdg(Vector((0, -1, 0))), "f_idle_neutral_01" if name != "joking" else "f_idle_nervous_01", t + 2)
    bpy.context.view_layer.update()
    hY = head_of("YOU"); chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y)
    hB = bone_world(BARISTA["arm"], "Bip01 Head"); chB = bone_world(BARISTA["arm"], "Bip01 Spine2"); FB, RB = body_frame(BARISTA)
    restY = chY + RY * 0.2 + Vector((0, 0, -0.38))
    if name in ("found", "joking"):                                       # the borrowed phone in both hands, reading
        p = chY + FY * 0.3 + Vector((0, 0, 0.02)); hold(Y, "R", BPH, p, hY); hand_to(Y, "L", p - RY * 0.05 + Vector((0, 0, -0.04)), (0, 0, -0.5))
        show(BPH_TX, "bph_found" if t < W("L07", "thank") else "bph_signin", lambda: UI.found_text(1.0) if t < W("L07", "thank") else UI.fake_signin(1.0))
        if name == "joking": show(BPH_TX, "bph_off", lambda: UI.lock(0))
    elif name == "calls":                                                 # at her ear
        ear = hY + RY * 0.09 + FY * 0.02 + Vector((0, 0, -0.03)); BPH.location = ear; aim_screen(BPH, hY + RY * 0.5)
        hand_to(Y, "R", ear + Vector((0, 0, -0.05)), (0, 0, -0.5)); hand_to(Y, "L", restY - RY * 0.4, (0, 0, -0.4))
        show(BPH_TX, "bph_call", lambda: UI.call("My bank", 0.5))
    else:
        BPH.location = OFFSTAGE
        if camp is not None: hand_to(Y, "R", chY + FY * 0.22 + RY * 0.16 + Vector((0, 0, -0.06 + 0.03 * math.sin(t * 7))), (0, 0, -0.5))
        else: hand_to(Y, "R", restY, (0, 0, -0.4))
        hand_to(Y, "L", restY - RY * 0.4, (0, 0, -0.4))
    hand_to(BARISTA, "R", chB + RB * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4)); hand_to(BARISTA, "L", chB - RB * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    if to_cam and camp is not None: look_at(Y, camp, 0.85)
    elif name in ("found", "joking"): look_at(Y, BPH.matrix_world.translation if t < S["L10"] else hB, 0.85)
    else: look_at(Y, hB, 0.7)
    look_at(BARISTA, hY if name != "joking" else BPH.matrix_world.translation, 0.8)
    set_face(Y, t, "YOU", [[0, "worried", 0.8], [W("L07", "found"), "relief", 1], [S["L10"] - 0.1, "flat", 1], [S["L11"], "helpful", 0.9],
                           [S["L12"], "cheeky", 0.8], [S["L16"], "focused", 1], [S["L17"], "helpful", 1], [W("L17", "him"), "smug", 0.8]],
             lips=lips_on("YOU", t))
    bpy.context.view_layer.update()

def set_frame(t, cam_loc=None):
    rig.T_NOW = t
    name = shot_at(t)[0]; where = SET_OF[name]
    if where == "street":
        if name in ("borrow", "walkout", "end"): street_late(t, cam_loc, name)
        else: street_snatch(t, cam_loc)
    elif where == "bedsit": bedsit_frame(t, cam_loc, name)
    else: cafe_frame(t, cam_loc, name)

# =====================================================================================================================
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8; cam.data.clip_start = 0.01
cam.data.clip_end = 300.0
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 60; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
# the streetlight at x=0 stands between the frame-1 camera and her: it leaves the shot for sn1 and sn2
POST0 = [o for o in bpy.data.objects if o.name.split(".")[0] in ("s_post", "s_arm", "s_head")
         and abs((o.matrix_world @ (sum((Vector(b) for b in o.bound_box), Vector()) / 8)).x) < 1.0]
def set_cam(t):
    name, t0, t1, fn = shot_at(t); r = fn(t); p, tg, lens, foc = r[:4]
    for o in POST0: o.hide_render = name in ("sn1", "sn2")   # its light stays, so her lighting does not jump at the cut
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    if name == "sn1": cam.rotation_euler.rotate_axis("Z", math.radians(-6 * (1 - ramp(t, 0, SLO0))))   # a little roll settling out
    cam.data.lens = lens; cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = 5.6 if name in CLOSE else 2.8
    where = SET_OF[name]
    fill_d.energy = 90 if where == "street" else 25 if where == "bedsit" else 60
    fill_d.color = (0.85, 0.88, 1.0) if where == "street" else (1.0, 0.86, 0.72)
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.4
for clip in ("f_idle_neutral_01", "f_idle_nervous_01", "f_idle_nervous_02", "f_idle_breathe_01", "f_gestic_talk_excited_01", "f_walk_neutral_01",
             "f_walk_fast_01", "m_idle_neutral_01", "m_sit_chair_idle_neutral_01"): bake(clip)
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
    od = "build/tm_test"; os.makedirs(od, exist_ok=True)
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
    print(f"Ten Minutes: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    import shutil
    for f in range(max(f0, 0), min(f1, F_END), a.step):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        hs = hidden_span(f / FPS)
        if hs and f % 12 and f - 1 >= 0 and hidden_span((f - 1) / FPS) == hs and os.path.exists(os.path.join(a.out, f"{f - 1:04d}.png")):
            shutil.copyfile(os.path.join(a.out, f"{f - 1:04d}.png"), p); continue
        render_frame(f, p)
