"""toll_scene.py: Phoneverse EP1 "The Toll Road Text" (64.9 s). Built on qr_scene4.py (same street, rig, phone, lighting).
Blender 5 / bpy, Cycles CPU. Timed to drafts/phoneverse-toll-text/audio/fit (Puck VO, off camera, no lip sync).
Phone UI only on phone screens (toll_ui.py). Every link, number and agency name is fictional.

Sets: the night street from QR Parking (road along X, a toll gantry over it at x = -7.5) and the scammer's den (a dark room
far off at x = 40). Cast: YOU (Female_Adult_01, pink dress), the SCAMMER (Male_Adult_01, hood, face never shown),
the NEIGHBOR (Male_Adult_03), MOM (Female_Adult_04).

  .venv/bin/python render/toll_scene.py --test --samples 6     # one still per shot -> build/toll_test/
  .venv/bin/python render/toll_scene.py --frames 0 1560         # a range (resumable) -> build/toll/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-toll-text", "audio", "fit")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403
import toll_ui as UI
import qr_ui2 as UI2
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/toll"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--testout", default="build/toll_test")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json")))
T_END = round(TLR[-1]["end"] + 0.4, 2)
def W(line, word, end=False, n=0):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    h = [x for x in WORDS if x["line"] == line and k(x) == word]
    if len(h) <= n: raise SystemExit(f"word {word!r} not in {line}")
    return h[n]["end"] if end else h[n]["start"]
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)
EXPR.update({"dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
             "pleased": {"mouthSmileLeft": 0.4, "mouthSmileRight": 0.4, "browInnerUp": 0.1}})
AU_ADD.update({"dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
               "pleased": {"AU_12_LipCornerPuller": 0.5}})

# ---------------------------------------------------------------- helpers (as qr_scene4.py)
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
def paper_mat(name, im_path, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(im_path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    return m
def emit_img_mat(name, im_path, strength=1.3):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.load(im_path, check_existing=True); nt.links.new(tx.outputs["Color"], em.inputs["Color"])
    em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0]); return m
def cached(key, make):
    p = os.path.join(UIC, "toll_" + key + ".png")
    if not os.path.exists(p): make().save(p)
    return p
SCREEN_KEY = {}
def show(tx, key, make):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "toll_" + key + ".png")
    if not os.path.exists(p): make().resize((540, 960)).save(p)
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
def head_of(c): return bone_world(c["arm"], "Bip01 Head")
OFFSTAGE = Vector((0, 0, -200))

# ---------------------------------------------------------------- the street (QR Parking set, no pay station)
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.22, 0.2, 0.42, 1); bg.inputs[1].default_value = 1.4
box("pave", (40, 3.0, 0.12), (0, 1.5, 0.06), noise_mat("pavem", (0.2, 0.2, 0.22), (0.27, 0.27, 0.29), 14))
box("kerb", (40, 0.15, 0.14), (0, 0.0, 0.07), mat("kerbm", (0.45, 0.45, 0.46), 0.7))
box("road", (40, 10, 0.05), (0, -5.0, 0.0), mat("roadm", (0.04, 0.04, 0.05), 0.18))
box("line", (40, 0.12, 0.052), (0, -3.4, 0.0), mat("linem", (0.8, 0.75, 0.5), 0.5))
box("wall", (40, 0.3, 4.0), (0, 3.15, 2.0), brick_mat("brick", (0.42, 0.19, 0.14), (0.35, 0.16, 0.12), (0.55, 0.52, 0.48), 6.0))
box("shop1", (2.6, 0.06, 1.6), (-2.2, 2.98, 1.4), emit_mat("shop1m", (1.0, 0.62, 0.32), 2.0))
box("shop2", (2.2, 0.06, 1.5), (3.6, 2.98, 1.35), emit_mat("shop2m", (0.55, 0.75, 1.0), 1.4))
box("shop3", (2.4, 0.06, 1.5), (-6.4, 2.98, 1.35), emit_mat("shop3m", (0.9, 0.85, 0.6), 1.6))
box("awning", (2.8, 0.7, 0.08), (-2.2, 2.7, 2.35), mat("awnm", (0.45, 0.06, 0.08), 0.7), rot=(math.radians(-12), 0, 0))
box("bin", (0.45, 0.45, 0.9), (2.4, 2.6, 0.57), mat("binm", (0.06, 0.12, 0.08), 0.5))
box("bollard", (0.12, 0.12, 0.9), (-3.4, 0.3, 0.57), mat("bolm", (0.1, 0.1, 0.1), 0.4))
postm = mat("postm", (0.15, 0.17, 0.16), 0.5, 0.6)
for nm, LA, en in (("sl1", Vector((1.6, 0.35, 0)), 2200), ("sl2", Vector((-6.5, 0.35, 0)), 1400), ("sl3", Vector((7.5, 0.35, 0)), 900)):
    tube(nm + "post", LA, LA + Vector((0, 0, 4.6)), 0.06, postm)
    box(nm + "head", (0.3, 0.45, 0.09), LA + Vector((-0.2, -0.7, 4.5)), emit_mat(nm + "hm", (1.0, 0.8, 0.5), 18))
    lamp(nm, "SPOT", LA + Vector((-0.2, -0.7, 4.4)), en, (1.0, 0.74, 0.45), 0.25, LA + Vector((-0.8, -0.4, 0)))
    bpy.data.lights[nm].spot_size = math.radians(95); bpy.data.lights[nm].spot_blend = 0.6
lamp("moon", "AREA", (0, -7, 6), 500, (0.6, 0.65, 1.0), 10.0, (0, 1, 1))
_sun = lamp("dusk_sun", "SUN", (0, 0, 10), 1.6, (1.0, 0.62, 0.5), aim=(-3, 6, 0)); _sun.data.angle = math.radians(8)
lamp("shopglow", "AREA", (-2.2, 2.6, 1.4), 60, (1.0, 0.62, 0.32), 2.4, (-2.2, 0, 1.0))

# the toll gantry over the road (always there: this is a toll road)
GX = -7.5; _gpm = mat("gantrym", (0.35, 0.37, 0.4), 0.4, 0.6)
for y_ in (-7.2, -0.35): tube(f"gpost{y_}", (GX, y_, 0), (GX, y_, 5.8), 0.12, _gpm)
box("gbeam", (0.3, 7.2, 0.5), (GX, -3.8, 5.6), _gpm)
for sgn in (1, -1):
    _ts = plane(f"tollsign{sgn}", 3.4, 0.97, emit_img_mat(f"tollsignm{sgn}", cached("gantry", UI.gantry_sign), 1.3), None, (GX + 0.17 * sgn, -3.8, 5.0))
    _ts.rotation_euler = (math.radians(90), 0, math.radians(90 * sgn))
for i in range(3): box(f"gcam{i}", (0.2, 0.15, 0.15), (GX + 0.2, -5.6 + i * 1.8, 5.25), mat("camm", (0.1, 0.1, 0.12), 0.4))
lamp("gantrylight", "AREA", (GX + 1.5, -3.8, 4.6), 300, (0.8, 0.9, 1.0), 3.0, (GX, -3.8, 0))

def car(name, c_, loc, hl=0.5):
    o = empty(name, loc); bm = mat(name + "_paint", c_, 0.2, 0.5); gm = mat(name + "_glass", (0.01, 0.012, 0.015), 0.05, 0.3); tm = mat(name + "_tyre", (0.03, 0.03, 0.03), 0.8)
    box(name + "_body", (4.2, 1.8, 0.7), (0, 0, 0.6), bm, bevel=0.12, parent=o)
    box(name + "_cab", (1.9, 1.56, 0.55), (-0.35, 0, 1.22), gm, parent=o); box(name + "_roof", (1.95, 1.6, 0.06), (-0.4, 0, 1.5), bm, bevel=0.02, parent=o)
    th = math.atan2(0.55, 0.5); box(name + "_ws", (0.743, 1.55, 0.012), (0.85, 0, 1.225), gm, rot=(0, th, 0), parent=o)
    for sx in (1.35, -1.35):
        for sy in (0.86, -0.86): cyl(name + "_wh", 0.33, 0.22, (sx, sy, 0.33), tm, rot=(math.radians(90), 0, 0), parent=o)
    for sy in (0.6, -0.6):
        box(name + "_hl", (0.05, 0.3, 0.1), (2.1, sy, 0.75), emit_mat(name + "_hlm", (1.0, 0.95, 0.85), hl), parent=o)
        box(name + "_tl", (0.05, 0.3, 0.1), (-2.1, sy, 0.8), emit_mat(name + "_tlm", (1.0, 0.05, 0.03), 6), parent=o)
    return o
CAR_AT = Vector((-1.6, -1.15, 0)); CAR = car("car", (0.02, 0.04, 0.035), CAR_AT)
CAR2 = car("car2", (0.55, 0.55, 0.58), Vector((0, -2.6, 0)), 30)        # the car that tears through frames 1-12
CAR2.rotation_euler = (0, 0, math.radians(180))                         # driving toward -x, under the gantry

# ---------------------------------------------------------------- the scammer's den (far off at x = 40)
DEN = Vector((40, 0, 0))
_dw = mat("denwall", (0.07, 0.07, 0.09), 0.9); _df = mat("denfloor", (0.05, 0.045, 0.04), 0.8)
box("den_floor", (5, 5, 0.1), DEN + Vector((0, 0, -0.05)), _df); box("den_ceil", (5, 5, 0.1), DEN + Vector((0, 0, 2.85)), _dw)
box("den_back", (5, 0.1, 2.9), DEN + Vector((0, 1.6, 1.4)), _dw); box("den_front", (5, 0.1, 2.9), DEN + Vector((0, -2.5, 1.4)), _dw)
box("den_l", (0.1, 5, 2.9), DEN + Vector((-2.5, 0, 1.4)), _dw); box("den_r", (0.1, 5, 2.9), DEN + Vector((2.5, 0, 1.4)), _dw)
box("desk", (1.7, 0.75, 0.05), DEN + Vector((0, 0.8, 0.75)), mat("deskm", (0.18, 0.11, 0.06), 0.6))
for dx in (-0.8, 0.8): box(f"deskleg{dx}", (0.05, 0.7, 0.75), DEN + Vector((dx, 0.8, 0.375)), mat("deskl", (0.1, 0.1, 0.1), 0.5))
box("laptop_base", (0.36, 0.25, 0.015), DEN + Vector((0.45, 0.85, 0.78)), mat("lapm", (0.2, 0.2, 0.22), 0.3, 0.6))
box("laptop_scr", (0.36, 0.012, 0.23), DEN + Vector((0.45, 0.98, 0.9)), emit_mat("lapscr", (0.35, 0.55, 1.0), 3.0), rot=(math.radians(-12), 0, 0))
_pg = [emit_mat(f"dphg{i}", c_, 2.5) for i, c_ in enumerate(((0.3, 0.9, 0.5), (0.4, 0.6, 1.0), (0.9, 0.85, 0.4)))]
for i in range(9):          # a row of burner phones on the desk, screens lit
    box(f"burner{i}", (0.07, 0.14, 0.008), DEN + Vector((-0.7 + i * 0.12, 0.62 + (i % 2) * 0.12, 0.78)), _pg[i % 3])
box("den_board", (1.6, 0.03, 0.9), DEN + Vector((-0.6, 1.53, 1.6)), mat("boardm", (0.15, 0.13, 0.1), 0.9))
for i in range(14): box(f"note{i}", (0.16, 0.01, 0.12), DEN + Vector((-1.25 + (i % 7) * 0.2, 1.5, 1.85 - (i // 7) * 0.3)), mat(f"notem{i}", (0.9, 0.85, 0.3) if i % 3 else (0.95, 0.5, 0.5), 0.9))
lamp("den_lamp", "POINT", DEN + Vector((0.7, 0.7, 1.35)), 90, (1.0, 0.6, 0.3), 0.15)
lamp("den_fill", "AREA", DEN + Vector((0.0, -0.8, 2.6)), 220, (0.55, 0.6, 1.0), 2.5, DEN + Vector((0, 0.6, 0.8)))
lamp("den_glow", "AREA", DEN + Vector((0.45, 0.7, 1.0)), 40, (0.4, 0.6, 1.0), 0.4, DEN + Vector((0.45, -0.5, 1.3)))

# ---------------------------------------------------------------- cast and props
DRV = load_char("Female_Adult_01", True, "tex")     # YOU
STM = load_char("Male_Adult_01", False, "tex")      # the scammer, hood up, face never shown
NB = load_char("Male_Adult_03", True, "tex")        # the neighbor
MOM = load_char("Female_Adult_04", True, "tex")     # You's mom
HOOD = empty("hood"); sphere("hood_cap", 0.125, (0, 0.0, 0.02), mat("hoodm", (0.025, 0.025, 0.03), 0.9), seg=20, parent=HOOD); HOOD.children[0].scale = (1.0, 1.05, 0.85)
YPH, YPH_TX = make_phone("yphone", (0.12, 0.12, 0.14))       # You's phone: the same one all video
SPH, SPH_TX = make_phone("sphone", (0.02, 0.02, 0.02))       # the scammer's
NPH, NPH_TX = make_phone("nphone", (0.1, 0.25, 0.45))        # the neighbor's
MPH, MPH_TX = make_phone("mphone", (0.75, 0.35, 0.5))        # Mom's
PHONES = (YPH, SPH, NPH, MPH)
CARD = empty("bankcard")
box("card_body", (0.0856, 0.054, 0.0025), (0, 0, 0), mat("cardm", (0.05, 0.2, 0.62), 0.35), bevel=0.003, parent=CARD)
box("card_chip", (0.012, 0.01, 0.001), (-0.025, 0.004, 0.0015), mat("chipm", (0.85, 0.68, 0.25), 0.3, 0.8), parent=CARD)
box("card_strip", (0.06, 0.004, 0.001), (0.0, -0.016, 0.0015), mat("cardnum", (0.85, 0.88, 0.95), 0.5), parent=CARD)
LIC = empty("license")
plane("lic_face", 0.0856, 0.054, emit_img_mat("licm", cached("license", UI.license_card), 0.9), LIC, (0, 0, 0.0013))
box("lic_body", (0.0856, 0.054, 0.002), (0, 0, 0), mat("licb", (0.85, 0.88, 0.92), 0.5), parent=LIC)
PKG = empty("package")                                       # line 24: the "missed package"
box("pkg_box", (0.42, 0.32, 0.28), (0, 0, 0.14), mat("pkgm", (0.55, 0.37, 0.18), 0.8), parent=PKG)
box("pkg_tape", (0.43, 0.06, 0.285), (0, 0, 0.14), mat("tapem", (0.75, 0.62, 0.4), 0.4), parent=PKG)
box("pkg_label", (0.14, 0.004, 0.09), (0.08, -0.162, 0.16), mat("labm", (0.95, 0.95, 0.92), 0.6), parent=PKG)

Y_AT = Vector((-0.3, 0.28, 0)); H_Y = hdg(Vector((1, 0.35, 0)))      # You by her car, facing down the street (+x)
NB_AT = Vector((-3.6, 0.7, 0)); H_NB = hdg(Vector((1, -0.25, 0)))     # the neighbor, the gantry behind him from the camera
MOM_AT = Vector((2.6, 1.1, 0)); H_MOM = hdg(Vector((-0.4, -1, 0)))
STM_AT = DEN + Vector((0, 0.05, 0)); H_STM = hdg(Vector((0, 1, 0)))

def holder(c, key, pos, h_, ph, tx, screen, raise_=0.0, clip=None, t=0.0, face=None, look=None, who="DRV"):
    """a person standing, phone in the right hand at chest height (raise_ 1: up at eye level); screen = (key, maker)"""
    clip = clip or ("m_idle_neutral_01" if c in (STM, NB) else "f_idle_neutral_01")
    drive(c, key, pos, h_, clip, t); bpy.context.view_layer.update()
    hd = head_of(c); F, R = body_frame(c); ch = bone_world(c["arm"], "Bip01 Spine2")
    low = ch + F * 0.32 + R * 0.08 + Vector((0, 0, 0.02)); hi = hd + F * 0.36 + R * 0.06 + Vector((0, 0, -0.12))
    hold(c, "R", ph, low.lerp(hi, raise_), hd + Vector((0, 0, 0.02)))
    hand_to(c, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    if screen: show(tx, screen[0], screen[1])
    look_at(c, look if look is not None else ph.location, 0.9)
    if c is not STM: set_face(c, t, who, face or [[0, "focused", 0.8]], lips=False)
    return hd, F, R, ch
def in_left(c, ph, prop, off=0.0):
    """a card held in the left hand beside the phone, face toward the phone's viewer"""
    n_, up_, axR_ = phone_frame(ph); cp = ph.location - axR_ * 0.085 - up_ * (0.03 + off) + n_ * 0.015
    prop.location = cp; prop.rotation_euler = ph.rotation_euler.copy(); hand_to(c, "L", cp - axR_ * 0.035 - n_ * 0.02, (0, 0, -0.5))
def you(t, screen, raise_=0.0, face=None, look=None, clip=None):
    return holder(DRV, "DRV", Y_AT, H_Y, YPH, YPH_TX, screen, raise_, clip, t, face, look, "DRV")
def ks(name, maker, p, n=30): return (f"{name}{int(p * n)}", lambda: maker(p))

# ---------------------------------------------------------------- per-line actions
T_BUZZ = 0.35
def a_buzz(t, camp=None):        # L01: the text arrives, she lifts the phone
    p_ = ramp(t, T_BUZZ, W("L01", "twelve") + 0.45); you(t, ks("amt", lambda q: UI.sms(q, "amount"), p_), raise_=ramp(t, 0.0, 1.0),
                                                        face=[[0, "focused", 0.7], [W("L01", "twelve"), "shock", 0.8]])
def a_fee(t, camp=None):
    p_ = ramp(t, S["L02"], E["L02"] - 0.1); you(t, ks("fee", lambda q: UI.sms(q, "fee"), p_), raise_=1.0, face=[[0, "shock", 0.8]])
def a_tap(t, camp=None):
    p_ = ramp(t, S["L03"], W("L03", "looks") - 0.1); you(t, ks("tap", lambda q: UI.sms(q, "tap"), p_), raise_=1.0)
def a_site(t, camp=None):
    p_ = ramp(t, W("L03", "looks") - 0.1, E["L03"]); you(t, ks("site", UI.fake_site, p_), raise_=1.0, face=[[0, "pleased", 0.5]])
def a_card(t, camp=None):
    p_ = ramp(t, S["L04"], E["L04"]); you(t, ks("card", UI.card_form, p_), raise_=0.6); in_left(DRV, YPH, CARD)
def a_lic(t, camp=None):
    p_ = ramp(t, S["L05"], E["L05"]); you(t, ks("lic", UI.license_form, p_), raise_=0.6); in_left(DRV, YPH, LIC)
def scammer(t, screen, props=False):
    holder(STM, "STM", STM_AT, H_STM, SPH, SPH_TX, screen, 0.15, t=t, look=SPH.location)
    if props:
        in_left(STM, SPH, CARD); n_, up_, axR_ = phone_frame(SPH)
        LIC.location = SPH.location - axR_ * 0.085 + up_ * 0.035 + n_ * 0.016; LIC.rotation_euler = SPH.rotation_euler.copy()
    bpy.context.view_layer.update(); wear_head(HOOD, STM, 0.08)
def a_den(t, camp=None): scammer(t, ks("got", UI.scam_got, 0.0))
def a_got(t, camp=None): scammer(t, ks("got", UI.scam_got, ramp(t, S["L07"], E["L07"] - 0.2)), props=True)
def a_sent(t, camp=None): scammer(t, ks("sent", UI.scam_sent, ramp(t, S["L09"], E["L09"])))
def a_crowd(t, camp=None):       # L08: You, the neighbor and Mom, all reading the same toll text
    for c, key, pos, h_, ph, tx, who in ((DRV, "DRV", Y_AT, hdg(Vector((0.2, -1, 0))), YPH, YPH_TX, "DRV"),
                                         (NB, "NB", Y_AT + Vector((-1.25, 0.55, 0)), hdg(Vector((0.4, -1, 0))), NPH, NPH_TX, "NB"),
                                         (MOM, "MOM", Y_AT + Vector((1.2, 0.5, 0)), hdg(Vector((-0.3, -1, 0))), MPH, MPH_TX, "MOM")):
        holder(c, key, pos, h_, ph, tx, ("amt30", lambda: UI.sms(1.0, "amount")), 0.3, t=t, face=[[0, "dread", 0.7]], who=who)
def a_stop(t, camp=None): you(t, ks("tap", lambda q: UI.sms(q, "tap"), 0.5), raise_=0.8, face=[[0, "shock", 1.0]], look=camp)
def a_dont(t, camp=None):
    p_ = ramp(t, W("L10", "don't") - 0.1, E["L10"]); you(t, ks("stop", lambda q: UI.sms(q, "stop"), p_), raise_=1.0)
def a_fake(t, camp=None):
    p_ = ramp(t, S["L11"], E["L11"] - 0.3); you(t, ks("fake", lambda q: UI.sms(q, "fake"), p_), raise_=1.0, face=[[0, "focused", 1.0]])
def a_real(t, camp=None): you(t, ks("real", UI.real_toll, ramp(t, S["L12"], E["L12"]) * 0.65), raise_=1.0)
def a_call(t, camp=None): you(t, ks("tcall", UI.toll_call, ramp(t, S["L13"], E["L13"])), raise_=1.0)
def a_zero(t, camp=None): you(t, ks("real", UI.real_toll, 0.65 + 0.35 * ramp(t, S["L14"], W("L14", "then"))), raise_=1.0, face=[[0, "pleased", 1.0]])
def a_nofee(t, camp=None): you(t, ("real30", lambda: UI.real_toll(1.0)), raise_=0.4, face=[[0, "pleased", 1.0]], look=camp)
def a_junk(t, camp=None):
    p_ = ramp(t, S["L15"], W("L15", "forward") - 0.1); you(t, ks("junk", lambda q: UI.sms(q, "junk"), p_), raise_=1.0)
def a_fwd(t, camp=None):
    p_ = ramp(t, W("L15", "forward") - 0.1, E["L15"]); you(t, ks("fwd", lambda q: UI.sms(q, "fwd"), p_), raise_=1.0)
def a_del(t, camp=None):
    p_ = ramp(t, S["L16"] - 0.05, E["L16"] + 0.1); you(t, ks("del", lambda q: UI.sms(q, "delete"), p_), raise_=1.0)
def a_bank(t, camp=None):
    p_ = ramp(t, S["L17"], E["L17"]); you(t, ks("bcall", UI.bank_call, p_), raise_=0.6, face=[[0, "dread", 0.7]]); in_left(DRV, YPH, CARD)
def a_disp(t, camp=None): you(t, ks("disp", UI.dispute, ramp(t, S["L18"], E["L18"])), raise_=1.0)
def a_ic3(t, camp=None): you(t, ks("ic3", UI.ic3_form, ramp(t, S["L19"], E["L19"])), raise_=1.0)
def a_nb(t, camp=None):
    p_ = ramp(t, S["L20"], E["L20"] - 0.3)
    holder(NB, "NB", NB_AT, H_NB, NPH, NPH_TX, ks("nbpaid", UI.paid_fake, p_), 0.5, t=t, face=[[0, "pleased", 0.8]], who="NB")
def a_didnt(t, camp=None): you(t, ("real30", lambda: UI.real_toll(1.0)), raise_=0.4, face=[[0, "pleased", 1.0]], look=camp)
def a_share(t, camp=None):
    p_ = ramp(t, S["L22"] + 0.2, W("L22", "tell")); you(t, ks("share", UI2.share_mom, p_), raise_=1.0, face=[[0, "pleased", 0.7]])
def a_mom(t, camp=None):
    tl_ = W("L22", "like"); fo = W("L22", "follow"); p_ = 0.1 if t < tl_ - 0.1 else (0.3 if t < fo else min(1.0, 0.62 + (t - fo) * 0.6))
    holder(MOM, "MOM", MOM_AT, H_MOM, MPH, MPH_TX, (f"mom{int(p_ * 40)}", lambda: UI.mom_like(p_)), 0.4, t=t,
           face=[[0, "pleased", 0.6], [tl_, "pleased", 1.0]], who="MOM")
def a_mompaid(t, camp=None):
    p_ = ramp(t, S["L23"], W("L23", "state")); holder(MOM, "MOM", MOM_AT, H_MOM, MPH, MPH_TX, ks("mpaid", UI.mom_paid, p_), 0.6, t=t, who="MOM")
def a_momfp(t, camp=None):       # Mom's facepalm on "never been to"
    t0 = W("L23", "never")
    holder(MOM, "MOM", MOM_AT, H_MOM, MPH, MPH_TX, ("mpaid30", lambda: UI.mom_paid(1.0)), 0.0, t=t, face=[[0, "pleased", 0.3], [t0, "dread", 1.0]], look=camp, who="MOM")
    hd = head_of(MOM); F, R = body_frame(MOM); ch = bone_world(MOM["arm"], "Bip01 Spine2"); k = ramp(t, t0 - 0.15, t0 + 0.2)
    hand_to(MOM, "L", (ch - R * 0.2 + Vector((0, 0, -0.4))).lerp(hd + F * 0.12 + Vector((0, 0, 0.06)), k), (0, 0, -0.5) if k < 0.5 else (0, 0, 0.6),
            fingers=(R if k > 0.5 else None), across=Vector((0, 0, 1)))
PKG_AT = Y_AT + Vector((0.55, -0.15, 0.12))
def a_next(t, camp=None):
    p_ = ramp(t, S["L24"], W("L24", "package") + 0.3); you(t, ks("pkg", UI.package_text, p_), raise_=0.5, face=[[0, "focused", 0.9]])
    PKG.location = PKG_AT; PKG.rotation_euler = (0, 0, math.radians(20))

# ---------------------------------------------------------------- cameras
def cam_of(p, tg, lens, foc): return p, tg, lens, foc
def c_rush(t):      # frames 1-12: the car tears under the gantry; the camera rushes in on You lifting her phone
    u = 1 - (1 - clamp(t / 1.35)) ** 3; hd = head_of(DRV); F, R = body_frame(DRV)
    p = (Y_AT + Vector((3.6, -1.6, 0.4))).lerp(hd + F * 0.95 + R * 0.35 + Vector((0, 0, -0.1)), u)
    return cam_of(p, hd.lerp(YPH.location, 0.45), lerp(22, 30, u), hd)
def c_phone(t0, t1, d0=0.24, d1=0.19, side=0.07, ph=None):
    def f(t):
        P = ph or YPH; u = ramp(t, t0, t1); n, up, axR = phone_frame(P)
        return cam_of(P.location + n * lerp(d0, d1, u) + axR * side * lerp(1.0, 0.7, u) + up * 0.02, P.location + up * 0.06, 30, P.location)
    return f
def c_hands(t0, t1, ph=None):      # phone + the card in the other hand
    def f(t):
        P = ph or YPH; u = ramp(t, t0, t1); n, up, axR = phone_frame(P); c_ = P.location - axR * 0.04
        return cam_of(c_ + n * lerp(0.27, 0.23, u) - axR * 0.1 + up * 0.04, c_ + up * 0.03, 28, c_)
    return f
def c_face(t0, t1, d0=0.9, d1=0.7, snap=False, who=None):
    def f(t):
        c = who or DRV; u = ramp(t, t0, t0 + 0.25) if snap else ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd + F * lerp(d0, d1, ease(u)) + R * 0.1 + Vector((0, 0, -0.1)), hd + Vector((0, 0, -0.14)), 32, hd + F * 0.1)
    return f
def c_ots(t0, t1, who=None, ph=None):
    def f(t):
        c = who or DRV; P = ph or YPH; u = ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd - F * 0.3 + R * 0.22 + Vector((0, 0, 0.1)) + F * 0.1 * u, P.location + Vector((0, 0, 0.12)), lerp(32, 36, u), P.location)
    return f
def c_den(t):       # behind the scammer's shoulder: the hood, the desk of burner phones, the laptop glow
    u = ramp(t, S["L06"] - 0.1, S["L07"]); hd = head_of(STM)
    return cam_of((DEN + Vector((1.15, -1.5, 1.75))).lerp(DEN + Vector((0.95, -1.2, 1.7)), u),
                  DEN + Vector((0.0, 0.7, 1.15)), 24, hd)
def c_crowd(t):     # from the road: the three of them on their phones, a slow push
    u = ramp(t, S["L08"] - 0.1, S["L09"]); ctr = Y_AT + Vector((0.1, 0.45, 1.2))
    return cam_of((ctr + Vector((1.5, -3.0, 0.75))).lerp(ctr + Vector((1.3, -2.7, 0.65)), u),
                  ctr + Vector((0, 0, -0.1)), 22, ctr)
def c_nb(t):        # the neighbor, his phone; the gantry and the toll road behind him
    u = ramp(t, S["L20"] - 0.1, W("L20", "never")); hd = head_of(NB); F, R = body_frame(NB)
    return cam_of(hd + F * lerp(1.5, 1.2, u) + R * 0.45 + Vector((0, 0, -0.05)), hd + Vector((0, 0, -0.25)) - R * 0.15, 26, hd)
def c_next(t):      # pull back: You, the phone, the package at her feet
    u = ramp(t, W("L24", "package") - 0.1, T_END); hd = head_of(DRV); F, R = body_frame(DRV)
    return cam_of(hd + F * lerp(2.1, 2.6, u) - R * 0.35 + Vector((0, 0, -0.45)), hd.lerp(PKG_AT, 0.33) + Vector((0, 0, 0.1)), 28, hd.lerp(PKG_AT, 0.35))   # QC2/3: head cropped, then under the chip

# ---------------------------------------------------------------- shots: (id, t0, t1, action, camera)
def B(line, word=None, d=0.1): return (W(line, word) if word else S[line]) - d
SHOTS = [
    ("rush", -1, 1.35, a_buzz, c_rush),
    ("amount", 1.35, B("L02"), a_buzz, c_phone(1.35, S["L02"], 0.26, 0.2)),
    ("fee", B("L02"), B("L03"), a_fee, c_phone(S["L02"], S["L03"], 0.24, 0.19, -0.07)),
    ("tap", B("L03"), B("L03", "looks"), a_tap, c_phone(S["L03"], W("L03", "looks"), 0.26, 0.2, -0.08)),
    ("site", B("L03", "looks"), B("L04"), a_site, c_phone(W("L03", "looks"), S["L04"])),
    ("card", B("L04"), B("L05"), a_card, c_hands(S["L04"], S["L05"])),
    ("lic", B("L05"), B("L06"), a_lic, c_hands(S["L05"], S["L06"])),
    ("den", B("L06"), B("L07"), a_den, c_den),
    ("got", B("L07"), B("L08"), a_got, c_hands(S["L07"], S["L08"], SPH)),
    ("crowd", B("L08"), B("L09"), a_crowd, c_crowd),
    ("sent", B("L09"), B("L10"), a_sent, c_phone(S["L09"], S["L10"], 0.26, 0.2, 0.07, SPH)),
    ("stop", B("L10"), B("L10", "don't"), a_stop, c_face(S["L10"] - 0.1, W("L10", "don't"), 1.3, 0.62, snap=True)),
    ("dont", B("L10", "don't"), B("L11"), a_dont, c_phone(W("L10", "don't"), S["L11"], 0.24, 0.19, -0.06)),
    ("fake", B("L11"), B("L12"), a_fake, c_phone(S["L11"], S["L12"], 0.25, 0.2)),
    ("real", B("L12"), B("L13"), a_real, c_phone(S["L12"], S["L13"], 0.27, 0.21, 0.09)),
    ("tcall", B("L13"), B("L14"), a_call, c_phone(S["L13"], S["L14"], 0.25, 0.2, -0.07)),
    ("zero", B("L14"), B("L14", "then"), a_zero, c_phone(S["L14"], W("L14", "then"))),
    ("nofee", B("L14", "then"), B("L15"), a_nofee, c_face(W("L14", "then"), S["L15"], 0.95, 0.75)),
    ("junk", B("L15"), B("L15", "forward"), a_junk, c_phone(S["L15"], W("L15", "forward"), 0.25, 0.2, -0.06)),
    ("fwd", B("L15", "forward"), B("L16"), a_fwd, c_phone(W("L15", "forward"), S["L16"], 0.22, 0.2, 0.06)),
    ("del", B("L16"), B("L17"), a_del, c_phone(S["L16"], S["L17"], 0.24, 0.2, -0.05)),
    ("bank", B("L17"), B("L18"), a_bank, c_hands(S["L17"], S["L18"])),
    ("disp", B("L18"), B("L19"), a_disp, c_phone(S["L18"], S["L19"], 0.25, 0.2, -0.07)),
    ("ic3", B("L19"), B("L20"), a_ic3, c_phone(S["L19"], S["L20"])),
    ("nb", B("L20"), B("L20", "never"), a_nb, c_nb),
    ("nbpaid", B("L20", "never"), B("L21"), a_nb, c_phone(W("L20", "never"), S["L21"], 0.25, 0.2, 0.07, NPH)),
    ("didnt", B("L21"), B("L22"), a_didnt, c_face(S["L21"] - 0.1, S["L22"], 1.1, 0.7, snap=True)),
    ("share", B("L22"), B("L22", "tell"), a_share, c_phone(S["L22"], W("L22", "tell"), 0.27, 0.21, 0.08)),
    ("momface", B("L22", "tell"), B("L22", "like", 0.15), a_mom, c_face(W("L22", "tell"), W("L22", "like"), 1.1, 0.85, who=MOM)),
    ("momlike", B("L22", "like", 0.15), B("L23"), a_mom, c_phone(W("L22", "like"), S["L23"], 0.26, 0.21, 0.07, MPH)),
    ("mompaid", B("L23"), B("L23", "never"), a_mompaid, c_phone(S["L23"], W("L23", "never"), 0.25, 0.2, -0.07, MPH)),
    ("momfp", B("L23", "never"), B("L24"), a_momfp, c_face(W("L23", "never") - 0.1, S["L24"], 0.95, 0.8, who=MOM)),
    ("next", B("L24"), B("L24", "package"), a_next, c_phone(S["L24"], W("L24", "package"))),
    ("nextwide", B("L24", "package"), T_END + 1, a_next, c_next)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    for c in (DRV, STM, NB, MOM): place_arm(c, OFFSTAGE, 0)
    for o in PHONES + (CARD, LIC, PKG, HOOD): o.location = OFFSTAGE
    CAR2.location = Vector((lerp(10.0, -14.0, clamp(t / 0.9)), -2.6, 0)) if t < 0.9 else OFFSTAGE
    act(t, camp); bpy.context.view_layer.update()
    return name

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.01; cam.data.clip_end = 300
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 40; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
CLOSE = ("amount", "fee", "site", "card", "lic", "got", "sent", "dont", "fake", "tcall", "zero", "junk", "fwd", "bank", "disp", "ic3", "nbpaid", "momlike", "mompaid", "next")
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
for clip in ("m_idle_neutral_01", "f_idle_neutral_01"): bake(clip)
sc.frame_set(1)

def render_frame(f, path):
    t = f / FPS
    set_frame(t); set_cam(t); shot = set_frame(t, cam.location.copy()); set_cam(t)
    sc.render.filepath = os.path.abspath(path)
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = os.path.join(ROOT, a.testout); os.makedirs(od, exist_ok=True)
    for name, t0, t1, *_ in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}.png"))
else:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True); f0, f1 = a.frames
    print(f"toll: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END + 1)):
        p = os.path.join(od, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
