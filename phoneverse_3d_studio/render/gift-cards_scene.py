"""gift-cards_scene.py: Phoneverse EP5 "Pay with gift cards" (64.5 s). Blender 5 / bpy, Cycles CPU, the series rig (rig.py).
Timed to drafts/phoneverse-gift-cards/audio/fit (Puck VO, narrator off camera, no lip sync). Phone UI only on the phone and the
scammer's laptop screen (gift-cards_ui.py). Built on the QR Parking v2 pipeline (qr_scene4.py).

Sets (one world, three rooms far apart):
  STORE  (x ~ 0):  a corner store at night: gift card wall, a spinner rack, the checkout and the cashier, a tree, a snowy door.
  SCAM   (x = 30): the scammer's room: a standing desk, laptop, Santa hat, headset, string lights.
  HOME   (x = -30): a living room: sofa, lamp, tree; Mom, the nephew (Leo) and the grandson each get one beat here.
Cast: YOU (Female_Adult_01, the pink dress), CASHIER (Female_Adult_12), SCAMMER (Male_Adult_06), MOM (Female_Adult_04),
      LEO the nephew (Male_Adult_16), GRANDSON (Male_Adult_09).

  .venv/bin/python render/gift-cards_scene.py --test --samples 6   # one still per shot -> build/gift-cards_test/
  .venv/bin/python render/gift-cards_scene.py --frames 0 1560       # resumable -> build/gift-cards/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-gift-cards", "audio", "fit")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403
import importlib.util as _ilu; _sp = _ilu.spec_from_file_location("gift_cards_ui", os.path.join(os.path.dirname(os.path.abspath(__file__)), "gift-cards_ui.py")); UI = _ilu.module_from_spec(_sp); _sp.loader.exec_module(UI)

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/gift-cards"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--at", type=float, default=0.6)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json"))); T_END = json.load(open(os.path.join(EP, "meta.json")))["T_END"]
def Wn(line, word, n=0, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    h = [x for x in WORDS if x["line"] == line and k(x) == word]
    return (h[n]["end"] if end else h[n]["start"]) if len(h) > n else (E[line] if end else S[line])
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)
EXPR.update({"dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
             "pleased": {"mouthSmileLeft": 0.4, "mouthSmileRight": 0.4, "browInnerUp": 0.1}})
AU_ADD.update({"dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5}, "pleased": {"AU_12_LipCornerPuller": 0.5}})

# ---------------------------------------------------------------- helpers (from qr_scene4.py)
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
def paper_mat(name, im_path, rough=0.6, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(im_path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    if emit: nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = emit
    return m, tx
def emit_img_mat(name, im_path, strength=1.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.load(im_path, check_existing=True); nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0]); return m
def rgba_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
    bs.inputs["Roughness"].default_value = 0.5; nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.2
    return m
def cached(key, make):
    p = os.path.join(UIC, "gc_" + key + ".png")
    if not os.path.exists(p): make().save(p)
    return p
SCREEN_KEY = {}
def show(tx, key, make, size=(540, 960)):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "gc_" + key + ".png")
    if not os.path.exists(p): make().resize(size).save(p)
    tx.image = bpy.data.images.load(p, check_existing=True); SCREEN_KEY[tx.name] = key
def plane(name, w, h, m, parent=None, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); p_ = bpy.context.active_object; p_.name = name
    p_.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True); p_.data.materials.append(m)
    if parent: p_.parent = parent
    p_.location = loc; return p_
def make_phone(name, case_rgb, w=0.074, h=0.152):
    body = box(name, (w, h, 0.009), (0, 0, -80), mat(name + "_case", case_rgb, 0.45), bevel=0.003)
    m, tx = img_mat(name + "_scr", 3.0); plane(name + "_screen", w - 0.008, h - 0.009, m, body, (0, 0, 0.0047))
    return body, tx
def aim_screen(phone, at): phone.rotation_euler = (Vector(at) - phone.location).normalized().to_track_quat("Z", "Y").to_euler()
def phone_frame(ph):
    R3 = ph.rotation_euler.to_matrix(); return R3 @ Vector((0, 0, 1)), R3 @ Vector((0, 1, 0)), R3 @ Vector((1, 0, 0))
def hold(c, side, ph, p, aim):
    ph.location = p; aim_screen(ph, aim); n, up, axR = phone_frame(ph); s_ = 1 if side == "R" else -1
    hand_to(c, side, p + axR * 0.05 * s_ - n * 0.025 - up * 0.04, (0, 0, -0.6), fingers=-axR * 0.7 * s_ - n * 0.7 + up * 0.2, across=-up)
def lamp(name, kind, loc, energy, color, size=0.5, aim=None, shadow=True):
    d = bpy.data.lights.new(name, kind); d.energy = energy; d.color = color; d.use_shadow = shadow
    if kind == "AREA": d.size = size
    elif kind in ("POINT", "SPOT"): d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d); col.objects.link(o); o.location = loc
    if aim is not None: o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o
def hdg(v): return math.degrees(math.atan2(v.x, -v.y))
def head_of(c): return bone_world(c["arm"], "Bip01 Head")
def wear_head(obj, c, along, fwd=0.0):
    hd = head_of(c); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); F, _ = body_frame(c); obj.location = hd + up * along + F * fwd
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler()
OFFSTAGE = Vector((0, 0, -200))
def rest(c, sides=("L", "R")):
    F, R = body_frame(c); ch = bone_world(c["arm"], "Bip01 Spine2")
    for sd in sides: hand_to(c, sd, ch + R * 0.2 * (1 if sd == "R" else -1) + Vector((0, 0, -0.4)), (0, 0, -0.4))
def xmas_tree(name, at, scale=1.0, parent=None):
    g = empty(name, (0, 0, 0)); gm = mat(name + "_m", (0.03, 0.22, 0.07), 0.8)
    cyl(name + "_trunk", 0.06 * scale, 0.25 * scale, at + Vector((0, 0, 0.12 * scale)), mat(name + "_tr", (0.25, 0.14, 0.06), 0.8), parent=g)
    for i, (r_, z_) in enumerate(((0.55, 0.55), (0.42, 0.95), (0.28, 1.3))):
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r_ * scale, radius2=0.02, depth=0.6 * scale, location=at + Vector((0, 0, z_ * scale)))
        o = bpy.context.active_object; o.data.materials.append(gm); o.parent = g
    sphere(name + "_star", 0.06 * scale, at + Vector((0, 0, 1.66 * scale)), emit_mat(name + "_starm", (1.0, 0.85, 0.3), 25), parent=g)
    for i in range(24):
        a_ = i * 2.4; z_ = 0.3 + i * 0.047; r_ = 0.56 - z_ * 0.33
        sphere(f"{name}_b{i}", 0.022 * scale, at + Vector((r_ * math.cos(a_), r_ * math.sin(a_), z_)) * scale, BULBS[i % 4], seg=8, parent=g)
    return g
BULBS = [emit_mat(f"bulb{i}", c_, 30) for i, c_ in enumerate(((1, 0.15, 0.1), (1, 0.8, 0.2), (0.2, 1, 0.3), (0.2, 0.4, 1)))]
def string_lights(name, x0, x1, y, z, n=30):
    for i in range(n):
        x_ = x0 + (x1 - x0) * i / (n - 1); sphere(f"{name}{i}", 0.028, Vector((x_, y, z - 0.12 * math.sin((i % 10) / 9 * math.pi))), BULBS[i % 4], seg=8)

# ---------------------------------------------------------------- STORE (x ~ 0). Back wall at y = 4 (faces -y); the door on the left wall (x = -4)
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.3, 0.27, 0.35, 1); bg.inputs[1].default_value = 0.6
box("floor", (9, 9, 0.1), (0, 0.5, -0.05), noise_mat("floorm", (0.55, 0.52, 0.48), (0.62, 0.6, 0.56), 10))
box("bwall", (9, 0.2, 3.4), (0, 4.1, 1.7), mat("bwallm", (0.72, 0.62, 0.5), 0.8))
box("lwall", (0.2, 9, 3.4), (-4.1, 0.5, 1.7), mat("lwallm", (0.66, 0.58, 0.48), 0.8))
box("rwall", (0.2, 9, 3.4), (4.1, 0.5, 1.7), mat("rwallm", (0.66, 0.58, 0.48), 0.8))
box("ceil", (9, 9, 0.1), (0, 0.5, 3.45), mat("ceilm", (0.85, 0.85, 0.82), 0.9))
for i, x_ in enumerate((-2.2, 0.2, 2.4)):
    box(f"tube{i}", (1.4, 0.12, 0.04), (x_, 1.8, 3.38), emit_mat(f"tubem{i}", (1.0, 0.95, 0.85), 12))
    lamp(f"ceil_l{i}", "AREA", (x_, 1.8, 3.3), 260, (1.0, 0.92, 0.8), 1.4, (x_, 1.8, 0))
lamp("key_front", "AREA", (0.5, -2.5, 2.6), 300, (1.0, 0.88, 0.75), 3.0, (0.8, 2.5, 1.2))
# gift card wall: a pegboard with rows of cards, the red GIFT CARDS sign above
box("peg", (2.4, 0.04, 1.3), (1.3, 3.98, 1.55), mat("pegm", (0.85, 0.85, 0.82), 0.7))
pg = plane("rack_sign", 2.0, 0.5, emit_img_mat("racksignm", cached("racksign", UI.rack_sign), 1.4)); pg.location = (1.3, 3.95, 2.5); pg.rotation_euler = (math.radians(90), 0, 0)
CARD_MATS = [paper_mat(f"cardf{i}", cached(f"cardf{i}", lambda i=i: UI.card_front(i)), 0.4, 0.25)[0] for i in range(4)]
for r in range(4):
    for c_ in range(7):
        cp = plane(f"wcard{r}_{c_}", 0.2, 0.125, CARD_MATS[(r + c_) % 4]); cp.location = (0.35 + c_ * 0.32, 3.94, 1.05 + r * 0.32); cp.rotation_euler = (math.radians(90), 0, 0)
# the spinner rack (spins hard in frames 1-12)
SPIN_AT = Vector((2.25, 2.1, 0)); SPIN = empty("spin", SPIN_AT)
cyl("spin_pole", 0.03, 1.8, (0, 0, 0.9), mat("polem", (0.7, 0.7, 0.72), 0.3, 0.8), parent=SPIN)
cyl("spin_base", 0.3, 0.05, (0, 0, 0.03), mat("basem", (0.2, 0.2, 0.22), 0.4), parent=SPIN)
for f_ in range(4):
    ang = f_ * math.pi / 2; d_ = Vector((math.cos(ang), math.sin(ang), 0))
    for r in range(4):
        for c_ in range(2):
            o = plane(f"sc{f_}_{r}_{c_}", 0.2, 0.125, CARD_MATS[(f_ + r + c_) % 4], SPIN)
            side = Vector((-d_.y, d_.x, 0)); o.location = d_ * 0.16 + side * (c_ - 0.5) * 0.24 + Vector((0, 0, 0.75 + r * 0.24))
            o.rotation_euler = (math.radians(90), 0, ang + math.radians(90))
TAG = empty("pricetag", OFFSTAGE)
for k_, rz in (("f", 0), ("b", 180)):
    t_ = plane("tag_" + k_, 0.26, 0.139, rgba_mat("tagm" + k_, cached("tag500", UI.tag500)), TAG, (0.1, 0, -0.001 if k_ == "b" else 0)); t_.rotation_euler = (0, math.radians(rz), 0)
# shelves on the back wall, left of the card wall
BOXC = [(0.8, 0.2, 0.15), (0.15, 0.45, 0.75), (0.9, 0.75, 0.2), (0.2, 0.6, 0.3), (0.85, 0.85, 0.85)]
_rng = random.Random(5)
for sh in range(3):
    z_ = 0.5 + sh * 0.6; box(f"shelf{sh}", (2.8, 0.45, 0.04), (-1.4, 3.75, z_), mat("shelfm", (0.4, 0.3, 0.2), 0.6))
    x_ = -2.7
    while x_ < -0.1:
        w_ = _rng.uniform(0.12, 0.26); h_ = _rng.uniform(0.15, 0.4); bbox((w_ - 0.01, 0.3, h_), (x_ + w_ / 2, 3.75, z_ + 0.02 + h_ / 2), mat(f"bx{len(BATCH)}_{sh}", _rng.choice(BOXC), 0.6)); x_ += w_
flush_batches()
ss = plane("store_sign", 2.6, 0.55, emit_img_mat("storesignm", cached("storesign", UI.store_sign), 1.2)); ss.location = (-1.4, 3.95, 2.7); ss.rotation_euler = (math.radians(90), 0, 0)
string_lights("sl", -3.9, 3.9, 3.97, 3.15, 44)
# checkout counter (left), register, cashier behind it
CO = Vector((-2.4, 1.3, 0))
box("counter", (1.8, 0.7, 1.0), CO + Vector((0, 0, 0.5)), mat("counterm", (0.25, 0.12, 0.08), 0.5))
box("ctop", (1.9, 0.78, 0.05), CO + Vector((0, 0, 1.02)), mat("ctopm", (0.85, 0.85, 0.82), 0.3))
box("reg", (0.4, 0.35, 0.22), CO + Vector((0.4, 0.05, 1.16)), mat("regm", (0.12, 0.12, 0.14), 0.4))
box("regscr", (0.34, 0.03, 0.22), CO + Vector((0.4, -0.08, 1.38)), emit_mat("regscrm", (0.2, 0.7, 0.4), 3), rot=(math.radians(-15), 0, 0))
# door + window on the left wall: snowy blue night
box("door", (0.05, 1.2, 2.3), (-4.0, -1.2, 1.15), emit_mat("doorm", (0.35, 0.5, 0.9), 1.6))
box("doorframe", (0.08, 1.3, 0.08), (-3.98, -1.2, 2.32), mat("dfm", (0.15, 0.15, 0.17), 0.5))
_sn = emit_mat("snowe", (1, 1, 1), 2); SNOW = []
for i in range(40): SNOW.append((sphere(f"sn{i}", _rng.uniform(0.008, 0.016), (0, 0, 0), _sn, seg=6), _rng.uniform(-1.7, -0.7), _rng.uniform(0, 2.3), _rng.uniform(0.3, 0.6)))
STORE_TREE = xmas_tree("stree", Vector((-3.4, 3.3, 0)))

# ---------------------------------------------------------------- SCAM room (x = 30)
SX = Vector((30, 0, 0))
box("s_floor", (5, 5, 0.1), SX + Vector((0, 1, -0.05)), mat("sfloorm", (0.15, 0.13, 0.12), 0.8))
box("s_wall", (5, 0.2, 3.0), SX + Vector((0, 2.6, 1.5)), mat("swallm", (0.18, 0.2, 0.26), 0.8))
box("s_wall2", (0.2, 5, 3.0), SX + Vector((-2.2, 1, 1.5)), mat("swallm2", (0.16, 0.18, 0.24), 0.8))
box("s_desk", (1.4, 0.7, 0.05), SX + Vector((0, 1.1, 1.05)), mat("sdeskm", (0.3, 0.2, 0.12), 0.5))
for dx in (-0.65, 0.65):
    for dy in (-0.3, 0.3): box("s_leg", (0.04, 0.04, 1.05), SX + Vector((dx, 1.1 + dy, 0.52)), mat("slegm", (0.1, 0.1, 0.1), 0.4))
LAP = empty("laptop", SX + Vector((0.0, 1.15, 1.08)))
box("lap_base", (0.36, 0.25, 0.015), (0, 0, 0.008), mat("lapm", (0.55, 0.56, 0.6), 0.3, 0.7), parent=LAP)
LAPSCR = empty("lapscr", (0, 0.12, 0.015)); LAPSCR.parent = LAP; LAPSCR.rotation_euler = (math.radians(80), 0, 0)
box("lap_lid", (0.36, 0.23, 0.01), (0, 0.115, -0.006), mat("lapm2", (0.55, 0.56, 0.6), 0.3, 0.7), parent=LAPSCR)
_lm, LAP_TX = img_mat("lapscr", 2.2); plane("lap_screen", 0.34, 0.212, _lm, LAPSCR, (0, 0.115, 0.0))
# piles of gift cards on the desk
for i in range(9):
    o = plane(f"pile{i}", 0.1, 0.0625, CARD_MATS[i % 4]); o.location = SX + Vector((0.42 + (i % 3) * 0.05, 0.95 + (i // 3) * 0.04, 1.08 + i * 0.002)); o.rotation_euler = (0, 0, math.radians(i * 17))
string_lights("ssl", 28.0, 32.0, 2.48, 2.5, 30)
SCAM_TREE = xmas_tree("sctree", SX + Vector((1.5, 2.0, 0)), 0.8)
lamp("s_glow", "AREA", SX + Vector((0, 0.6, 1.4)), 40, (0.5, 0.75, 1.0), 0.6, SX + Vector((0, -0.4, 1.6)))
lamp("s_key", "AREA", SX + Vector((-1.2, -1.2, 2.4)), 220, (1.0, 0.72, 0.5), 2.0, SX + Vector((0, 0.4, 1.4)))
lamp("s_rim", "AREA", SX + Vector((1.3, 2.2, 2.2)), 160, (1.0, 0.3, 0.25), 1.0, SX + Vector((0, 0.6, 1.5)))

# ---------------------------------------------------------------- HOME (x = -30)
HX = Vector((-30, 0, 0))
box("h_floor", (6, 5, 0.1), HX + Vector((0, 1, -0.05)), noise_mat("hfloorm", (0.4, 0.26, 0.16), (0.46, 0.3, 0.18), 8))
box("h_wall", (6, 0.2, 3.0), HX + Vector((0, 2.6, 1.5)), mat("hwallm", (0.55, 0.62, 0.55), 0.85))
box("h_sofa", (2.0, 0.8, 0.45), HX + Vector((-1.0, 2.0, 0.23)), mat("sofam", (0.55, 0.2, 0.2), 0.9))
box("h_sofab", (2.0, 0.25, 0.5), HX + Vector((-1.0, 2.35, 0.7)), mat("sofam2", (0.5, 0.18, 0.18), 0.9))
box("h_win", (1.2, 0.05, 1.0), HX + Vector((1.3, 2.48, 1.6)), emit_mat("hwinm", (0.3, 0.45, 0.85), 1.4))
box("h_frame", (1.3, 0.06, 0.06), HX + Vector((1.3, 2.46, 1.6)), mat("hfrm", (0.95, 0.95, 0.95), 0.5))
HOME_TREE = xmas_tree("htree", HX + Vector((2.3, 1.9, 0)))
cyl("h_lamp", 0.02, 1.5, HX + Vector((-2.3, 2.1, 0.75)), mat("hlampm", (0.2, 0.2, 0.2), 0.4))
cyl("h_shade", 0.2, 0.3, HX + Vector((-2.3, 2.1, 1.6)), emit_mat("hshadem", (1.0, 0.8, 0.55), 6))
string_lights("hsl", -32.9, -27.1, 2.48, 2.6, 30)
lamp("h_key", "AREA", HX + Vector((0.6, -1.6, 2.4)), 320, (1.0, 0.82, 0.62), 2.5, HX + Vector((0, 1.2, 1.2)))
lamp("h_warm", "POINT", HX + Vector((-2.3, 1.9, 1.6)), 60, (1.0, 0.7, 0.4), 0.3)
# the gift under the store's tree (L17): a wrapped box, a gift card and a "To: Leo" tag on top
GIFT = empty("gift", OFFSTAGE)
box("gift_box", (0.34, 0.34, 0.24), (0, 0, 0.12), mat("giftm", (0.7, 0.05, 0.08), 0.5), parent=GIFT)
box("gift_rib", (0.345, 0.05, 0.245), (0, 0, 0.12), mat("ribm", (0.95, 0.85, 0.4), 0.3, 0.6), parent=GIFT)
box("gift_rib2", (0.05, 0.345, 0.245), (0, 0, 0.12), mat("ribm", (0.95, 0.85, 0.4), 0.3, 0.6), parent=GIFT)
_gc = plane("gift_card", 0.13, 0.081, CARD_MATS[1], GIFT, (-0.07, -0.04, 0.243)); _gc.rotation_euler = (0, 0, math.radians(-12))
_gt = plane("gift_tag", 0.14, 0.081, paper_mat("gtagm", cached("gifttag", UI.gift_tag), 0.6, 0.3)[0], GIFT, (0.08, 0.07, 0.244)); _gt.rotation_euler = (0, 0, math.radians(10))
GIFT_AT = Vector((-3.0, 2.85, 0))

# ---------------------------------------------------------------- props in hands
DPH, DPH_TX = make_phone("dphone", (0.85, 0.35, 0.55))        # YOU's phone: pink case (continuity)
MPH, MPH_TX = make_phone("mphone", (0.12, 0.12, 0.14))        # anyone else's phone
CARD_BACK_M, CARD_BACK_TX = paper_mat("cardback", cached("cardback0", lambda: UI.card_back(0.0)), 0.4, 0.25)
def card_obj(name, i):
    g = empty(name, OFFSTAGE)
    box(name + "_b", (0.0856, 0.054, 0.0015), (0, 0, 0), mat(name + "_e", (0.9, 0.9, 0.9), 0.4), parent=g)
    plane(name + "_f", 0.0856, 0.054, CARD_MATS[i % 4], g, (0, 0, 0.0009))
    bk = plane(name + "_k", 0.0856, 0.054, CARD_BACK_M, g, (0, 0, -0.0009)); bk.rotation_euler = (0, math.radians(180), 0)
    return g
HCARDS = [card_obj(f"hc{i}", i) for i in range(5)]
RECEIPT = empty("receipt", OFFSTAGE); plane("rec_p", 0.075, 0.136, paper_mat("recm", cached("receipt", UI.receipt), 0.8, 0.2)[0], RECEIPT)
COIN = empty("coin", OFFSTAGE); cyl("coin_c", 0.012, 0.002, (0, 0, 0), mat("coinm", (0.75, 0.7, 0.6), 0.25, 1.0), verts=20, parent=COIN)
HAT = empty("santa")
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.12, radius2=0.012, depth=0.26, location=(0, 0, 0.13)); _c = bpy.context.active_object
_c.data.materials.append(mat("hatred", (0.6, 0.03, 0.04), 0.8)); _c.parent = HAT; _c.rotation_euler = (math.radians(-18), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.019, location=(0, 0, 0.0)); _t = bpy.context.active_object
_t.data.materials.append(mat("hatwhite", (0.9, 0.9, 0.88), 0.95)); _t.parent = HAT
sphere("hat_bob", 0.035, (0, -0.08, 0.25), mat("hatwhite2", (0.92, 0.92, 0.9), 0.95), seg=12, parent=HAT)
SET = empty("headset")
bpy.ops.mesh.primitive_torus_add(major_radius=0.105, minor_radius=0.008, location=(0, 0, 0)); _h = bpy.context.active_object
_h.data.materials.append(mat("hsm", (0.05, 0.05, 0.06), 0.4)); _h.parent = SET; _h.rotation_euler = (0, math.radians(90), 0)
for s_ in (-1, 1): cyl("cup", 0.04, 0.03, (s_ * 0.1, 0, -0.03), mat("hsm", (0.05, 0.05, 0.06), 0.4), rot=(0, math.radians(90), 0), parent=SET)

# ---------------------------------------------------------------- cast
YOU = load_char("Female_Adult_01", True, "tex"); CASH = load_char("Female_Adult_12", False, "tex"); SCAM = load_char("Male_Adult_06", False, "tex")
MOM = load_char("Female_Adult_04", True, "tex"); LEO = load_char("Male_Adult_16", False, "tex"); GRAND = load_char("Male_Adult_09", False, "tex")
CAST = (YOU, CASH, SCAM, MOM, LEO, GRAND)
YOU_AT = Vector((1.35, 2.0, 0)); H_YOU = hdg(Vector((-0.25, -1, 0)))
CASH_AT = CO + Vector((0.1, 0.75, 0)); H_CASH = hdg(Vector((0.3, -1, 0)))
SCAM_AT = SX + Vector((0.0, 0.45, 0)); H_SCAM = hdg(Vector((0, 1, 0)))     # faces his desk (+y), back to the room

# ---------------------------------------------------------------- per-character actions
def you_pose(t, pos=None, h_=None, clip="f_idle_neutral_01", face=None, look=None):
    drive(YOU, "YOU", pos or YOU_AT, H_YOU if h_ is None else h_, clip, t); bpy.context.view_layer.update()
    set_face(YOU, t, "YOU", face or [[0, "focused", 0.8]], lips=False)
    if look is not None: look_at(YOU, look, 0.9)
    hd = head_of(YOU); F, R = body_frame(YOU); ch = bone_world(YOU["arm"], "Bip01 Spine2"); return hd, F, R, ch
def phone_ear(c, ph, hd, F, R, side="L"):
    s_ = -1 if side == "L" else 1; p = hd + R * 0.095 * s_ + F * 0.03 + Vector((0, 0, -0.02))
    ph.location = p; ph.rotation_euler = (R * s_).to_track_quat("-Z", "Z").to_euler()
    hand_to(c, side, p + Vector((0, 0, -0.06)) - F * 0.01 + R * 0.02 * s_, (0, 0, -0.5), fingers=Vector((0, 0, 1)), across=F)
def phone_front(c, ph, hd, F, R, ch, raise_=0.5, side="R"):
    s_ = 1 if side == "R" else -1
    low = ch + F * 0.32 + R * 0.08 * s_ + Vector((0, 0, 0.02)); hi = hd + F * 0.36 + R * 0.06 * s_ + Vector((0, 0, -0.12))
    hold(c, side, ph, low.lerp(hi, raise_), hd + Vector((0, 0, 0.02)))
def cards_fan(c, F, R, ch, n=5, at=None, spread=1.0):
    base = at if at is not None else ch + F * 0.36 + R * 0.08 + Vector((0, 0, -0.02))
    for i, g in enumerate(HCARDS):
        if i >= n: g.location = OFFSTAGE; continue
        a_ = (i - (n - 1) / 2) * 14 * spread; g.location = base + R * (i - (n - 1) / 2) * 0.012 * spread + F * 0.001 * i
        q = (-F).to_track_quat("Z", "Y"); g.rotation_euler = (q @ Quaternion(Vector((0, 0, 1)), math.radians(a_ + 90))).to_euler()
    hand_to(c, "R", base - F * 0.02 + Vector((0, 0, -0.04)), (0, 0, -0.5), fingers=-R * 0.3 + Vector((0, 0, 1)), across=F)

def a_rush(t, camp=None):          # L01: she pulls cards off the spinner, phone to her ear
    hd, F, R, ch = you_pose(t, face=[[0, "focused", 0.9], [0.9, "panic", 0.6]], look=SPIN_AT + Vector((0, 0, 1.3)) if t < 1.0 else None)
    phone_ear(YOU, DPH, hd, F, R)
    k = ramp(t, 0.35, 0.9); card_at = (SPIN_AT + Vector((-0.12, -0.12, 1.25))).lerp(ch + F * 0.36 + R * 0.08, k)
    cards_fan(YOU, F, R, ch, n=1 + int(4 * ramp(t, 0.6, 2.4)), at=card_at, spread=ramp(t, 0.7, 1.3))
def tag_frame(t, t0):
    if t < t0 - 0.05: TAG.location = OFFSTAGE; return
    k = clamp((t - t0 + 0.05) / 0.3); s_ = (1 + 0.35 * math.sin(k * math.pi) if k < 1 else 1.0) * ease(min(1, k * 2.5))
    TAG.location = SPIN_AT + Vector((-0.2, -0.22, 1.55)); TAG.scale = (s_,) * 3
    TAG.rotation_euler = (math.radians(90), math.radians(14 * math.sin(t * 3.1) * math.exp(-(t - t0) * 0.7) - 10), math.radians(200))
def a_hold_ear(t, camp=None, face=None):   # phone at her ear, cards in the other hand
    hd, F, R, ch = you_pose(t, face=face or [[0, "panic", 0.7]], look=camp); phone_ear(YOU, DPH, hd, F, R); cards_fan(YOU, F, R, ch)
def scam_pose(t, clip="m_idle_neutral_01", look=None, lap=None):
    drive(SCAM, "SCAM", SCAM_AT, H_SCAM, clip, t); bpy.context.view_layer.update()
    hd_ = head_of(SCAM); F_, R_ = body_frame(SCAM); HAT.location = hd_ + Vector((0, 0, 0.14)) - F_ * 0.01
    HAT.rotation_euler = (Vector((0, 0, 1)) - F_ * 0.15).normalized().to_track_quat("Z", "Y").to_euler()
    if lap: show(LAP_TX, lap[0], lap[1], (640, 400))
    look_at(SCAM, look if look is not None else LAP.location + Vector((0, 0.1, 0.1)), 0.8)
    F, R = body_frame(SCAM); ch = bone_world(SCAM["arm"], "Bip01 Spine2"); return F, R, ch
def a_scam_hurry(t, camp=None):
    F, R, ch = scam_pose(t, "m_gestic_talk_excited_01", look=LAP.location + Vector((0, 0, 0.25)), lap=("lapc0", lambda: UI.laptop(0.0)))
    phone_ear(SCAM, MPH, head_of(SCAM), F, R, "R"); show(MPH_TX, "scam_call", lambda: UI.stay_on(0.3))
def a_scam_type(t, camp=None, t0=0.0, t1=1.0, mode="cards"):
    p_ = ramp(t, t0, t1); F, R, ch = scam_pose(t, lap=(f"lap{mode}{int(p_ * 30)}", lambda: UI.laptop(p_, mode)))
    for sd, s_ in (("L", -1), ("R", 1)):
        tap = 0.015 * math.sin(t * 22 + s_)
        hand_to(SCAM, sd, LAP.location + Vector((0.08 * s_, -0.06, 0.04 + tap)), (0, 0, -0.5), fingers=F, across=-R * s_)
def a_phone(t, camp, key, make, face=None, raise_=0.6):
    hd, F, R, ch = you_pose(t, face=face); phone_front(YOU, DPH, hd, F, R, ch, raise_); show(DPH_TX, key, make)
    for g in HCARDS: g.location = OFFSTAGE
    hand_to(YOU, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4)); look_at(YOU, DPH.location, 0.9)
def a_scratch(t, camp=None):       # L03: a coin scratches the silver strip on the back of the card
    hd, F, R, ch = you_pose(t, face=[[0, "focused", 1.0]]); phone_ear(YOU, DPH, hd, F, R)
    k = ramp(t, S["L03"] + 0.3, Wn("L03", "back", end=True) + 0.25)
    show(CARD_BACK_TX, f"cb{int(k * 12)}", lambda: UI.card_back(k), (430, 270))
    c_at = ch + F * 0.34 + R * 0.04 + Vector((0, 0, 0.05)); g = HCARDS[0]; g.location = c_at
    g.rotation_euler = (c_at - (camp if camp is not None else c_at - F)).normalized().to_track_quat("Z", "Y").to_euler()   # the back (-Z) faces the lens
    for h_ in HCARDS[1:]: h_.location = OFFSTAGE
    hand_to(YOU, "R", c_at - R * 0.05 + Vector((0, 0, -0.03)), (0, 0, -0.5), fingers=-R, across=F)
    nb = (camp - c_at).normalized() if camp is not None else -F
    COIN.location = c_at + R * lerp(-0.03, 0.03, (math.sin(t * 14) + 1) / 2) + nb * 0.004 + Vector((0, 0, -0.008))
    COIN.rotation_euler = g.rotation_euler; look_at(YOU, c_at, 0.9)
def a_empty_cards(t, camp=None):   # L05: she stares at the empty cards
    hd, F, R, ch = you_pose(t, face=[[0, "dread", 1.0]]); DPH.location = OFFSTAGE; cards_fan(YOU, F, R, ch, at=ch + F * 0.34 + Vector((0, 0, 0.12)))
    hand_to(YOU, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4)); look_at(YOU, HCARDS[2].location if t < E["L05"] - 1.0 else camp, 0.9)
def a_walkin(t, camp=None):        # L11: she walks in from the door, phone at her ear
    W0, W1 = Vector((-3.4, -1.2, 0)), Vector((-1.0, 0.4, 0)); d_ = clamp((t - S["L11"] + 0.6) / 2.6)
    hd, F, R, ch = you_pose(t, W0.lerp(W1, d_), hdg(W1 - W0), "f_walk_neutral_01", face=[[0, "panic", 0.6]])
    phone_ear(YOU, DPH, hd, F, R); hand_to(YOU, "R", ch + R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4)); [setattr(g, "location", OFFSTAGE) for g in HCARDS]
    cash_pose(t)
def cash_pose(t, face=None, look=None):
    drive(CASH, "CASH", CASH_AT, H_CASH, "f_idle_neutral_01", t + 3); bpy.context.view_layer.update()
    rest(CASH); look_at(CASH, look if look is not None else CO + Vector((0.4, 0, 1.2)), 0.8)
def a_cashier(t, camp=None):       # L12: the cashier scanning the cards, not looking up
    cash_pose(t, look=CO + Vector((0.4, -0.1, 1.05)))
    F, R = body_frame(CASH); g = HCARDS[0]; c_at = CO + Vector((0.2 + 0.12 * math.sin(t * 2), -0.05, 1.1)); g.location = c_at; g.rotation_euler = (0, 0, 0.3)
    hand_to(CASH, "R", c_at + Vector((0, 0.03, 0.02)), (0, 0, -0.5)); [setattr(h, "location", OFFSTAGE) for h in HCARDS[1:]]
    hd, F2, R2, ch = you_pose(t, CO + Vector((0.3, -0.85, 0)), hdg(Vector((0, 1, 0))), face=[[0, "panic", 0.6]]); phone_ear(YOU, DPH, hd, F2, R2)
    hand_to(YOU, "R", ch + R2 * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
def a_slow(t, camp=None):          # L13: the phone at her ear, then she lowers it on "slow down"
    hd, F, R, ch = you_pose(t, face=[[0, "panic", 0.8], [Wn("L13", "slow"), "focused", 1.0]], look=camp)
    k = ramp(t, Wn("L13", "slow") - 0.2, Wn("L13", "down", end=True))
    if k < 0.5: phone_ear(YOU, DPH, hd, F, R)
    else: phone_front(YOU, DPH, hd, F, R, ch, 0.2, "L"); show(DPH_TX, "slow0", lambda: UI.slow_down(0.0))
    cards_fan(YOU, F, R, ch)
def a_keep(t, camp=None):          # L15: the card and the receipt, held up together
    hd, F, R, ch = you_pose(t, face=[[0, "focused", 0.8]]); DPH.location = OFFSTAGE
    c_at = ch + F * 0.36 + R * 0.1 + Vector((0, 0, 0.12)); q = ((camp if camp is not None else c_at + F) - c_at).normalized().to_track_quat("Z", "Y")
    HCARDS[0].location = c_at; HCARDS[0].rotation_euler = q.to_euler(); [setattr(h, "location", OFFSTAGE) for h in HCARDS[1:]]
    r_at = ch + F * 0.36 - R * 0.1 + Vector((0, 0, 0.12)); RECEIPT.location = r_at; RECEIPT.rotation_euler = q.to_euler()
    hand_to(YOU, "R", c_at + Vector((0, 0, -0.04)) - F * 0.01, (0, 0, -0.5), fingers=Vector((0, 0, 1)), across=-R)
    hand_to(YOU, "L", r_at + Vector((0, 0, -0.07)) - F * 0.01, (0, 0, -0.5), fingers=Vector((0, 0, 1)), across=R)
    look_at(YOU, camp if camp is not None else c_at, 0.9)
def a_gift(t, camp=None): GIFT.location = GIFT_AT
def a_no(t, camp=None):            # L18: she shakes her head "no", phone down
    hd, F, R, ch = you_pose(t, face=[[0, "focused", 1.0]]); DPH.location = OFFSTAGE; [setattr(h, "location", OFFSTAGE) for h in HCARDS]
    rest(YOU); sh = math.sin((t - Wn("L18", "say")) * 14) * 0.18 * ramp(t, Wn("L18", "say") - 0.05, Wn("L18", "say") + 0.1)
    look_at(YOU, (camp if camp is not None else hd + F) + R * sh * 3, 1.0)
def a_me(t, camp=None):            # L20: "Me?" she points at herself
    hd, F, R, ch = you_pose(t, face=[[0, "pleased", 1.0]], look=camp); DPH.location = OFFSTAGE; [setattr(h, "location", OFFSTAGE) for h in HCARDS]
    k = ramp(t, S["L20"] - 0.1, S["L20"] + 0.25); hand_to(YOU, "R", (ch + R * 0.2 + Vector((0, 0, -0.4))).lerp(ch + F * 0.12 + R * 0.02 + Vector((0, 0, 0.02)), k), (0, 0, -0.5), fingers=-F, across=Vector((0, 0, 1)))
    hand_to(YOU, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
MOM_AT = HX + Vector((-0.6, 1.2, 0)); H_MOM = hdg(Vector((0.3, -1, 0)))
def a_mom(t, camp=None):           # L19: Mom on her phone: a heart on "like", Follow -> Following on "follow"
    drive(MOM, "MOM", MOM_AT, H_MOM, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(MOM); F, R = body_frame(MOM); ch = bone_world(MOM["arm"], "Bip01 Spine2")
    hold(MOM, "R", MPH, ch + F * 0.3 + R * 0.08 + Vector((0, 0, 0.06)), hd + Vector((0, 0, 0.02)))
    tl_ = Wn("L19", "like"); fo = Wn("L19", "follow"); p_ = 0.1 if t < tl_ - 0.1 else (0.3 if t < fo else min(1.0, 0.62 + (t - fo) * 0.6))
    show(MPH_TX, f"mom{int(p_ * 40)}", lambda: UI.mom_like(p_)); hand_to(MOM, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(MOM, MPH.location, 0.9); set_face(MOM, t, "MOM", [[0, "pleased", 0.6], [tl_, "pleased", 1.0]], lips=False)
LEO_AT = HX + Vector((0.5, 1.1, 0)); H_LEO = hdg(Vector((-0.2, -1, 0)))
def a_leo(t, camp=None):           # L20: Leo, on his phone, the gift card tossed aside
    drive(LEO, "LEO", LEO_AT, H_LEO, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(LEO); F, R = body_frame(LEO); ch = bone_world(LEO["arm"], "Bip01 Spine2")
    hold(LEO, "R", MPH, ch + F * 0.3 + R * 0.06 + Vector((0, 0, 0.1)), hd + Vector((0, 0, 0.02))); show(MPH_TX, "leo_game", lambda: UI.wave(0.3, "LEVEL 99", (30, 20, 60)))
    g = HCARDS[1]; c_at = ch + F * 0.3 - R * 0.18 + Vector((0, 0, -0.1)); g.location = c_at; g.rotation_euler = ((-F).to_track_quat("Z", "Y")).to_euler()
    hand_to(LEO, "L", c_at + Vector((0, 0, -0.04)), (0, 0, -0.5)); look_at(LEO, MPH.location, 0.9)
GRAND_AT = HX + Vector((0.2, 1.3, 0)); H_GRAND = hdg(Vector((0.2, -1, 0)))
def a_grand(t, camp=None):         # L10 end: the real grandson picks up, he's fine
    drive(GRAND, "GRAND", GRAND_AT, H_GRAND, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(GRAND); F, R = body_frame(GRAND); phone_ear(GRAND, MPH, hd, F, R, "R"); hand_to(GRAND, "L", bone_world(GRAND["arm"], "Bip01 Spine2") - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(GRAND, camp if camp is not None else hd + F, 0.7)

# ---------------------------------------------------------------- cameras
def cam_of(p, tg, lens, foc): return p, tg, lens, foc
def c_rush(t):        # frames 1-12: the spinner whips through the foreground; the lens rushes in to her
    u = 1 - (1 - clamp(t / 1.5)) ** 3; hd = head_of(YOU)
    p = Vector((3.4, -0.8, 1.1)).lerp(Vector((2.2, 0.55, 1.5)), u); return cam_of(p, hd.lerp(SPIN_AT + Vector((0, 0, 1.3)), 0.35) + Vector((0, 0, -0.15)), lerp(24, 30, u), hd)
def c_face(t0, t1, d0=0.95, d1=0.75, who=None, side=0.12, dz=-0.1, lens=32):
    def f(t):
        c = who or YOU; u = ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd + F * lerp(d0, d1, u) + R * side + Vector((0, 0, dz)), hd + Vector((0, 0, -0.14)), lens, hd + F * 0.1)
    return f
def c_phone(t0, t1, d0=0.24, d1=0.19, side=0.07, ph=None):
    def f(t):
        P = ph or DPH; u = ramp(t, t0, t1); n, up, axR = phone_frame(P)
        return cam_of(P.location + n * lerp(d0, d1, u) + axR * side + up * 0.02, P.location + up * 0.06, 30, P.location)
    return f
def c_scam_wide(t0, t1):        # behind and beside him: the Santa hat, the laptop, the cards on the desk
    def f(t):
        u = ramp(t, t0, t1); return cam_of(SX + Vector((1.15, -0.35, 1.75)).lerp(Vector((0.95, -0.15, 1.7)), u) if False else SX + Vector(lerp(Vector((1.25, -0.45, 1.8)), Vector((1.0, -0.2, 1.72)), u)),
                                       SX + Vector((-0.05, 0.85, 1.38)), 26, SX + Vector((0, 0.6, 1.5)))
    return f
def c_laptop(t0, t1):
    def f(t):
        u = ramp(t, t0, t1); bpy.context.view_layer.update(); ctr = LAPSCR.matrix_world @ Vector((0, 0.115, 0))
        n = (LAPSCR.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized()
        return cam_of(ctr + n * lerp(0.5, 0.4, u) + Vector((0.1, 0, 0.3)), ctr + Vector((0, 0, -0.01)), 30, ctr)
    return f
def c_scratch(t):     # over her right shoulder, close on the card back and the coin
    u = ramp(t, S["L03"], Wn("L03", "read")); g = HCARDS[0].location; F, R = body_frame(YOU)
    return cam_of(g - F * lerp(0.3, 0.26, u) + R * 0.12 + Vector((0, 0, 0.2)), g, 62, g)
def c_cards(t):       # in front of her, low: the five dead cards big, her face above
    u = ramp(t, S["L05"] - 0.1, S["L06"]); hd = head_of(YOU); F, R = body_frame(YOU); cm = HCARDS[2].location
    return cam_of(cm + F * lerp(0.75, 0.5, u) + R * 0.08 + Vector((0, 0, -0.08)), cm.lerp(hd, 0.45), 28, cm.lerp(hd, 0.3))
def c_walkin(t):      # from inside the store: she walks in from the door, phone at her ear; the counter beside her
    u = ramp(t, S["L11"] - 0.1, Wn("L11", "stay")); hd = head_of(YOU)
    return cam_of(Vector((0.4, 1.6, 1.55)).lerp(Vector((0.0, 1.3, 1.5)), u), hd + Vector((0, 0, -0.4)), 36, hd)
def c_cash(t):        # over her shoulder at the counter: the cashier looks down at the cards, never at her
    u = ramp(t, Wn("L12", "cashier") - 0.1, S["L13"]); hd = head_of(CASH)
    return cam_of(CO + Vector((1.0, -1.25, 1.6)).lerp(CO + Vector((0.8, -1.0, 1.55)), u), hd + Vector((0, 0, -0.3)), 30, hd)
def c_keep(t):
    u = ramp(t, S["L15"] - 0.1, Wn("L15", "ask")); hd = head_of(YOU); F, R = body_frame(YOU); cm = HCARDS[0].location.lerp(RECEIPT.location, 0.5)
    return cam_of(cm + F * lerp(0.7, 0.5, u) + Vector((0, 0, 0.02)), cm.lerp(hd, 0.35), 28, cm)
def c_gift(t):
    u = ramp(t, S["L17"] - 0.1, S["L18"]); g = GIFT_AT + Vector((0, 0, 0.24))
    return cam_of(g + Vector((0.4, -0.55, 0.6)).lerp(Vector((0.28, -0.38, 0.45)), u), g + Vector((0, 0, 0.02)), 30, g)
def c_home(who, t0, t1, d0=1.1, d1=0.9):
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(who); F, R = body_frame(who)
        return cam_of(hd + F * lerp(d0, d1, u) + R * 0.25 + Vector((0, 0, -0.15)), hd + Vector((0, 0, -0.28)), 30, hd)
    return f
def c_leo(t):
    u = ramp(t, Wn("L20", "nephew") - 0.1, S["L21"]); hd = head_of(LEO); F, R = body_frame(LEO)
    return cam_of(hd + F * lerp(1.5, 1.25, u) + R * 0.35 + Vector((0, 0, -0.35)), hd + Vector((0, 0, -0.4)), 30, hd)

# ---------------------------------------------------------------- shots: (id, t0, t1, action, camera)
T_MAN = Wn("L01", "man") - 0.1; T_READ = Wn("L03", "read") - 0.1; T_PAY = Wn("L06", "pay") - 0.1; T_NUM = Wn("L10", "already") - 0.1
T_STAY = Wn("L11", "stay") - 0.1; T_CASHIER = Wn("L12", "cashier") - 0.1; T_SCAM = Wn("L13", "it's") - 0.1; T_ASK = Wn("L15", "ask") - 0.1
T_SAY = Wn("L18", "say") - 0.1; T_LIKE = Wn("L19", "like") - 0.15; T_NEPH = Wn("L20", "nephew") - 0.1
def P(key, make, t0, t1, face=None):
    return lambda t, camp=None: a_phone(t, camp, f"{key}{int(ramp(t, t0, t1) * 30)}", lambda: make(ramp(t, t0, t1)), face)
SHOTS = [
    ("rush", -1, 1.5, a_rush, c_rush),
    ("ear", 1.5, T_MAN, lambda t, c=None: a_hold_ear(t, c), c_face(1.5, T_MAN, 0.9, 0.7, side=-0.2)),
    ("hurry", T_MAN, S["L02"] - 0.1, a_scam_hurry, c_scam_wide(T_MAN, S["L02"])),
    ("power", S["L02"] - 0.1, S["L03"] - 0.1, P("pow", UI.power, S["L02"], E["L02"]), c_phone(S["L02"], S["L03"])),
    ("scratch", S["L03"] - 0.1, T_READ, a_scratch, c_scratch),
    ("laptop1", T_READ, S["L04"] - 0.1, lambda t, c=None: a_scam_type(t, c, T_READ, E["L04"]), c_laptop(T_READ, S["L04"])),
    ("balance", S["L04"] - 0.1, S["L05"] - 0.1, P("bal", UI.balance, S["L04"], E["L04"]), c_phone(S["L04"], S["L05"], 0.25, 0.2, -0.07)),
    ("empty", S["L05"] - 0.1, S["L06"] - 0.1, a_empty_cards, c_cards),
    ("scammer", S["L06"] - 0.1, T_PAY, lambda t, c=None: a_scam_type(t, c, S["L06"] - 3, S["L06"]), c_scam_wide(S["L06"], T_PAY)),
    ("only", T_PAY, S["L07"] - 0.1, P("only", UI.only_scammers, T_PAY, E["L06"]), c_phone(T_PAY, S["L07"], 0.25, 0.21)),
    ("three", S["L07"] - 0.1, S["L08"] - 0.1, P("three", UI.three_callers, S["L07"] + 0.1, E["L07"] - 0.2), c_phone(S["L07"], S["L08"], 0.26, 0.2, -0.06)),
    ("grandson", S["L08"] - 0.1, S["L09"] - 0.1, P("grand", UI.grandson, S["L08"], E["L08"], [[0, "surprised", 0.8]]), c_phone(S["L08"], S["L09"])),
    ("clone", S["L09"] - 0.1, S["L10"] - 0.1, lambda t, c=None: a_scam_type(t, c, S["L09"], E["L09"], "wave"), c_laptop(S["L09"], S["L10"])),
    ("callback", S["L10"] - 0.1, T_NUM, P("cb", UI.callback, S["L10"] + 0.1, T_NUM + 0.1), c_phone(S["L10"], T_NUM, 0.25, 0.2, -0.07)),
    ("grand", T_NUM, S["L11"] - 0.1, a_grand, c_home(GRAND, T_NUM, S["L11"], 1.0, 0.85)),
    ("walkin", S["L11"] - 0.1, T_STAY, a_walkin, c_walkin),
    ("stay", T_STAY, S["L12"] - 0.1, P("stay", UI.stay_on, T_STAY, E["L11"]), c_phone(T_STAY, S["L12"])),
    ("map", S["L12"] - 0.1, T_CASHIER, P("map", UI.stores_map, S["L12"], T_CASHIER), c_phone(S["L12"], T_CASHIER, 0.26, 0.21, -0.06)),
    ("cashier", T_CASHIER, S["L13"] - 0.1, a_cashier, c_cash),
    ("slow", S["L13"] - 0.1, T_SCAM, a_slow, c_face(S["L13"] - 0.1, T_SCAM, 1.0, 0.72, side=0.1)),
    ("scam", T_SCAM, S["L14"] - 0.1, P("slow", UI.slow_down, T_SCAM - 0.6, E["L13"]), c_phone(T_SCAM, S["L14"], 0.25, 0.2)),
    ("company", S["L14"] - 0.1, S["L15"] - 0.1, P("gcc", UI.gc_company, S["L14"], E["L14"]), c_phone(S["L14"], S["L15"], 0.25, 0.2, -0.07)),
    ("keep", S["L15"] - 0.1, T_ASK, a_keep, c_keep),
    ("photo", T_ASK, S["L16"] - 0.1, P("photo", UI.photo, T_ASK - 0.6, E["L15"]), c_phone(T_ASK, S["L16"])),
    ("report", S["L16"] - 0.1, S["L17"] - 0.1, P("rep", UI.report, S["L16"] + 0.2, E["L16"]), c_phone(S["L16"], S["L17"], 0.25, 0.2, -0.07)),
    ("gift", S["L17"] - 0.1, S["L18"] - 0.1, a_gift, c_gift),
    ("sayno_ph", S["L18"] - 0.1, T_SAY, P("no", UI.say_no, S["L18"] - 0.1, Wn("L18", "no", end=True)), c_phone(S["L18"], T_SAY)),
    ("sayno", T_SAY, S["L19"] - 0.1, a_no, c_face(T_SAY, S["L19"], 0.85, 0.7)),
    ("mom_face", S["L19"] - 0.1, T_LIKE, a_mom, c_home(MOM, S["L19"], T_LIKE)),
    ("mom_phone", T_LIKE, S["L20"] - 0.1, a_mom, c_phone(T_LIKE, S["L20"], 0.26, 0.21, ph=MPH)),
    ("me", S["L20"] - 0.1, T_NEPH, a_me, c_face(S["L20"] - 0.1, T_NEPH, 0.95, 0.8)),
    ("leo", T_NEPH, S["L21"] - 0.1, a_leo, c_leo),
    ("seen", S["L21"] - 0.1, S["L22"] - 0.1, P("seen", UI.nephew_chat, S["L21"], E["L21"]), c_phone(S["L21"], S["L22"], 0.25, 0.2, -0.07)),
    ("charity", S["L22"] - 0.1, T_END + 1, P("char", UI.charity, S["L22"], E["L22"] + 0.2), c_phone(S["L22"], T_END, 0.26, 0.2)),
]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    if camp is None: camp = cam.location.copy()
    for c in CAST: place_arm(c, OFFSTAGE, 0)
    for o in [DPH, MPH, RECEIPT, COIN, HAT, SET, GIFT] + HCARDS: o.location = OFFSTAGE
    SPIN.rotation_euler = (0, 0, -math.radians(900) * (1 - (1 - clamp(t / 1.6)) ** 2) - t * 0.15)    # whips round, settles
    tag_frame(t, Wn("L01", "five")) if name in ("rush", "ear") else setattr(TAG, "location", OFFSTAGE)
    for o_, x_, z0, v_ in SNOW: o_.location = Vector((-4.12, x_, (z0 - v_ * t) % 2.3))
    if name in ("rush", "ear", "walkin", "slow", "keep", "sayno", "me", "empty", "cashier"): cash_pose(t)
    act(t, camp); bpy.context.view_layer.update()
    return name

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.01; cam.data.clip_end = 300
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 40; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
CLOSE = ("power", "scratch", "laptop1", "balance", "only", "three", "grandson", "clone", "callback", "stay", "map", "scam", "company", "photo", "report", "sayno_ph", "mom_phone", "seen", "charity", "gift")
def set_cam(t):
    name = shot_at(t)[0]; p, tg, lens, foc = shot_at(t)[4](t)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.focus_distance = max(0.03, (foc - p).length); cam.data.dof.aperture_fstop = 4.0 if name in CLOSE else 2.4
    fill_d.energy = 25 if name in CLOSE else 110
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
for clip in ("m_idle_neutral_01", "f_idle_neutral_01", "f_walk_neutral_01", "m_gestic_talk_excited_01"): bake(clip)
sc.frame_set(1)

def render_frame(f, path):
    t = f / FPS
    set_frame(t); set_cam(t); shot = set_frame(t, cam.location.copy()); set_cam(t)
    sc.render.filepath = os.path.abspath(path)
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = os.path.join(ROOT, "build", "gift-cards_test"); os.makedirs(od, exist_ok=True)
    for name, t0, t1, *_ in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * a.at
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}.png"))
else:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True); f0, f1 = a.frames
    print(f"gift cards: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END + 1)):
        p = os.path.join(od, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
