"""part4_scene.py: "Cheers, Biscuit" Part 4, "Aeroplane Mode". Blender 5 / bpy, Cycles CPU. Same characters, faces and lip
sync as Parts 1-3 (shared helpers in rig.py), timed to Part 4's own voice timeline (drafts/phoneverse-cheers-biscuit-part4/
audio/out). Global frame numbers from 0.

Sets (far apart in one Blender scene):
  MARKET (origin)  a Christmas market at dusk: wooden chalet stalls, fairy lights, a mulled-wine stall with a stallholder,
                   a crowd, a kid on a scooter, pigeons on the stall roof. You and Jess at the mulled-wine counter.
  DEN    (x=200)   Parts 2-3's den, re-dressed: no laptop or headset; a bag, the two phones, a mince pie, a window on the
                   back wall where the blue lights arrive.
The camera dives into the green dot on You's watch and comes out of You's phone screen on the den bench (compose_part4.py
hides the cut with the watch-map zoom), and adds the LAST SEEN counter, the settings inserts and the PART 4 tag.

  .venv/bin/python render/part4_scene.py --test                 # one still per shot -> build/p4_test/
  .venv/bin/python render/part4_scene.py --one 500              # one frame
  .venv/bin/python render/part4_scene.py --frames 0 900         # a range (resumable) -> build/p4/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-cheers-biscuit-part4", "audio", "out")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403  (resets Blender to an empty scene)
import part4_ui as UI

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--one", type=int); ap.add_argument("--frames", nargs=2, type=int)
ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--step", type=int, default=1); ap.add_argument("--out", default="build/p4"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TL = {r["id"]: r for r in json.load(open(os.path.join(EP, "timeline.json")))}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def W(line, word, nth=0, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    hits = [x for x in WORDS if x["line"] == line and k(x) == word]
    if not hits: return S[line] if not end else E[line]
    return hits[nth]["end"] if end else hits[nth]["start"]
T_END = E["L27"] + 0.45
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)

EXPR.update({
    "dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
    "excited": {"mouthSmileLeft": 0.7, "mouthSmileRight": 0.7, "browInnerUp": 0.5, "browOuterUpLeft": 0.5, "browOuterUpRight": 0.5, "eyeWideLeft": 0.4, "eyeWideRight": 0.4, "jawOpen": 0.15},
    "proud": {"mouthSmileLeft": 0.45, "mouthSmileRight": 0.45, "browOuterUpLeft": 0.3, "browOuterUpRight": 0.3, "cheekSquintLeft": 0.2},
    "worried": {"browInnerUp": 0.75, "mouthFrownLeft": 0.25, "mouthFrownRight": 0.25, "mouthPressLeft": 0.2, "mouthPressRight": 0.2},
    "puzzled": {"browInnerUp": 0.3, "browDownRight": 0.4, "browOuterUpLeft": 0.5, "mouthPucker": 0.3, "mouthLeft": 0.2},
})
AU_ADD.update({
    "dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
    "excited": {"AU_06_CheekRaiser": 0.6, "AU_12_LipCornerPuller": 0.8, "AU_01_InnerBrowRaiser": 0.5, "AU_02_OuterBrowRaiser": 0.5},
    "proud": {"AU_12_LipCornerPuller": 0.5, "AU_06_CheekRaiser": 0.3},
    "worried": {"AU_01_InnerBrowRaiser": 0.9, "AU_15_LipCornerDepressor": 0.3, "AU_24_LipPressor": 0.3},
    "puzzled": {"AU_02_L_OuterBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3},
})

# =====================================================================================================================
# props and helpers (as in part3_scene.py)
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
    p = os.path.join(UIC, "p4_" + key.replace(" ", "_") + ".png")
    if not os.path.exists(p):
        im = make(); im.resize(size).save(p)
    tx.image = bpy.data.images.load(p, check_existing=True); SCREEN_KEY[tx.name] = key
def make_phone(name, case_rgb):
    body = box(name, (0.074, 0.152, 0.009), (0, 0, -80), mat(name + "_case", case_rgb, 0.45), bevel=0.003)
    m, tx = img_mat(name + "_scr"); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0047)); s = bpy.context.active_object
    s.name = name + "_screen"; s.scale = (0.066, 0.143, 1); bpy.ops.object.transform_apply(scale=True); s.data.materials.append(m); s.parent = body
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
def room(c, sx, sy, sz, wall_m, floor_m, ceil_m=None):
    cx, cy, cz = c
    box("floor", (sx, sy, 0.1), (cx, cy, cz - 0.05), floor_m); box("ceil", (sx, sy, 0.1), (cx, cy, cz + sz + 0.05), ceil_m or wall_m)
    for dx, dy, w_, d_ in ((sx / 2, 0, 0.1, sy), (-sx / 2, 0, 0.1, sy), (0, -sy / 2, sx, 0.1)):
        box("wall", (w_, d_, sz), (cx + dx, cy + dy, cz + sz / 2), wall_m)
    # back wall (y = +sy/2) in three pieces round a window (the blue lights come through it)
    y_ = cy + sy / 2
    box("wall_bl", ((sx - 1.4) / 2, 0.1, sz), (cx - (sx + 1.4) / 4, y_, cz + sz / 2), wall_m)
    box("wall_br", ((sx - 1.4) / 2, 0.1, sz), (cx + (sx + 1.4) / 4, y_, cz + sz / 2), wall_m)
    box("wall_lo", (1.4, 0.1, 1.2), (cx, y_, cz + 0.6), wall_m); box("wall_hi", (1.4, 0.1, sz - 2.2), (cx, y_, cz + 2.2 + (sz - 2.2) / 2), wall_m)

JPH, JPH_TX = make_phone("jessphone", (0.92, 0.82, 0.3))        # Jess's phone (yellow case, as in Parts 2-3)
NEW, NEW_TX = make_phone("newphone", (0.35, 0.75, 0.62))        # You's phone (mint case)

# =====================================================================================================================
# MARKET: aisle along X between two rows of chalets. The mulled-wine stall's counter front edge is at y=0.12 (stall behind,
# +y); the far row faces it across the aisle at y=-5.4. Dusk: deep blue sky, warm stall light, fairy lights everywhere.
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.05, 0.08, 0.2, 1); bg.inputs[1].default_value = 0.55
moon = bpy.data.lights.new("moon", "SUN"); moon.energy = 0.35; moon.color = (0.6, 0.7, 1.0); moon.angle = math.radians(3)
mo = bpy.data.objects.new("moon", moon); col.objects.link(mo); mo.rotation_euler = Euler((math.radians(55), 0, math.radians(-30)))
cobble = brick_mat("cobbles", (0.22, 0.21, 0.2), (0.17, 0.16, 0.16), (0.08, 0.08, 0.08), scale=9.0, rough=0.75)
box("ground", (90, 60, 0.1), (0, -2, -0.05), cobble)
woodm = [mat(f"chalet{i}", c, 0.75) for i, c in enumerate([(0.24, 0.14, 0.08), (0.28, 0.17, 0.09), (0.2, 0.12, 0.07), (0.32, 0.2, 0.11)])]
roofm = mat("roof", (0.25, 0.1, 0.07), 0.8); snowm = mat("snow", (0.92, 0.94, 0.98), 0.55)
counterm = mat("counter", (0.3, 0.19, 0.1), 0.6)
signtxt = emit_mat("sign_txt", (1.0, 0.93, 0.78), 4.0)
bulb = emit_mat("bulb", (1.0, 0.8, 0.42), 16); bulb_r = emit_mat("bulb_r", (1.0, 0.25, 0.2), 12); bulb_g = emit_mat("bulb_g", (0.3, 1.0, 0.45), 10)
stallglow = emit_mat("stall_glow", (1.0, 0.78, 0.5), 0.8)
GOODS = [mat(f"good{i}", c, 0.45) for i, c in enumerate([(0.8, 0.1, 0.1), (0.1, 0.35, 0.7), (0.9, 0.75, 0.1), (0.1, 0.5, 0.25), (0.85, 0.85, 0.85), (0.6, 0.2, 0.6)])]
SIGNS = ["GIFTS", "CANDLES", "FUDGE", "TOYS", "CREPES", "WREATHS", "SCARVES", "BAUBLES", "HOT CHOCOLATE", "CHEESE"]
def chalet(x0, w_, y_front, facing, k, label, main=False):
    """a wooden market chalet. facing -1: the counter faces -y (front edge at y_front). facing +1: faces +y."""
    s = -facing; d_ = 2.2; yc = y_front + s * d_ / 2; wm = woodm[k % len(woodm)]
    box(f"ch_back{k}", (w_, 0.08, 2.45), (x0, y_front + s * d_, 1.22), wm)
    for sx_ in (-1, 1): box(f"ch_side{k}{sx_}", (0.08, d_, 2.45), (x0 + sx_ * w_ / 2, yc, 1.22), wm)
    box(f"ch_front{k}", (w_, 0.06, 1.0), (x0, y_front + s * 0.03, 0.5), wm)                               # under the counter
    box(f"ch_counter{k}", (w_ + 0.1, 0.5, 0.07), (x0, y_front + s * 0.24, 1.035), counterm)
    for side in (-1, 1):   # pitched roof, ridge along x, overhanging the counter
        ang = math.radians(28) * side
        rp = Vector((x0, yc + side * 0.62, 2.78)); box(f"ch_roof{k}{side}", (w_ + 0.5, 1.55, 0.07), rp, roofm, rot=(ang, 0, 0))
        box(f"ch_snow{k}{side}", (w_ + 0.45, 1.45, 0.05), rp + Vector((0, 0.02 * side, 0.05)), snowm, rot=(ang, 0, 0))
    box(f"ch_glow{k}", (w_ - 0.3, 0.05, 1.3), (x0, y_front + s * (d_ - 0.12), 1.65), stallglow)
    for g in range(int(w_ * 5)):   # goods on the shelves inside
        gx = x0 - w_ / 2 + 0.25 + rnd.uniform(0, w_ - 0.5); gz = rnd.choice([1.3, 1.75]); gm = GOODS[rnd.randrange(len(GOODS))]
        bbox((rnd.uniform(0.1, 0.22), 0.14, rnd.uniform(0.1, 0.25)), (gx, y_front + s * (d_ - 0.4), gz), gm)
    for sz in (1.2, 1.65): bbox((w_ - 0.3, 0.35, 0.03), (x0, y_front + s * (d_ - 0.35), sz), counterm)
    rot_t = (math.radians(90), 0, 0 if facing < 0 else math.radians(180))
    box(f"ch_signb{k}", (min(w_ - 0.4, 2.3), 0.06, 0.38), (x0, y_front + s * 0.02 - facing * 0.25, 2.3), mat(f"sb{k}", (0.12, 0.05, 0.03), 0.6))
    text(label, (x0, y_front - facing * 0.29, 2.3), 0.2 if len(label) > 9 else 0.24, signtxt, rot=rot_t)
    for i in range(int(w_ * 9)):   # fairy lights along the roof edge, sagging between hooks
        u = i / (w_ * 9); x_ = x0 - w_ / 2 - 0.2 + u * (w_ + 0.4)
        z_ = 2.35 - 0.07 * abs(math.sin(u * math.pi * 4))
        bsphere(0.022, (x_, y_front - facing * 0.36, z_), [bulb, bulb, bulb_r, bulb_g][i % 4] if not main else bulb, seg=6)
    lamp(f"ch_light{k}", "AREA", (x0, y_front + s * 1.0, 2.25), 40 if main else 22, (1.0, 0.72, 0.45), w_ * 0.6, (x0, y_front - facing * 0.5, 1.0), shadow=main)
X_STALLS = [-12.6, -9.4, -6.2, -3.1, 0.0, 3.1, 6.2, 9.4, 12.6]
for i, x_ in enumerate(X_STALLS):
    if abs(x_) < 0.01: continue
    chalet(x_, 2.9, 0.12, -1, i, SIGNS[i % len(SIGNS)])
for i, x_ in enumerate(X_STALLS):
    chalet(x_ + 1.5, 2.9, -5.4, +1, 20 + i, SIGNS[(i + 4) % len(SIGNS)])
chalet(0.0, 2.9, 0.12, -1, 99, "MULLED WINE", main=True)
# the mulled-wine stall's own dressing: a big pot, a stack of mugs, a garland
potm = mat("pot", (0.12, 0.12, 0.13), 0.35, 0.8)
cyl("mw_pot", 0.22, 0.32, (-0.85, 0.75, 1.23), potm, verts=24)
cyl("mw_wine", 0.205, 0.01, (-0.85, 0.75, 1.385), mat("wine", (0.25, 0.02, 0.04), 0.15), verts=24)
mugm = mat("mug", (0.62, 0.05, 0.08), 0.35); mughand = mugm
def make_mug(name, loc):
    e_ = empty(name, loc); cyl(name + "_b", 0.042, 0.095, (0, 0, 0.0475), mugm, verts=16, parent=e_)
    cyl(name + "_w", 0.038, 0.004, (0, 0, 0.085), mat(name + "_wine", (0.3, 0.03, 0.05), 0.1), verts=16, parent=e_)
    tube(name + "_h", (0.042, 0, 0.025), (0.066, 0, 0.07), 0.009, mughand, parent=e_); return e_
for i in range(6): make_mug(f"mw_stack{i}", (-0.35 + 0.1 * (i % 3), 0.85, 1.07 + 0.1 * (i // 3)))
MUGJ, MUGY = make_mug("mug_jess", (0, 0, -80)), make_mug("mug_you", (0, 0, -80))
MUG_REST = [Vector((-0.12, 0.3, 1.07)), Vector((0.02, 0.32, 1.07))]
PH_REST = [Vector((0.95, 0.28, 1.075)), Vector((1.1, 0.3, 1.075))]     # where Jess slaps the phones down (right end)
# overhead garlands zig-zagging across the aisle, and two big trees at the ends
for x in range(-14, 16, 4):
    for i in range(0, 40):
        u = i / 39; y = lerp(0.0, -5.4, u); z = 4.1 - 0.9 * math.sin(math.pi * u)
        bsphere(0.035, (x + 1.0 * u, y, z), [bulb, bulb_r, bulb, bulb_g][i % 4], seg=6)
treem = mat("tree", (0.05, 0.2, 0.08), 0.85); trunk = mat("trunk", (0.2, 0.12, 0.06), 0.9)
gold = emit_mat("bauble_g", (1.0, 0.7, 0.25), 6); redb = emit_mat("bauble_r", (1.0, 0.15, 0.12), 6)
for tx_, ty_ in ((-17.0, -2.6), (17.5, -2.6)):
    cyl(f"trunk{tx_}", 0.25, 1.0, (tx_, ty_, 0.5), trunk)
    for j, (r_, z_) in enumerate(((2.3, 1.6), (1.8, 3.2), (1.25, 4.6), (0.7, 5.8))):
        bpy.ops.mesh.primitive_cone_add(radius1=r_, depth=2.2, location=(tx_, ty_, z_), vertices=20); o = bpy.context.active_object; o.data.materials.append(treem)
    for i in range(70):
        h_ = rnd.uniform(0.5, 6.4); r_ = 2.3 * (1 - h_ / 7.0) + 0.1; a_ = rnd.uniform(0, 6.28)
        bsphere(0.07, (tx_ + r_ * math.cos(a_), ty_ + r_ * math.sin(a_), h_ + 0.6), [gold, redb, bulb][i % 3], seg=6)
# town behind: dark facades with lit windows (so the background never goes black)
win_lit = emit_mat("win_lit", (1.0, 0.78, 0.5), 2.2); win_dark = mat("win_dark", (0.04, 0.05, 0.08), 0.1, 0.3); facm = mat("facade", (0.12, 0.1, 0.1), 0.9)
for yy, s_ in ((7.0, 1), (-12.5, -1)):
    box(f"town{yy}", (80, 3, 14), (0, yy + s_ * 1.5, 7), facm)
    for x in range(-38, 40, 3):
        for z in (4.0, 7.0, 10.0):
            bbox((1.2, 0.1, 1.6), (x, yy - s_ * 0.02, z), win_lit if rnd.random() < 0.45 else win_dark)
flush_batches()
# pigeons on the mulled-wine stall's roof (fly off on "Babe! You're telling me this now?!")
pig_body = mat("pigeon", (0.45, 0.46, 0.52), 0.8); pig_neck = mat("pigeon_neck", (0.2, 0.32, 0.3), 0.5, 0.3); pig_wing = mat("pigeon_wing", (0.38, 0.39, 0.45), 0.8)
PIGEONS = []
for i in range(5):
    rp = random.Random(60 + i)
    PIGEONS.append(dict(base=Vector((rp.uniform(-1.1, 1.2), 1.22 + rp.uniform(-0.04, 0.04), 3.13)), h=rp.uniform(-0.4, 0.4) + math.pi,
                        dt=rp.uniform(0.0, 0.2), dirv=Vector((rp.uniform(-1, 1), rp.uniform(-1.0, -0.3), 0)).normalized(), ph=rp.uniform(0, 6)))
for i, pg in enumerate(PIGEONS):
    e_ = empty(f"pigeon{i}"); pg["obj"] = e_
    b_ = sphere(f"pg_body{i}", 0.1, (0, 0, 0.09), pig_body, seg=12, parent=e_); b_.scale = (0.75, 1.25, 0.75)
    hd_ = sphere(f"pg_head{i}", 0.04, (0, -0.12, 0.16), pig_neck, seg=10, parent=e_)
    box(f"pg_tail{i}", (0.06, 0.1, 0.012), (0, 0.15, 0.09), pig_wing, parent=e_)
    wl = empty(f"pg_wl{i}"); wl.parent = e_; wl.location = (-0.05, 0, 0.13); box(f"pg_wingL{i}", (0.16, 0.12, 0.008), (-0.08, 0, 0), pig_wing, parent=wl)
    wr = empty(f"pg_wr{i}"); wr.parent = e_; wr.location = (0.05, 0, 0.13); box(f"pg_wingR{i}", (0.16, 0.12, 0.008), (0.08, 0, 0), pig_wing, parent=wr)
    pg.update(head=hd_, wl=wl, wr=wr)
# the scooter (kid's, red, no brand)
scoot = empty("scooter", (0, -200, 0)); scm = mat("scooter", (0.8, 0.08, 0.08), 0.4, 0.4); blk = mat("black_metal", (0.02, 0.02, 0.025), 0.4, 0.6)
box("sc_deck", (0.55, 0.13, 0.03), (0, 0, 0.09), scm, parent=scoot)
tube("sc_stem", (0.3, 0, 0.09), (0.34, 0, 0.82), 0.015, blk, parent=scoot); tube("sc_bar", (0.34, -0.2, 0.82), (0.34, 0.2, 0.82), 0.013, blk, parent=scoot)
for wx in (-0.27, 0.3): cyl(f"sc_wh{wx}", 0.06, 0.03, (wx, 0, 0.06), blk, rot=(math.radians(90), 0, 0), verts=14, parent=scoot)

# =====================================================================================================================
# DEN (x=200): bench, shelves of boxes, the hooded figure on a stool; tonight: a bag, two phones, a mince pie, a window
OD = Vector((200, 0, 0))
room((200, 0, 0), 7, 7, 3.2, mat("dn_wall", (0.09, 0.085, 0.09), 0.95), noise_mat("dn_floor", (0.06, 0.06, 0.065), (0.11, 0.11, 0.115), 20))
wood = mat("dn_bench", (0.16, 0.11, 0.07), 0.7)
box("dn_bench", (2.6, 0.8, 0.05), OD + Vector((0, -0.75, 0.76)), wood)
for dx in (-1.2, 1.2):
    for dy in (-1.05, -0.45): box("dn_leg", (0.05, 0.05, 0.76), OD + Vector((dx, dy, 0.38)), wood)
cardb = mat("dn_card", (0.62, 0.45, 0.28), 0.9)
for i in range(14):
    box(f"dn_shelfbox{i}", (rnd.uniform(0.4, 0.7), 0.4, rnd.uniform(0.3, 0.5)), OD + Vector((-2.5 + (i % 7) * 0.78, -2.95, 0.95 + (i // 7) * 0.75)), cardb, rot=(0, 0, rnd.uniform(-0.1, 0.1)))
for j in range(2): box("dn_shelf", (6, 0.5, 0.04), OD + Vector((0, -2.9, 0.72 + j * 0.75)), mat("dn_shelfm", (0.2, 0.2, 0.22), 0.5, 0.6))
# the window behind him: a dark street outside, a blind half down; the police lights arrive here
box("dn_win_frame", (1.5, 0.12, 1.1), OD + Vector((0, 3.52, 1.7)), mat("dn_frame", (0.2, 0.2, 0.22), 0.6))
winm, WIN_NODE = None, None
winm = bpy.data.materials.new("dn_window"); winm.use_nodes = True
_em = winm.node_tree.nodes.new("ShaderNodeEmission"); _em.inputs["Color"].default_value = (0.03, 0.04, 0.08, 1); _em.inputs["Strength"].default_value = 1.0
winm.node_tree.links.new(_em.outputs[0], winm.node_tree.nodes["Material Output"].inputs[0]); WIN_NODE = _em
box("dn_window", (1.38, 0.02, 0.98), OD + Vector((0, 3.47, 1.7)), winm)
box("dn_blind", (1.38, 0.03, 0.36), OD + Vector((0, 3.44, 2.06)), mat("dn_blindm", (0.5, 0.48, 0.42), 0.8))
for i in range(4): box(f"dn_bar{i}", (0.02, 0.03, 0.62), OD + Vector((-0.45 + 0.3 * i, 3.43, 1.52)), mat("dn_barm", (0.05, 0.05, 0.05), 0.4, 0.7))
cyl("dn_stool", 0.2, 0.5, OD + Vector((0, 0.15, 0.25)), mat("dn_stoolm", (0.04, 0.04, 0.045), 0.5), verts=20)
BAGP = OD + Vector((0.62, -0.62, 0.9))
dbag = empty("den_bag", BAGP); box("dbag_body", (0.36, 0.14, 0.26), (0, 0, 0), mat("bagm", (0.06, 0.06, 0.07), 0.8), bevel=0.02, parent=dbag)
PIE = OD + Vector((-0.42, -0.6, 0.79))
plate = cyl("dn_plate", 0.09, 0.008, PIE, mat("plate", (0.9, 0.9, 0.88), 0.3), verts=20)
pie = empty("pie", PIE + Vector((0, 0, 0.02))); cyl("pie_b", 0.04, 0.03, (0, 0, 0), mat("pastry", (0.8, 0.55, 0.25), 0.7), verts=16, parent=pie)
DEN_PH = {"JESS": OD + Vector((-0.12, -0.58, 0.79)), "YOU": OD + Vector((0.2, -0.56, 0.79))}
lamp("dn_tube", "AREA", OD + Vector((0, 0.6, 3.0)), 120, (0.75, 0.9, 1.0), 1.4, OD + Vector((0, -0.6, 0.8)))
box("dn_tube_glow", (1.2, 0.08, 0.04), OD + Vector((0, 0.6, 3.12)), emit_mat("dn_tubem", (0.8, 0.95, 1.0), 6))
lamp("dn_rim", "AREA", OD + Vector((1.4, 1.6, 2.0)), 45, (0.5, 0.6, 1.0), 0.8, OD + Vector((0, 0, 1.2)))
ph_glow_den = lamp("ph_glow_den", "POINT", DEN_PH["YOU"] + Vector((0, 0, 0.12)), 0.5, (0.6, 1.0, 0.75), 0.05, shadow=False); ph_glow_den.visible_camera = False
BLUE = lamp("dn_blue", "AREA", OD + Vector((0, 4.6, 1.8)), 0.0, (0.15, 0.3, 1.0), 1.6, OD + Vector((0, 0, 1.1)))
BLUE2 = lamp("dn_red", "AREA", OD + Vector((1.2, 4.6, 1.8)), 0.0, (0.2, 0.25, 1.0), 1.0, OD + Vector((0, 0, 1.1)))

HOOD = load_char("Male_Adult_06", False, "tex")
hood_m = mat("hood_fabric", (0.035, 0.035, 0.04), 0.95)
for m_ in HOOD["meshes"]:
    for sl in m_.material_slots: sl.material = hood_m
hood = sphere("hood", 0.14, (0, 0, -60), hood_m, seg=32)
for f_ in hood.data.polygons: f_.use_smooth = True
HBAG = empty("hood_bag"); box("hbag_body", (0.3, 0.1, 0.22), (0, 0, 0), mat("hbagm", (0.06, 0.06, 0.07), 0.8), bevel=0.02, parent=HBAG)

# =====================================================================================================================
# cast
C = {"YOU": load_char("Female_Adult_01", True, "tex"), "JESS": load_char("Female_Adult_15", True, "tex")}
STALL = load_char("Male_Adult_16", False, "tex")
KID = load_char("Male_Child_01", False, "tex")
# winter dressing: a scarf for You, a bobble hat for Jess, a Santa hat and apron for the stallholder
scarfm = mat("scarf", (0.85, 0.75, 0.2), 0.9); hatm = mat("bobble", (0.1, 0.25, 0.6), 0.95); pomm = mat("pom", (0.95, 0.95, 0.95), 0.95)
SCARF = empty("scarf"); bpy.ops.mesh.primitive_torus_add(major_radius=0.075, minor_radius=0.03, location=(0, 0, 0)); o_ = bpy.context.active_object
o_.data.materials.append(scarfm); o_.parent = SCARF; o_.scale = (1.0, 1.15, 0.9)
BOBBLE = empty("bobble"); s_ = sphere("bob_hat", 0.105, (0, 0, 0), hatm, seg=20, parent=BOBBLE); s_.scale = (1.0, 1.05, 0.75)
sphere("bob_pom", 0.04, (0, 0, 0.085), pomm, seg=12, parent=BOBBLE)
SANTA = empty("santa"); bpy.ops.mesh.primitive_cone_add(radius1=0.105, depth=0.26, location=(0, 0, 0.1), vertices=20); o_ = bpy.context.active_object
o_.data.materials.append(mat("santa_red", (0.75, 0.05, 0.05), 0.85)); o_.parent = SANTA
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.025, location=(0, 0, -0.02)); o_ = bpy.context.active_object; o_.data.materials.append(pomm); o_.parent = SANTA
sphere("santa_pom", 0.03, (0.0, 0.0, 0.24), pomm, seg=10, parent=SANTA)
# You's smartwatch (left wrist): body + screen; placed on her wrist every frame
WATCH = empty("watch"); box("watch_body", (0.04, 0.046, 0.011), (0, 0, 0), mat("watch_case", (0.05, 0.05, 0.06), 0.3, 0.6), bevel=0.006, parent=WATCH)
for sy_ in (-1, 1): box(f"watch_strap{sy_}", (0.024, 0.05, 0.006), (0, sy_ * 0.045, -0.006), mat("strap", (0.15, 0.15, 0.17), 0.7), parent=WATCH)
wm_, WATCH_TX = img_mat("watch_scr", 1.6); bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0.0058)); ws_ = bpy.context.active_object
ws_.scale = (0.035, 0.042, 1); bpy.ops.object.transform_apply(scale=True); ws_.data.materials.append(wm_); ws_.parent = WATCH
ph_glow = lamp("ph_glow", "POINT", (0, 0, -50), 0.5, (0.85, 0.85, 1.0), 0.05, shadow=False); ph_glow.visible_camera = False
EXTRAS = []
ext_specs = [("Male_Adult_01", "m_walk_neutral", 1, -2.1, 1.0), ("Female_Adult_02", "f_walk_neutral_01", -1, -2.9, 1.0),
             ("Male_Adult_03", "m_walk_stroll_01", 1, -3.6, 0.9), ("Female_Adult_08", "f_walk_stroll_01", -1, -4.2, 0.9),
             ("Male_Adult_09", "m_walk_neutral", -1, -2.4, 1.05), ("Female_Adult_12", "f_walk_neutral", 1, -3.3, 1.0),
             ("Male_Adult_07", "m_walk_cool_01", -1, -3.9, 1.0), ("Female_Adult_17", "f_walk_stroll_01", 1, -2.7, 0.9),
             ("Female_Adult_04", "f_walk_fast_01", 1, -4.4, 1.2), ("Male_Adult_18", "m_walk_fast_01", -1, -3.0, 1.15)]
for i, (nm, clip, dirn, y, sp) in enumerate(ext_specs):
    fac = not os.path.exists(os.path.join(rig.A, nm, f"{nm}.fbx"))     # some extras only come as the _facial model
    c = load_char(nm, fac, "tex"); c.update(clip=clip, dirn=dirn, y=y, speed=sp, x0=rnd.uniform(-13, 13)); EXTRAS.append(c)
SIT = "m_sit_chair_idle_neutral_01"
OFFSTAGE = Vector((0, 0, -200))
def head_of(who): return bone_world((C[who] if who in C else HOOD)["arm"], "Bip01 Head")

# =====================================================================================================================
# choreography: key times (all from the voice timeline; the same anchors as sfx_part4.py)
YOU_STAND, JESS_STAND = Vector((-0.42, -0.6, 0)), Vector((0.42, -0.6, 0))
T_DOWN = W("L02", "down")                  # Jess slaps both phones on the counter
T_MUG = W("L02", "hands", end=True)        # ... and picks up the two mugs
T_SCOOT = S["L03"] + 0.95                  # the scooter kid whizzes past behind them (You flinches)
T_FACE = S["L04"] - 0.1                    # they turn to each other; Jess hands You a mug
T_GIVE0, T_GIVE1 = S["L04"] + 0.3, S["L04"] + 0.9
T_SWEEP = S["L04"] + 1.45                  # a gloved hand sweeps both phones off the counter
T_TURNBACK = S["L05"] - 0.45               # You turns back to an empty counter
T_SWJ = S["L06"] - 1.0                     # he swipes down on Jess's lock screen
T_PLANE = S["L06"] - 0.4                   # taps the plane: Find My goes dark (chime)
T_SWY1, T_SWY2 = S["L07"] - 1.15, S["L07"] - 0.55   # two swipes on You's phone: nothing opens (thunk, thunk)
T_STUFF = E["L07"] + 0.15                  # shrug, both phones in the bag
T_WATCH = S["L08"] - 0.55                  # You lifts her wrist: Find My
T_STOPDOT = S["L19"] - 0.35                # You's dot stops moving
T_SLAM = S["L19"] + 0.15
T_GRAB = S["L20"] - 0.05
T_LIFT = S["L21"] + 0.6                    # You lifts her watch to call
DIVE = E["L22"] + 0.05                     # into the green dot on the watch
T_DEN = S["L23"] - 0.2                     # (behind the map zoom) out of You's phone screen on the den bench
T_BACK = S["L25"] - 0.35                   # hard cut back to the market
T_PAY = E["L26"] + 0.1                     # hard cut to the den: the payoff
T_BLUE = W("L27", "cheers", end=True)      # blue light floods the window mid-word
T_KNOCK = E["L27"]
T_FLY = S["L18"] + 0.15
ZOOM = (DIVE + 0.55, T_DEN)                # compose_part4.py: the map-zoom over the dive cut
def jess_min(t): return 0 if t < T_PLANE + 5 else int((t - T_PLANE) / 6)
def you_route(t): return clamp((t - T_PLANE) / (T_STOPDOT - T_PLANE))
H_FACE_YOU, H_FACE_JESS = 90.0, -90.0      # facing each other across the counter front

# the hooded figure's path: cold-open spot; walks in; the sweep; then away down the aisle (+x)
P_IN0, P_SWEEP = Vector((3.6, -0.32, 0)), Vector((1.35, -0.3, 0))
T_IN0 = T_SWEEP - 1.7
AWAY = [Vector((1.35, -0.3, 0)), Vector((2.3, -2.5, 0)), Vector((30.0, -2.6, 0))]
T_AWAY0, V_AWAY = T_SWEEP + 0.45, 0.95
def hood_state(t):
    """(location, heading, clip, clip time) for the market"""
    if t < S["L02"] - 0.45: return Vector((6.0, -2.7, 0)), 90.0, "m_idle_neutral_01", t
    if t < T_IN0: return OFFSTAGE, 0.0, "m_idle_neutral_01", t
    if t < T_SWEEP - 0.15:
        k = (t - T_IN0) / (T_SWEEP - 0.15 - T_IN0); return P_IN0.lerp(P_SWEEP, k), -90.0, "m_walk_cool_01", t
    if t < T_AWAY0: return P_SWEEP, lerp(-90, 180, ramp(t, T_SWEEP - 0.15, T_SWEEP + 0.1)), "m_idle_neutral_01", t
    d = (t - T_AWAY0) * V_AWAY; L0 = (AWAY[1] - AWAY[0]).length
    if d < L0: p = AWAY[0].lerp(AWAY[1], d / L0); v = AWAY[1] - AWAY[0]
    else: p = AWAY[1] + (AWAY[2] - AWAY[1]).normalized() * (d - L0); v = AWAY[2] - AWAY[1]
    h = math.degrees(math.atan2(v.x, -v.y))
    if t < T_AWAY0 + 0.4: h = lerp(180, h, ramp(t, T_AWAY0, T_AWAY0 + 0.4))
    return p, h, "m_walk_cool_01", (t - T_AWAY0) * 0.85
def hood_market(t): return S["L02"] - 0.45 <= t < T_WATCH + 1.0 or t < S["L02"] - 0.45
def in_den(t): return T_DEN <= t < T_BACK or t >= T_PAY

def cam_of(loc, tgt, lens, foc=None, roll=0.0): return Vector(loc), Vector(tgt), lens, Vector(foc if foc is not None else tgt), roll
def phone_nup(ph):
    M = ph.matrix_world.to_3x3(); return ph.matrix_world.translation.copy(), (M @ Vector((0, 0, 1))).normalized(), (M @ Vector((0, 1, 0))).normalized()
def mid2(): return (head_of("YOU") + head_of("JESS")) / 2

# ---------------------------------------------------------------- market shots
def sh_thumb(t):    # cold open: extreme close-up over his shoulder: a gloved thumb slides down a lit lock screen (fairy lights behind)
    p, n, up = phone_nup(JPH); u = ramp(t, 0.0, S["L02"] - 0.45); _, RH = body_frame(HOOD)
    eye = p + n * lerp(0.2, 0.17, u) - RH * 0.13 + up * 0.03
    return cam_of(eye, p + up * 0.01, 36, p)
def sh_crane(t):    # (starts under the sign board, z 2.11, and the roof) crane down through the stall's fairy lights to a two-shot over the counter (from behind the counter)
    u = ease(ramp(t, S["L02"] - 0.45, S["L02"] + 1.4)); m = mid2()
    eye = Vector((0.05, 1.05, lerp(2.02, 1.55, u))); tgt = (m + Vector((0, 0, -0.35))).lerp(m + Vector((0, 0, -0.18)), u)
    return cam_of(eye, tgt, lerp(24, 30, u), m)
def sh_scooter(t):  # profile two-shot from the stall's side: the scooter whips past behind them; You flinches
    m = mid2(); return cam_of(Vector((-0.55, 0.95, 1.42)), m + Vector((0.05, -0.4, -0.2)), 27, m)
def sh_mugs(t):     # two-shot from the left: Jess hands You a mug; behind them a gloved hand sweeps the phones off the counter
    m = mid2(); u = ramp(t, S["L04"], T_TURNBACK)
    return cam_of(Vector((0.05 + 0.1 * u, -2.7, 1.5)), Vector((0.55, -0.15, 1.2)), 24, m)
def sh_empty(t):    # (camera kept clear of his walk-away path) over You's shoulder onto the empty counter; snap zoom
    tgt = Vector((1.02, 0.28, 1.08)); u = ramp(t, S["L05"] + 0.3, S["L05"] + 0.6)
    eye = Vector((-0.95, -1.75, 1.6)); return cam_of(eye, tgt + Vector((-0.25, -0.2, 0.25)) * (1 - u), lerp(26, 44, u), tgt)
def sh_swj(t):      # over his right shoulder onto Jess's phone while he walks: swipe down, the plane, dark
    p, n, up = phone_nup(JPH); _, RH = body_frame(HOOD); return cam_of(p + n * 0.18 - RH * 0.13 + up * 0.03, p, 34, p)
def sh_walkaway(t): # tracking over his shoulder as he walks through the crowd, phone in hand
    hd = head_of("HOOD"); F, Rt = body_frame(HOOD)
    return cam_of(hd - F * 1.25 + Rt * 0.55 + Vector((0, 0, 0.12)), hd + F * 1.6 + Vector((0, 0, -0.4)), 32, hd + F * 0.4)
def sh_swy(t):      # insert on You's phone: swipe down, nothing; again, nothing
    p, n, up = phone_nup(NEW); _, RH = body_frame(HOOD); return cam_of(p + n * 0.18 - RH * 0.13 + up * 0.03, p, 34, p)
def sh_stuff(t):    # medium wide from the front: he shrugs, shoves both phones in his bag, melts into the crowd
    hd = head_of("HOOD"); F, Rt = body_frame(HOOD)
    return cam_of(hd + F * 3.2 + Rt * 0.6 + Vector((0, 0, -0.25)), hd + Vector((0, 0, -0.55)), 30, hd)
def sh_watch(t):    # insert: You's watch, from her own eye line (Find My with two dots)
    p = WATCH.matrix_world.translation; hY = head_of("YOU")
    return cam_of(p + (hY - p).normalized() * 0.2 + Vector((0.02, 0.0, 0.0)), p, 32, p)
def sh_grey(t):     # Jess, close, panicking
    hJ = head_of("JESS"); F, Rt = body_frame(C["JESS"])
    return cam_of(hJ + F * 0.85 + Rt * 0.35 + Vector((0, 0, -0.06)), hJ + Vector((0, 0, -0.04)), 40, hJ)
def sh_live(t):     # over You's shoulder: the watch in the foreground, Jess beyond
    hY = head_of("YOU"); F, Rt = body_frame(C["YOU"]); p = WATCH.matrix_world.translation
    return cam_of(hY - F * 0.45 - Rt * 0.3 + Vector((0, 0, 0.08)), p.lerp(head_of("JESS"), 0.45), 30, p.lerp(head_of("JESS"), 0.3))
def sh_calm(t):     # slow push-in on You: deadly calm
    hY = head_of("YOU"); F, Rt = body_frame(C["YOU"]); u = ramp(t, S["L11"], S["L13"])
    return cam_of(hY + F * (0.95 - 0.25 * u) - Rt * 0.3 + Vector((0, 0, -0.06)), hY + Vector((0, 0, -0.02)), lerp(40, 48, u), hY)
def sh_mime(t):     # Jess medium: mimes the swipe, points at the watch
    hJ = head_of("JESS"); F, Rt = body_frame(C["JESS"])
    return cam_of(hJ + F * 1.5 + Rt * 0.45 + Vector((0, 0, -0.25)), hJ + Vector((0, 0, -0.3)), 32, hJ)
def sh_smug(t):     # You, smug for the first time in the series
    hY = head_of("YOU"); F, Rt = body_frame(C["YOU"]); u = ramp(t, S["L15"], S["L16"])
    return cam_of(hY + F * (0.8 - 0.1 * u) - Rt * 0.25 + Vector((0, 0, -0.05)), hY + Vector((0, 0, -0.01)), 44, hY)
def sh_insert(t):   # compose_part4.py covers this span with the full-screen settings inserts (rendered anyway, cheaply)
    return sh_smug(t)
def sh_shriek(t):   # wide enough for the pigeons: Jess shrieks, they scatter off the stall roof
    m = mid2(); return cam_of(Vector((m.x + 0.35, -2.75, 1.35)), m + Vector((0.2, 0.2, 0.1)), 26, m)
def sh_slam(t):     # two-shot: Jess slams her mug down and rolls up her sleeves; You grabs her arm
    m = mid2(); return cam_of(Vector((m.x + 1.2, -2.3, 1.42)), m + Vector((0, 0.1, -0.25)), 26, m)
def sh_grab(t):
    m = mid2(); u = ramp(t, S["L20"], S["L22"])
    return cam_of(Vector((m.x - 1.45 + 0.15 * u, -2.0 + 0.15 * u, 1.48)), m + Vector((0, 0, -0.18)), lerp(28, 31, u), m)
def sh_oi(t):       # Jess glares straight down the lens
    hJ = head_of("JESS"); F, Rt = body_frame(C["JESS"]); u = ramp(t, S["L22"], DIVE)
    return cam_of(hJ + F * (0.85 - 0.2 * u) + Rt * 0.12 + Vector((0, 0, -0.04)), hJ + Vector((0, 0, -0.02)), 40, hJ)
def sh_dive(t):     # from Jess's face down onto You's raised watch, then into the green dot
    u = ease(clamp((t - DIVE) / (ZOOM[0] + 0.3 - DIVE))); hJ = head_of("JESS"); F, Rt = body_frame(C["JESS"])
    start = hJ + F * 0.65 + Rt * 0.12 + Vector((0, 0, -0.04)); p = WATCH.matrix_world.translation
    M = WATCH.matrix_world.to_3x3(); n = (M @ Vector((0, 0, 1))).normalized()
    end = p + n * 0.05
    return cam_of(start.lerp(end, u), hJ.lerp(p, min(1.0, u * 1.5)), lerp(40, 26, u), p)
def sh_call(t):     # back at the market: You talks into her watch; Jess leans in shouting
    m = mid2(); u = ramp(t, T_BACK, T_PAY)
    return cam_of(Vector((m.x + 1.45 - 0.1 * u, -2.05 + 0.15 * u, 1.48)), m + Vector((0, 0, -0.15)), lerp(28, 31, u), m)
# ---------------------------------------------------------------- den shots
def sh_den(t):      # out of You's phone screen (face up on the bench), rising past his shoulder: he tips the bag out, eats a pie
    u = ease(clamp((t - T_DEN) / 1.6)); p = DEN_PH["YOU"]; hd = head_of("HOOD")
    start = p + Vector((0, 0, 0.04)); side = hd + Vector((0.45, -0.75, -0.05))
    tgt = p.lerp(hd + Vector((0, 0, -0.3)), u)
    return cam_of(start.lerp(side, u), tgt, lerp(20, 32, u), tgt)
def sh_payoff(t):   # slow push-in on his gloved hand over You's glowing phone; the window behind him turns blue
    u = ramp(t, T_PAY, T_END); p = DEN_PH["YOU"]; hd = head_of("HOOD")
    tgt = p.lerp(hd, 0.55) + Vector((0, 0.3, 0.2))          # his hand, the glowing phone, and the window behind him
    return cam_of(p + Vector((0.35 - 0.08 * u, -1.25 + 0.25 * u, 0.3 - 0.04 * u)), tgt, lerp(24, 28, u), p.lerp(hd, 0.25))

sh_thumb = sh_swj = sh_swy = lambda t: sh_walkaway(t)   # these spans are full-screen phone inserts in compose_part4.py
SHOTS = [("thumb", -1, S["L02"] - 0.45, sh_thumb), ("crane", S["L02"] - 0.45, S["L03"] - 0.1, sh_crane),
         ("scooter", S["L03"] - 0.1, S["L04"], sh_scooter), ("mugs", S["L04"], T_TURNBACK, sh_mugs),
         ("empty", T_TURNBACK, T_SWJ - 0.15, sh_empty), ("swj", T_SWJ - 0.15, S["L06"] + 0.35, sh_swj),
         ("walkaway", S["L06"] + 0.35, T_SWY1 - 0.25, sh_walkaway), ("swy", T_SWY1 - 0.25, T_STUFF - 0.05, sh_swy),
         ("stuff", T_STUFF - 0.05, S["L08"] - 0.15, sh_stuff), ("watch", S["L08"] - 0.15, S["L09"] - 0.05, sh_watch),
         ("grey", S["L09"] - 0.05, S["L10"], sh_grey), ("live", S["L10"], S["L11"], sh_live), ("calm", S["L11"], S["L13"], sh_calm),
         ("mime", S["L13"], S["L15"], sh_mime), ("smug", S["L15"], S["L16"] - 0.1, sh_smug), ("insert", S["L16"] - 0.1, S["L18"] - 0.05, sh_insert),
         ("shriek", S["L18"] - 0.05, S["L19"] - 0.1, sh_shriek), ("slam", S["L19"] - 0.1, S["L20"], sh_slam), ("grab", S["L20"], S["L22"], sh_grab),
         ("oi", S["L22"], DIVE, sh_oi), ("dive", DIVE, T_DEN, sh_dive), ("den", T_DEN, T_BACK, sh_den),
         ("call", T_BACK, T_PAY, sh_call), ("payoff", T_PAY, T_END + 5, sh_payoff)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[0] if t < SHOTS[0][1] else SHOTS[-1]
DEN_SHOTS = ("den", "payoff")
CLOSE = ("thumb", "swj", "swy", "watch", "dive", "den")
INSERT_SPANS = [(S["L16"] - 0.1, S["L18"] - 0.05), (S["L08"] - 0.15, S["L09"] - 0.05), (DIVE + 0.1, T_DEN),
                (-1, S["L02"] - 0.45), (T_SWJ - 0.15, S["L06"] + 0.35), (T_SWY1 - 0.25, T_STUFF - 0.05)]     # compose shows the settings inserts; render these frames at low cost

# =====================================================================================================================
# screens
def screen_jess(t):
    if t < S["L02"] - 0.45:   # cold open: the thumb pulls Control Centre a little way down
        p = round(0.38 * ramp(t, 0.9, 3.0), 2); return f"jcold_{p}", (lambda: UI.control_centre(p) if p > 0 else UI.xmas_lock())
    if t < T_SWJ: return "jlock", UI.xmas_lock
    if t < T_PLANE + 0.9:
        p = round(ramp(t, T_SWJ, T_SWJ + 0.35), 2); pl = round(ramp(t, T_PLANE, T_PLANE + 0.15), 2)
        tp = round(clamp((t - T_PLANE) / 0.3), 1) if t >= T_PLANE else 0.0
        return f"jcc_{p}_{pl}_{tp}", lambda: UI.control_centre(p, pl, tp)
    if t < T_PLANE + 1.4: return "jplane", lambda: UI.xmas_lock(plane=True)
    return "jdark", lambda: Image_black()
def Image_black():
    from PIL import Image; return Image.new("RGB", (1080, 1920), (3, 3, 5))
def screen_you(t):
    for ts in (T_SWY1, T_SWY2):
        if ts <= t < ts + 0.45: sk = round(clamp((t - ts) / 0.45), 1); return f"yno_{sk}", lambda: UI.you_lock(sk, 1)
    return "ylock", lambda: UI.xmas_lock(who="you")
def screen_watch(t):
    if T_BACK <= t < T_PAY: s_ = int(t - T_BACK + 3); return f"wcall_{s_}", lambda: UI.watch_call(s_)
    jm = jess_min(t); yp = round(you_route(t), 2); st = t >= T_STOPDOT; pl = round(0.5 + 0.5 * math.sin(t * 6), 1)
    return f"wmap_{jm}_{yp}_{int(st)}_{pl}", lambda: UI.watch_map(jm, yp, st, pl)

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
    """the phone at p, screen aimed at `aim`, gripped by one hand"""
    ph.location = p; aim_screen(ph, aim); n, up, axR = phone_frame(ph); s_ = 1 if side == "R" else -1
    hand_to(c, side, p + axR * 0.05 * s_ - n * 0.025 - up * 0.04, (0, 0, -0.6), fingers=-axR * 0.7 * s_ - n * 0.7 + up * 0.2, across=-up)
def flat(ph, p, yaw=0.0):
    ph.location = p; ph.rotation_euler = (0, 0, math.radians(yaw))
def mug_in(c, side, mug, p):
    mug.location = p + Vector((0, 0, -0.05)); mug.rotation_euler = (0, 0, 0)
    hand_to(c, side, p + Vector((0, 0, 0.0)), (0, 0, -0.5)); curl(c["arm"], 55, (side,))
def osc(t, f, t0, t1, a=1.0): return math.sin((t - t0) * f) * a * ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.15, t1))
def wear(obj, c, bone, off, scale=1.0):
    """pin a prop to a bone in the character's facing frame (off = right, forward, up in metres)"""
    F, Rt = body_frame(c); p = bone_world(c["arm"], bone)
    obj.location = p + Rt * off[0] + F * off[1] + Vector((0, 0, off[2])); obj.rotation_euler = (0, 0, math.atan2(F.y, F.x) - math.pi / 2)
    obj.scale = (scale,) * 3

def wear_head(obj, c, along):
    """sit a hat on top of the skull: along the head bone's own up axis (Biped heads point +X up the skull)"""
    hd = bone_world(c["arm"], "Bip01 Head"); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); obj.location = hd + up * along
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler(); obj.scale = (1, 1, 1)

def set_frame(t, cam_loc=None):
    rig.T_NOW = t
    camp = cam_loc
    Y, J = C["YOU"], C["JESS"]
    # ---------------- DEN: he sits at the bench; tips the bag; a mince pie; reaches for You's phone; freezes in blue light
    drive(HOOD, "HOOD_DEN" if in_den(t) else "HOOD", OD + Vector((0, 0.16, -0.3)) if in_den(t) else OFFSTAGE, 0, SIT, t)
    if in_den(t):
        sit_legs(HOOD); rot_bone(HOOD["arm"], "Bip01 Spine2", (0, 0, 9)); bpy.context.view_layer.update()
        hd = head_of("HOOD"); _, fdir = face_dir(HOOD); fh = Vector((fdir.x, fdir.y, 0)).normalized()
        tip = ramp(t, T_DEN + 0.15, T_DEN + 0.75) if t < T_BACK else 1.0
        dbag.location = BAGP + Vector((0, 0, 0.12 * math.sin(math.pi * tip))); dbag.rotation_euler = (math.radians(-60 * math.sin(math.pi * tip)), 0, 0)
        for who, ph in (("JESS", JPH), ("YOU", NEW)):
            flat(ph, BAGP.lerp(DEN_PH[who], tip) + Vector((0, 0, 0.1 * math.sin(math.pi * tip))), 180 + (10 if who == "YOU" else -15))
        look_at(HOOD, DEN_PH["YOU"] if t >= T_PAY else (PIE if S["L24"] - 0.5 <= t < E["L24"] else DEN_PH["JESS"]), 0.8)
        hc = head_of("HOOD"); hm = HOOD["arm"].matrix_world @ HOOD["arm"].pose.bones["Bip01 Head"].matrix
        hood.matrix_world = Matrix.Translation(hc + hm.to_3x3() @ Vector((0.04, 0, 0)) + Vector((0, 0.03, 0.06))) @ Matrix.Diagonal((0.95, 1.22, 1.12, 1.0))
        # left hand: the bag, then the mince pie to his mouth on L24
        if t < T_DEN + 0.9: hand_to(HOOD, "L", dbag.location + Vector((-0.15, 0.05, 0.08)), (0, 0, -0.5))
        elif S["L24"] - 0.6 <= t < E["L24"] + 0.2:
            k = ramp(t, S["L24"] - 0.6, S["L24"] - 0.1); mouth = hc + fh * 0.12 + Vector((0, 0, -0.08))
            pp = PIE.lerp(mouth, k); pie.location = pp; hand_to(HOOD, "L", pp + Vector((0, 0, -0.02)), (0, 0, -0.5))
        else:
            pie.location = PIE + Vector((0, 0, 0.02)); hand_to(HOOD, "L", PIE + Vector((0.05, 0.12, 0.05)), (0, 0, -0.5))
        # right hand: rests by Jess's dead phone, then reaches over You's glowing phone and freezes
        if t >= T_PAY:
            k = ramp(t, T_PAY + 0.1, T_BLUE - 0.1); hover = DEN_PH["YOU"] + Vector((0, 0.02, 0.09))
            hand_to(HOOD, "R", (DEN_PH["JESS"] + Vector((0.05, 0.08, 0.05))).lerp(hover, k), (0, 0, -0.5))
        else: hand_to(HOOD, "R", DEN_PH["JESS"] + Vector((0.05, 0.08, 0.05)), (0, 0, -0.5))
        bl = 0.0 if t < T_BLUE else (0.55 + 0.45 * math.sin((t - T_BLUE) * 14)) * ramp(t, T_BLUE, T_BLUE + 0.12)
        BLUE.data.energy = 2200 * bl; BLUE2.data.energy = 500 * (0.55 + 0.45 * math.sin((t - T_BLUE) * 14 + 2.2)) * ramp(t, T_BLUE, T_BLUE + 0.12) if t >= T_BLUE else 0.0
        WIN_NODE.inputs["Color"].default_value = (0.03 + 0.1 * bl, 0.04 + 0.25 * bl, 0.08 + 1.0 * bl, 1); WIN_NODE.inputs["Strength"].default_value = 1.0 + 14 * bl
        ph_glow_den.location = DEN_PH["YOU"] + Vector((0, 0, 0.12))
        show(NEW_TX, "ylock", lambda: UI.xmas_lock(who="you")); show(JPH_TX, "jdark", Image_black)
        # park the market cast
        for c_, k_ in ((Y, "YOU"), (J, "JESS"), (STALL, "STALL"), (KID, "KID")): place_arm(c_, OFFSTAGE, 0)
        for i, c_ in enumerate(EXTRAS): place_arm(c_, OFFSTAGE, 0)
        for o_ in (MUGJ, MUGY, WATCH, SCARF, BOBBLE, SANTA, HBAG): o_.location = OFFSTAGE
        bpy.context.view_layer.update(); return
    # ---------------- MARKET: the hooded figure
    if hood_market(t):
        hl, hh, hc_, hct = hood_state(t)
        drive(HOOD, "HOOD", hl, hh, hc_, hct)
    else:
        drive(HOOD, "HOOD", OFFSTAGE, 0, "m_idle_neutral_01", t)
    hdH = head_of("HOOD"); hmH = HOOD["arm"].matrix_world @ HOOD["arm"].pose.bones["Bip01 Head"].matrix
    hood.matrix_world = Matrix.Translation(hdH + hmH.to_3x3() @ Vector((0.04, 0, 0)) + Vector((0, 0.03, 0.06))) @ Matrix.Diagonal((0.95, 1.22, 1.12, 1.0))
    FH, RH = body_frame(HOOD); chH = bone_world(HOOD["arm"], "Bip01 Spine2")
    wear(HBAG, HOOD, "Bip01 Pelvis", (-0.2, 0.05, -0.02))
    read_h = chH + FH * 0.33 + RH * 0.02 + Vector((0, 0, 0.08))
    # his hands and the phones
    phones_on_counter = T_DOWN + 0.05 <= t < T_SWEEP
    if t < S["L02"] - 0.45:      # cold open: Jess's phone in his left hand, the right thumb sliding down it
        hold(HOOD, "L", JPH, read_h, hdH + Vector((0, 0, 0.02)))
        p, n, up = phone_nup(JPH); k = ramp(t, 0.9, 3.0)
        hand_to(HOOD, "R", p + up * lerp(0.075, 0.0, k) + n * 0.02 + Vector((0, 0, 0.0)), (0, 0, -0.5))
        flat(NEW, OFFSTAGE)
    elif t < T_SWEEP - 0.05:
        pass                     # the phones are with Jess / on the counter (below)
    elif t < T_SWEEP + 0.3:      # the sweep: right hand across the counter end, both phones into it
        k = ramp(t, T_SWEEP - 0.05, T_SWEEP + 0.25); grab = PH_REST[0].lerp(PH_REST[1], 0.5) + Vector((0, 0, 0.03))
        hand_to(HOOD, "R", grab.lerp(chH + FH * 0.2 + RH * 0.15, ramp(t, T_SWEEP + 0.1, T_SWEEP + 0.3)), (0, 0, -0.5))
        hw = bone_world(HOOD["arm"], "Bip01 R Hand")
        for i, ph in enumerate((JPH, NEW)): flat(ph, PH_REST[i].lerp(hw, k), 90)
    elif t < T_SWJ - 0.5:        # walks off, both phones low in his right hand
        hw = chH + FH * 0.12 + RH * 0.22 + Vector((0, 0, -0.38)); hand_to(HOOD, "R", hw, (0, 0, -0.5))
        for i, ph in enumerate((JPH, NEW)): flat(ph, hw + Vector((0, 0, 0.01 * i)), math.degrees(math.atan2(FH.y, FH.x)))
    elif t < T_PLANE + 0.6:      # Jess's phone up; the swipe; the tap
        hold(HOOD, "L", JPH, read_h, hdH + Vector((0, 0, 0.02))); p, n, up = phone_nup(JPH)
        k = ramp(t, T_SWJ, T_SWJ + 0.35); tap = 0.015 * max(0.0, 1 - abs(t - T_PLANE) / 0.12)
        fin = p + up * lerp(0.075, 0.01, k) + n * (0.02 - tap)
        if t >= T_PLANE - 0.2: fin = p + up * 0.055 + Vector((0, 0, 0)) - (phone_frame(JPH)[2]) * 0.02 + n * (0.02 - tap)
        hand_to(HOOD, "R", fin, (0, 0, -0.5)); flat(NEW, HBAG.location)
    elif t < T_SWY1 - 0.4:       # Jess's phone into the bag; walking
        flat(JPH, HBAG.location); flat(NEW, HBAG.location); hand_to(HOOD, "R", chH + FH * 0.1 + RH * 0.22 + Vector((0, 0, -0.4)), (0, 0, -0.5))
    elif t < T_STUFF:            # You's phone up: swipe, nothing; swipe, nothing
        hold(HOOD, "L", NEW, read_h, hdH + Vector((0, 0, 0.02))); p, n, up = phone_nup(NEW)
        sw = max(ramp(t, T_SWY1, T_SWY1 + 0.3) * (1 - ramp(t, T_SWY1 + 0.35, T_SWY1 + 0.5)), ramp(t, T_SWY2, T_SWY2 + 0.3) * (1 - ramp(t, T_SWY2 + 0.35, T_SWY2 + 0.5)))
        hand_to(HOOD, "R", p + up * lerp(0.075, 0.01, sw) + n * 0.02, (0, 0, -0.5)); flat(JPH, HBAG.location)
    else:                        # shrug; both in the bag
        flat(JPH, HBAG.location); flat(NEW, HBAG.location)
        k = ramp(t, T_STUFF, T_STUFF + 0.4); hand_to(HOOD, "R", (read_h + RH * 0.1).lerp(HBAG.location + Vector((0, 0, 0.1)), k), (0, 0, -0.5))
    # ---------------- the stallholder (behind the counter, Santa hat), the scooter kid, the crowd, the pigeons
    drive(STALL, "STALL", Vector((0.8, 1.0, 0)), 0, "m_idle_neutral_01", t + 2.0)
    wear_head(SANTA, STALL, 0.15)
    if T_SCOOT - 1.6 < t < T_SCOOT + 1.6:
        x_ = -4.5 * (t - T_SCOOT); scoot.location = Vector((x_, -1.55, 0)); scoot.rotation_euler = (0, 0, math.pi)
        drive(KID, "KID", scoot.location + Vector((0, 0, 0.1)), -90, "m_idle_neutral_01", t)
    else:
        scoot.location = Vector((0, -200, 0)); place_arm(KID, OFFSTAGE, 0)
    for i, c in enumerate(EXTRAS):
        x_ = c["x0"] + c["dirn"] * c["speed"] * t
        x_ = (x_ + 14) % 28 - 14
        drive(c, f"X{i}", Vector((x_, c["y"], 0)), 90 if c["dirn"] > 0 else -90, c["clip"], t * c["speed"] / 1.15 + i * 0.37)
    for i, pg in enumerate(PIGEONS):
        tf = t - (T_FLY + pg["dt"]); o = pg["obj"]
        if tf < 0:
            o.location = pg["base"]; o.rotation_euler = (0, 0, pg["h"] + 0.3 * math.sin(t * 0.7 + pg["ph"]))
            pk = max(0.0, math.sin(t * 5.0 + pg["ph"])) ** 6; pg["head"].location = (0, -0.12 - 0.03 * pk, 0.16 - 0.08 * pk)
            pg["wl"].rotation_euler = (0, 0, 0); pg["wr"].rotation_euler = (0, 0, 0)
        else:
            d_ = pg["dirv"]; o.location = pg["base"] + d_ * (2.4 * tf + 1.2 * tf * tf) + Vector((0, 0, 1.6 * tf + 1.4 * tf * tf))
            o.rotation_euler = (math.radians(-25), 0, math.atan2(-d_.x, d_.y) + math.pi)
            fl = math.radians(70) * math.sin(tf * 2 * math.pi * 11 + pg["ph"]); pg["wl"].rotation_euler = (0, fl, 0); pg["wr"].rotation_euler = (0, -fl, 0)
    # ---------------- You and Jess at the counter
    face = ramp(t, T_FACE, T_FACE + 0.5) * (1 - ramp(t, T_TURNBACK, T_TURNBACK + 0.4)) + ramp(t, S["L08"] - 0.7, S["L08"] - 0.2)
    face = clamp(face)
    flinch = ramp(t, T_SCOOT - 0.25, T_SCOOT) * (1 - ramp(t, T_SCOOT + 0.5, T_SCOOT + 1.0))
    hY_ = lerp(180, H_FACE_YOU, face) - 35 * flinch; hJ_ = lerp(180, H_FACE_JESS, face)
    shriek = S["L18"] <= t < E["L18"] + 0.3
    drive(Y, "YOU", YOU_STAND, hY_, "f_idle_nervous_01" if (S["L05"] <= t < S["L08"] or S["L20"] <= t < E["L20"]) else "f_idle_neutral_01", t)
    drive(J, "JESS", JESS_STAND, hJ_, "f_idle_neutral_01" if t < T_DOWN + 0.4 or t >= S["L19"] else "f_drink_idle", t + 1.3)
    if shriek: rot_bone(J["arm"], "Bip01 Spine1", (0, 0, osc(t, 18, S["L18"], E["L18"] + 0.3, 4))); bpy.context.view_layer.update()
    if flinch > 0: rot_bone(Y["arm"], "Bip01 Spine1", (0, 0, -9 * flinch)); bpy.context.view_layer.update()
    hY, hJ = head_of("YOU"), head_of("JESS")
    FY, RY = body_frame(Y); FJ, RJ = body_frame(J)
    chY, chJ = bone_world(Y["arm"], "Bip01 Spine2"), bone_world(J["arm"], "Bip01 Spine2")
    # ---- looks
    wpos = WATCH.matrix_world.translation.copy()
    if t < T_DOWN: lookY = hJ
    elif t < T_SCOOT - 0.4: lookY = Vector(PH_REST[0]) if t < S["L03"] + 0.6 else hJ
    elif t < T_SCOOT + 0.8: lookY = Vector((-4.5 * (t - T_SCOOT) - 0.5, -1.55, 1.2))           # after the scooter
    elif t < T_TURNBACK: lookY = hJ
    elif t < S["L08"] - 0.6: lookY = Vector((1.0, 0.3, 1.08))                                     # the empty counter
    elif t < S["L09"]: lookY = wpos
    elif t < S["L10"]: lookY = hJ
    elif t < S["L11"]: lookY = wpos
    elif S["L19"] <= t < T_LIFT: lookY = hJ
    elif T_LIFT <= t < E["L25"]: lookY = wpos if t < S["L25"] else hJ
    else: lookY = hJ
    look_at(Y, lookY, 0.85)
    if t < T_DOWN + 0.2: lookJ = Vector(PH_REST[0])
    elif t < T_MUG + 0.5: lookJ = MUG_REST[0]
    elif t < T_TURNBACK + 0.3: lookJ = hY
    elif t < S["L08"] - 0.6: lookJ = Vector((1.0, 0.3, 1.08))
    elif t < S["L09"] + 0.3: lookJ = wpos
    elif S["L18"] <= t < E["L18"]: lookJ = hJ + FJ * 2 + Vector((0, 0, 0.6))
    elif S["L22"] <= t < DIVE + 0.3 and camp is not None: lookJ = camp                            # "Oi, camera"
    elif S["L25"] <= t: lookJ = wpos if t >= S["L26"] else hY
    else: lookJ = hY
    look_at(J, lookJ, 0.85)
    hY, hJ = head_of("YOU"), head_of("JESS")
    # ---- winter dressing on the bones
    SCARF.location = OFFSTAGE; wear_head(BOBBLE, J, 0.2); BOBBLE.scale = (0.9, 0.9, 0.9)
    # ---- Jess: both phones in her hands, slaps them down, picks up the mugs, hands You one, slams hers down, sleeves
    if t < T_DOWN:
        k = ramp(t, T_DOWN - 0.45, T_DOWN)
        for i, (side, ph) in enumerate((("L", JPH), ("R", NEW))):
            p_ = (chJ + FJ * 0.3 + RJ * (0.12 if side == "R" else -0.12) + Vector((0, 0, -0.05))).lerp(PH_REST[i] + Vector((0, 0, 0.03)), k)
            if t >= S["L02"] - 0.45: hold(J, side, ph, p_, hJ + Vector((0, 0, 0.05)) if k < 0.5 else p_ + Vector((0, 0, 1)))
    else:
        if phones_on_counter:
            for i, ph in enumerate((JPH, NEW)): flat(ph, PH_REST[i], 92 + 8 * i)
    held_y = T_GIVE1 <= t                         # You has her mug from here
    if t < T_DOWN + 0.1:
        for mg, rp in zip((MUGJ, MUGY), MUG_REST): mg.location = rp; mg.rotation_euler = (0, 0, 0)
    elif t < T_MUG + 0.35:
        k = ramp(t, T_DOWN + 0.1, T_MUG + 0.3)
        for side, mg, rp in (("L", MUGJ, MUG_REST[0]), ("R", MUGY, MUG_REST[1])):
            hp_ = rp.lerp(chJ + FJ * 0.28 + RJ * (0.12 if side == "R" else -0.12) + Vector((0, 0, -0.12)), ramp(t, T_MUG - 0.1, T_MUG + 0.35))
            hand_to(J, side, (bone_world(J["arm"], f"Bip01 {side} Hand")).lerp(rp + Vector((0, 0, 0.05)), k) if t < T_MUG - 0.1 else hp_ + Vector((0, 0, 0.05)), (0, 0, -0.5))
            mg.location = rp if t < T_MUG - 0.1 else hp_
    else:
        # Jess keeps the left-hand mug; the right-hand mug goes to You
        slam = ramp(t, T_SLAM - 0.2, T_SLAM)
        if t < T_SLAM: pJ = chJ + FJ * 0.26 - RJ * 0.14 + Vector((0, 0, -0.1 + 0.25 * (1 if S["L18"] <= t < E["L18"] else 0)))
        else: pJ = Vector((0.55, 0.22, 1.075 + 0.05))
        if t < T_SLAM: mug_in(J, "L", MUGJ, pJ)
        else: MUGJ.location = Vector((0.55, 0.22, 1.075)); MUGJ.rotation_euler = (0, 0, 0)
        if not held_y:
            meet = (chY + chJ) / 2 + Vector((0, 0, -0.1)); k = ramp(t, T_GIVE0, T_GIVE1)
            mug_in(J, "R", MUGY, (chJ + FJ * 0.26 + RJ * 0.14 + Vector((0, 0, -0.1))).lerp(meet, k))
        # Jess's right hand after the hand-over: mimes the swipe (L13), points at the watch (L14), sleeves (L19), hip
        elif S["L13"] <= t < E["L13"]:
            k = math.sin(clamp((t - W("L13", "swipe") + 0.2) / 0.5) * math.pi)
            hand_to(J, "R", chJ + FJ * 0.35 + RJ * 0.1 + Vector((0, 0, 0.2 - 0.25 * k)), (0, 0, -0.5))
        elif S["L14"] <= t < E["L14"] + 0.2:
            hand_to(J, "R", wpos.lerp(chJ + FJ * 0.4, 0.45), (0, 0, -0.4))
        elif S["L19"] <= t < E["L19"]:
            k = osc(t, 12, W("L19", "right"), E["L19"], 1)
            hand_to(J, "R", chJ + FJ * 0.22 - RJ * 0.05 + Vector((0, 0, -0.1 + 0.06 * k)), (0, 0, -0.5))
            if t >= T_SLAM: hand_to(J, "L", chJ + FJ * 0.22 + RJ * 0.05 + Vector((0, 0, -0.08 - 0.06 * k)), (0, 0, -0.5))
        elif S["L26"] <= t < E["L26"] + 0.3:
            hand_to(J, "R", chJ + FJ * 0.3 + Vector((0, 0, 0.1)), (0, 0, -0.5))
        else:
            hand_to(J, "R", chJ + RJ * 0.2 + FJ * 0.02 + Vector((0, 0, -0.38)), (0, 0, -0.4))
        if t >= T_SLAM and not (S["L19"] <= t < E["L19"]): hand_to(J, "L", chJ - RJ * 0.2 + FJ * 0.02 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    # ---- You: the mug (right hand) once Jess hands it over; the watch (left wrist) up to read it, and to call
    if held_y:
        if T_GRAB <= t < E["L20"] + 0.3:   # grabs Jess's arm with her mug hand's... free left hand; mug stays low
            mug_in(Y, "R", MUGY, chY + FY * 0.18 + RY * 0.18 + Vector((0, 0, -0.32)))
        else:
            mug_in(Y, "R", MUGY, chY + FY * 0.24 + RY * 0.12 + Vector((0, 0, -0.14)))
    reading = (T_WATCH <= t < S["L11"] + 0.2) or (T_STOPDOT - 0.3 <= t < S["L19"] + 0.4) or (T_LIFT <= t < DIVE + 1.4) or (T_BACK <= t < T_PAY)
    if T_GRAB <= t < E["L20"] + 0.3:
        hand_to(Y, "L", bone_world(J["arm"], "Bip01 R Forearm"), (0, 0, -0.4))
    elif reading:
        k = min(ramp(t, T_WATCH, T_WATCH + 0.35) if t < S["L11"] + 0.2 else 1.0, 1.0)
        up_ = chY + FY * 0.3 + RY * 0.02 + Vector((0, 0, 0.12 if not (T_BACK <= t < T_PAY) else 0.22))
        rest = chY - RY * 0.2 + FY * 0.03 + Vector((0, 0, -0.38))
        hand_to(Y, "L", rest.lerp(up_, k if T_WATCH <= t < S["L11"] + 0.2 else 1.0), (0, 0, -0.5))
    else:
        hand_to(Y, "L", chY - RY * 0.2 + FY * 0.03 + Vector((0, 0, -0.38)), (0, 0, -0.4))
    # watch on the left wrist, face turned to her eyes when she reads it
    wl = bone_world(Y["arm"], "Bip01 L Hand"); fa = bone_world(Y["arm"], "Bip01 L Forearm")
    WATCH.location = wl + (fa - wl).normalized() * 0.045
    look_to = hY if reading else WATCH.location + Vector((0, 0, 1))
    n = (look_to - WATCH.location).normalized(); WATCH.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
    WATCH.location += n * 0.02
    # ---- screens
    show(JPH_TX, *screen_jess(t)); show(NEW_TX, *screen_you(t)); show(WATCH_TX, *screen_watch(t), size=(450, 540))
    pp, pn, _ = phone_nup(JPH if t < T_PLANE + 1.0 else NEW); ph_glow.location = pp + pn * 0.12
    # ---- faces
    set_face(Y, t, "YOU", [[0, "happy", 0.6], [S["L03"], "worried", 0.8], [T_SCOOT - 0.2, "shock", 1], [T_SCOOT + 0.7, "happy", 0.5],
                           [T_TURNBACK + 0.2, "dread", 1], [S["L08"], "focused", 1], [S["L11"], "focused", 0.8], [S["L15"], "smug", 0.9],
                           [S["L18"], "surprised", 0.5], [S["L20"], "worried", 1], [S["L21"], "focused", 0.9], [S["L25"], "focused", 1],
                           [S["L26"], "incredulous", 0.6]], lips=True)
    set_face(J, t, "JESS", [[0, "excited", 1], [S["L03"], "happy", 0.8], [S["L04"], "cheeky", 0.9], [T_TURNBACK, "surprised", 0.8],
                            [S["L09"], "panic", 1], [S["L10"], "worried", 0.8], [S["L13"], "dread", 0.9], [S["L14"], "angry", 0.8],
                            [S["L16"], "worried", 0.5], [S["L18"], "shock", 1], [S["L19"], "angry", 1], [S["L22"], "angry", 0.9],
                            [S["L26"], "angry", 0.7], [E["L26"], "smug", 0.6]], lips=True)
    for o_ in (dbag, pie): pass
    BLUE.data.energy = 0.0; BLUE2.data.energy = 0.0
    bpy.context.view_layer.update()

# =====================================================================================================================
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8; cam.data.clip_start = 0.01
cam.data.clip_end = 300.0
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 90; fill_d.size = 2.0; fill_d.color = (1.0, 0.88, 0.78); fill_d.use_shadow = False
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
    if name not in ("thumb", "swj", "swy", "watch", "dive"):
        p = clear_of_heads(p, tg, ("HOOD",) if name in DEN_SHOTS else ("YOU", "JESS"))
    k = (p - tg).length / max(1e-4, (p0 - tg).length); lens *= k ** 0.8
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = (8.0 if name in ("watch", "dive") else 5.6) if name in CLOSE else 2.8
    fill_d.energy = 5 if name in DEN_SHOTS else (8 if name in CLOSE else (12 if name in ("walkaway", "stuff") else 55))
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
for clip in {"f_idle_neutral_01", "f_idle_nervous_01", "f_drink_idle", "m_idle_neutral_01", "m_walk_cool_01", SIT} | {c["clip"] for c in EXTRAS}: bake(clip)
sc.frame_set(1)

def clear_extras_near_cam(t, r=0.8):
    """crowd extras walk lanes at y -2.1..-4.4, where several market cameras sit: an extra that would pass within r of the
    lens at any moment of the current shot is kept offstage for that whole shot (no walk-through-the-lens, no mid-shot pop)"""
    if in_den(t): return
    name, t0, t1, fn = shot_at(t); c0 = cam.location; moved = False
    for c in EXTRAS:
        for k in range(int(max(0.0, t1 - t0) * 10) + 1):
            tt = t0 + k * 0.1; x_ = (c["x0"] + c["dirn"] * c["speed"] * tt + 14) % 28 - 14
            if math.hypot(x_ - c0.x, c["y"] - c0.y) < r: place_arm(c, OFFSTAGE, 0); moved = True; break
    if moved: bpy.context.view_layer.update()
    return moved

def render_frame(f, path, samples=None):
    t = f / FPS
    set_frame(t); set_cam(t); set_frame(t, cam.location.copy()); shot = set_cam(t)    # pass 2: looks that aim at the lens
    if clear_extras_near_cam(t) and os.environ.get("DBG") == "4": print("DBG4", f, shot, flush=True)
    if os.environ.get("DBG") == "4": return
    sc.render.filepath = os.path.abspath(path)
    sc.cycles.samples = samples or a.samples
    if any(t0 <= t < t1 for t0, t1 in INSERT_SPANS): sc.cycles.samples = 4           # hidden (or blurred) under the 2D inserts
    if os.environ.get("DBG") == "3":
        pp = JPH.matrix_world.translation; dirc = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
        print("DBG3", f, shot, "cam", tuple(round(v, 3) for v in cam.location), "phone", tuple(round(v, 3) for v in pp),
              "angle_to_phone", round(math.degrees(dirc.angle((pp - cam.location).normalized())), 1), "dist", round((pp - cam.location).length, 3),
              "hood_head", tuple(round(v, 3) for v in head_of("HOOD")), flush=True); return
    if os.environ.get("DBG") == "2":
        print("DBG", f, shot, tuple(round(v, 3) for v in cam.location), "dYOU", round((cam.location - head_of("YOU")).length, 3),
              "dJESS", round((cam.location - head_of("JESS")).length, 3), "dHOOD", round((cam.location - head_of("HOOD")).length, 3), flush=True); return
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = "build/p4_test"; os.makedirs(od, exist_ok=True)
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
    print(f"Part 4: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    import shutil
    HIDDEN = [(S["L16"] - 0.1, S["L18"] - 0.05), (S["L08"] - 0.15, S["L09"] - 0.05), (DIVE + 0.1, T_DEN),
              (-1, S["L02"] - 0.45), (T_SWJ - 0.15, S["L06"] + 0.35), (T_SWY1 - 0.25, T_STUFF - 0.05)]   # covered or blurred by 2D inserts
    def hidden(f): return next((s for s in HIDDEN if s[0] <= f / FPS < s[1]), None)
    for f in range(max(f0, 0), min(f1, F_END), a.step):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        hs = hidden(f)
        if hs and f % 12 and f - 1 >= 0 and hidden(f - 1) == hs and os.path.exists(os.path.join(a.out, f"{f - 1:04d}.png")):
            shutil.copyfile(os.path.join(a.out, f"{f - 1:04d}.png"), p); continue     # a still is enough under an insert
        render_frame(f, p)
