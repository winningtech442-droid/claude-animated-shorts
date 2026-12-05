"""menu_scene.py: the Phoneverse standalone "The Menu Trick" (5 Dec). Blender 5 / bpy, Cycles CPU. Same rig, faces and lip
sync as the series (shared helpers in rig.py), timed to this video's voice timeline (drafts/phoneverse-menu-trick/audio/out).
Global frame numbers from 0. New cast: You (the page), Dani (her mate), the Raffle Man (Santa hat, a leaflet, a ticket book).

Sets (far apart in one Blender scene):
  PUB    (origin)   a Friday-night pub in December: a tall round poser table by the door, fairy lights, a fake tree,
                    the bar along the back wall with a few drinkers, warm pendant lamps.
  STREET (x=200)    the pavement outside under one streetlight, brick wall, parked car, wet road.
compose_menu.py adds the lock-screen and settings inserts, the red lock-on ring, the STEP labels, the time card, the
rewind effect, the follow button, captions.

  .venv/bin/python render/menu_scene.py --test                 # one still per shot -> build/mt_test/
  .venv/bin/python render/menu_scene.py --frames 0 900         # a range (resumable) -> build/mt/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-menu-trick", "audio", "out")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403  (resets Blender to an empty scene)
import menu_ui as UI

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--one", type=int); ap.add_argument("--frames", nargs=2, type=int)
ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--step", type=int, default=1); ap.add_argument("--out", default="build/mt"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json")))
TL = {r["id"]: r for r in TLR}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def W(line, word, nth=0, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    hits = [x for x in WORDS if x["line"] == line and k(x) == word]
    if not hits: return S[line] if not end else E[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
T_END = E["L27"] + 0.35
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)

EXPR.update({
    "dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
    "worried": {"browInnerUp": 0.75, "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25, "mouthPressLeft": 0.2, "mouthPressRight": 0.2},
    "deflated": {"browInnerUp": 0.55, "eyeSquintLeft": 0.2, "eyeSquintRight": 0.2, "mouthFrownLeft": 0.5, "mouthFrownRight": 0.5, "mouthRollLower": 0.2},
    "salesman": {"mouthSmileLeft": 0.85, "mouthSmileRight": 0.85, "browOuterUpLeft": 0.5, "browOuterUpRight": 0.5, "cheekSquintLeft": 0.35, "cheekSquintRight": 0.35},
    "polite": {"mouthSmileLeft": 0.3, "mouthSmileRight": 0.3, "mouthPressLeft": 0.25, "mouthPressRight": 0.25, "browInnerUp": 0.2},
})
AU_ADD.update({
    "dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
    "worried": {"AU_01_InnerBrowRaiser": 0.9, "AU_15_LipCornerDepressor": 0.3, "AU_24_LipPressor": 0.3},
    "deflated": {"AU_01_InnerBrowRaiser": 0.7, "AU_15_LipCornerDepressor": 0.8, "AU_43_EyesClosed": 0.2},
    "salesman": {"AU_12_LipCornerPuller": 0.9, "AU_06_CheekRaiser": 0.6, "AU_02_OuterBrowRaiser": 0.4},
    "polite": {"AU_12_LipCornerPuller": 0.3, "AU_24_LipPressor": 0.3},
})

# =====================================================================================================================
# props and helpers (as in part5_scene.py)
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
def paper_mat(name, im_path):
    """a printed sheet: the picture as base colour, lit by the room (not glowing)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(im_path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = 0.75
    return m
SCREEN_KEY = {}
def show(tx, key, make, size=(540, 960)):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "mt_" + key.replace(" ", "_") + ".png")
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

YPH, YPH_TX = make_phone("youphone", (0.15, 0.55, 0.6))          # You's phone (teal case)
DPH, DPH_TX = make_phone("daniphone", (0.85, 0.75, 0.3))         # Dani's phone (mustard case)
leaf_png = os.path.join(UIC, "mt_leaflet.png")
if not os.path.exists(leaf_png): UI.leaflet().save(leaf_png)
def make_leaflet(name):
    o = empty(name, (0, 0, -80)); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); p_ = bpy.context.active_object
    p_.name = name + "_sheet"; p_.scale = (0.148, 0.21, 1); bpy.ops.object.transform_apply(scale=True)
    p_.data.materials.append(paper_mat(name + "_m", leaf_png)); p_.parent = o
    box(name + "_back", (0.146, 0.208, 0.0008), (0, 0, -0.0006), mat(name + "_bm", (0.92, 0.9, 0.86), 0.8), parent=o)
    return o
LEAF = make_leaflet("leaf"); LEAF2 = make_leaflet("leaf2")        # the one he uses; a fresh one for the return
TBOOK = empty("tbook", (0, 0, -80))
box("tb_body", (0.11, 0.06, 0.018), (0, 0, 0), mat("tbm", (0.95, 0.85, 0.2), 0.7), parent=TBOOK)
box("tb_top", (0.11, 0.02, 0.019), (0, 0.035, 0), mat("tbt", (0.85, 0.15, 0.15), 0.6), parent=TBOOK)

# =====================================================================================================================
# PUB: a tall round poser table at the origin (top z=TZ). The door is off to the left (x=-3); the bar along the back
# wall (y=+3); the front of the room (y<-2) is where most cameras sit. Warm and dim, fairy lights, a fake tree.
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.02, 0.025, 0.05, 1); bg.inputs[1].default_value = 0.4
TZ = 1.06
PX, PY, PZ = 9.0, 8.0, 3.0
floorm = noise_mat("p_floor", (0.07, 0.04, 0.025), (0.11, 0.065, 0.035), 9); wallm = mat("p_wall", (0.06, 0.14, 0.09), 0.85)
panel = mat("p_panel", (0.11, 0.055, 0.03), 0.5)
box("p_floor", (PX, PY, 0.1), (0, 0, -0.05), floorm); box("p_ceil", (PX, PY, 0.1), (0, 0, PZ + 0.05), mat("p_ceilm", (0.5, 0.42, 0.3), 0.9))
for dx, dy, w_, d_ in ((PX / 2, 0, 0.1, PY), (-PX / 2, 0, 0.1, PY), (0, PY / 2, PX, 0.1), (0, -PY / 2, PX, 0.1)):
    box("p_wall", (w_, d_, PZ), (dx, dy, PZ / 2), wallm)
    box("p_dado", (w_ + 0.02 if w_ > 1 else 0.12, d_ + 0.02 if d_ > 1 else 0.12, 1.0), (dx * 0.995, dy * 0.995, 0.5), panel)
for i in range(7): box("p_beam", (PX, 0.18, 0.2), (0, -3.5 + i * 1.2, PZ - 0.1), mat("p_beamm", (0.12, 0.07, 0.04), 0.7))
# the poser table + two more tables behind
tabm = mat("p_table", (0.09, 0.045, 0.02), 0.3); metal = mat("p_metal", (0.08, 0.08, 0.08), 0.4, 0.9)
def poser(x, y):
    cyl("p_ttop", 0.4, 0.04, (x, y, TZ - 0.02), tabm, verts=32); cyl("p_tleg", 0.035, TZ - 0.04, (x, y, (TZ - 0.04) / 2), metal, verts=12)
    cyl("p_tfoot", 0.25, 0.03, (x, y, 0.015), metal, verts=24)
poser(0, 0); poser(2.4, 1.2); poser(-2.2, 1.6)
# the bar: counter along the back wall, pumps, bottles on shelves
barm = mat("p_bar", (0.22, 0.12, 0.06), 0.4)
box("p_bar", (6.0, 0.7, 1.1), (0.8, 3.2, 0.55), barm, bevel=0.02); box("p_bartop", (6.1, 0.8, 0.05), (0.8, 3.15, 1.12), mat("p_bartopm", (0.3, 0.16, 0.08), 0.25))
for i in range(5):
    tube("p_pump", (-1.2 + i * 0.6, 3.0, 1.15), (-1.2 + i * 0.6, 3.0, 1.45), 0.025, mat(f"p_pumpm{i}", [(0.9, 0.9, 0.85), (0.1, 0.1, 0.1)][i % 2], 0.3, 0.6))
for j in range(2):
    box("p_shelf", (5.0, 0.25, 0.03), (0.8, 3.85, 1.6 + j * 0.45), mat("p_shelfm", (0.2, 0.12, 0.07), 0.5))
    for i in range(22):
        c_ = [(0.15, 0.4, 0.15), (0.5, 0.25, 0.08), (0.75, 0.7, 0.6), (0.3, 0.08, 0.1)][(i + j) % 4]
        cyl("p_bottle", 0.035, 0.28, (-1.6 + i * 0.22, 3.85, 1.76 + j * 0.45), glass_mat(f"p_bot{i}{j}", c_), verts=10)
box("p_mirror", (4.6, 0.02, 0.9), (0.8, 3.96, 2.3), mat("p_mirm", (0.6, 0.6, 0.62), 0.05, 1.0))
# the door on the left wall, a window with frost, the fake tree in the front-left corner
box("p_door", (0.06, 1.0, 2.1), (-PX / 2 + 0.06, -1.2, 1.05), mat("p_doorm", (0.1, 0.22, 0.15), 0.5))
box("p_doorglass", (0.07, 0.6, 0.7), (-PX / 2 + 0.07, -1.2, 1.6), emit_mat("p_dglass", (0.3, 0.4, 0.7), 0.6))
box("p_window", (0.07, 1.6, 1.0), (-PX / 2 + 0.07, 1.2, 1.7), emit_mat("p_win", (0.18, 0.25, 0.5), 0.5))
treem = mat("tree", (0.05, 0.26, 0.09), 0.85)
bulb = emit_mat("bulb", (1.0, 0.75, 0.38), 16); bulb_r = emit_mat("bulb_r", (1.0, 0.22, 0.18), 12); bulb_g = emit_mat("bulb_g", (0.3, 1.0, 0.45), 10)
bulb_b = emit_mat("bulb_b", (0.35, 0.5, 1.0), 12)
TX_, TY_ = -3.6, -3.0
for r_, z_ in ((0.6, 0.5), (0.47, 0.98), (0.32, 1.42), (0.18, 1.8)):
    bpy.ops.mesh.primitive_cone_add(radius1=r_, depth=0.7, location=(TX_, TY_, z_), vertices=18); bpy.context.active_object.data.materials.append(treem)
for i in range(34):
    h_ = rnd.uniform(0.2, 1.9); r_ = 0.6 * (1 - h_ / 2.2) + 0.04; a_ = rnd.uniform(0, 6.28)
    bsphere(0.03, (TX_ + r_ * math.cos(a_), TY_ + r_ * math.sin(a_), h_), [bulb, bulb_r, bulb_g, bulb_b][i % 4], seg=6)
# fairy lights in swags along the beams and over the bar
for row in range(3):
    y_ = -2.4 + row * 2.2
    for i in range(60):
        u = i / 59; x_ = lerp(-4.2, 4.2, u); z_ = PZ - 0.22 - 0.25 * abs(math.sin(u * math.pi * 5))
        bsphere(0.016, (x_, y_, z_), [bulb, bulb_r, bulb, bulb_g, bulb_b][i % 5], seg=6)
for i in range(70):
    u = i / 69; bsphere(0.016, (lerp(-2.0, 3.6, u), 3.55, 2.85 - 0.18 * abs(math.sin(u * math.pi * 6))), [bulb, bulb_r, bulb_g][i % 3], seg=6)
# tinsel and cards behind the bar, beer mats and two empties on the other tables
cardc = [(0.8, 0.1, 0.12), (0.1, 0.45, 0.25), (0.95, 0.85, 0.3), (0.2, 0.35, 0.7), (0.95, 0.95, 0.95)]
CARDM = [mat(f"card{i}", c, 0.6) for i, c in enumerate(cardc)]
for i in range(14): bbox((0.14, 0.01, 0.19), (-1.4 + 0.3 * i, 3.9, 2.95 - 0.05 * math.sin(i)), CARDM[i % 5])
for x_, y_ in ((2.4, 1.2), (-2.2, 1.6)):
    cyl("p_empty", 0.04, 0.15, (x_ + 0.1, y_, TZ + 0.075), glass_mat("p_emptym"), verts=14)
flush_batches()
# pints on the poser table (amber with a head)
beer = mat("beer", (0.45, 0.18, 0.02), 0.08, emit=(0.5, 0.2, 0.02), strength=0.25); head_m = mat("beerhead", (0.95, 0.92, 0.85), 0.8)
def pint(name):
    o = empty(name, (0, 0, -80))
    bpy.ops.mesh.primitive_cone_add(radius1=0.034, radius2=0.042, depth=0.13, location=(0, 0, 0.065), vertices=24)
    g_ = bpy.context.active_object; g_.name = name + "_b"; g_.data.materials.append(beer); g_.parent = o
    for f_ in g_.data.polygons: f_.use_smooth = True
    cyl(name + "_h", 0.0425, 0.024, (0, 0, 0.14), head_m, verts=24, parent=o)
    cyl(name + "_base", 0.036, 0.012, (0, 0, 0.006), glass_mat(name + "_gm", (0.9, 0.85, 0.7)), verts=24, parent=o)
    return o
PINT1, PINT2 = pint("pint1"), pint("pint2")
P1_AT = Vector((-0.24, 0.14, TZ)); P2_AT = Vector((0.21, 0.1, TZ))
PH_AT = Vector((-0.12, -0.1, TZ + 0.0055))                         # You's phone, face up, between the pints, nearest the thief
DPH_AT = PH_AT + Vector((0.03, 0.0, 0.0))                           # Dani's phone in the last shot: same spot, so it loops
LEAF_START = PH_AT + Vector((0.05, -0.3, 0.0075))                    # frame 1: the leaflet already sliding in
# light: warm pendants over the tables, the bar glow, a cool kicker from the door
for x_, y_ in ((0, 0), (2.4, 1.2), (-2.2, 1.6)):
    lamp("p_pend", "POINT", (x_, y_, 2.2), 90, (1.0, 0.72, 0.42), 0.25)
    cyl("p_shade", 0.18, 0.16, (x_, y_, 2.32), emit_mat(f"p_shadem{x_}", (1.0, 0.7, 0.4), 3), verts=16)
    tube("p_flex", (x_, y_, 2.4), (x_, y_, PZ), 0.006, metal)
lamp("p_bar_glow", "AREA", (0.8, 2.6, 2.4), 200, (1.0, 0.68, 0.4), 4.0, (0.8, 3.2, 1.0))
lamp("p_door_kick", "AREA", (-3.6, -1.2, 2.0), 90, (0.6, 0.7, 1.0), 1.2, (0, 0, 1.3))
lamp("p_front_fill", "AREA", (0.2, -3.0, 2.2), 70, (1.0, 0.8, 0.6), 3.0, (0, 0, 1.3))

# =====================================================================================================================
# STREET (x=200): pavement, a brick wall, one streetlight, a parked car's shape, a wet road
OS_ = Vector((200, 0, 0))
box("s_pave", (14, 3.0, 0.12), OS_ + Vector((0, 0.5, 0.06)), noise_mat("s_pavem", (0.2, 0.2, 0.22), (0.27, 0.27, 0.29), 14))
box("s_kerb", (14, 0.15, 0.14), OS_ + Vector((0, -1.0, 0.07)), mat("s_kerbm", (0.4, 0.4, 0.42), 0.7))
box("s_road", (14, 8, 0.05), OS_ + Vector((0, -5.0, 0.0)), mat("s_roadm", (0.05, 0.05, 0.06), 0.25))
box("s_wall", (14, 0.3, 3.2), OS_ + Vector((0, 2.1, 1.6)), brick_mat("s_brick", (0.45, 0.2, 0.15), (0.38, 0.17, 0.13), (0.55, 0.52, 0.48), 6.0))
box("s_pubwin", (2.2, 0.05, 1.3), OS_ + Vector((-3.2, 1.94, 1.5)), emit_mat("s_pubwinm", (1.0, 0.65, 0.35), 2.2))
for i in range(12): bsphere(0.016, OS_ + Vector((-4.3 + 0.2 * i, 1.9, 2.22 - 0.06 * abs(math.sin(i)))), [bulb, bulb_r, bulb_g][i % 3], seg=6)
flush_batches()
LAMP_AT = OS_ + Vector((0.9, -0.75, 0))
tube("s_post", LAMP_AT, LAMP_AT + Vector((0, 0, 4.2)), 0.05, mat("s_postm", (0.15, 0.17, 0.16), 0.5, 0.6))
tube("s_arm", LAMP_AT + Vector((0, 0, 4.1)), LAMP_AT + Vector((0, 0.5, 4.15)), 0.035, mat("s_postm2", (0.15, 0.17, 0.16), 0.5, 0.6))
box("s_head", (0.25, 0.4, 0.08), LAMP_AT + Vector((0, 0.55, 4.1)), emit_mat("s_headm", (1.0, 0.8, 0.5), 18))
lamp("s_light", "SPOT", LAMP_AT + Vector((0, 0.55, 4.0)), 900, (1.0, 0.75, 0.45), 0.2, LAMP_AT + Vector((0, 0.6, 0)))
bpy.data.lights["s_light"].spot_size = math.radians(85); bpy.data.lights["s_light"].spot_blend = 0.6
box("s_car", (1.9, 4.2, 1.1), OS_ + Vector((-3.0, -2.3, 0.6)), mat("s_carm", (0.08, 0.12, 0.2), 0.2, 0.4), bevel=0.15)
lamp("s_moon", "AREA", OS_ + Vector((0, -6, 5)), 120, (0.45, 0.55, 0.9), 6.0, OS_ + Vector((0, 0.5, 1)))

# =====================================================================================================================
# cast
C = {"YOU": load_char("Female_Adult_01", True, "tex"), "DANI": load_char("Female_Adult_11", True, "tex"),
     "RAFFLE": load_char("Male_Adult_02", True, "tex")}
def patch_missing_tex(c):
    """Rocketbox ships Male_Adult_02 without its head normal/specular and its hair-card opacity textures. Drop the missing
    maps (Cycles would paint them magenta); the hair cards go fully transparent (the Santa hat covers the scalp)."""
    for m_ in c["meshes"]:
        for sl in m_.material_slots:
            mt = sl.material
            if not mt or not mt.use_nodes: continue
            nt = mt.node_tree
            if mt.name.endswith("_opacity"):
                for nd in list(nt.nodes): nt.nodes.remove(nd)
                tr = nt.nodes.new("ShaderNodeBsdfTransparent"); ou = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(tr.outputs[0], ou.inputs[0])
                continue
            for nd in list(nt.nodes):
                if nd.type == "TEX_IMAGE" and nd.image and not os.path.exists(bpy.path.abspath(nd.image.filepath)):
                    nt.nodes.remove(nd)
patch_missing_tex(C["RAFFLE"])
EXTRAS = [load_char(n, False, "tex") for n in ("Male_Adult_09", "Female_Adult_08", "Male_Adult_16")]
EXTRA_AT = [(Vector((-0.6, 2.55, 0)), 180, "m_idle_neutral_01"), (Vector((0.1, 2.5, 0)), 165, "f_idle_breathe_01"),
            (Vector((2.65, 1.35, 0)), 250, "m_idle_look_around_01")]
# the Raffle Man's Santa hat
HAT = empty("hat"); hatm = mat("santa_red", (0.42, 0.015, 0.02), 0.9); furm = mat("santa_fur", (0.95, 0.95, 0.93), 0.95)
bpy.ops.mesh.primitive_cone_add(radius1=0.105, depth=0.26, location=(0, 0, 0.11), vertices=20); h_ = bpy.context.active_object
h_.data.materials.append(hatm); h_.parent = HAT; h_.rotation_euler = (math.radians(-18), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.108, minor_radius=0.024, location=(0, 0, 0)); t_ = bpy.context.active_object
t_.data.materials.append(furm); t_.parent = HAT
sphere("hat_pom", 0.035, (0, -0.07, 0.22), furm, seg=12, parent=HAT)
HOOD = empty("hood"); hoodm = mat("hood_black", (0.025, 0.025, 0.03), 0.9)
sphere("hood_cap", 0.118, (0, 0.0, 0.02), hoodm, seg=20, parent=HOOD); HOOD.children[0].scale = (1.0, 1.0, 0.82)
OFFSTAGE = Vector((0, 0, -200))
def head_of(who): return bone_world(C[who]["arm"], "Bip01 Head")
def hdg(v): return math.degrees(math.atan2(v.x, -v.y))

YOU_P = Vector((-0.55, 0.05, 0)); DANI_P = Vector((0.55, 0.12, 0)); R_AT = Vector((-0.05, -0.62, 0))
DOOR_P = Vector((-3.6, -1.2, 0))
H_YOU = hdg(Vector((1, 0.05, 0))); H_DANI = hdg(Vector((-1, -0.1, 0))); H_R = hdg(Vector((0, 1, 0)))
YOU_ST = OS_ + Vector((-0.3, -0.35, 0)); RAF_ST = OS_ + Vector((0.6, 0.55, 0))   # on the street

# =====================================================================================================================
# choreography: key times (all from the voice timeline; the same anchors as compose_menu.py and sfx_menu.py)
SN_END = 2.0                                # cold open: the fake-out snatch on the street, 0-2.0 s, then the smash cut to the pub
T_FRZ = 1.85                                # the snatch freezes (the red X is stamped on it in compose)
T_SLIDE = (1.9, 2.45)                       # hook: the leaflet slides over the phone
T_DRAG = (2.55, 3.45)                        # hook: dragged off the table with the phone under it, up to his chest
T_SLAP = S["L02"] - 0.08                     # her hand slaps the empty table
T_REW = W("L04", "rewind")                   # rewind (compose: the VHS rewind)
T_SET = S["L05"] - 0.3                       # FRIDAY 6:42 PM: she lays the phone down
T_PINT = S["L06"] - 0.15                     # Dani plonks the pints
T_WALK = S["L07"] + 0.9                      # he starts over from the door
T_LAY = W("L08", "hamper")                   # he lays the leaflet flat over the phone
T_WAVE = (S["L10"] - 0.1, E["L10"] + 0.1)    # the ticket book at her eye level
T_NO = (S["L11"], E["L11"] + 0.2)            # her polite wave
T_SLOW = (S["L12"] - 0.1, E["L12"] + 0.15)   # slow motion: the leaflet comes back with the phone under it
T_PULL = W("L12", "back") - 0.2
T_PAT = (S["L14"] - 0.1, E["L14"] + 0.1)
T_CALLD = (S["L15"] - 0.35, E["L15"] + 0.2)  # Dani: phone to her ear
T_REW2 = S["L19"] - 0.35                     # rewind to 6:42 for fix 1
T_ZIP = W("L19", "zipped")
T_LAND = W("L20", "lands")
T_OUT = S["L21"] - 0.25; T_IN = S["L25"] - 0.2
T_INS_CODE = (W("L23", "bank") - 0.25, E["L23"] + 0.05)   # insert: his lock screen lights up with the bank code
T_INS_SET = (S["L24"] - 0.05, E["L24"] + 0.1)             # inserts: the two settings paths
T_FLASH = (S["L25"] - 0.1, E["L25"] + 0.3)
T_BACK = S["L26"] - 0.45                     # the Raffle Man is back with a new leaflet
T_TILT = W("L27", "table") - 0.9             # the last shot tilts down to the table (matches frame 1 for the loop)
T_LEAF_END = (E["L27"] - 0.25, T_END)        # the next leaflet's edge slides in as it loops
INSERT_SPANS = [T_INS_CODE, T_INS_SET]

def cam_of(loc, tgt, lens, foc=None, roll=0.0): return Vector(loc), Vector(tgt), lens, Vector(foc if foc is not None else tgt), roll
def phone_nup(ph):
    M = ph.matrix_world.to_3x3(); return ph.matrix_world.translation.copy(), (M @ Vector((0, 0, 1))).normalized(), (M @ Vector((0, 1, 0))).normalized()

# ---------------------------------------------------------------- shots
TABLE_C = Vector((-0.04, -0.04, TZ))
def sh_table(t):    # the smash cut: wide and high, then a hard punch in onto the phone between the pints as the leaflet lands
    u = ease(ramp(t, SN_END, SN_END + 0.45)); v = ramp(t, SN_END + 0.45, T_DRAG[1]); f = PH_AT + Vector((0.02, 0.02, 0))
    return cam_of(PH_AT + Vector((lerp(0.26, 0.12, u), lerp(0.85, 0.6, u), lerp(1.12, 0.98, u) - 0.06 * v)), f, lerp(22, 28, u) + 2 * v, f)
def sh_loss(t):     # medium on You: the slap on the empty table, the look round, then deadpan down the lens with her pint
    h = head_of("YOU"); u = ramp(t, T_SLAP - 0.1, S["L04"])
    return cam_of(Vector((-0.2, -1.35, 1.48)) + Vector((lerp(0.08, -0.05, u), lerp(0.0, 0.25, u), 0)), h + Vector((0.12, 0, -0.22)), 30, h)
def sh_point(t):    # close: "Right. Rewind." She points at the lens
    h = head_of("YOU"); return cam_of(h + Vector((0.32, -0.85, -0.05)), h + Vector((0.02, 0, -0.06)), 38, h)
def sh_setup(t):    # wide two-shot from the front: she lays the phone down, Dani plonks the pints; the door behind
    u = ramp(t, T_SET - 0.3, S["L07"]); return cam_of(Vector((lerp(0.55, 0.4, u), -2.25, 1.6)), Vector((-0.05, 0.1, 1.2)), lerp(26, 29, u), Vector((0, 0, 1.3)))
def sh_thief(t):    # behind the Raffle Man at the door: over his shoulder to the table, the phone face up; slow push as he moves
    hr = head_of("RAFFLE"); d_ = (Vector((PH_AT.x, PH_AT.y, 1.35)) - hr); d_.z = 0; d_.normalize(); pr = Vector((d_.y, -d_.x, 0))
    return cam_of(hr - d_ * 1.1 + pr * 0.38 + Vector((0, 0, 0.22)), Vector((PH_AT.x, PH_AT.y, TZ + 0.15)), 30, PH_AT)
def sh_cover(t):    # three-shot from the bar side: he lays the leaflet flat; You and Dani turn to him
    u = ramp(t, S["L08"] - 0.1, S["L09"]); return cam_of(Vector((lerp(0.95, 0.85, u), 1.55, 1.75)), Vector((-0.05, -0.25, 1.2)), 27, Vector((0, -0.3, 1.25)))
def sh_snap(t):     # snap zoom to the leaflet on the table
    u = ease(clamp((t - S["L09"]) / 0.25)); f = PH_AT
    return cam_of(Vector((0.3, 0.45, 1.75)), f, lerp(30, 58, u), f)
def sh_wave(t):     # over his shoulder onto You: the ticket book at her eye level, her polite no
    hy = head_of("YOU"); hr = head_of("RAFFLE"); d_ = hy - hr; d_.z = 0; d_.normalize(); pr = Vector((d_.y, -d_.x, 0))
    return cam_of(hr - d_ * 0.8 - pr * 0.3 + Vector((0, 0, 0.14)), hy + Vector((0, 0, -0.12)), 32, hy)
def sh_slow(t):     # low and close at the table edge: his thumb on the leaflet, the phone's corner under it; slides off
    u = ramp(t, T_SLOW[0], T_SLOW[1]); f = PH_AT + Vector((0, -0.12 * u, 0.02))
    return cam_of(Vector((PH_AT.x + 0.18, PH_AT.y + 0.55, TZ + lerp(0.13, 0.17, u))), f, 32, f)
def sh_lost(t):     # two-shot from the front: "Where's your phone?" / patting every pocket
    m_ = (head_of("YOU") + head_of("DANI")) / 2; u = ramp(t, T_SLOW[1], S["L15"])
    d_ = Vector((0.45, -1, 0)).normalized(); return cam_of(m_ + d_ * lerp(2.0, 1.85, u) + Vector((0, 0, -0.1)), m_ + Vector((0, 0, -0.2)), 30, head_of("DANI"))
def sh_vm(t):       # Dani close, phone to her ear; You slumped beside her (soft)
    hd = head_of("DANI"); return cam_of(hd + Vector((-0.75, -0.5, -0.05)), hd + Vector((0.05, 0, -0.1)), 34, hd)
def sh_follow(t):   # You straight down the lens, close: the follow ask, then "Here's how to stop it"; slow push
    h = head_of("YOU"); F, Rt = body_frame(C["YOU"]); u = ramp(t, S["L17"] - 0.1, E["L18"])
    d_ = Vector((0.2, -1, 0)).normalized()
    return cam_of(h + d_ * lerp(0.95, 0.72, u) + Vector((0, 0, -0.05)), h + Vector((0, 0, -0.07)), 36, h)
def sh_zip(t):      # medium on You: she picks the phone up and zips it into her jacket pocket
    h = head_of("YOU"); return cam_of(Vector((-0.25, -1.4, 1.42)), h + Vector((0.08, 0, -0.42)), 30, h)
def sh_bare(t):     # three-shot from the bar side: the leaflet lands on bare wood; his smile drops
    return cam_of(Vector((0.85, 1.5, 1.72)), Vector((-0.05, -0.25, 1.22)), 28, Vector((0, -0.3, 1.25)))
def sh_street1(t):  # outside: under the streetlight, over his shoulder onto her phone in his hand (the lock screen lights)
    hr = head_of("RAFFLE"); p, n, up = phone_nup(YPH); F, Rt = body_frame(C["RAFFLE"])
    return cam_of(hr - F * 0.42 + Rt * 0.3 + Vector((0, 0, 0.1)), p, 30, p)
def sh_street2(t):  # You on the pavement, teacher mode, down the lens; him behind her under the light, reading
    h = head_of("YOU"); u = ramp(t, S["L22"] - 0.25, E["L23"])
    return cam_of(h + Vector((lerp(-0.1, -0.15, u), lerp(-1.45, -1.15, u), -0.06)), h + Vector((0.25, 0, -0.12)), 30, h)
def sh_flash(t):    # back in the pub: Dani holds her phone up to the lens (previews hidden)
    hd = head_of("DANI"); return cam_of(hd + Vector((0.05, -0.95, -0.12)), hd + Vector((-0.05, 0, -0.18)), 34, hd)
def sh_nooo(t):     # over the Raffle Man's Santa hat onto You and Dani: both slap a hand on their pocket; "No. Nooo."
    m_ = (head_of("YOU") + head_of("DANI")) / 2; hr = head_of("RAFFLE"); d_ = m_ - hr; d_.z = 0; d_.normalize()
    pr = Vector((d_.y, -d_.x, 0)); return cam_of(hr - d_ * 0.95 + pr * 0.25 + Vector((0, 0, 0.28)), m_ + Vector((0, 0, -0.15)), 29, m_)
def sh_end(t):      # You down the lens: "Send this to the mate..."; then tilts down to the table (Dani's phone, the pints)
    h = head_of("YOU"); u = ease(ramp(t, T_TILT, T_TILT + 1.1))
    eye0 = h + Vector((0.18, -0.9, -0.04)); tg0 = h + Vector((0, 0, -0.06))
    c1, t1, l1, f1 = sh_table(0.0)[:4]
    return cam_of(eye0.lerp(c1, u), tg0.lerp(t1, u), lerp(36, l1, u), tg0.lerp(f1, u))


# ---------------------------------------------------------------- the cold open: the snatch everyone expects (street, 0-2.0 s)
# eff(t): choreography time. Real time to 0.5 s, then slow motion (x0.3) until the freeze at T_FRZ, so the grab and the spinning phone
# play out over "snatch it out your hand"; the picture is held from T_FRZ to the smash cut.
SLO = 0.3
def eff(t):
    t = min(t, T_FRZ)
    return t if t < 0.5 else 0.5 + (t - 0.5) * SLO
TE_GRAB, TE_THROW = 0.55, 0.70
GX = 202.2                                   # where the grab happens (the streetlight is behind them, backlighting)
YOU_V, THIEF_V = 1.45, 5.0
def you_sn(te): return Vector((GX - YOU_V * (TE_GRAB - te), 0.42, 0))
def thief_sn(te): return Vector((GX + 0.12 + THIEF_V * (te - TE_GRAB), -0.18, 0))
H_SN = hdg(Vector((1, 0, 0)))
def phone_you(te):    # in her right hand (the road side), screen up toward her face
    return you_sn(te) + Vector((0.12, -0.2, 1.05))
def thief_hand(te):   # his hand: reaching for the phone, then pulled in to his chest
    if te < TE_GRAB: return phone_you(te)
    k = ramp(te, TE_GRAB, TE_THROW); chest = thief_sn(te) + Vector((0.35, 0.02, 1.15 + 0.05 * math.sin(te * 40)))
    return phone_you(TE_GRAB).lerp(chest, k)
def phone_air(te):    # thrown: a ballistic arc toward the camera side with a tumble
    d = te - TE_THROW; p0 = thief_hand(TE_THROW); v = Vector((0.8, -1.6, 2.6)); return p0 + v * d + Vector((0, 0, -0.5 * 5.0 * d * d)), Vector((5.5 * d * 6, 3.0 * d * 6, 9 * d * 6))
def snatch_frame(t, camp):
    te = eff(t); rig.T_NOW = te
    Y, D, R, TH = C["YOU"], C["DANI"], C["RAFFLE"], EXTRAS[0]
    place_arm(D, OFFSTAGE, 0); place_arm(R, OFFSTAGE, 0); HAT.location = OFFSTAGE
    for k in (1, 2): place_arm(EXTRAS[k], OFFSTAGE, 0)
    for o_ in (LEAF, LEAF2, TBOOK, DPH): o_.location = OFFSTAGE
    drive(Y, "YOU_SN", you_sn(te), H_SN, "f_walk_neutral_01", te)
    drive(TH, "THIEF_SN", thief_sn(te), H_SN, "m_run_fast_01", te)
    bpy.context.view_layer.update()
    show(YPH_TX, "snatch_scr", lambda: UI.lock(True, 1))
    FT, RT = body_frame(TH); chT = bone_world(TH["arm"], "Bip01 Spine2")
    chY = bone_world(Y["arm"], "Bip01 Spine2"); FY, RY = body_frame(Y)
    if te < TE_GRAB + 0.02:                                           # she walks scrolling; his hand reaches for it
        hold(Y, "R", YPH, phone_you(te), phone_you(te) + Vector((-0.2, 0.3, 0.25)))
        hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
        reach = ramp(te, TE_GRAB - 0.2, TE_GRAB); rest_ = chT + FT * 0.2 + Vector((0, 0, -0.3))
        hand_to(TH, "R", rest_.lerp(phone_you(te) + Vector((0, 0.04, 0)), reach), (0, 0, -0.5))
    elif te < TE_THROW:                                               # yanked out of her hand into his
        ph = thief_hand(te); flat(YPH, ph, 0); YPH.rotation_euler = (math.radians(20), math.radians(10), math.radians(30 * (te - TE_GRAB) / 0.15))
        hand_to(TH, "R", ph, (0, 0, -0.5))
        hand_to(Y, "R", ph.lerp(phone_you(te), 0.25) + Vector((-0.05, 0, 0)), (0, 0, -0.5)); hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
    else:                                                             # thrown up: spinning in slow motion
        pa, rot = phone_air(te); YPH.location = pa; YPH.rotation_euler = (rot.x, rot.y, rot.z)
        hand_to(TH, "R", chT + FT * 0.3 + Vector((0, 0, 0.25)), (0, 0, -0.5))
        k = ramp(te, TE_THROW, TE_THROW + 0.12); hand_to(Y, "R", phone_you(TE_GRAB).lerp(chY + FY * 0.45 + Vector((0, 0, 0.25)), k), (0, 0, -0.5))
        hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.35)), (0, 0, -0.4))
    look_at(Y, YPH.matrix_world.translation if te < TE_GRAB + 0.1 else thief_sn(te) + Vector((0, 0, 1.5)), 0.85)
    look_at(TH, YPH.matrix_world.translation if te < TE_THROW else thief_sn(te) + Vector((3, 0, 1.6)), 0.8)
    set_face(Y, t, "YOU", [[0, "happy", 0.4], [0.5, "shock", 1]], lips=False)
    bpy.context.view_layer.update(); wear_head(HOOD, TH, 0.1)
    bpy.context.view_layer.update()

def sh_sn1(t):     # frame 1: low and ahead of her, backing away as she walks scrolling; the thief already sprinting up behind her
    te = eff(t); y = you_sn(te); return cam_of(y + Vector((2.6 + 0.8 * t, -1.2, 0.35)), y + Vector((-0.5, 0.1, 0.95)), 28, y + Vector((0, 0, 1.2)))
def sh_sn2(t):     # three-quarter front onto the grab, a hard whip in
    u = ramp(t, 0.5, 1.2); g = Vector((GX + 0.15 + 0.35 * u, 0.1, 1.15)); return cam_of(Vector((GX + 1.5 + 0.3 * u, -2.7, 1.0 - 0.1 * u)), g, 30, g)
def sh_sn3(t):     # the phone tumbling mid-air, centred; the thief runs off through the background
    te = eff(t); pa, _ = phone_air(max(te, TE_THROW)); u = ramp(t, 1.2, T_FRZ)
    return cam_of(pa + Vector((0.12 + 0.1 * u, -1.35 + 0.1 * u, 0.04)), pa, 34, pa)

SHOTS = [("snatch1", -1, 0.5, sh_sn1), ("snatch2", 0.5, 1.2, sh_sn2), ("snatch3", 1.2, SN_END, sh_sn3),
         ("table", SN_END, S["L02"] - 0.1, sh_table), ("loss", S["L02"] - 0.1, S["L04"], sh_loss), ("point", S["L04"], T_SET - 0.15, sh_point),
         ("setup", T_SET - 0.15, S["L07"] - 0.1, sh_setup), ("thief", S["L07"] - 0.1, S["L08"] - 0.1, sh_thief),
         ("cover", S["L08"] - 0.1, S["L09"], sh_cover), ("snap", S["L09"], S["L10"] - 0.1, sh_snap), ("wave", S["L10"] - 0.1, T_SLOW[0], sh_wave),
         ("slow", T_SLOW[0], T_SLOW[1], sh_slow), ("lost", T_SLOW[1], S["L15"] - 0.1, sh_lost), ("vm", S["L15"] - 0.1, S["L17"] - 0.1, sh_vm),
         ("follow", S["L17"] - 0.1, T_REW2, sh_follow), ("zip", T_REW2, S["L20"] - 0.1, sh_zip), ("bare", S["L20"] - 0.1, T_OUT, sh_bare),
         ("street1", T_OUT, S["L22"] - 0.25, sh_street1), ("street2", S["L22"] - 0.25, T_IN, sh_street2),
         ("flash", T_IN, T_BACK, sh_flash), ("nooo", T_BACK, S["L27"] - 0.1, sh_nooo), ("end", S["L27"] - 0.1, T_END + 5, sh_end)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[0] if t < SHOTS[0][1] else SHOTS[-1]
STREET_SHOTS = ("street1", "street2")
SNATCH_SHOTS = ("snatch1", "snatch2", "snatch3")
CLOSE = ("table", "snap", "slow", "street1")
def outside(t): return shot_at(t)[0] in STREET_SHOTS

# =====================================================================================================================
# per-frame action
def phone_frame(ph):
    R3 = ph.rotation_euler.to_matrix(); return R3 @ Vector((0, 0, 1)), R3 @ Vector((0, 1, 0)), R3 @ Vector((1, 0, 0))
def hold(c, side, ph, p, aim):
    ph.location = p; aim_screen(ph, aim); n, up, axR = phone_frame(ph); s_ = 1 if side == "R" else -1
    hand_to(c, side, p + axR * 0.05 * s_ - n * 0.025 - up * 0.04, (0, 0, -0.6), fingers=-axR * 0.7 * s_ - n * 0.7 + up * 0.2, across=-up)
def flat(ph, p, yaw=0.0):
    ph.location = p; ph.rotation_euler = (0, 0, math.radians(yaw))
def wear_head(obj, c, along):
    hd = bone_world(c["arm"], "Bip01 Head"); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); obj.location = hd + up * along
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler(); obj.scale = (1, 1, 1)
def walk_path(t, t0, p0, p1, speed):
    v = p1 - p0; L_ = v.length; d_ = clamp((t - t0) * speed / L_) if L_ > 0 else 1.0
    return p0.lerp(p1, d_), hdg(v), 0 < d_ < 1
def lips_on(who, t):
    """lip sync only on lines this character says on camera (thoughts and voice-overs are lips OFF)"""
    for r in TLR:
        if r["who"] == who and r["start"] - 0.1 <= t <= r["end"] + 0.1: return r["lips"] == "ON"
    return True

def leaf_and_phone(t):
    """where the leaflet and You's phone are. Returns (leaf_loc, leaf_yaw, leaf_tilt, phone_loc or None, phone_in_hand_of)
    phone_loc None = the phone is in someone's hand (or gone)."""
    up = Vector((0, 0, 0.0075))
    cover = PH_AT + Vector((0.01, 0.0, 0.0075))
    if t < S["L02"] - 0.1:                                     # the hook (the theft, at full speed)
        if t < T_DRAG[0]:
            u = ease(ramp(t, *T_SLIDE)); lp_ = LEAF_START.lerp(cover, u)
            return lp_, 8 * (1 - u), 0.0, PH_AT, None
        u = ramp(t, *T_DRAG); edge = PH_AT + Vector((0.0, -0.42, 0.0075))
        if u < 0.55: lp_ = cover.lerp(edge, u / 0.55); return lp_, 0.0, 0.0, lp_ - up, None
        k = (u - 0.55) / 0.45; chest = head_of("RAFFLE") + Vector((0, -0.1, -0.5)) if C["RAFFLE"] else edge
        lp_ = edge.lerp(chest, k); return lp_, 0.0, 70 * k, lp_ - up, None
    if t < T_SET + 0.5:                                         # the loss and the rewind: the table is bare
        return OFFSTAGE, 0, 0, None if t >= T_SET - 0.3 else OFFSTAGE, "YOU" if t >= T_SET - 0.3 else None
    if t < T_LAY - 0.35:                                        # set up; the thief walks over with the leaflet in his hand
        return None, 0, 0, PH_AT, None
    if t < T_SLOW[0] or (T_SLOW[0] <= t < T_PULL):              # covered
        u = ease(ramp(t, T_LAY - 0.35, T_LAY + 0.15))
        return (None if u <= 0 else cover), 0.0, 0.0, PH_AT, None
    if t < T_SLOW[1] + 0.1:                                     # slow motion: pulled back with the phone stuck under it
        u = ease(ramp(t, T_PULL, T_SLOW[1] - 0.2)); edge = PH_AT + Vector((0.0, -0.42, 0.0075))
        lp_ = cover.lerp(edge, min(1.0, u / 0.7))
        if u > 0.7:
            k = (u - 0.7) / 0.3; lp_ = edge.lerp(head_of("RAFFLE") + Vector((0, -0.1, -0.5)), k); return lp_, 0.0, 70 * k, lp_ - up, None
        return lp_, 0.0, 0.0, lp_ - up, None
    if t < T_REW2:                                              # gone
        return OFFSTAGE, 0, 0, OFFSTAGE, None
    if t < T_IN:                                                # fix 1: the phone back on the table; she zips it away
        if t < T_ZIP - 0.6: return OFFSTAGE if t < T_LAND - 0.4 else None, 0, 0, PH_AT, None
        if t < T_ZIP + 0.15: return OFFSTAGE, 0, 0, None, "YOU"
        if t < T_LAND - 0.4: return OFFSTAGE, 0, 0, OFFSTAGE, None
        u = ease(ramp(t, T_LAND - 0.35, T_LAND + 0.1)); return (None if u <= 0 else PH_AT + Vector((0.01, 0.0, 0.0008))), 0.0, 0.0, OFFSTAGE, None
    return OFFSTAGE, 0, 0, OFFSTAGE, None

def set_frame(t, cam_loc=None):
    rig.T_NOW = t
    camp = cam_loc
    Y, D, R = C["YOU"], C["DANI"], C["RAFFLE"]
    out = outside(t)
    HOOD.location = OFFSTAGE
    for o_ in (PINT1, PINT2): o_.location = OFFSTAGE
    LEAF2.location = OFFSTAGE; TBOOK.location = OFFSTAGE
    if t < SN_END:
        snatch_frame(t, camp); return
    if out:
        street_frame(t, camp); return
    for k, (p_, h_, clip) in enumerate(EXTRA_AT): drive(EXTRAS[k], f"X{k}", p_, h_, clip, t + 3 * k)
    PINT1.location = P1_AT + Vector((-0.05, 0.02, 0)) if t < T_SET else P1_AT; PINT2.location = P2_AT
    # ---------------- You and Dani at the table
    clipY = "f_idle_neutral_01"
    if T_PAT[0] <= t < T_PAT[1] + 0.4: clipY = "f_idle_nervous_02"
    elif S["L16"] <= t < E["L16"] + 0.5: clipY = "f_idle_breathe_01"
    elif S["L22"] <= t < E["L24"] or S["L17"] <= t < E["L18"]: clipY = "f_gestic_talk_excited_01"
    drive(Y, "YOU", YOU_P, H_YOU, clipY, t)
    clipD = "f_idle_neutral_01" if not (S["L06"] <= t < E["L06"]) else "f_gestic_talk_excited_01"
    if T_SET - 0.3 <= t < T_PINT: drive(D, "DANI", DANI_P + Vector((0.35, 0.3, 0)).lerp(Vector((0, 0, 0)), ramp(t, T_SET - 0.3, T_PINT - 0.3)), H_DANI, "f_walk_neutral_01" if t < T_PINT - 0.3 else clipD, t)
    else: drive(D, "DANI", DANI_P, H_DANI, clipD, t + 1.3)
    if T_SET - 0.3 <= t < T_PINT + 0.3 and t < S["L07"]:     # Dani brings the round (pints arrive in her hands)
        k = ease(ramp(t, T_PINT - 0.5, T_PINT))
        PINT1.location = (head_of("DANI") + Vector((-0.25, -0.05, -0.55))).lerp(P1_AT, k)
        PINT2.location = (head_of("DANI") + Vector((-0.2, 0.08, -0.55))).lerp(P2_AT, k)
    # ---------------- the Raffle Man
    raf_here = True
    if t < S["L02"] - 0.1: drive(R, "RAFFLE", R_AT, H_R, "m_idle_neutral_01", t)
    elif t < S["L07"] - 0.1: place_arm(R, OFFSTAGE, 0); raf_here = False
    elif t < T_SLOW[1] + 0.1:
        if t < T_WALK: drive(R, "RAFFLE", DOOR_P, hdg(R_AT - DOOR_P), "m_idle_look_around_01" if t < S["L07"] + 0.4 else "m_idle_neutral_01", t)
        else:
            p_, h_, walking = walk_path(t, T_WALK, DOOR_P, R_AT, 1.6)
            drive(R, "RAFFLE", p_, h_ if walking else H_R, "m_walk_neutral" if walking else ("m_gestic_talk_excited_01" if S["L10"] <= t < E["L10"] else "m_idle_neutral_01"), t)
    elif S["L20"] - 0.6 <= t < T_OUT:
        p_, h_, walking = walk_path(t, S["L20"] - 0.6, R_AT + Vector((-0.9, -0.2, 0)), R_AT, 1.6)
        drive(R, "RAFFLE", p_, h_ if walking else H_R, "m_walk_neutral" if walking else "m_idle_neutral_01", t)
    elif t >= T_BACK:
        p_, h_, walking = walk_path(t, T_BACK - 0.7, DOOR_P + Vector((1.6, 0.2, 0)), R_AT, 1.6)
        drive(R, "RAFFLE", p_, h_ if walking else H_R, "m_walk_neutral" if walking else "m_idle_neutral_01", t)
    else: place_arm(R, OFFSTAGE, 0); raf_here = False
    if not raf_here: HAT.location = OFFSTAGE
    bpy.context.view_layer.update()
    hY, hD = head_of("YOU"), head_of("DANI")
    FY, RY = body_frame(Y); FD, RD = body_frame(D); chY = bone_world(Y["arm"], "Bip01 Spine2"); chD = bone_world(D["arm"], "Bip01 Spine2")
    # ---------------- the leaflet and the phone
    lp_, lyaw, ltilt, php, holder = leaf_and_phone(t)
    restY = chY + RY * 0.2 + FY * 0.03 + Vector((0, 0, -0.38)); restD = chD + RD * 0.2 + FD * 0.03 + Vector((0, 0, -0.38))
    if raf_here:
        hR = head_of("RAFFLE"); FR, RR = body_frame(R); chR = bone_world(R["arm"], "Bip01 Spine2")
        restR = chR + RR * 0.2 + FR * 0.03 + Vector((0, 0, -0.38))
        if lp_ is None:      # the leaflet in his left hand, held up to show
            lp_ = chR + FR * 0.32 - RR * 0.12 + Vector((0, 0, -0.05)); ltilt = 75; lyaw = 0
            hand_to(R, "L", lp_ + Vector((0, 0, -0.08)), (0, 0, -0.5))
        elif lp_ is not OFFSTAGE and (lp_ - chR).length < 0.9:
            hand_to(R, "L", lp_ + Vector((0.0, -0.06, 0.03)), (0, 0, -0.5))
        else: hand_to(R, "L", restR - RR * 0.4, (0, 0, -0.5))
        # the ticket book in his right hand; waved at her eye level on L10
        if T_WAVE[0] <= t < T_WAVE[1]:
            bp_ = hY + (chR - hY).normalized() * 0.32 + Vector((0.03 * math.sin(t * 13), 0, -0.05 + 0.03 * math.sin(t * 9)))
        else: bp_ = chR + FR * 0.25 + RR * 0.12 + Vector((0, 0, -0.15))
        TBOOK.location = bp_; TBOOK.rotation_euler = (math.radians(70), 0, math.atan2(FR.y, FR.x)); hand_to(R, "R", bp_ + Vector((0, 0, -0.02)), (0, 0, -0.5))
        look_at(R, PH_AT if (t < T_LAY + 0.3 or T_SLOW[0] <= t) else hY, 0.85)
        if t >= T_BACK: look_at(R, (hY + hD) / 2, 0.85)
    if lp_ is OFFSTAGE or lp_ is None: LEAF.location = OFFSTAGE
    else: LEAF.location = lp_; LEAF.rotation_euler = (math.radians(ltilt), 0, math.radians(lyaw + 180))   # print faces You and Dani
    if t >= T_BACK and raf_here:   # the new leaflet held up to show
        chR = bone_world(R["arm"], "Bip01 Spine2"); FR, RR = body_frame(R); l2 = chR + FR * 0.32 - RR * 0.12 + Vector((0, 0, -0.05))
        LEAF2.location = l2; LEAF2.rotation_euler = (math.radians(75), 0, math.atan2(FR.y, FR.x) + math.pi / 2); hand_to(R, "L", l2 + Vector((0, 0, -0.08)), (0, 0, -0.5))
    # You's phone
    if php is OFFSTAGE: YPH.location = OFFSTAGE
    elif php is not None: flat(YPH, php, -12)
    show(YPH_TX, "lock_on", lambda: UI.lock(True, 1))
    # ---------------- You's hands
    if holder == "YOU" and t < T_SET + 0.5:            # lays the phone down, face up
        k = ease(ramp(t, T_SET - 0.3, T_SET + 0.35)); pp = (chY + FY * 0.3 + Vector((0, 0, -0.02))).lerp(PH_AT, k)
        flat(YPH, pp, -12 * k); hand_to(Y, "R", pp + Vector((0, 0, 0.03)), (0, 0, -0.5))
    elif holder == "YOU":                               # picks it up off the table, zips it into her front pocket
        k = ease(ramp(t, T_ZIP - 0.6, T_ZIP - 0.15)); pocket = chY + FY * 0.13 + RY * 0.1 + Vector((0, 0, -0.28))
        pp = PH_AT.lerp(pocket, k); flat(YPH, pp, -12); YPH.rotation_euler = (math.radians(80 * k), 0, math.radians(-12))
        hand_to(Y, "R", pp + Vector((0, 0, 0.02)), (0, 0, -0.5))
        if t > T_ZIP: YPH.location = OFFSTAGE
        hand_to(Y, "L", pocket + Vector((-0.06, 0.0, 0.12 - 0.12 * ramp(t, T_ZIP - 0.05, T_ZIP + 0.3))), (0, 0, -0.5))
    elif T_ZIP + 0.15 <= t < T_ZIP + 0.6:
        hand_to(Y, "L", chY + FY * 0.13 + RY * 0.02 + Vector((0, 0, -0.16)), (0, 0, -0.5)); hand_to(Y, "R", restY, (0, 0, -0.4))
    elif abs(t - T_SLAP) < 0.5:                         # slaps the empty table
        k = max(0.0, 1 - abs(t - T_SLAP) / 0.25); hand_to(Y, "R", PH_AT + Vector((-0.04, 0.03, 0.02 + 0.12 * (1 - k))), (0, 0, -0.5))
    elif S["L03"] - 0.2 <= t < E["L03"] + 0.3:          # pint halfway up
        pp = chY + FY * 0.28 + RY * 0.08 + Vector((0, 0, 0.05)); PINT1.location = pp + Vector((0, 0, -0.07)); hand_to(Y, "R", pp, (0, 0, -0.5))
    elif S["L04"] <= t < E["L04"] + 0.2 and camp is not None:   # points at the lens
        hand_to(Y, "R", chY + (camp - chY).normalized() * 0.5 + Vector((0, 0, 0.12)), (0, 0, -0.5))
    elif T_NO[0] <= t < T_NO[1]:                        # a polite little wave: no thanks
        hand_to(Y, "R", chY + FY * 0.3 + RY * 0.05 + Vector((0.04 * math.sin(t * 16), 0, 0.12)), (0, 0, -0.5))
    elif T_PAT[0] <= t < T_PAT[1]:                      # pats her pockets
        k = (t * 5) % 2 > 1; hand_to(Y, "R", chY + RY * 0.17 + Vector((0, 0, -0.35 if k else -0.25)), (0, 0, -0.4))
        hand_to(Y, "L", chY - RY * 0.17 + FY * 0.03 + Vector((0, 0, -0.25 if k else -0.35)), (0, 0, -0.4))
    elif (S["L17"] <= t < E["L18"] or S["L27"] <= t < T_TILT) and camp is not None:   # talks to the lens with her hand
        hand_to(Y, "R", chY + FY * 0.22 + RY * 0.16 + Vector((0, 0, -0.06 + 0.03 * math.sin(t * 7))), (0, 0, -0.5))
    elif S["L20"] <= t < E["L20"] + 0.3:                # "you pick it up": picks the leaflet up and hands it back
        if LEAF.location.z > -10: hand_to(Y, "R", LEAF.location + Vector((-0.04, 0.0, 0.03)), (0, 0, -0.5))
    elif T_BACK + 0.4 <= t < S["L27"]:                  # slaps a hand on her pocket
        hand_to(Y, "R", chY + FY * 0.13 + RY * 0.1 + Vector((0, 0, -0.26)), (0, 0, -0.4))
    else:
        hand_to(Y, "R", restY, (0, 0, -0.4))
    if not (T_PAT[0] <= t < T_PAT[1] or holder == "YOU" or T_ZIP + 0.15 <= t < T_ZIP + 0.6): hand_to(Y, "L", restY - RY * 0.4, (0, 0, -0.4))
    if S["L20"] <= t < E["L20"] + 0.3 and t > W("L20", "pick") - 0.1:
        LEAF.location = chY + FY * 0.35 + Vector((0, 0, 0.05)); LEAF.rotation_euler = (math.radians(70), 0, math.radians(hdg(FY)))
    # ---------------- Dani's hands (her phone to her ear on L15; flashes it at the lens on L25; down on the table at the end)
    if T_CALLD[0] <= t < T_CALLD[1]:
        ear = hD + RD * 0.09 + FD * 0.02 + Vector((0, 0, -0.03)); DPH.location = ear; aim_screen(DPH, hD + RD * 0.5)
        hand_to(D, "R", ear + Vector((0, 0, -0.05)), (0, 0, -0.5))
    elif T_FLASH[0] <= t < T_FLASH[1] and camp is not None:
        pp = chD + (camp - chD).normalized() * 0.4 + RD * 0.12 + Vector((0, 0, 0.04)); hold(D, "R", DPH, pp, camp)
        show(DPH_TX, "dani_done", lambda: UI.dani_done())
    elif t >= S["L27"] - 0.2:
        k = ease(ramp(t, S["L27"] - 0.2, S["L27"] + 0.6)); pp = (chD + FD * 0.3 + Vector((0, 0, -0.05))).lerp(DPH_AT, k)
        flat(DPH, pp, 15 * k); hand_to(D, "R", pp + Vector((0, 0, 0.03)) if k < 1 else restD, (0, 0, -0.5))
        show(DPH_TX, "dani_lock", lambda: UI.dani_done())
    elif T_BACK + 0.4 <= t:
        hand_to(D, "R", chD + FD * 0.13 + RD * 0.1 + Vector((0, 0, -0.26)), (0, 0, -0.4)); DPH.location = OFFSTAGE
    elif T_PINT - 0.5 <= t < T_PINT + 0.1 and t < S["L07"]:
        hand_to(D, "R", PINT2.location + Vector((0.05, 0, 0.08)), (0, 0, -0.5)); hand_to(D, "L", PINT1.location + Vector((0.05, 0, 0.08)), (0, 0, -0.5)); DPH.location = OFFSTAGE
    else:
        hand_to(D, "R", restD, (0, 0, -0.4)); DPH.location = OFFSTAGE
    if not (T_PINT - 0.5 <= t < T_PINT + 0.1 and t < S["L07"]): hand_to(D, "L", restD - RD * 0.4, (0, 0, -0.4))
    # the loop: Dani's phone stays on the table under the last shot, then the next leaflet's edge slides in
    if t >= T_LEAF_END[0]:
        u = ease(ramp(t, *T_LEAF_END)); LEAF.location = (PH_AT + Vector((0.06, -0.5, 0.0075))).lerp(LEAF_START, u)
        LEAF.rotation_euler = (0, 0, math.radians(188))
    # ---------------- looks
    if S["L06"] <= t < E["L06"] + 0.4: lookY = hD
    elif raf_here and t >= S["L08"] - 0.2 and t < T_SLOW[1]: lookY = head_of("RAFFLE")
    elif raf_here and t >= T_BACK: lookY = head_of("RAFFLE")
    elif S["L13"] <= t < S["L17"]: lookY = PH_AT if T_PAT[0] <= t < T_PAT[1] else hD
    else: lookY = hD
    if camp is not None and (S["L03"] <= t < T_SET or S["L17"] - 0.1 <= t < T_REW2 or S["L27"] - 0.1 <= t < T_TILT): lookY = camp
    look_at(Y, lookY, 0.85)
    if T_FLASH[0] <= t < T_FLASH[1] and camp is not None: lookD = camp
    elif raf_here and (S["L08"] - 0.2 <= t < T_SLOW[1] or t >= T_BACK): lookD = head_of("RAFFLE")
    elif S["L27"] - 0.2 <= t: lookD = DPH_AT
    else: lookD = head_of("YOU")
    look_at(D, lookD, 0.85)
    # ---------------- faces
    set_face(Y, t, "YOU", [[0, "happy", 0.6], [S["L02"] - 0.1, "shock", 1], [S["L03"], "tired", 0.9], [S["L04"], "cheeky", 0.9],
                           [S["L05"], "happy", 0.8], [S["L08"], "polite", 1], [S["L11"], "polite", 1], [S["L13"], "worried", 1],
                           [S["L14"], "angry", 0.9], [S["L16"], "deflated", 1], [S["L17"], "helpful", 0.9], [S["L19"], "smug", 0.8],
                           [S["L25"], "happy", 0.8], [T_BACK, "incredulous", 1], [S["L27"], "cheeky", 0.9]], lips=lips_on("YOU", t))
    set_face(D, t, "DANI", [[0, "happy", 0.7], [S["L06"], "cheeky", 1], [S["L08"], "polite", 0.8], [S["L13"], "worried", 1],
                            [S["L15"], "dread", 0.9], [S["L16"], "worried", 0.8], [S["L25"], "smug", 1], [T_BACK, "incredulous", 1],
                            [S["L27"], "happy", 0.7]], lips=lips_on("DANI", t))
    if raf_here:
        set_face(R, t, "RAFFLE", [[0, "smug", 0.8], [S["L07"], "smug", 1], [S["L08"] - 0.3, "salesman", 1], [S["L11"], "smug", 1],
                                  [T_LAND + 0.2, "deflated", 1], [T_BACK, "salesman", 1]], lips=lips_on("RAFFLE", t))
        bpy.context.view_layer.update(); wear_head(HAT, R, 0.13)          # after look_at: the hat follows the head
    bpy.context.view_layer.update()

def street_frame(t, camp):
    Y, D, R = C["YOU"], C["DANI"], C["RAFFLE"]
    place_arm(D, OFFSTAGE, 0)
    for k in range(3): place_arm(EXTRAS[k], OFFSTAGE, 0)
    for o_ in (LEAF, LEAF2, TBOOK, DPH): o_.location = OFFSTAGE
    drive(R, "RAFFLE_ST", RAF_ST, hdg(Vector((-0.4, -1, 0))), "m_idle_neutral_01", t)
    drive(Y, "YOU_ST", YOU_ST, hdg(Vector((0.15, -1, 0))), "f_gestic_talk_excited_01" if t >= S["L22"] else "f_idle_neutral_01", t)
    bpy.context.view_layer.update()
    hR = head_of("RAFFLE"); FR, RR = body_frame(R); chR = bone_world(R["arm"], "Bip01 Spine2")
    pp = chR + FR * 0.3 + RR * 0.04 + Vector((0, 0, 0.08)); hold(R, "R", YPH, pp, hR + Vector((0, 0, 0.02)))
    hand_to(R, "L", chR - RR * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    code = t >= T_INS_CODE[0]
    show(YPH_TX, f"street_{int(code)}", lambda: UI.lock(True, 1, code=code))
    look_at(R, YPH.matrix_world.translation, 0.9)
    hY = head_of("YOU"); FY, RY = body_frame(Y); chY = bone_world(Y["arm"], "Bip01 Spine2")
    if S["L23"] <= t < E["L23"] + 0.3:        # points back at him over her shoulder
        hand_to(Y, "L", chY + (hR - chY).normalized() * 0.45 + Vector((0, 0, 0.12)), (0, 0, -0.5))
    else: hand_to(Y, "L", chY - RY * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    hand_to(Y, "R", chY + RY * 0.2 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    look_at(Y, camp if camp is not None and t >= S["L22"] - 0.2 else hR, 0.85)
    set_face(R, t, "RAFFLE", [[0, "smug", 0.8], [W("L21", "aww"), "sweet", 1]], lips=lips_on("RAFFLE", t))
    set_face(Y, t, "YOU", [[0, "angry", 0.6], [S["L22"], "helpful", 1], [S["L23"], "focused", 1]], lips=lips_on("YOU", t))
    bpy.context.view_layer.update(); wear_head(HAT, R, 0.13)
    bpy.context.view_layer.update()

# =====================================================================================================================
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8; cam.data.clip_start = 0.01
cam.data.clip_end = 300.0
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 60; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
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
    if name not in CLOSE and name not in ("thief", "wave", "nooo") + SNATCH_SHOTS:
        p = clear_of_heads(p, tg, ("YOU", "RAFFLE") if name in STREET_SHOTS else ("YOU", "DANI", "RAFFLE"))
    k = (p - tg).length / max(1e-4, (p0 - tg).length); lens *= k ** 0.8
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = 5.6 if name in CLOSE else 2.8
    fill_d.energy = 35 if name in STREET_SHOTS else 160 if name in SNATCH_SHOTS else 60
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
for clip in ("m_run_fast_01", "f_idle_neutral_01", "f_idle_nervous_02", "f_idle_breathe_01", "f_gestic_talk_excited_01", "f_walk_neutral_01",
             "m_idle_neutral_01", "m_idle_look_around_01", "m_walk_neutral", "m_gestic_talk_excited_01"): bake(clip)
sc.frame_set(1)

def hidden_span(t): return next((s for s in INSERT_SPANS if s[0] <= t < s[1]), None)
def render_frame(f, path, samples=None):
    t = f / FPS
    set_frame(t); set_cam(t); set_frame(t, cam.location.copy()); shot = set_cam(t)    # pass 2: looks that aim at the lens
    sc.render.filepath = os.path.abspath(path)
    sc.cycles.samples = samples or a.samples
    if hidden_span(t): sc.cycles.samples = 4                                           # covered by the 2D inserts
    from bpy_extras.object_utils import world_to_camera_view
    pv = world_to_camera_view(sc, cam, YPH.matrix_world.translation)
    json.dump({"phone": [round(pv.x, 4), round(pv.y, 4)] if YPH.location.z > -10 else None, "shot": shot}, open(os.path.splitext(path)[0] + ".json", "w"))
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = "build/mt_test"; os.makedirs(od, exist_ok=True)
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
    print(f"Menu Trick: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    import shutil
    for f in range(max(f0, 0), min(f1, F_END), a.step):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        if T_FRZ <= f / FPS < SN_END and f > int(T_FRZ * FPS) and os.path.exists(os.path.join(a.out, f"{int(T_FRZ * FPS):04d}.png")):
            fz = int(T_FRZ * FPS)
            shutil.copyfile(os.path.join(a.out, f"{fz:04d}.png"), p); shutil.copyfile(os.path.join(a.out, f"{fz:04d}.json"), os.path.splitext(p)[0] + ".json"); continue
        hs = hidden_span(f / FPS)
        if hs and f % 12 and f - 1 >= 0 and hidden_span((f - 1) / FPS) == hs and os.path.exists(os.path.join(a.out, f"{f - 1:04d}.png")):
            shutil.copyfile(os.path.join(a.out, f"{f - 1:04d}.png"), p); continue     # a still is enough under an insert
        render_frame(f, p)
