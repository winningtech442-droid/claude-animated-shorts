"""qr_scene4.py: Phoneverse standalone "The QR Parking Trap", the FULL video (lines 1-25; shots 1-8 are the approved v3 test, lines 1-6 of the script with the user's 20 Dec edit; tight pauses).
Brighter dusk grade, a prop for each spoken noun (the $12 tag, the ticket, the scammer's card list). Chips and captions: compose_qr2.py.
Blender 5 / bpy, Cycles CPU, the series rig (rig.py). Timed to drafts/phoneverse-qr-parking/audio/out (Puck VO, narrator off
camera, so no lip sync). The QR and the payment UI exist only on the phone screen and on the printed sign (qr_ui.py).

Set: one night street. Road along X (y<0), kerb at y=0, pavement to a brick wall at y=3. A pay station by the kerb with
the city's sign; a sticker over it. The driver's car parked at the kerb. One streetlight.
Cast: YOU, the page's main character (Female_Adult_01, the lady in the pink dress), as the driver; and the STICKER MAN (Male_Adult_01, hood up, face unseen).

  .venv/bin/python render/qr_scene.py --test            # one still per shot -> build/qr_test/
  .venv/bin/python render/qr_scene.py --frames 0 430    # a range (resumable) -> build/qr/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-qr-parking", "audio", "v3")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403
import qr_ui as UI
import qr_ui2 as UI2
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/qr4"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json")))
_FIT = os.path.join(EP, "..", "v4", "fit", "words.json")
if os.path.exists(_FIT):   # v4 (emotional take): same line slots; word times from L18 on follow the new voice
    WORDS = [w for w in WORDS if w["line"] < "L21"] + [w for w in json.load(open(_FIT)) if w["line"] >= "L21"]
def W(line, word, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    h = [x for x in WORDS if x["line"] == line and k(x) == word]
    return (h[0]["end"] if end else h[0]["start"]) if h else (E[line] if end else S[line])
T_END = 60.95
def Wn(line, word, n):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    h = [x for x in WORDS if x["line"] == line and k(x) == word]
    return h[n]["start"] if len(h) > n else S[line]
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)
EXPR.update({"dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
             "pleased": {"mouthSmileLeft": 0.4, "mouthSmileRight": 0.4, "browInnerUp": 0.1}})
AU_ADD.update({"dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
               "pleased": {"AU_12_LipCornerPuller": 0.5}})

# ---------------------------------------------------------------- key times (from the voice)
T_TAG = W("L01", "twelve")                         # the $12 price tag pops onto the meter
T_SCAN = (1.35, W("L01", "code", True))           # the viewfinder finds the code; the link chip slides up on "code"
T_PAID = (W("L02", "payment") - 0.35, W("L02", "successful") + 0.25)
T_CRACK = W("L03", "fake")                         # "...a fake sticker": the paid screen cracks
T_SLAPSHOT = W("L03", "sticker") - 0.05            # earlier that night
T_SLAP = W("L04", "placed")                        # the sticker goes on
T_PEELSHOT = T_SLAP + 0.4
T_PEEL = (W("L04", "real") - 0.3, W("L04", "code", True) - 0.25)   # peeled back to the city's real code
T_TKSHOT = S["L05"] - 0.1
T_WALK = T_TKSHOT - 1.2                            # back to the car (already walking when the shot starts)
T_GRAB = W("L05", "anyways") + 0.05                 # he pulls the ticket off the windscreen
T_REACT = T_GRAB + 0.35
T_STRANGER = W("L06", "thief") - 0.15              # the thief now has your bank card

# ---------------------------------------------------------------- helpers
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
    p = os.path.join(UIC, "qr_" + key + ".png")
    if not os.path.exists(p): make().save(p)
    return p
SCREEN_KEY = {}
def show(tx, key, make):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "qr_" + key + ".png")
    if not os.path.exists(p): make().resize((540, 960)).save(p)
    tx.image = bpy.data.images.load(p, check_existing=True); SCREEN_KEY[tx.name] = key
def plane(name, w, h, m, parent=None, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); p_ = bpy.context.active_object; p_.name = name
    p_.scale = (w, h, 1); bpy.ops.object.transform_apply(scale=True); p_.data.materials.append(m)
    if parent: p_.parent = parent
    p_.location = loc; return p_
def make_phone(name, case_rgb, w=0.074, h=0.152):
    body = box(name, (w, h, 0.009), (0, 0, -80), mat(name + "_case", case_rgb, 0.45), bevel=0.003)
    m, tx = img_mat(name + "_scr"); s = plane(name + "_screen", w - 0.008, h - 0.009, m, body, (0, 0, 0.0047))
    return body, tx
def aim_screen(phone, at, up=None):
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

# ---------------------------------------------------------------- the street
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.22, 0.2, 0.42, 1); bg.inputs[1].default_value = 1.4     # dusk, not black night
box("pave", (24, 3.0, 0.12), (0, 1.5, 0.06), noise_mat("pavem", (0.2, 0.2, 0.22), (0.27, 0.27, 0.29), 14))
box("kerb", (24, 0.15, 0.14), (0, 0.0, 0.07), mat("kerbm", (0.45, 0.45, 0.46), 0.7))
box("road", (24, 10, 0.05), (0, -5.0, 0.0), mat("roadm", (0.04, 0.04, 0.05), 0.18))      # low roughness: wet, catches the lights
box("line", (24, 0.12, 0.052), (0, -3.4, 0.0), mat("linem", (0.8, 0.75, 0.5), 0.5))
box("wall", (24, 0.3, 4.0), (0, 3.15, 2.0), brick_mat("brick", (0.42, 0.19, 0.14), (0.35, 0.16, 0.12), (0.55, 0.52, 0.48), 6.0))
box("shop1", (2.6, 0.06, 1.6), (-2.2, 2.98, 1.4), emit_mat("shop1m", (1.0, 0.62, 0.32), 2.0))
box("shop2", (2.2, 0.06, 1.5), (3.6, 2.98, 1.35), emit_mat("shop2m", (0.55, 0.75, 1.0), 1.4))
box("awning", (2.8, 0.7, 0.08), (-2.2, 2.7, 2.35), mat("awnm", (0.45, 0.06, 0.08), 0.7), rot=(math.radians(-12), 0, 0))
box("bin", (0.45, 0.45, 0.9), (2.4, 2.6, 0.57), mat("binm", (0.06, 0.12, 0.08), 0.5))
box("bollard", (0.12, 0.12, 0.9), (-3.4, 0.3, 0.57), mat("bolm", (0.1, 0.1, 0.1), 0.4))
LAMP_AT = Vector((1.6, 0.35, 0))
postm = mat("postm", (0.15, 0.17, 0.16), 0.5, 0.6)
tube("post", LAMP_AT, LAMP_AT + Vector((0, 0, 4.6)), 0.06, postm); tube("arm", LAMP_AT + Vector((0, 0, 4.5)), LAMP_AT + Vector((-0.2, -0.6, 4.55)), 0.04, postm)
box("lhead", (0.3, 0.45, 0.09), LAMP_AT + Vector((-0.2, -0.7, 4.5)), emit_mat("lheadm", (1.0, 0.8, 0.5), 18))
lamp("streetlight", "SPOT", LAMP_AT + Vector((-0.2, -0.7, 4.4)), 2200, (1.0, 0.74, 0.45), 0.25, LAMP_AT + Vector((-0.8, -0.4, 0)))
bpy.data.lights["streetlight"].spot_size = math.radians(95); bpy.data.lights["streetlight"].spot_blend = 0.6
LAMP2 = Vector((-6.5, 0.35, 0)); tube("post2", LAMP2, LAMP2 + Vector((0, 0, 4.6)), 0.06, postm)
box("lhead2", (0.3, 0.45, 0.09), LAMP2 + Vector((-0.2, -0.7, 4.5)), emit_mat("lheadm2", (1.0, 0.8, 0.5), 18))
lamp("streetlight2", "SPOT", LAMP2 + Vector((-0.2, -0.7, 4.4)), 900, (1.0, 0.74, 0.45), 0.25, LAMP2 + Vector((0, -0.4, 0)))
bpy.data.lights["streetlight2"].spot_size = math.radians(95)
lamp("moon", "AREA", (0, -7, 6), 500, (0.6, 0.65, 1.0), 10.0, (0, 1, 1))
_sun = lamp("dusk_sun", "SUN", (0, 0, 10), 1.6, (1.0, 0.62, 0.5), aim=(-3, 6, 0)); _sun.data.angle = math.radians(8)
lamp("shopglow", "AREA", (-2.2, 2.6, 1.4), 60, (1.0, 0.62, 0.32), 2.4, (-2.2, 0, 1.0))

# the pay station by the kerb, sign facing the pavement (+y)
P_AT = Vector((0.35, 0.45, 0))
greym = mat("paym", (0.22, 0.24, 0.26), 0.35, 0.7)
cyl("paypost", 0.055, 1.05, P_AT + Vector((0, 0, 0.525)), greym)
box("payhead", (0.34, 0.2, 0.6), P_AT + Vector((0, 0, 1.33)), greym, bevel=0.02)
box("payhood", (0.38, 0.26, 0.04), P_AT + Vector((0, 0.02, 1.65)), mat("payhoodm", (0.1, 0.25, 0.55), 0.4))
SG_W, SG_H = 0.22, 0.22 * 860 / 600; SG_C = P_AT + Vector((0, 0.1015, 1.32))
SIGN_ROT = (math.radians(90), 0, math.radians(180))
real = plane("sign_real", SG_W, SG_H, paper_mat("realm", cached("plate_real", lambda: UI.plate("real")), 0.45)); real.location = SG_C; real.rotation_euler = SIGN_ROT
STK = empty("sticker", (0, 0, -80))
plane("sticker_face", SG_W, SG_H, paper_mat("stkm", cached("plate_sticker", lambda: UI.plate("sticker")), 0.35), STK, (0, -SG_H / 2, 0))
box("sticker_back", (SG_W, SG_H, 0.0006), (0, -SG_H / 2, -0.0005), mat("stkbm", (0.92, 0.92, 0.9), 0.7), parent=STK)
STK_TOP = SG_C + Vector((0, 0.0025, SG_H / 2))
def sticker_on(angle=90.0, hinge=None):
    STK.location = hinge if hinge is not None else STK_TOP; STK.rotation_euler = (math.radians(angle), 0, math.radians(180))
def sticker_corner():
    bpy.context.view_layer.update(); return STK.matrix_world @ Vector((SG_W * 0.35, -SG_H * 0.95, 0.004))

# the driver's car at the kerb, nose to +x, and a second car that drives through frames 1-12
def car(name, c_, loc):
    o = empty(name, loc); bm = mat(name + "_paint", c_, 0.2, 0.5); gm = mat(name + "_glass", (0.01, 0.012, 0.015), 0.05, 0.3); tm = mat(name + "_tyre", (0.03, 0.03, 0.03), 0.8)
    box(name + "_body", (4.2, 1.8, 0.7), (0, 0, 0.6), bm, bevel=0.12, parent=o)
    box(name + "_cab", (1.9, 1.56, 0.55), (-0.35, 0, 1.22), gm, parent=o); box(name + "_roof", (1.95, 1.6, 0.06), (-0.4, 0, 1.5), bm, bevel=0.02, parent=o)
    th = math.atan2(0.55, 0.5); box(name + "_ws", (0.743, 1.55, 0.012), (0.85, 0, 1.225), gm, rot=(0, th, 0), parent=o)
    for sx in (1.35, -1.35):
        for sy in (0.86, -0.86): cyl(name + "_wh", 0.33, 0.22, (sx, sy, 0.33), tm, rot=(math.radians(90), 0, 0), parent=o)
    for sy in (0.6, -0.6):
        box(name + "_hl", (0.05, 0.3, 0.1), (2.1, sy, 0.75), emit_mat(name + "_hlm", (1.0, 0.95, 0.85), 30 if name == "car2" else 0.5), parent=o)
        box(name + "_tl", (0.05, 0.3, 0.1), (-2.1, sy, 0.8), emit_mat(name + "_tlm", (1.0, 0.05, 0.03), 6), parent=o)
    return o, th
CAR_AT = Vector((-1.6, -1.15, 0)); CAR, TH_WS = car("car", (0.02, 0.04, 0.035), CAR_AT)
CAR2, _ = car("car2", (0.55, 0.55, 0.58), Vector((0, -2.6, 0)))
tube("wiper", CAR_AT + Vector((1.13, -0.6, 0.97)), CAR_AT + Vector((1.05, 0.45, 1.05)), 0.008, mat("wiperm", (0.02, 0.02, 0.02), 0.6))
TICKET = empty("ticket", (0, 0, -80))
plane("ticket_face", 0.26, 0.15, paper_mat("tkm", cached("ticket", UI.ticket), 0.7), TICKET)
TK_ON = CAR_AT + Vector((1.0, 0.3, 1.09))
TK_ROT = (Matrix.Rotation(TH_WS, 3, "Y") @ Matrix.Rotation(math.radians(90), 3, "Z")).to_euler()
DPH, DPH_TX = make_phone("dphone", (0.12, 0.12, 0.14))
def rgba_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
    bs.inputs["Roughness"].default_value = 0.5; nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.2
    return m
TAG = empty("pricetag", (0, 0, -80)); TAG_AT = P_AT + Vector((0.27, 0.1, 1.5))
_tg = plane("tag_face", 0.26, 0.139, rgba_mat("tagm", cached("tag12", UI.price_tag)), TAG, (0.1, 0, 0))
_tg2 = plane("tag_back", 0.26, 0.139, rgba_mat("tagm2", cached("tag12", UI.price_tag)), TAG, (0.1, 0, -0.001)); _tg2.rotation_euler = (0, math.radians(180), 0)
_tg2.location = (0.1, 0, -0.001)
tube("tag_string", (0, 0, 0), (-0.12, 0, 0.1), 0.002, mat("strm", (0.9, 0.9, 0.85), 0.8), parent=TAG)
def tag_frame(t):
    if t < T_TAG - 0.05: TAG.location = OFFSTAGE; return
    k = clamp((t - T_TAG + 0.05) / 0.3); s_ = 1 + 0.35 * math.sin(k * math.pi) if k < 1 else 1.0
    s_ *= ease(min(1, k * 2.5)); TAG.location = TAG_AT; TAG.scale = (s_,) * 3
    sw = math.radians(14 * math.sin(t * 3.1) * math.exp(-(t - T_TAG) * 0.7) - 18)
    TAG.rotation_euler = (math.radians(90), sw, math.radians(180))

# ---------------------------------------------------------------- cast
DRV = load_char("Female_Adult_01", True, "tex"); STM = load_char("Male_Adult_01", False, "tex")   # DRV is You
HOOD = empty("hood"); sphere("hood_cap", 0.125, (0, 0.0, 0.02), mat("hoodm", (0.025, 0.025, 0.03), 0.9), seg=20, parent=HOOD); HOOD.children[0].scale = (1.0, 1.05, 0.85)
NB = load_char("Male_Adult_03", True, "tex")      # a neighbour (line 19), face seen, not the scammer
HAT = empty("santa")
bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.12, radius2=0.012, depth=0.26, location=(0, 0, 0.13)); _c = bpy.context.active_object
_c.data.materials.append(mat("hatred", (0.6, 0.03, 0.04), 0.8)); _c.parent = HAT; _c.rotation_euler = (math.radians(-18), 0, 0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.1, minor_radius=0.019, location=(0, 0, 0.0)); _t = bpy.context.active_object
_t.data.materials.append(mat("hatwhite", (0.9, 0.9, 0.88), 0.95)); _t.parent = HAT
sphere("hat_bob", 0.035, (0, -0.08, 0.25), mat("hatwhite2", (0.92, 0.92, 0.9), 0.95), seg=12, parent=HAT)
MOM = load_char("Female_Adult_04", True, "tex")   # line 21: You's mom, liking and following on her own phone
def grp(name): return empty(name)
CARD = grp("bankcard")      # lines 6, 22: the stolen bank card itself
box("card_body", (0.0856, 0.054, 0.0025), (0, 0, 0), mat("cardm", (0.05, 0.2, 0.62), 0.35), bevel=0.003, parent=CARD)
box("card_chip", (0.012, 0.01, 0.001), (-0.025, 0.004, 0.0015), mat("chipm", (0.85, 0.68, 0.25), 0.3, 0.8), parent=CARD)
box("card_strip", (0.06, 0.004, 0.001), (0.0, -0.016, 0.0015), mat("cardnum", (0.85, 0.88, 0.95), 0.5), parent=CARD)
PARTY = grp("party")        # line 22: the scammers' Christmas party around him
WALLDEC = grp("walldec")
_gm = mat("treem", (0.03, 0.22, 0.07), 0.8); _TR = Vector((3.0, 2.75, 0.12))
cyl("trunk", 0.06, 0.25, _TR + Vector((0, 0, 0.12)), mat("trunkm", (0.25, 0.14, 0.06), 0.8), parent=PARTY)
for i, (r_, z_) in enumerate(((0.55, 0.55), (0.42, 0.95), (0.28, 1.3))):
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r_, radius2=0.02, depth=0.6, location=_TR + Vector((0, 0, z_))); _o = bpy.context.active_object
    _o.data.materials.append(_gm); _o.parent = PARTY
sphere("star", 0.06, _TR + Vector((0, 0, 1.66)), emit_mat("starm", (1.0, 0.85, 0.3), 25), parent=PARTY)
_bulbs = [emit_mat(f"bulb{i}", c_, 30) for i, c_ in enumerate(((1, 0.15, 0.1), (1, 0.8, 0.2), (0.2, 1, 0.3), (0.2, 0.4, 1)))]
for i in range(26):
    a_ = i * 2.4; z_ = 0.3 + i * 0.045; r_ = 0.56 - z_ * 0.33
    sphere(f"tb{i}", 0.022, _TR + Vector((r_ * math.cos(a_), r_ * math.sin(a_), z_)), _bulbs[i % 4], seg=8, parent=PARTY)
for i in range(30):          # a string of lights along the wall
    x_ = 2.4 + i * 0.15; sphere(f"wl{i}", 0.03, Vector((x_, 2.96, 1.75 - 0.12 * math.sin((i % 10) / 9 * math.pi))), _bulbs[i % 4], seg=8, parent=WALLDEC)
for i, (dx, dy, sz, c_) in enumerate(((-0.45, -0.25, 0.22, (0.7, 0.05, 0.08)), (0.35, -0.3, 0.18, (0.1, 0.4, 0.15)), (0.0, -0.5, 0.15, (0.85, 0.7, 0.2)), (0.6, 0.05, 0.25, (0.15, 0.2, 0.6)))):
    box(f"gift{i}", (sz, sz, sz * 0.8), _TR + Vector((dx, dy, sz * 0.4)), mat(f"giftm{i}", c_, 0.5), parent=PARTY)
    box(f"ribbon{i}", (sz + 0.005, 0.03, sz * 0.8 + 0.005), _TR + Vector((dx, dy, sz * 0.4)), mat(f"ribm{i}", (0.95, 0.9, 0.8), 0.4), parent=PARTY)
_ban = cached("partybanner", lambda: (lambda im: (ImageDraw.Draw(im).text((40, 30), "XMAS PARTY", fill=(255, 230, 120), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 150)), im)[1])(Image.new("RGB", (1024, 220), (150, 15, 25))))
_bp = plane("banner", 1.6, 0.34, emit_img_mat("banm", _ban, 1.0), WALLDEC, (3.5, 2.99, 2.05)); _bp.rotation_euler = (math.radians(90), 0, math.radians(180))
PARTY.location = OFFSTAGE; WALLDEC.location = OFFSTAGE
LOST = grp("lost")           # line 23: last year, her card drops into the snow
_LP = Vector((-1.2, 1.1, 0.12)); LOSTCARD = grp("lostcard")
box("lc_body", (0.0856, 0.054, 0.0025), (0, 0, 0), mat("cardm2", (0.55, 0.1, 0.45), 0.35), bevel=0.003, parent=LOSTCARD)
box("lc_chip", (0.012, 0.01, 0.001), (-0.025, 0.004, 0.0015), mat("chipm2", (0.85, 0.68, 0.25), 0.3, 0.8), parent=LOSTCARD)
_snm = mat("snowm", (0.95, 0.96, 1.0), 0.9); _rng = __import__("random").Random(23); SNOW = []
for i in range(90):
    o_ = sphere(f"sn{i}", _rng.uniform(0.006, 0.014), (0, 0, 0), _snm, seg=6, parent=LOST); SNOW.append((o_, _rng.uniform(-1.2, 1.2), _rng.uniform(-0.6, 1.2), _rng.uniform(0, 1.6), _rng.uniform(0.25, 0.5)))
for i in range(40):          # settled snow: flattened flakes on the pavement
    o_ = sphere(f"drift{i}", _rng.uniform(0.02, 0.06), _LP + Vector((_rng.uniform(-0.8, 0.8), _rng.uniform(-0.4, 0.8), 0.0)), _snm, seg=8, parent=LOST); o_.scale = (1, 1, 0.15)
LOST.location = OFFSTAGE
GANTRY = grp("gantry")       # line 24: the toll road
_gx = -7.5; _gpm = mat("gantrym", (0.35, 0.37, 0.4), 0.4, 0.6)
for y_ in (-7.2, -0.35): tube(f"gpost{y_}", (_gx, y_, 0), (_gx, y_, 5.8), 0.12, _gpm, parent=GANTRY)
box("gbeam", (0.3, 7.2, 0.5), (_gx, -3.8, 5.6), _gpm, parent=GANTRY)
_tsign = cached("tollsign", lambda: (lambda im: (ImageDraw.Draw(im).text((60, 40), "TOLL ROAD", fill=(255, 255, 255), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 180)), ImageDraw.Draw(im).text((70, 260), "PAY BY PLATE  ·  NO CASH", fill=(255, 220, 90), font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 80)), im)[2])(Image.new("RGB", (1400, 400), (20, 90, 55))))
_ts = plane("tollsign", 3.4, 0.97, emit_img_mat("tollsignm", _tsign, 1.3), GANTRY, (_gx + 0.17, -3.8, 5.3)); _ts.rotation_euler = (math.radians(90), 0, math.radians(90))
for i in range(3): box(f"cam{i}", (0.2, 0.15, 0.15), (_gx + 0.1, -5.6 + i * 1.8, 5.25), mat("camm", (0.1, 0.1, 0.12), 0.4), parent=GANTRY)
GANTRY.location = OFFSTAGE
def head_of(c): return bone_world(c["arm"], "Bip01 Head")
D_AT = P_AT + Vector((0.02, 0.62, 0)); H_SIGN = hdg(Vector((0, -1, 0)))
WALK0, WALK1 = Vector((2.2, 1.3, 0)), Vector((-0.3, 0.28, 0))     # back to the car
D_TK = WALK1; H_TK = hdg(TK_ON - D_TK)

# ---------------------------------------------------------------- per-frame action
def driver_pay(t, camp=None):
    drive(DRV, "DRV", D_AT, H_SIGN, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(DRV); F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2")
    up = ramp(t, 0.1, 0.85); low = ch + F * 0.28 + R * 0.12 + Vector((0, 0, -0.32)); hi = hd + F * 0.36 + R * 0.06 + Vector((0, 0, -0.12))
    hold(DRV, "R", DPH, low.lerp(hi, up), hd + Vector((0, 0, 0.02)))
    hand_to(DRV, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    if t < T_SCAN[1] + 0.1: show(DPH_TX, f"scan{int(ramp(t, *T_SCAN) * 24)}", lambda: UI.scan(ramp(t, *T_SCAN)))
    elif t < T_CRACK - 0.05: show(DPH_TX, f"paid{int(ramp(t, *T_PAID) * 30)}", lambda: UI.paid(ramp(t, *T_PAID)))
    else: cr = ramp(t, T_CRACK - 0.05, T_CRACK + 0.35); show(DPH_TX, f"crack{int(cr * 12)}", lambda: UI.paid(1.0, cr))
    look_at(DRV, DPH.location, 0.9)
    set_face(DRV, t, "DRV", [[0, "focused", 0.8], [W("L02", "successful"), "pleased", 1], [T_CRACK, "shock", 1]], lips=False)

def driver_ticket(t, camp=None):
    pos, h_, walking = (lambda d_: (WALK0.lerp(WALK1, d_), hdg(WALK1 - WALK0), 0 < d_ < 1))(clamp((t - T_WALK) / 1.75))
    if not walking and t > T_WALK: h_ = lerp(hdg(WALK1 - WALK0), H_TK, ramp(t, T_WALK + 1.75, T_WALK + 2.1))
    drive(DRV, "DRV", pos, h_, "f_walk_neutral_01" if walking else "f_idle_neutral_01", t - T_WALK); bpy.context.view_layer.update()
    hd = head_of(DRV); F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2")
    DPH.location = OFFSTAGE
    if t < T_GRAB - 0.35:
        TICKET.location = TK_ON; TICKET.rotation_euler = TK_ROT
        if not walking: hand_to(DRV, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4)); hand_to(DRV, "R", ch + R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    else:
        k = ramp(t, T_GRAB - 0.35, T_GRAB); g = ramp(t, T_GRAB, T_GRAB + 0.45)
        rest = ch + F * 0.35 - R * 0.05 + Vector((0, 0, 0.05)); tk = (TK_ON + Vector((0, 0, 0.03))).lerp(rest, g)
        hand_to(DRV, "L", (ch - R * 0.2 + Vector((0, 0, -0.4))).lerp(tk, k), (0, 0, -0.5))
        TICKET.location = tk if g > 0 else TK_ON
        TICKET.rotation_euler = TK_ROT if g <= 0 else (F.to_track_quat("Z", "Y").to_euler() if False else (Matrix.Rotation(math.radians(70 * g), 3, "X") @ TK_ROT.to_matrix()).to_euler())
        hand_to(DRV, "R", ch + R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(DRV, TICKET.location, 0.9)
    set_face(DRV, t, "DRV", [[0, "pleased", 0.4], [T_WALK + 1.8, "shock", 1.0]], lips=False)

def driver_react(t, camp=None):
    h_ = hdg(Vector((-1, 0.2, 0))); drive(DRV, "DRVR", D_TK, h_, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(DRV); F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2")
    pp = ch + F * 0.34 + R * 0.1 + Vector((0, 0, 0.1)); hold(DRV, "R", DPH, pp, hd + Vector((0, 0, 0.02)))
    tk = ch + F * 0.34 - R * 0.02 + Vector((0, 0, -0.2)); hand_to(DRV, "L", tk, (0, 0, -0.5))
    TICKET.location = tk + F * 0.03; TICKET.rotation_euler = (F.to_track_quat("Z", "Y") @ Quaternion((0, 0, 1), 0)).to_euler()
    TICKET.rotation_euler = ((camp if camp is not None else hd) - tk).normalized().to_track_quat("Z", "Y").to_euler()   # turned to the lens so it reads
    show(DPH_TX, "crack12", lambda: UI.paid(1.0, 1.0))
    look_at(DRV, TICKET.location if t < T_REACT + 0.45 else (camp if camp is not None else DPH.location), 0.9)
    set_face(DRV, t, "DRV", [[0, "shock", 1.0], [T_REACT + 0.5, "dread", 1.0]], lips=False)

def stm_slap(t, camp=None):
    drive(STM, "STM", D_AT + Vector((0.05, 0.02, 0)), H_SIGN, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(STM); ch = bone_world(STM["arm"], "Bip01 Spine2")
    held = ch + F * 0.3 + R * 0.1 + Vector((0, 0, 0.08)); on = SG_C + Vector((0.02, 0.05, 0.02))
    k = ramp(t, T_SLAP - 0.4, T_SLAP); press = ramp(t, T_SLAP, T_SLAP + 0.6); off = ramp(t, T_SLAP + 0.9, T_SLAP + 1.3)
    hp = held.lerp(on, k) + Vector((0, 0, -0.1 * press)); hp = hp.lerp(ch + R * 0.2 + Vector((0, 0, -0.4)), off)
    hand_to(STM, "R", hp, (0, 0, -0.5)); hand_to(STM, "L", ch - R * 0.18 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    if t < T_SLAP: sticker_on(lerp(130, 90, k), (held + Vector((0, 0.0, SG_H * 0.5))).lerp(STK_TOP, k))
    else: sticker_on(90)
    look_at(STM, SG_C if t > T_SLAP - 0.6 else SG_C + Vector((2.5, 0.5, 0.3)), 0.8)
    bpy.context.view_layer.update(); wear_head(HOOD, STM, 0.08)

def driver_peel(t, camp=None):
    drive(DRV, "DRVP", P_AT + Vector((0.42, 0.5, 0)), hdg(Vector((-0.55, -1, 0))), "f_idle_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2")
    u = ramp(t, *T_PEEL); sticker_on(lerp(90, -55, u))
    c_ = sticker_corner(); reach = ramp(t, T_PEEL[0] - 0.55, T_PEEL[0])
    hand_to(DRV, "R", (ch + R * 0.2 + Vector((0, 0, -0.4))).lerp(c_ + Vector((0, 0.02, 0)), reach), (0, 0, -0.5),
            fingers=Vector((0, -1, 0.2)), across=Vector((1, 0, 0)))
    hand_to(DRV, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(DRV, SG_C, 0.9); set_face(DRV, t, "DRV", [[0, "focused", 1.0]], lips=False)

STR_AT = Vector((4.6, 2.35, 0)); H_STR = hdg(Vector((-1, -0.3, 0)))
def stm_cards(t, camp=None):
    drive(STM, "STMC", STR_AT, H_STR, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(STM); F, R = body_frame(STM); ch = bone_world(STM["arm"], "Bip01 Spine2")
    pp = ch + F * 0.32 + R * 0.06 + Vector((0, 0, 0.12)); hold(STM, "R", DPH, pp, hd + Vector((0, 0, 0.02)))
    n_, up_, axR_ = phone_frame(DPH); cp = DPH.location - axR_ * 0.075 - up_ * 0.03 + n_ * 0.012
    CARD.location = cp; CARD.rotation_euler = DPH.rotation_euler.copy(); hand_to(STM, "L", cp - axR_ * 0.035 - n_ * 0.02, (0, 0, -0.5))
    p_ = ramp(t, T_STRANGER + 0.1, W("L06", "card") + 0.2); show(DPH_TX, f"stolen{int(p_ * 20)}", lambda: UI.stolen(p_))
    look_at(STM, DPH.location, 0.9); bpy.context.view_layer.update()     # no hood here: the lens sits by his head, it would fill the frame

# ---------------------------------------------------------------- shots: (id, t0, t1, action, camera)
def cam_of(p, tg, lens, foc): return p, tg, lens, foc
def c_rush(t):      # frames 1-12: a car tears through the foreground; the camera rushes in on him raising the phone
    u = 1 - (1 - clamp(t / 1.35)) ** 3; hd = head_of(DRV)
    p = Vector((4.2, 1.9, 0.45)).lerp(Vector((1.05, 1.55, 1.45)), u); tg = hd + Vector((-0.05, -0.32, -0.22))
    return cam_of(p, tg, lerp(26, 32, u), hd)
def c_ots(t):       # over his right shoulder: the phone against the sign
    u = ramp(t, 1.35, T_PAID[0]); hd = head_of(DRV); F, R = body_frame(DRV)
    p = hd - F * 0.32 + R * 0.24 + Vector((0, 0, 0.1)) + F * 0.08 * u; tg = DPH.location + Vector((0, 0, 0.14))   # phone below the caption
    return cam_of(p, tg, lerp(30, 34, u), DPH.location)
def c_screen(t):    # close on the screen: processing -> the tick; a slow orbit
    u = ramp(t, T_PAID[0], T_SLAPSHOT); n, up, axR = phone_frame(DPH)
    p = DPH.location + n * lerp(0.21, 0.19, u) + axR * lerp(0.07, 0.11, u) + up * 0.02; tg = DPH.location + up * 0.06
    return cam_of(p, tg, 30, DPH.location)
def c_ticket(t):    # low by the windscreen: the orange ticket big in the foreground, he walks up behind it
    u = ramp(t, T_TKSHOT, T_REACT); p = TK_ON + Vector((0.75, -0.85, 0.28)).lerp(Vector((0.6, -0.7, 0.3)), u)
    foc = TK_ON.lerp(head_of(DRV), ramp(t, T_TKSHOT + 0.2, T_TKSHOT + 0.8)); tg = TK_ON.lerp(D_TK + Vector((0, 0, 1.45)), 0.45)
    return cam_of(p, tg, 22, foc)
def c_react(t):     # in front of him: phone and ticket in his hands, his face above; slow push
    u = ramp(t, T_REACT, T_STRANGER); hd = head_of(DRV); F, R = body_frame(DRV)
    p = hd + F * lerp(1.05, 0.8, u) + R * 0.12 + Vector((0, 0, -0.18)); tg = hd + Vector((0, 0, -0.28)) + F * 0.2
    return cam_of(p, tg, 30, hd + F * 0.1)
def c_crack(t):     # over his shoulder, close: the "paid" screen splits; the ticket in his other hand
    n, up, axR = phone_frame(DPH); u = ramp(t, T_CRACK - 0.45, S["L04"] - 0.1)
    p = DPH.location + n * lerp(0.23, 0.2, u) + axR * 0.09 + up * 0.02; tg = DPH.location + up * 0.06
    return cam_of(p, tg, 30, DPH.location)
def c_cards(t):     # close over his shoulder: the list of cards coming in; his face never shown
    n, up, axR = phone_frame(DPH); u = ramp(t, T_STRANGER, T_END)
    p = DPH.location + n * lerp(0.26, 0.21, u) - axR * 0.08 + up * 0.03; tg = DPH.location + up * 0.07
    return cam_of(p, tg, 30, DPH.location)
def c_slap(t):      # earlier that night: side-on, the hood, the sticker going on
    u = ramp(t, T_SLAPSHOT, T_PEELSHOT); p = SG_C + Vector((0.95, 0.62, -0.1)).lerp(Vector((0.7, 0.48, -0.12)), u)
    return cam_of(p, SG_C + Vector((0, 0.22, -0.2)), 30, SG_C + Vector((0, 0.08, 0)))
def c_peel(t):      # macro on the sign: the sticker peels away from the real code
    u = ramp(t, T_PEELSHOT, T_TKSHOT); p = SG_C + Vector((-0.12, 0.5, 0.05)).lerp(Vector((-0.07, 0.4, 0.03)), u)
    return cam_of(p, SG_C + Vector((0, 0, -0.02)), 38, SG_C)


# ================================================================ lines 7-25 (the full video)
def you_hold(t, camp, pos, h_, screen, raise_=0.0, face=None, look=None, clip="f_idle_neutral_01"):
    """You standing, phone in her right hand at chest height (raise_ 1: up at eye level); screen = (key, maker)"""
    drive(DRV, "DRV4", pos, h_, clip, t); bpy.context.view_layer.update()
    hd = head_of(DRV); F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2")
    low = ch + F * 0.32 + R * 0.08 + Vector((0, 0, 0.02)); hi = hd + F * 0.36 + R * 0.06 + Vector((0, 0, -0.12))
    hold(DRV, "R", DPH, low.lerp(hi, raise_), hd + Vector((0, 0, 0.02)))
    hand_to(DRV, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    if screen: show(DPH_TX, screen[0], screen[1])
    look_at(DRV, look if look is not None else DPH.location, 0.9)
    set_face(DRV, t, "DRV", face or [[0, "focused", 0.8]], lips=False)

T7 = S["L07"] - 0.1
def a_delete(t, camp=None):
    p_ = ramp(t, S["L07"], E["L07"] + 0.15); you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), (f"home{int(p_ * 40)}", lambda: UI2.home(p_)), face=[[0, "dread", 0.8]])
def a_stop(t, camp=None):
    you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), ("home40", lambda: UI2.home(1.0)), face=[[0, "shock", 0.7]], look=camp)
def a_meter(t, camp=None):     # she looks over at the meter (the sticker still on it)
    you_hold(t, camp, D_TK, hdg(SG_C - D_TK), None, face=[[0, "focused", 0.9]], look=SG_C); DPH.location = OFFSTAGE
    hand_to(DRV, "R", bone_world(DRV["arm"], "Bip01 Spine2") + body_frame(DRV)[1] * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
WK0, WK1 = Vector((-1.4, 0.55, 0)), P_AT + Vector((0.42, 0.5, 0))
def a_walkup(t, camp=None):
    d_ = clamp((t - (S["L10"] - 0.1)) / 2.1); walking = d_ < 1; pos = WK0.lerp(WK1, ease(d_) if False else d_)
    h_ = hdg(WK1 - WK0) if walking else lerp(hdg(WK1 - WK0), hdg(Vector((-0.55, -1, 0))), ramp(t, S["L10"] + 2.0, S["L10"] + 2.4))
    drive(DRV, "DRVW", pos, h_, "f_walk_neutral_01" if walking else "f_idle_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2"); DPH.location = OFFSTAGE
    if not walking:
        for sd, s_ in (("L", -1), ("R", 1)): hand_to(DRV, sd, ch + R * 0.2 * s_ + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(DRV, SG_C, 0.9); set_face(DRV, t, "DRV", [[0, "focused", 1.0]], lips=False)
def _at_sign(t):
    drive(DRV, "DRVP", WK1, hdg(Vector((-0.55, -1, 0))), "f_idle_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2"); hand_to(DRV, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(DRV, SG_C, 0.9); set_face(DRV, t, "DRV", [[0, "focused", 1.0]], lips=False); return F, R, ch
def a_thumb(t, camp=None):     # her thumb drags across the code, left to right, twice
    F, R, ch = _at_sign(t); u = ramp(t, S["L11"] + 0.1, E["L11"] + 0.1); x = math.sin(u * math.pi * 2 - math.pi / 2) * 0.07
    hand_to(DRV, "R", SG_C + Vector((x, 0.03, -0.02)), (0, 0, -0.5), fingers=Vector((0, -1, 0.2)), across=Vector((1, 0, 0)))
def a_edge(t, camp=None):      # ...and catches the sticker's edge: the corner lifts a little
    F, R, ch = _at_sign(t); u = ramp(t, Wn("L12", "edge", 0) - 0.5, Wn("L12", "edge", 0) + 0.1); sticker_on(lerp(90, 74, ease(u)))
    hand_to(DRV, "R", sticker_corner() + Vector((0, 0.025, 0)), (0, 0, -0.5), fingers=Vector((0, -1, 0.2)), across=Vector((1, 0, 0)))
def _scanning(t, camp, screen):
    you_hold(t, camp, D_AT, H_SIGN, screen, raise_=1.0, face=[[0, "focused", 0.9]])
def a_link(t, camp=None):
    p_ = ramp(t, S["L13"] + 0.3, E["L13"] + 0.2); _scanning(t, camp, (f"lchk{int(p_ * 30)}", lambda: UI2.link_check(p_)))
def a_close(t, camp=None):
    t0 = Wn("L14", "close", 0) - 0.1
    if t < t0: _scanning(t, camp, ("lchk30", lambda: UI2.link_check(1.0)))
    else: p_ = ramp(t, t0, t0 + 0.9); _scanning(t, camp, (f"closed{int(p_ * 20)}", lambda: UI2.closed(p_)))
def a_city(t, camp=None):
    p_ = ramp(t, S["L15"] + 0.2, E["L15"] + 0.1); _scanning(t, camp, (f"city{int(p_ * 30)}", lambda: UI2.city_app(p_)))
def a_bank(t, camp=None):
    p_ = ramp(t, S["L16"] + 0.6, E["L16"] + 0.2); you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), (f"call{int(p_ * 30)}", lambda: UI2.calling(p_)), face=[[0, "dread", 0.6]])
def a_report(t, camp=None):
    p_ = ramp(t, S["L17"] + 0.2, E["L17"]); you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), (f"rep{int(p_ * 30)}", lambda: UI2.report(p_)))
def a_empty(t, camp=None): pass
def a_neighbor(t, camp=None):  # a neighbour scans the same sticker
    drive(NB, "NB", D_AT, H_SIGN, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(NB); F, R = body_frame(NB); ch = bone_world(NB["arm"], "Bip01 Spine2")
    hold(NB, "R", DPH, hd + F * 0.38 + R * 0.06 + Vector((0, 0, -0.14)), hd + Vector((0, 0, 0.02)))
    hand_to(NB, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    p_ = ramp(t, S["L19"], E["L19"]); show(DPH_TX, f"scan{int(p_ * 24)}", lambda: UI.scan(p_)); look_at(NB, DPH.location, 0.9)
    YOU_BY = WK1 + Vector((1.1, 0.35, 0)); drive(DRV, "DRVN", YOU_BY, hdg(D_AT - YOU_BY), "f_idle_neutral_01", t); bpy.context.view_layer.update()
    Fd, Rd = body_frame(DRV); chd = bone_world(DRV["arm"], "Bip01 Spine2")
    for sd, s_ in (("L", -1), ("R", 1)): hand_to(DRV, sd, chd + Rd * 0.2 * s_ + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(DRV, hd, 0.9); set_face(DRV, t, "DRV", [[0, "dread", 0.5]], lips=False)
def a_notyou(t, camp=None):
    you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), ("city30", lambda: UI2.city_app(1.0)), face=[[0, "pleased", 1.0]], look=camp)
def a_share(t, camp=None):
    p_ = ramp(t, S["L21"] + 0.3, E["L21"]); you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), (f"share{int(p_ * 30)}", lambda: UI2.share_mom(p_)), face=[[0, "pleased", 0.7]])
def a_xmas(t, camp=None):
    stm_cards(t, camp); p_ = ramp(t, Wn("L22", "christmas", 0) - 0.3, E["L22"]); show(DPH_TX, f"xmas{int(p_ * 30)}", lambda: UI2.xmas_cards(p_))
    bpy.context.view_layer.update(); wear_head(HAT, STM, 0.055)
def a_gosh(t, camp=None):      # facepalm on "Gosh"
    you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), None, face=[[0, "pleased", 0.3], [Wn("L23", "gosh", 0), "dread", 1.0]], look=camp); DPH.location = OFFSTAGE
    hd = head_of(DRV); F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2"); k = ramp(t, Wn("L23", "gosh", 0) - 0.15, Wn("L23", "gosh", 0) + 0.2)
    hand_to(DRV, "L", (ch - R * 0.2 + Vector((0, 0, -0.4))).lerp(hd + F * 0.12 + Vector((0, 0, 0.06)), k), (0, 0, -0.5) if k < 0.5 else (0, 0, 0.6), fingers=(R if k > 0.5 else None), across=Vector((0, 0, 1)))
    hand_to(DRV, "R", ch + R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
def a_toll(t, camp=None):
    p_ = ramp(t, Wn("L24", "text", 0), Wn("L24", "empties", 0)); you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), (f"toll{int(p_ * 30)}", lambda: UI2.toll_text(p_)))
def a_loop(t, camp=None):      # back to the opening: she raises her phone at the meter (the loop to "You paid $12...")
    driver_pay(t - S["L25"] + 0.6, camp)

def c_phone(t0, t1, d0=0.24, d1=0.19, side=0.07):
    def f(t):
        u = ramp(t, t0, t1); n, up, axR = phone_frame(DPH)
        return cam_of(DPH.location + n * lerp(d0, d1, u) + axR * side + up * 0.02, DPH.location + up * 0.06, 30, DPH.location)
    return f
def c_face(t0, t1, d0=0.9, d1=0.7, snap=False):
    def f(t):
        u = ramp(t, t0, t0 + 0.25) if snap else ramp(t, t0, t1); hd = head_of(DRV); F, R = body_frame(DRV)
        return cam_of(hd + F * lerp(d0, d1, ease(u)) + R * 0.1 + Vector((0, 0, -0.1)), hd + Vector((0, 0, -0.12)), 32, hd + F * 0.1)
    return f
def c_meterwide(t):            # from the road edge: the meter (sticker on) and her by the car, a slow dolly
    u = ramp(t, S["L09"] - 0.1, S["L10"]); p = Vector((2.6, -1.0, 1.2)).lerp(Vector((2.2, -0.8, 1.15)), u)
    return cam_of(p, P_AT.lerp(D_TK, 0.4) + Vector((0, 0, 1.0)), 28, SG_C)
def c_walkup(t):               # low, behind the meter: she walks up into frame
    u = ramp(t, S["L10"] - 0.1, S["L11"]); p = P_AT + Vector((0.6, -0.35, 0.75)).lerp(Vector((0.55, -0.3, 0.9)), u)
    return cam_of(p, head_of(DRV) + Vector((0, 0, -0.35)), 26, head_of(DRV))
def c_thumb(t):
    u = ramp(t, S["L11"] - 0.1, S["L12"]); p = SG_C + Vector((-0.22, 0.4, 0.1)).lerp(Vector((-0.17, 0.33, 0.08)), u)
    return cam_of(p, SG_C + Vector((0, 0, -0.02)), 36, SG_C)
def c_edge(t):
    u = ramp(t, S["L12"] - 0.1, S["L13"]); cn = SG_C + Vector((SG_W * 0.35, 0, -SG_H * 0.45))
    p = cn + Vector((-0.26, 0.36, 0.1)).lerp(Vector((-0.2, 0.3, 0.08)), u); return cam_of(p, cn + Vector((0.02, 0, 0.05)), 32, cn)
def c_ots2(t0, t1):
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(DRV); F, R = body_frame(DRV)
        return cam_of(hd - F * 0.3 + R * 0.22 + Vector((0, 0, 0.1)) + F * 0.1 * u, DPH.location + Vector((0, 0, 0.12)), lerp(32, 36, u), DPH.location)
    return f
def c_same1(t):                # the meter, front-on, slight push
    u = ramp(t, S["L18"] - 0.1, Wn("L18", "same", 1)); p = SG_C + Vector((0.4, 1.6, 0.0)).lerp(Vector((0.3, 1.3, 0.0)), u)
    return cam_of(p, SG_C + Vector((0, 0, -0.1)), 28, SG_C)
def c_same2(t):                # the street from high up: the car, the meter, the lamp
    u = ramp(t, Wn("L18", "same", 1), Wn("L18", "same", 2)); p = Vector((4.5, 2.6, 3.6)).lerp(Vector((4.1, 2.5, 3.4)), u)
    return cam_of(p, Vector((-0.3, -0.3, 0.5)), 24, P_AT)
def c_same3(t):                # macro on the $12 tag
    u = ramp(t, Wn("L18", "same", 2), S["L19"]); bpy.context.view_layer.update(); ctr = _tg.matrix_world.translation.copy()
    p = ctr + Vector((0.05, 0.75, 0.02)).lerp(Vector((0.04, 0.6, 0.02)), u)
    return cam_of(p, ctr + Vector((0, 0, -0.03)), 32, ctr)
def c_neighbor(t):             # side-on: the neighbour scanning, You just behind him watching
    u = ramp(t, S["L19"] - 0.1, S["L20"]); p = D_AT + Vector((1.7, 1.2, 1.4)).lerp(Vector((1.45, 1.0, 1.4)), u)
    return cam_of(p, head_of(NB) + Vector((0.2, 0, -0.3)), 30, head_of(NB))
def c_xmas_wide(t):            # behind the scammer: the Santa hat, the phone; no face
    u = ramp(t, S["L22"] - 0.1, Wn("L22", "christmas", 0)); hd = head_of(STM); F, R = body_frame(STM)
    return cam_of(hd - F * lerp(0.9, 0.7, u) + R * 0.35 + Vector((0, 0, 0.2)), hd + F * 0.2 + Vector((0, 0, -0.15)), 30, hd)
def c_xmas_party(t):           # close on his phone and the card, the lit tree behind
    u = ramp(t, Wn("L22", "christmas", 0) - 0.1, S["L23"]); hd = head_of(STM); F, R = body_frame(STM)
    return cam_of(hd - F * lerp(0.55, 0.45, u) + R * 0.32 + Vector((0, 0, 0.05)), DPH.location + Vector((0, 0, 0.02)), 30, DPH.location)
def c_loop(t):                 # mirrors the opening rush (the loop back to line 1)
    u = 1 - (1 - ramp(t, S["L25"] - 0.1, T_END)) ** 2; hd = head_of(DRV)
    return cam_of(Vector((3.0, 1.8, 0.9)).lerp(Vector((1.05, 1.55, 1.45)), u), hd + Vector((-0.05, -0.32, -0.22)), lerp(28, 32, u), hd)

def a_xmas_party(t, camp=None):
    a_xmas(t, camp); F, R = body_frame(STM); cp_ = camp if camp is not None else head_of(STM) - F
    d_ = head_of(STM) - cp_; d_.z = 0; d_.normalize(); r_ = Vector((d_.y, -d_.x, 0)); tg = cp_ + d_ * 3.2 + r_ * 1.0
    PARTY.location = Vector((tg.x - _TR.x, tg.y - _TR.y, 0)); WALLDEC.location = Vector((0, 0, 0))
MOM_AT = Vector((-4.6, 1.9, 0)); H_MOM = hdg(Vector((0.5, -1, 0)))
def a_mom(t, camp=None):      # line 21: Mom on her phone: a heart on "like", Follow -> Following on "follow"
    drive(MOM, "MOM", MOM_AT, H_MOM, "f_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(MOM); F, R = body_frame(MOM); ch = bone_world(MOM["arm"], "Bip01 Spine2")
    hold(MOM, "R", DPH, ch + F * 0.3 + R * 0.08 + Vector((0, 0, 0.06)), hd + Vector((0, 0, 0.02)))
    tl_ = Wn("L21", "like", 0); fo = Wn("L21", "follow", 0); p_ = 0.1 if t < tl_ - 0.1 else (0.3 if t < fo else min(1.0, 0.62 + (t - fo) * 0.6))
    show(DPH_TX, f"mom{int(p_ * 40)}", lambda: UI2.mom_like(p_))
    tap = ramp(t, tl_ - 0.25, tl_) * (1 - ramp(t, tl_ + 0.1, tl_ + 0.35)) + ramp(t, fo - 0.25, fo) * (1 - ramp(t, fo + 0.1, fo + 0.35))
    hand_to(MOM, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    look_at(MOM, DPH.location, 0.9); set_face(MOM, t, "MOM", [[0, "pleased", 0.6], [tl_, "pleased", 1.0]], lips=False)
def c_mom_face(t):
    u = ramp(t, Wn("L21", "tell", 0), Wn("L21", "like", 0)); hd = head_of(MOM); F, R = body_frame(MOM)
    return cam_of(hd + F * lerp(1.1, 0.85, u) + R * 0.25 + Vector((0, 0, -0.15)), hd + Vector((0, 0, -0.25)), 30, hd)
T_LOST = Wn("L23", "lost", 0)
def a_lost(t, camp=None):     # line 23, "last year": her card slips from her pocket into the snow as she walks on
    LOST.location = Vector((0, 0, 0)); k = ramp(t, T_LOST - 0.05, T_LOST + 0.45)
    LOSTCARD.location = _LP + Vector((0.05, 0.1, lerp(0.85, 0.004, k * k))); LOSTCARD.rotation_euler = (math.radians(lerp(70, 0, k)), math.radians(lerp(30, 0, k)), math.radians(lerp(0, 25, k)))
    for o_, x_, y_, z0, v_ in SNOW: o_.location = _LP + Vector((x_ + 0.05 * math.sin(t * 2 + z0 * 7), y_, (z0 - v_ * (t - T_LOST)) % 1.6))
    w_ = ramp(t, T_LOST - 0.4, T_LOST + 1.6); pos = (_LP + Vector((0.6, 0.15, -0.12))).lerp(_LP + Vector((-1.4, 0.15, -0.12)), w_)
    drive(DRV, "DRVL", pos, hdg(Vector((-1, 0, 0))), "f_walk_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2")
    for sd, s_ in (("L", -1), ("R", 1)): hand_to(DRV, sd, ch + R * 0.2 * s_ + Vector((0, 0, -0.4)), (0, 0, -0.4))
def c_lost(t):
    u = ramp(t, T_LOST - 0.1, S["L24"]); c_ = _LP + Vector((0.05, 0.1, 0.0))
    return cam_of(c_ + Vector((0.32, -0.42, 0.14)).lerp(Vector((0.25, -0.33, 0.11)), u), c_ + Vector((-0.06, 0.12, 0.09)), 30, c_)
def a_tollroad(t, camp=None):  # line 24: the toll gantry, a car passing under it
    GANTRY.location = Vector((0, 0, 0)); CAR2.location = Vector((lerp(-1.0, -13.0, ramp(t, S["L24"] - 0.1, Wn("L24", "text", 0))), -2.6, 0))
def c_tollroad(t):
    u = ramp(t, S["L24"] - 0.1, Wn("L24", "text", 0))
    return cam_of(Vector((1.5, -3.6, 1.3)).lerp(Vector((0.6, -3.6, 1.6)), u), Vector((-7.5, -3.8, 3.8)), 24, Vector((-7.5, -3.8, 4)))
def a_drain(t, camp=None):
    p_ = ramp(t, Wn("L24", "empties", 0) - 0.1, S["L25"] - 0.15); you_hold(t, camp, D_TK, hdg(Vector((-1, 0.2, 0))), (f"drain{int(p_ * 40)}", lambda: UI2.bank_drain(p_)), face=[[0, "dread", 1.0]])

SHOTS = [("rush", -1, 1.35, driver_pay, c_rush), ("ots", 1.35, T_PAID[0], driver_pay, c_ots),
         ("screen", T_PAID[0], T_SLAPSHOT, driver_pay, c_screen), ("slap", T_SLAPSHOT, T_PEELSHOT, stm_slap, c_slap),
         ("peel", T_PEELSHOT, T_TKSHOT, driver_peel, c_peel), ("ticket", T_TKSHOT, T_REACT, driver_ticket, c_ticket),
         ("react", T_REACT, T_STRANGER, driver_react, c_react), ("cards", T_STRANGER, T7, stm_cards, c_cards),
         ("delete", T7, S["L08"] - 0.1, a_delete, c_phone(T7, S["L08"])),
         ("stop", S["L08"] - 0.1, S["L09"] - 0.1, a_stop, c_face(S["L08"] - 0.1, S["L09"], 1.3, 0.62, snap=True)),
         ("meter", S["L09"] - 0.1, S["L10"] - 0.1, a_meter, c_meterwide),
         ("walkup", S["L10"] - 0.1, S["L11"] - 0.1, a_walkup, c_walkup),
         ("thumb", S["L11"] - 0.1, S["L12"] - 0.1, a_thumb, c_thumb),
         ("edge", S["L12"] - 0.1, S["L13"] - 0.1, a_edge, c_edge),
         ("link", S["L13"] - 0.1, S["L14"] - 0.1, a_link, c_phone(S["L13"], S["L14"], 0.26, 0.2)),
         ("close", S["L14"] - 0.1, S["L15"] - 0.1, a_close, c_ots2(S["L14"], S["L15"])),
         ("city", S["L15"] - 0.1, S["L16"] - 0.1, a_city, c_phone(S["L15"], S["L16"], 0.25, 0.2, -0.07)),
         ("bank", S["L16"] - 0.1, S["L17"] - 0.1, a_bank, c_phone(S["L16"], S["L17"], 0.26, 0.21, -0.06)),
         ("report", S["L17"] - 0.1, S["L18"] - 0.1, a_report, c_phone(S["L17"], S["L18"])),
         ("same1", S["L18"] - 0.1, Wn("L18", "same", 1) - 0.05, a_empty, c_same1),
         ("same2", Wn("L18", "same", 1) - 0.05, Wn("L18", "same", 2) - 0.05, a_empty, c_same2),
         ("same3", Wn("L18", "same", 2) - 0.05, S["L19"] - 0.1, a_empty, c_same3),
         ("neighbor", S["L19"] - 0.1, S["L20"] - 0.1, a_neighbor, c_neighbor),
         ("notyou", S["L20"] - 0.1, S["L21"] - 0.1, a_notyou, c_face(S["L20"] - 0.1, S["L21"], 0.8, 0.68)),
         ("share_ots", S["L21"] - 0.1, Wn("L21", "tell", 0) - 0.05, a_share, c_ots2(S["L21"], Wn("L21", "tell", 0))),
         ("mom_face", Wn("L21", "tell", 0) - 0.05, Wn("L21", "like", 0) - 0.15, a_mom, c_mom_face),
         ("mom_phone", Wn("L21", "like", 0) - 0.15, S["L22"] - 0.1, a_mom, c_phone(Wn("L21", "like", 0), S["L22"], 0.26, 0.21)),
         ("xmas_wide", S["L22"] - 0.1, Wn("L22", "christmas", 0) - 0.1, a_xmas_party, c_xmas_wide),
         ("xmas", Wn("L22", "christmas", 0) - 0.1, S["L23"] - 0.1, a_xmas_party, c_xmas_party),
         ("gosh", S["L23"] - 0.1, T_LOST - 0.1, a_gosh, c_face(S["L23"] - 0.1, T_LOST, 0.95, 0.8)),
         ("lost", T_LOST - 0.1, S["L24"] - 0.1, a_lost, c_lost),
         ("tollroad", S["L24"] - 0.1, Wn("L24", "text", 0) - 0.1, a_tollroad, c_tollroad),
         ("toll", Wn("L24", "text", 0) - 0.1, Wn("L24", "empties", 0) - 0.1, a_toll, c_phone(Wn("L24", "text", 0), Wn("L24", "empties", 0))),
         ("drain", Wn("L24", "empties", 0) - 0.1, S["L25"] - 0.1, a_drain, c_phone(Wn("L24", "empties", 0), S["L25"], 0.25, 0.2)),
         ("loop", S["L25"] - 0.1, T_END + 1, a_loop, c_loop)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    for c in (DRV, STM, NB, MOM): place_arm(c, OFFSTAGE, 0)
    CARD.location = OFFSTAGE; PARTY.location = OFFSTAGE; WALLDEC.location = OFFSTAGE; LOST.location = OFFSTAGE; GANTRY.location = OFFSTAGE
    HAT.location = OFFSTAGE; HOOD.location = OFFSTAGE; TICKET.location = OFFSTAGE; DPH.location = OFFSTAGE
    sticker_on(90)
    CAR2.location = Vector((lerp(9.0, -12.0, clamp(t / 0.75)), -2.6, 0)) if t < 0.75 else OFFSTAGE
    if name == "slap": STK.location = OFFSTAGE
    if name in ("rush", "ots", "screen", "peel", "loop", "same1", "same3", "meter", "neighbor"): tag_frame(t if name != "same3" else T_TAG + (t - Wn("L18", "same", 2)) + 0.05)
    else: TAG.location = OFFSTAGE
    # no ticket yet while he pays (it shows up while he is away)
    act(t, camp); bpy.context.view_layer.update()
    return name

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.01; cam.data.clip_end = 300
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 40; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
def set_cam(t):
    name = shot_at(t)[0]; p, tg, lens, foc = shot_at(t)[4](t)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.focus_distance = max(0.03, (foc - p).length); CLOSE = ("bank", "screen", "peel", "cards", "delete", "thumb", "edge", "link", "city", "report", "same3", "share", "xmas", "toll", "mom_phone", "drain", "lost")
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
    od = os.path.join(ROOT, "build", "qr4_test"); os.makedirs(od, exist_ok=True)
    for name, t0, t1, *_ in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}.png"))
else:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True); f0, f1 = a.frames
    print(f"QR test: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END + 1)):
        p = os.path.join(od, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
