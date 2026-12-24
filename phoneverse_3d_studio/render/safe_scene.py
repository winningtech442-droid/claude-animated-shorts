"""safe_scene.py: Phoneverse EP4 "The Safe Account Call" (lines L01-L25). Pipeline copied from qr_scene4.py.
Blender 5 / bpy, Cycles CPU, the series rig (rig.py). Timed to drafts/phoneverse-safe-account/audio/fit (Puck VO, narrator off camera).
Phone UI, laptop UI and card art live only on the 3D screens / props (safe_ui.py). No real brands; numbers use 555.

Sets: (1) the night street from the QR episode (pavement, brick wall, shops; one shop is now COMMUNITY BANK), Christmas lights.
      (2) the scammer's room at x=40: a standing desk, a laptop, a desk lamp, posters, a window of city lights.
Cast: YOU (Female_Adult_01, pink dress); SCAMMER (Male_Adult_01, hood up, face never shown); MOM (Female_Adult_04);
      NEIGHBORS (Male_Adult_03, Female_Adult_15).

  .venv/bin/python render/safe_scene.py --test --samples 6     # one still per shot -> build/safe_test/
  .venv/bin/python render/safe_scene.py --frames 0 1700         # a range (resumable) -> build/safe/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-safe-account", "audio", "fit")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403
import safe_ui as UI
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/safe"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json")))
T_END = round(E["L25"] + 0.45, 2)
def _k(x): return x["word"].lower().strip(".,!?'\"…–")
def W(line, word, end=False, n=0):
    h = [x for x in WORDS if x["line"] == line and _k(x) == word]
    if len(h) > n: return h[n]["end"] if end else h[n]["start"]
    print("WARN word not found", line, word, n); return E[line] if end else S[line]
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)
EXPR.update({"dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
             "pleased": {"mouthSmileLeft": 0.45, "mouthSmileRight": 0.45, "browInnerUp": 0.1}})
AU_ADD.update({"dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
               "pleased": {"AU_12_LipCornerPuller": 0.55}})

# ---------------------------------------------------------------- helpers (as qr_scene4.py)
def paper_mat(name, im_path, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(im_path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    return m
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
def emit_img_mat(name, im_path, strength=1.3):
    m, tx = img_mat(name, strength); tx.image = bpy.data.images.load(im_path, check_existing=True); return m
def cached(key, make):
    p = os.path.join(UIC, "safe_" + key + ".png")
    if not os.path.exists(p): make().save(p)
    return p
SCREEN_KEY = {}
def show(tx, key, make, size=(540, 960)):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "safe_" + key + ".png")
    if not os.path.exists(p): make().resize(size).save(p)
    tx.image = bpy.data.images.load(p, check_existing=True); SCREEN_KEY[tx.name] = key
def plane(name, w, h, m, parent=None, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); p_ = bpy.context.active_object; p_.name = name
    p_.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True); p_.data.materials.append(m)
    if parent: p_.parent = parent
    p_.location = loc; return p_
def make_phone(name, case_rgb, w=0.074, h=0.152):
    body = box(name, (w, h, 0.009), (0, 0, -80), mat(name + "_case", case_rgb, 0.45), bevel=0.003)
    m, tx = img_mat(name + "_scr"); plane(name + "_screen", w - 0.008, h - 0.009, m, body, (0, 0, 0.0047))
    return body, tx
def aim_screen(phone, at):
    n = (Vector(at) - phone.location).normalized(); phone.rotation_euler = n.to_track_quat("Z", "Y").to_euler()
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
def wear_head(obj, c, along):
    hd = bone_world(c["arm"], "Bip01 Head"); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); obj.location = hd + up * along
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler()
OFFSTAGE = Vector((0, 0, -200))
def head_of(c): return bone_world(c["arm"], "Bip01 Head")

# ---------------------------------------------------------------- set 1: the street (QR episode set, the pay station removed)
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.22, 0.2, 0.42, 1); bg.inputs[1].default_value = 1.4
box("pave", (24, 3.0, 0.12), (0, 1.5, 0.06), noise_mat("pavem", (0.2, 0.2, 0.22), (0.27, 0.27, 0.29), 14))
box("kerb", (24, 0.15, 0.14), (0, 0.0, 0.07), mat("kerbm", (0.45, 0.45, 0.46), 0.7))
box("road", (24, 10, 0.05), (0, -5.0, 0.0), mat("roadm", (0.04, 0.04, 0.05), 0.18))
box("line", (24, 0.12, 0.052), (0, -3.4, 0.0), mat("linem", (0.8, 0.75, 0.5), 0.5))
box("wall", (24, 0.3, 4.0), (0, 3.15, 2.0), brick_mat("brick", (0.42, 0.19, 0.14), (0.35, 0.16, 0.12), (0.55, 0.52, 0.48), 6.0))
BANK_X = -2.2
box("bankfront", (3.2, 0.08, 2.6), (BANK_X, 2.99, 1.3), mat("bankstone", (0.78, 0.76, 0.7), 0.6))
box("bankglass", (2.4, 0.06, 1.5), (BANK_X, 2.94, 1.1), emit_mat("bankglassm", (1.0, 0.86, 0.6), 2.2))
for x_ in (-0.95, 0.95): box(f"bankcol{x_}", (0.22, 0.22, 2.6), (BANK_X + x_ * 1.45, 2.86, 1.3), mat("bankcolm", (0.85, 0.83, 0.78), 0.5))
_bs = plane("banksign", 2.8, 0.6, emit_img_mat("banksignm", cached("banksign", UI.bank_sign), 1.4), None, (BANK_X, 2.88, 2.25)); _bs.rotation_euler = (math.radians(90), 0, math.radians(180)); _bs.scale.x = -1
box("shop2", (2.2, 0.06, 1.5), (3.6, 2.98, 1.35), emit_mat("shop2m", (0.55, 0.75, 1.0), 1.4))
box("awning2", (2.4, 0.7, 0.08), (3.6, 2.7, 2.3), mat("awnm", (0.1, 0.3, 0.15), 0.7), rot=(math.radians(-12), 0, 0))
box("bin", (0.45, 0.45, 0.9), (1.6, 2.6, 0.57), mat("binm", (0.06, 0.12, 0.08), 0.5))
_bulbs = [emit_mat(f"bulb{i}", c_, 30) for i, c_ in enumerate(((1, 0.15, 0.1), (1, 0.8, 0.2), (0.2, 1, 0.3), (0.2, 0.4, 1)))]
for i in range(80):          # Christmas lights along the wall, the whole street
    x_ = -6 + i * 0.15; sphere(f"wl{i}", 0.03, Vector((x_, 2.88, 2.75 - 0.12 * math.sin((i % 10) / 9 * math.pi))), _bulbs[i % 4], seg=8)
LAMP_AT = Vector((1.6, 0.35, 0)); postm = mat("postm", (0.15, 0.17, 0.16), 0.5, 0.6)
tube("post", LAMP_AT, LAMP_AT + Vector((0, 0, 4.6)), 0.06, postm); tube("arm", LAMP_AT + Vector((0, 0, 4.5)), LAMP_AT + Vector((-0.2, -0.6, 4.55)), 0.04, postm)
box("lhead", (0.3, 0.45, 0.09), LAMP_AT + Vector((-0.2, -0.7, 4.5)), emit_mat("lheadm", (1.0, 0.8, 0.5), 18))
lamp("streetlight", "SPOT", LAMP_AT + Vector((-0.2, -0.7, 4.4)), 2400, (1.0, 0.74, 0.45), 0.25, LAMP_AT + Vector((-1.2, 0.3, 0)))
bpy.data.lights["streetlight"].spot_size = math.radians(100); bpy.data.lights["streetlight"].spot_blend = 0.6
LAMP2 = Vector((-6.5, 0.35, 0)); tube("post2", LAMP2, LAMP2 + Vector((0, 0, 4.6)), 0.06, postm)
box("lhead2", (0.3, 0.45, 0.09), LAMP2 + Vector((-0.2, -0.7, 4.5)), emit_mat("lheadm2", (1.0, 0.8, 0.5), 18))
lamp("streetlight2", "SPOT", LAMP2 + Vector((-0.2, -0.7, 4.4)), 1400, (1.0, 0.74, 0.45), 0.25, LAMP2 + Vector((1.0, 0.6, 0)))
bpy.data.lights["streetlight2"].spot_size = math.radians(100)
lamp("moon", "AREA", (0, -7, 6), 500, (0.6, 0.65, 1.0), 10.0, (0, 1, 1))
_sun = lamp("dusk_sun", "SUN", (0, 0, 10), 1.6, (1.0, 0.62, 0.5), aim=(-3, 6, 0)); _sun.data.angle = math.radians(8)
lamp("bankglow", "AREA", (BANK_X, 2.5, 1.3), 90, (1.0, 0.8, 0.55), 2.4, (BANK_X, 0, 1.0))
def car(name, c_, loc):
    o = empty(name, loc); bm = mat(name + "_paint", c_, 0.2, 0.5); gm = mat(name + "_glass", (0.01, 0.012, 0.015), 0.05, 0.3); tm = mat(name + "_tyre", (0.03, 0.03, 0.03), 0.8)
    box(name + "_body", (4.2, 1.8, 0.7), (0, 0, 0.6), bm, bevel=0.12, parent=o)
    box(name + "_cab", (1.9, 1.56, 0.55), (-0.35, 0, 1.22), gm, parent=o); box(name + "_roof", (1.95, 1.6, 0.06), (-0.4, 0, 1.5), bm, bevel=0.02, parent=o)
    for sx in (1.35, -1.35):
        for sy in (0.86, -0.86): cyl(name + "_wh", 0.33, 0.22, (sx, sy, 0.33), tm, rot=(math.radians(90), 0, 0), parent=o)
    for sy in (0.6, -0.6):
        box(name + "_hl", (0.05, 0.3, 0.1), (2.1, sy, 0.75), emit_mat(name + "_hlm", (1.0, 0.95, 0.85), 30), parent=o)
        box(name + "_tl", (0.05, 0.3, 0.1), (-2.1, sy, 0.8), emit_mat(name + "_tlm", (1.0, 0.05, 0.03), 6), parent=o)
    return o
CAR2 = car("car2", (0.7, 0.12, 0.1), Vector((0, -2.6, 0)))
CAR3 = car("car3", (0.02, 0.04, 0.035), Vector((-5.5, -1.15, 0)))   # parked

# ---------------------------------------------------------------- set 2: the scammer's room at x = 40
RM = Vector((40, 0, 0))
box("rfloor", (5, 5, 0.1), RM + Vector((0, 0, -0.05)), noise_mat("rfloorm", (0.16, 0.13, 0.11), (0.22, 0.18, 0.15), 8))
box("rwall_b", (5, 0.1, 3.0), RM + Vector((0, 1.6, 1.5)), mat("rwallm", (0.2, 0.24, 0.32), 0.85))
box("rwall_l", (0.1, 5, 3.0), RM + Vector((-1.9, 0, 1.5)), mat("rwallm2", (0.22, 0.25, 0.33), 0.85))
box("rwall_r", (0.1, 5, 3.0), RM + Vector((1.9, 0, 1.5)), mat("rwallm3", (0.22, 0.25, 0.33), 0.85))
_city = cached("cityscape", lambda: (lambda im, r: ([ImageDraw.Draw(im).rectangle((x, 600 - h, x + 70, 600), fill=(20, 24, 40)) or
              [ImageDraw.Draw(im).rectangle((x + 8 + 20 * (j % 3), 600 - h + 15 + 28 * (j // 3), x + 20 + 20 * (j % 3), 600 - h + 30 + 28 * (j // 3)), fill=(255, 210, 120) if r.random() < 0.5 else (40, 44, 60)) for j in range(3 * (h // 28 - 1))]
              for x, h in [(i * 80, r.randint(180, 560)) for i in range(13)]], im)[1])(Image.new("RGB", (1024, 600), (40, 50, 110)), __import__("random").Random(5)))
_win = plane("rwindow", 1.6, 0.94, emit_img_mat("rwinm", _city, 1.2), None, RM + Vector((0.9, 1.54, 1.75))); _win.rotation_euler = (math.radians(90), 0, math.radians(180))
box("rwinframe", (1.7, 0.04, 1.04), RM + Vector((0.9, 1.56, 1.75)), mat("rframem", (0.08, 0.08, 0.09), 0.5))
DESK = RM + Vector((0, 0.55, 0)); dm = mat("deskm", (0.28, 0.18, 0.1), 0.5)
box("desktop", (1.5, 0.7, 0.05), DESK + Vector((0, 0, 1.02)), dm, bevel=0.01)
for sx in (-0.7, 0.7): box(f"deskleg{sx}", (0.05, 0.6, 1.0), DESK + Vector((sx, 0, 0.5)), mat("deskleg", (0.1, 0.1, 0.11), 0.4, 0.6))
LT = DESK + Vector((0.05, 0.05, 1.045))       # laptop base centre
box("lt_base", (0.34, 0.24, 0.018), LT + Vector((0, 0, 0.009)), mat("ltm", (0.55, 0.56, 0.6), 0.3, 0.8), bevel=0.004)
LT_SCR_C = LT + Vector((0, 0.115 + 0.012, 0.105)); LT_ROT = (math.radians(100), 0, math.radians(180))
box("lt_lid", (0.34, 0.012, 0.22), LT + Vector((0, 0.128, 0.11)), mat("ltm2", (0.5, 0.51, 0.55), 0.3, 0.8), rot=(math.radians(-10), 0, 0))
_lm, LT_TX = img_mat("lt_scr", 2.0); LTS = plane("lt_screen", 0.32, 0.2, _lm, None, LT + Vector((0, 0.118, 0.11))); LTS.rotation_euler = LT_ROT; LTS.scale.x = -1      # the plane maps the image mirrored from the -y side
cyl("lamp_base", 0.07, 0.02, DESK + Vector((-0.55, 0.15, 1.055)), mat("lampm", (0.1, 0.1, 0.1), 0.4))
tube("lamp_arm", DESK + Vector((-0.55, 0.15, 1.06)), DESK + Vector((-0.45, 0.05, 1.45)), 0.012, mat("lampm2", (0.1, 0.1, 0.1), 0.4))
sphere("lamp_head", 0.06, DESK + Vector((-0.42, 0.02, 1.45)), emit_mat("lampbulb", (1.0, 0.8, 0.5), 12))
lamp("r_desk", "AREA", DESK + Vector((-0.3, -0.3, 1.9)), 140, (1.0, 0.8, 0.55), 1.2, DESK + Vector((0, 0, 1.0)))
lamp("r_fill", "AREA", RM + Vector((0, -2.0, 2.4)), 220, (0.55, 0.65, 1.0), 3.0, RM + Vector((0, 0.5, 1.2)))
lamp("r_glow", "POINT", LT + Vector((0, 0.0, 0.2)), 18, (0.5, 0.7, 1.0), 0.2)
box("mug", (0.07, 0.07, 0.1), DESK + Vector((0.45, -0.1, 1.1)), mat("mugm", (0.75, 0.1, 0.12), 0.4))
for i, (dx, c_) in enumerate(((-1.2, (0.2, 0.5, 0.8)), (-0.5, (0.8, 0.6, 0.2)))):    # posters on the back wall
    box(f"poster{i}", (0.5, 0.02, 0.7), RM + Vector((dx, 1.54, 1.8)), mat(f"posterm{i}", c_, 0.8))
_rl = []
for i in range(26): _rl.append(sphere(f"rl{i}", 0.025, RM + Vector((-1.6 + i * 0.13, 1.52, 2.55 - 0.1 * math.sin((i % 8) / 7 * math.pi))), _bulbs[i % 4], seg=8))
BAGS = empty("bags", OFFSTAGE)    # L23: holiday shopping bags around him
for i, (dx, dy, c_) in enumerate(((-0.7, -0.2, (0.7, 0.05, 0.08)), (-0.45, -0.45, (0.1, 0.45, 0.2)), (0.65, -0.3, (0.85, 0.7, 0.2)), (0.85, 0.05, (0.15, 0.25, 0.7)))):
    b_ = box(f"bag{i}", (0.34, 0.16, 0.4), Vector((dx, dy, 0.2)), mat(f"bagm{i}", c_, 0.6), parent=BAGS)
    tube(f"bagh{i}a", Vector((dx - 0.08, dy, 0.4)), Vector((dx, dy, 0.52)), 0.008, mat("bagh", (0.9, 0.9, 0.85), 0.7), parent=BAGS)
    tube(f"bagh{i}b", Vector((dx, dy, 0.52)), Vector((dx + 0.08, dy, 0.4)), 0.008, mat("bagh", (0.9, 0.9, 0.85), 0.7), parent=BAGS)
_TR = Vector((-1.3, 0.9, 0.0)); _gm = mat("treem", (0.03, 0.22, 0.07), 0.8)
for i, (r_, z_) in enumerate(((0.45, 0.45), (0.34, 0.8), (0.22, 1.1))):
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r_, radius2=0.02, depth=0.5, location=RM + _TR + Vector((0, 0, z_))); _o = bpy.context.active_object; _o.data.materials.append(_gm); _o.parent = BAGS
    _o.location = _TR + Vector((0, 0, z_)) - Vector((0, 0, 0))
sphere("star", 0.05, _TR + Vector((0, 0, 1.4)), emit_mat("starm", (1.0, 0.85, 0.3), 25), parent=BAGS)

# ---------------------------------------------------------------- props
DPH, DPH_TX = make_phone("dphone", (0.85, 0.45, 0.6))        # You's phone (pink case), the same in every shot
SPH, SPH_TX = make_phone("sphone", (0.12, 0.12, 0.14))       # the scammer's / neighbours' phone
NPH, NPH_TX = make_phone("nphone", (0.2, 0.35, 0.6))
CARD = empty("card", OFFSTAGE)
box("card_body", (0.0856, 0.054, 0.0012), (0, 0, 0), mat("cardm", (0.08, 0.28, 0.67), 0.35), bevel=0.002, parent=CARD)
plane("card_front", 0.0856, 0.054, paper_mat("cardfm", cached("card_front", lambda: UI.card_face(False)), 0.35), CARD, (0, 0, 0.0007))
_cb = plane("card_back", 0.0856, 0.054, paper_mat("cardbm", cached("card_back", lambda: UI.card_face(True)), 0.35), CARD, (0, 0, -0.0007)); _cb.rotation_euler = (0, math.radians(180), 0)
PIG = empty("piggy", OFFSTAGE); pinkm = mat("pigm", (0.95, 0.45, 0.6), 0.35)
_pb = sphere("pig_body", 0.1, (0, 0, 0), pinkm, seg=24, parent=PIG); _pb.scale = (1.25, 1.0, 0.95)
cyl("pig_snout", 0.04, 0.04, (0.13, 0, 0.0), pinkm, rot=(0, math.radians(90), 0), parent=PIG)
for sy in (-0.015, 0.015): sphere(f"pig_n{sy}", 0.008, (0.152, sy, 0.0), mat("pignose", (0.5, 0.15, 0.25), 0.5), seg=8, parent=PIG)
for sy in (-0.05, 0.05):
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.03, radius2=0.002, depth=0.05, location=(0.07, sy, 0.09)); _e = bpy.context.active_object; _e.data.materials.append(pinkm); _e.parent = PIG
    sphere(f"pig_eye{sy}", 0.009, (0.11, sy * 0.7, 0.045), mat("pigeye", (0.02, 0.02, 0.02), 0.2), seg=8, parent=PIG)
for sx in (-0.06, 0.06):
    for sy in (-0.045, 0.045): cyl(f"pig_leg{sx}{sy}", 0.018, 0.05, (sx, sy, -0.095), pinkm, parent=PIG)
box("pig_slot", (0.05, 0.008, 0.004), (0, 0, 0.096), mat("slotm", (0.05, 0.02, 0.03), 0.5), parent=PIG)
COIN = cyl("coin", 0.016, 0.003, OFFSTAGE, mat("coinm", (0.95, 0.75, 0.25), 0.25, 0.9), verts=24)
HOOD = empty("hood"); sphere("hood_cap", 0.125, (0, 0.0, 0.02), mat("hoodm", (0.025, 0.025, 0.03), 0.9), seg=20, parent=HOOD); HOOD.children[0].scale = (1.0, 1.05, 0.85)
HAT = empty("santa")
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.12, radius2=0.012, depth=0.26, location=(0, 0, 0.13)); _c = bpy.context.active_object
_c.data.materials.append(mat("hatred", (0.6, 0.03, 0.04), 0.8)); _c.parent = HAT; _c.rotation_euler = (math.radians(-18), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.019, location=(0, 0, 0.0)); _t = bpy.context.active_object
_t.data.materials.append(mat("hatwhite", (0.9, 0.9, 0.88), 0.95)); _t.parent = HAT
sphere("hat_bob", 0.035, (0, -0.08, 0.25), mat("hatwhite2", (0.92, 0.92, 0.9), 0.95), seg=12, parent=HAT)

# ---------------------------------------------------------------- cast
YOU = load_char("Female_Adult_01", True, "tex"); STM = load_char("Male_Adult_01", False, "tex")
MOM = load_char("Female_Adult_04", True, "tex"); NB = load_char("Male_Adult_03", True, "tex"); NB2 = load_char("Female_Adult_15", True, "tex")
YOU_AT = Vector((0.2, 1.0, 0)); H_YOU = hdg(Vector((0.25, -1, 0)))
STM_AT = DESK + Vector((0.05, -0.62, 0)); H_STM = hdg(Vector((0, 1, 0)))

# ---------------------------------------------------------------- actions
def rest_hands(c, sides=("L", "R")):
    F, R = body_frame(c); ch = bone_world(c["arm"], "Bip01 Spine2")
    for sd in sides: hand_to(c, sd, ch + R * (0.2 if sd == "R" else -0.2) + Vector((0, 0, -0.4)), (0, 0, -0.4))
def you_hold(t, pos=None, h_=None, screen=None, raise_=0.0, face=None, look=None, clip="f_idle_neutral_01"):
    drive(YOU, "YOU", pos or YOU_AT, H_YOU if h_ is None else h_, clip, t); bpy.context.view_layer.update()
    hd = head_of(YOU); F, R = body_frame(YOU); ch = bone_world(YOU["arm"], "Bip01 Spine2")
    low = ch + F * 0.32 + R * 0.08 + Vector((0, 0, 0.02)); hi = hd + F * 0.36 + R * 0.06 + Vector((0, 0, -0.12))
    hold(YOU, "R", DPH, low.lerp(hi, raise_), hd + Vector((0, 0, 0.02)))
    rest_hands(YOU, ("L",))
    if screen: show(DPH_TX, screen[0], screen[1])
    look_at(YOU, look if look is not None else DPH.location, 0.9)
    set_face(YOU, t, "YOU", face or [[0, "focused", 0.8]], lips=False)
def at_ear(c, ph, side="R"):
    hd = head_of(c); F, R = body_frame(c); s_ = 1 if side == "R" else -1
    p = hd + R * 0.085 * s_ + F * 0.035 + Vector((0, 0, -0.02)); ph.location = p; aim_screen(ph, p + R * s_ + F * 0.35)
    n, up, axR = phone_frame(ph); hand_to(c, side, p - n * 0.02 + Vector((0, 0, -0.06)) - F * 0.01, (0, -0.3, -0.6))
def you_ear(t, screen, face=None, look=None, pos=None, h_=None, clip="f_idle_neutral_01"):
    drive(YOU, "YOU", pos or YOU_AT, H_YOU if h_ is None else h_, clip, t); bpy.context.view_layer.update()
    at_ear(YOU, DPH); rest_hands(YOU, ("L",)); show(DPH_TX, screen[0], screen[1])
    if look is not None: look_at(YOU, look, 0.8)
    set_face(YOU, t, "YOU", face or [[0, "dread", 0.8]], lips=False)
def scammer(t, lt=None, hat=False, bags=False, ear=False):
    drive(STM, "STM", STM_AT, H_STM, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(STM); ch = bone_world(STM["arm"], "Bip01 Spine2")
    for sd, s_ in (("L", -1), ("R", 1)):     # typing on the laptop
        if ear and sd == "R": continue
        tap = 0.012 * math.sin(t * 22 + s_ * 1.3)
        hand_to(STM, sd, LT + Vector((0.09 * s_, -0.06, 0.03 + tap)), (0, -0.2, -0.6), fingers=Vector((0, 1, -0.3)), across=Vector((1, 0, 0)))
    if ear: at_ear(STM, SPH, "R"); show(SPH_TX, "sph_call", lambda: UI.on_call(0.3))
    look_at(STM, LTS.location, 0.9)
    if lt: show(LT_TX, lt[0], lt[1], (1280, 800))
    bpy.context.view_layer.update(); (wear_head(HAT, STM, 0.055) if hat else wear_head(HOOD, STM, 0.08))
    if bags: BAGS.location = RM
def walker(c, key, p0, p1, t0, dur, t, clip):
    d_ = clamp((t - t0) / dur); pos = p0.lerp(p1, d_); drive(c, key, pos, hdg(p1 - p0), clip if 0 < d_ < 1 else clip.replace("walk", "idle"), t); bpy.context.view_layer.update()

# key times
T_INSIDE = W("L03", "inside")
T_SEND = W("L09", "send")
T_UP = W("L13", "up")
T_BACK = W("L15", "back")
T_CALL17 = W("L17", "call")
T_PIG = W("L24", "piggy")

def a_ring(t, camp=None):
    you_hold(t, screen=(f"inc{int(t * 8) % 8}", lambda: UI.incoming((int(t * 8) % 8) / 8)), raise_=ramp(t, 0.0, 1.0) * 0.6, face=[[0, "focused", 0.6], [1.5, "dread", 0.9]])
def a_cid(t, camp=None):
    p_ = ramp(t, S["L02"], E["L02"]); you_hold(t, screen=(f"cid{int(p_ * 20)}", lambda: UI.caller_id(p_)), raise_=0.6)
def a_alert(t, camp=None):
    p_ = ramp(t, S["L03"], T_INSIDE); you_hold(t, screen=(f"hack{int(p_ * 20)}", lambda: UI.hacker_alert(p_)), raise_=0.5, face=[[0, "dread", 1.0]])
def a_hacker(t, camp=None):
    p_ = ramp(t, T_INSIDE - 0.2, E["L03"]); scammer(t, (f"lt_hack{int(p_ * 20)}", lambda: UI.laptop("log", p_)))
def a_transfer(t, camp=None):
    p_ = 0.8 * ramp(t, S["L04"], E["L04"]); you_hold(t, screen=(f"tr{int(p_ * 40)}", lambda: UI.safe_transfer(p_)), raise_=0.6, face=[[0, "dread", 1.0]])
MOM0, MOM1 = Vector((-2.4, 1.9, 0)), Vector((2.6, 2.1, 0))
def a_secret(t, camp=None):      # L05: You on the call; Mom walks past and waves; You turns away
    tw = ramp(t, W("L05", "anyone") - 0.4, W("L05", "anyone") + 0.2)
    you_ear(t, ("oncall", lambda: UI.on_call(0.5)), face=[[0, "dread", 0.9]], h_=lerp(H_YOU, H_YOU + 55, tw))
    walker(MOM, "MOMW", MOM0, MOM1, S["L05"] - 0.3, 3.2, t, "f_walk_neutral_01")
    if t > W("L05", "tell") - 0.3:
        hd = head_of(MOM); F, R = body_frame(MOM); hand_to(MOM, "L", hd - R * 0.3 + F * 0.15 + Vector((0, 0, 0.15 + 0.05 * math.sin(t * 14))), (0, 0, -0.5))
    look_at(MOM, head_of(YOU), 0.8); set_face(MOM, t, "MOM", [[0, "pleased", 0.9]], lips=False)
def a_safe(t, camp=None):
    p_ = ramp(t, S["L06"], E["L06"]); scammer(t, (f"lt_safe{int(p_ * 25)}", lambda: UI.laptop("safe", p_)))
def a_spoof(t, camp=None):
    p_ = ramp(t, S["L07"], E["L07"]); scammer(t, (f"lt_spoof{int(p_ * 30)}", lambda: UI.laptop("spoof", p_)))
def a_reverse(t, camp=None):
    you_hold(t, screen=("tr_rev", lambda: UI.safe_transfer(0.8, warn=True)), raise_=0.6, face=[[0, "dread", 1.0]])
def a_send(t, camp=None):
    if t < T_SEND: key, mk = "tr_rev", lambda: UI.safe_transfer(0.8, warn=True)
    elif t < T_SEND + 0.35: key, mk = "tr_hit", lambda: UI.safe_transfer(1.0, warn=True)
    else: p_ = ramp(t, T_SEND + 0.35, E["L09"]); key, mk = f"gone{int(p_ * 30)}", (lambda: UI.gone(p_))
    you_hold(t, screen=(key, mk), raise_=0.6, face=[[0, "dread", 1.0]])
def a_stop(t, camp=None):
    you_hold(t, screen=("gone30", lambda: UI.gone(1.0)), face=[[0, "shock", 1.0]], look=camp)
BANK_YOU = Vector((BANK_X + 0.9, 1.6, 0))
def a_bank(t, camp=None):        # L11: You in front of the real bank, phone away
    drive(YOU, "YOUB", BANK_YOU, hdg(Vector((-0.6, 1, 0))), "f_idle_neutral_01", t); bpy.context.view_layer.update(); rest_hands(YOU)
    look_at(YOU, Vector((BANK_X, 2.9, 2.2)), 0.9); set_face(YOU, t, "YOU", [[0, "focused", 0.8]], lips=False)
def a_only(t, camp=None):
    scammer(t, ("lt_safe25", lambda: UI.laptop("safe", 1.0)))
def a_hang(t, camp=None):
    p_ = ramp(t, T_UP - 0.6, T_UP + 0.25); you_hold(t, screen=(f"hang{int(p_ * 20)}", lambda: UI.hangup(p_)), raise_=0.5, face=[[0, "focused", 1.0]])
def card_hold(t, flip):
    drive(YOU, "YOU", YOU_AT, H_YOU, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(YOU); F, R = body_frame(YOU); ch = bone_world(YOU["arm"], "Bip01 Spine2")
    cp = ch + F * 0.36 + R * 0.02 + Vector((0, 0, 0.14)); CARD.location = cp
    n = (F + Vector((0, 0, 0.35))).normalized(); q = n.to_track_quat("Z", "Y"); CARD.rotation_euler = (q @ Quaternion((0, 1, 0), math.pi * flip)).to_euler()
    hand_to(YOU, "R", cp + R * 0.09 - F * 0.025 + Vector((0, 0, -0.035)), (0, 0, -0.5), fingers=-R, across=Vector((0, 0, 1))); rest_hands(YOU, ("L",))
    look_at(YOU, cp, 0.9); set_face(YOU, t, "YOU", [[0, "focused", 1.0]], lips=False)
def a_flip(t, camp=None): card_hold(t, ramp(t, W("L14", "flip") - 0.1, W("L14", "over", True)))
def a_cardback(t, camp=None): card_hold(t, 1.0)
def a_dial(t, camp=None):
    p_ = ramp(t, T_BACK - 0.2, E["L15"]); you_hold(t, screen=(f"dial{int(p_ * 30)}", lambda: UI.dial_card(p_)), raise_=0.5)
def a_truth(t, camp=None):
    p_ = ramp(t, S["L16"], E["L16"]); you_ear(t, (f"real{int(p_ * 20)}", lambda: UI.real_bank(p_)), face=[[0, "focused", 0.6], [W("L16", "truth") - 0.3, "pleased", 1.0]], look=camp)
def a_sent(t, camp=None):
    you_hold(t, screen=("gone30", lambda: UI.gone(1.0)), raise_=0.5, face=[[0, "dread", 1.0]])
def a_callnow(t, camp=None):
    p_ = ramp(t, T_CALL17, E["L17"]); you_ear(t, (f"cn{int(p_ * 20)}", lambda: UI.calling_now(p_)), face=[[0, "dread", 0.9]], look=camp)
def a_report(t, camp=None):
    p_ = ramp(t, S["L18"] + 0.2, E["L18"]); you_hold(t, screen=(f"rep{int(p_ * 30)}", lambda: UI.report(p_)), raise_=0.5)
def a_same_call(t, camp=None): scammer(t, ("lt_spoof30", lambda: UI.laptop("spoof", 1.0)), ear=True)
def a_same_name(t, camp=None): scammer(t, ("lt_spoof30", lambda: UI.laptop("spoof", 1.0)), ear=True)
def a_every(t, camp=None):
    p_ = ramp(t, W("L19", "same", n=2) - 0.1, E["L19"]); scammer(t, (f"lt_log{int(p_ * 25)}", lambda: UI.laptop("log", p_)), ear=True)
NB_AT, NB2_AT = Vector((-0.45, 1.5, 0)), Vector((0.55, 1.85, 0))
def a_neighbors(t, camp=None):
    drive(NB, "NB", NB_AT, hdg(Vector((0.4, -1, 0))), "m_idle_neutral_01", t); bpy.context.view_layer.update(); at_ear(NB, SPH); rest_hands(NB, ("L",))
    show(SPH_TX, "sph_call", lambda: UI.on_call(0.3)); set_face(NB, t, "NB", [[0, "dread", 0.7]], lips=False)
    drive(NB2, "NB2", NB2_AT, hdg(Vector((-0.4, -1, 0))), "f_idle_neutral_01", t); bpy.context.view_layer.update(); at_ear(NB2, NPH, "L"); rest_hands(NB2, ("R",))
    show(NPH_TX, "nph_call", lambda: UI.incoming(0.4)); set_face(NB2, t, "NB2", [[0, "focused", 0.8]], lips=False)
def a_notyou(t, camp=None):
    you_hold(t, screen=("ended", UI.call_ended), face=[[0, "pleased", 1.0]], look=camp)
MOM_AT = Vector((-4.6, 1.9, 0)); H_MOM = hdg(Vector((0.5, -1, 0)))
def a_mom(t, camp=None):
    drive(MOM, "MOM", MOM_AT, H_MOM, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(MOM); F, R = body_frame(MOM); ch = bone_world(MOM["arm"], "Bip01 Spine2")
    hold(MOM, "R", NPH, ch + F * 0.3 + R * 0.08 + Vector((0, 0, 0.06)), hd + Vector((0, 0, 0.02)))
    tl_ = W("L22", "like"); fo = W("L22", "follow"); p_ = 0.1 if t < tl_ - 0.1 else (0.3 if t < fo else min(1.0, 0.62 + (t - fo) * 0.6))
    show(NPH_TX, f"mom{int(p_ * 40)}", lambda: UI.mom_like(p_)); rest_hands(MOM, ("L",))
    look_at(MOM, NPH.location, 0.9); set_face(MOM, t, "MOM", [[0, "pleased", 0.6], [tl_, "pleased", 1.0]], lips=False)
def a_shop(t, camp=None):
    p_ = ramp(t, S["L23"], E["L23"]); scammer(t, (f"lt_shop{int(p_ * 25)}", lambda: UI.laptop("shop", p_)), hat=True, bags=True)
def a_piggy(t, camp=None):
    drive(YOU, "YOU", YOU_AT, H_YOU, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(YOU); F, R = body_frame(YOU); ch = bone_world(YOU["arm"], "Bip01 Spine2")
    pp = ch + F * 0.36 + Vector((0, 0, 0.02)); PIG.location = pp; PIG.rotation_euler = (0, 0, math.atan2(-F.y, -F.x) + math.radians(180) + math.radians(35))
    hand_to(YOU, "L", pp - R * 0.13 + Vector((0, 0, -0.03)), (0, 0, -0.5)); hand_to(YOU, "R", pp + R * 0.13 + Vector((0, 0, -0.03)), (0, 0, -0.5))
    k = ramp(t, T_PIG - 0.1, T_PIG + 0.45)
    COIN.location = pp + Vector((0, 0, lerp(0.35, 0.09, k * k))) if k < 1 else OFFSTAGE; COIN.rotation_euler = (math.radians(90), 0, math.atan2(F.y, F.x))
    look_at(YOU, camp if camp is not None else pp, 0.8); set_face(YOU, t, "YOU", [[0, "pleased", 1.0]], lips=False)
def a_gift(t, camp=None):
    p_ = ramp(t, S["L25"], E["L25"]); you_hold(t, screen=(f"gift{int(p_ * 30)}", lambda: UI.giftcards(p_)), raise_=0.5, face=[[0, "focused", 0.9]])

# ---------------------------------------------------------------- cameras
def cam_of(p, tg, lens, foc): return p, tg, lens, foc
def c_rush(t):      # frames 1-12: a red car tears through the foreground; the camera rushes in on You raising the ringing phone
    hd = head_of(YOU)
    if t < 0.6:                 # beyond the far lane while the car crosses (never inside it), a quick lateral dolly
        k = t / 0.6; return cam_of(Vector((3.4 - 1.0 * k, -4.7, 0.6 + 0.3 * k)), hd + Vector((0, 0, -0.25)), 24, hd)
    u = 1 - (1 - clamp((t - 0.6) / 1.0)) ** 3
    return cam_of(Vector((2.4, -4.7, 0.9)).lerp(Vector((0.75, -0.35, 1.45)), u), hd + Vector((0, 0, -0.25)), lerp(24, 32, u), hd)
def c_phone(t0, t1, d0=0.24, d1=0.19, side=0.07, ph=None):
    def f(t):
        P = ph or DPH; u = ramp(t, t0, t1); n, up, axR = phone_frame(P)
        return cam_of(P.location + n * lerp(d0, d1, u) + axR * side + up * 0.02, P.location + up * 0.06, 30, P.location)
    return f
def c_ots(t0, t1):
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(YOU); F, R = body_frame(YOU)
        return cam_of(hd - F * 0.3 + R * 0.22 + Vector((0, 0, 0.1)) + F * 0.1 * u, DPH.location + Vector((0, 0, 0.12)), lerp(32, 36, u), DPH.location)
    return f
def c_face(t0, t1, d0=0.9, d1=0.7, snap=False, who=None):
    def f(t):
        c = who or YOU; u = ramp(t, t0, t0 + 0.25) if snap else ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd + F * lerp(d0, d1, ease(u)) + R * 0.1 + Vector((0, 0, -0.1)), hd + Vector((0, 0, -0.14)), 32, hd + F * 0.1)
    return f
def c_ear(t0, t1, who=None):      # from her phone side: the screen on the phone at her ear, her face in profile
    def f(t):
        c = who or YOU; u = ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        p = hd + R * lerp(0.75, 0.6, u) + F * 0.45 + Vector((0, 0, -0.08))
        return cam_of(p, hd + R * 0.05 + Vector((0, 0, -0.08)), 30, DPH.location if c is YOU else hd)
    return f
def c_secret(t):    # medium: You on the call, Mom passing behind
    u = ramp(t, S["L05"] - 0.1, S["L06"]); hd = head_of(YOU)
    return cam_of(Vector((1.6, -1.6, 1.45)).lerp(Vector((1.3, -1.25, 1.45)), u), YOU_AT + Vector((0.3, 0.6, 1.3)), 28, hd)
def c_room_ots(t0, t1, d0=0.75, d1=0.55):   # behind the scammer's shoulder: the laptop screen, his hood
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(STM)
        return cam_of(hd + Vector((0.32, -lerp(d0, d1, u), 0.12)), LT_SCR_C + Vector((0, 0, -0.02)), 30, LT_SCR_C)
    return f
def c_laptop(t0, t1, d0=0.48, d1=0.38, side=0.06):    # macro on the laptop screen
    def f(t):
        u = ramp(t, t0, t1); n = Vector((0, -math.cos(math.radians(10)), math.sin(math.radians(10))))
        return cam_of(LT_SCR_C + n * lerp(d0, d1, u) + Vector((side, 0, 0.02)), LT_SCR_C, 30, LT_SCR_C)
    return f
def c_room_wide(t0, t1):
    def f(t):
        u = ramp(t, t0, t1)
        return cam_of(RM + Vector((1.5, -1.9, 1.75)).lerp(Vector((1.2, -1.5, 1.7)), u), STM_AT + Vector((0.1, 0.4, 1.15)), 24, STM_AT + Vector((0, 0, 1.4)))
    return f
def c_bank(t):      # low by the kerb, tilting up from You to the bank sign
    u = ramp(t, S["L11"] - 0.1, S["L12"]); tg = (BANK_YOU + Vector((0, 0, 1.3))).lerp(Vector((BANK_X, 2.9, 2.2)), ease(u))
    return cam_of(Vector((BANK_X + 2.6, -1.6, 0.9)).lerp(Vector((BANK_X + 2.0, -1.2, 1.1)), u), tg, 24, Vector((BANK_X + 0.5, 2.4, 1.6)))
def c_card(t0, t1, d0=0.3, d1=0.23):
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(YOU); F, R = body_frame(YOU); cp = CARD.location
        return cam_of(cp + F * lerp(d0, d1, u) + R * 0.08 + Vector((0, 0, 0.16)), cp + Vector((0, 0, 0.04)), 32, cp)
    return f
def c_cardmacro(t):
    u = ramp(t, S["L15"] - 0.1, T_BACK); F, R = body_frame(YOU); cp = CARD.location
    return cam_of(cp + F * lerp(0.2, 0.15, u) + Vector((0, 0, 0.07)), cp, 34, cp)
def c_neighbors(t):
    u = ramp(t, S["L20"] - 0.1, S["L21"])
    return cam_of(Vector((0.15, -1.15, 1.55)).lerp(Vector((0.05, -0.85, 1.55)), u), Vector((0.05, 1.7, 1.25)), 26, NB_AT + Vector((0, 0, 1.6)))
def c_mom_face(t):
    u = ramp(t, S["L22"] - 0.1, W("L22", "like")); hd = head_of(MOM); F, R = body_frame(MOM)
    return cam_of(hd + F * lerp(1.1, 0.85, u) + R * 0.25 + Vector((0, 0, -0.15)), hd + Vector((0, 0, -0.25)), 30, hd)
def c_piggy(t):
    u = ramp(t, S["L24"] - 0.1, T_END); hd = head_of(YOU); F, R = body_frame(YOU)
    return cam_of(hd + F * lerp(1.0, 0.75, u) + R * 0.15 + Vector((0, 0, -0.3)), PIG.location.lerp(hd, 0.45), 30, PIG.location.lerp(hd, 0.5))

T_RUSH = 1.55; T_RING = W("L01", "money") - 0.05
SHOTS = [("rush", -1, T_RUSH, a_ring, c_rush),
         ("ring", T_RUSH, T_RING, a_ring, c_phone(T_RUSH, T_RING, 0.3, 0.22, 0.08)),
         ("danger", T_RING, S["L02"] - 0.1, a_ring, c_phone(T_RING, S["L02"], 0.3, 0.24, 0.06)),
         ("cid", S["L02"] - 0.1, S["L03"] - 0.1, a_cid, c_phone(S["L02"], S["L03"], 0.26, 0.2, -0.07)),
         ("alert", S["L03"] - 0.1, T_INSIDE - 0.1, a_alert, c_phone(S["L03"], T_INSIDE, 0.25, 0.21, 0.06)),
         ("hacker", T_INSIDE - 0.1, S["L04"] - 0.1, a_hacker, c_room_wide(T_INSIDE, S["L04"])),
         ("transfer", S["L04"] - 0.1, S["L05"] - 0.1, a_transfer, c_phone(S["L04"], S["L05"], 0.26, 0.19, 0.0)),
         ("secret", S["L05"] - 0.1, S["L06"] - 0.1, a_secret, c_secret),
         ("safe", S["L06"] - 0.1, S["L07"] - 0.1, a_safe, c_room_ots(S["L06"], S["L07"])),
         ("spoof", S["L07"] - 0.1, S["L08"] - 0.1, a_spoof, c_laptop(S["L07"], S["L08"])),
         ("reverse", S["L08"] - 0.1, S["L09"] - 0.1, a_reverse, c_phone(S["L08"], S["L09"], 0.36, 0.28, 0.05)),
         ("send", S["L09"] - 0.1, S["L10"] - 0.1, a_send, c_phone(S["L09"], S["L10"], 0.25, 0.2, -0.06)),
         ("stop", S["L10"] - 0.1, S["L11"] - 0.1, a_stop, c_face(S["L10"] - 0.1, S["L11"], 1.3, 0.62, snap=True)),
         ("bank", S["L11"] - 0.1, S["L12"] - 0.1, a_bank, c_bank),
         ("only", S["L12"] - 0.1, S["L13"] - 0.1, a_only, c_room_ots(S["L12"], S["L13"], 0.9, 0.7)),
         ("hang", S["L13"] - 0.1, S["L14"] - 0.1, a_hang, c_phone(S["L13"], S["L14"], 0.25, 0.2, 0.06)),
         ("flip", S["L14"] - 0.1, S["L15"] - 0.1, a_flip, c_card(S["L14"], S["L15"])),
         ("cardback", S["L15"] - 0.1, T_BACK + 0.15, a_cardback, c_cardmacro),
         ("dial", T_BACK + 0.15, S["L16"] - 0.1, a_dial, c_phone(T_BACK, S["L16"], 0.25, 0.2, -0.05)),
         ("truth", S["L16"] - 0.1, S["L17"] - 0.1, a_truth, c_ear(S["L16"], S["L17"])),
         ("sent", S["L17"] - 0.1, T_CALL17 - 0.1, a_sent, c_phone(S["L17"], T_CALL17, 0.25, 0.21, 0.05)),
         ("callnow", T_CALL17 - 0.1, S["L18"] - 0.1, a_callnow, c_ear(T_CALL17, S["L18"])),
         ("report", S["L18"] - 0.1, S["L19"] - 0.1, a_report, c_phone(S["L18"], S["L19"])),
         ("same1", S["L19"] - 0.1, W("L19", "same", n=1) - 0.05, a_same_call, c_room_wide(S["L19"], W("L19", "same", n=1))),
         ("same2", W("L19", "same", n=1) - 0.05, W("L19", "same", n=2) - 0.05, a_same_name, c_laptop(W("L19", "same", n=1), W("L19", "same", n=2), 0.4, 0.34, -0.05)),
         ("same3", W("L19", "same", n=2) - 0.05, S["L20"] - 0.1, a_every, c_room_ots(W("L19", "same", n=2), S["L20"], 0.7, 0.55)),
         ("neighbors", S["L20"] - 0.1, S["L21"] - 0.1, a_neighbors, c_neighbors),
         ("notyou", S["L21"] - 0.1, S["L22"] - 0.1, a_notyou, c_face(S["L21"] - 0.1, S["L22"], 0.8, 0.66)),
         ("mom_face", S["L22"] - 0.1, W("L22", "like") - 0.15, a_mom, c_mom_face),
         ("mom_phone", W("L22", "like") - 0.15, S["L23"] - 0.1, a_mom, c_phone(W("L22", "like"), S["L23"], 0.26, 0.21, ph=NPH)),
         ("shop", S["L23"] - 0.1, S["L24"] - 0.1, a_shop, c_room_wide(S["L23"], S["L24"])),
         ("piggy", S["L24"] - 0.1, S["L25"] - 0.1, a_piggy, c_piggy),
         ("gift", S["L25"] - 0.1, T_END + 1, a_gift, c_phone(S["L25"], T_END, 0.27, 0.2))]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    for c in (YOU, STM, MOM, NB, NB2): place_arm(c, OFFSTAGE, 0)
    for o in (CARD, PIG, COIN, HAT, HOOD, DPH, SPH, NPH, BAGS): o.location = OFFSTAGE
    CAR2.location = Vector((lerp(9.0, -12.0, clamp(t / 0.6)), -2.6, 0)) if t < 0.6 else OFFSTAGE
    act(t, camp); bpy.context.view_layer.update()
    return name

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.01; cam.data.clip_end = 300
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 40; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
CLOSE = ("ring", "cid", "alert", "transfer", "send", "spoof", "hang", "flip", "cardback", "dial", "sent", "report", "same2", "mom_phone", "gift")
def set_cam(t):
    name = shot_at(t)[0]; p, tg, lens, foc = shot_at(t)[4](t)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = 4.0 if name in CLOSE else 2.4
    fill_d.energy = 25 if name in CLOSE else 110
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
for clip in ("m_idle_neutral_01", "f_idle_neutral_01", "f_walk_neutral_01"): bake(clip)
sc.frame_set(1)

def render_frame(f, path):
    t = f / FPS
    set_frame(t); set_cam(t); shot = set_frame(t, cam.location.copy()); set_cam(t)
    sc.render.filepath = os.path.abspath(path)
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = os.path.join(ROOT, "build", "safe_test"); os.makedirs(od, exist_ok=True)
    for name, t0, t1, *_ in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}.png"))
else:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True); f0, f1 = a.frames
    print(f"safe: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END + 1)):
        p = os.path.join(od, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
