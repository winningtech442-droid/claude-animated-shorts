"""qr_scene3.py: Phoneverse standalone "The QR Parking Trap", v3 test (lines 1-6 of the script with the user's 20 Dec edit; tight pauses).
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

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/qr3"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def W(line, word, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…–")
    h = [x for x in WORDS if x["line"] == line and k(x) == word]
    return (h[0]["end"] if end else h[0]["start"]) if h else (E[line] if end else S[line])
T_END = 13.9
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
    hand_to(STM, "L", pp - R * 0.09 + Vector((0, 0, -0.03)), (0, 0, -0.5))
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

SHOTS = [("rush", -1, 1.35, driver_pay, c_rush), ("ots", 1.35, T_PAID[0], driver_pay, c_ots),
         ("screen", T_PAID[0], T_SLAPSHOT, driver_pay, c_screen), ("slap", T_SLAPSHOT, T_PEELSHOT, stm_slap, c_slap),
         ("peel", T_PEELSHOT, T_TKSHOT, driver_peel, c_peel), ("ticket", T_TKSHOT, T_REACT, driver_ticket, c_ticket),
         ("react", T_REACT, T_STRANGER, driver_react, c_react), ("cards", T_STRANGER, T_END + 1, stm_cards, c_cards)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    for c in (DRV, STM): place_arm(c, OFFSTAGE, 0)
    HOOD.location = OFFSTAGE; TICKET.location = OFFSTAGE; DPH.location = OFFSTAGE
    sticker_on(90)
    CAR2.location = Vector((lerp(9.0, -12.0, clamp(t / 0.75)), -2.6, 0)) if t < 0.75 else OFFSTAGE
    if name == "slap": STK.location = OFFSTAGE
    if name in ("rush", "ots", "screen", "peel"): tag_frame(t)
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
    cam.data.dof.focus_distance = max(0.03, (foc - p).length); cam.data.dof.aperture_fstop = 4.0 if name in ("screen", "peel", "cards") else 2.4
    fill_d.energy = 25 if name in ("screen", "peel", "cards") else 110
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
    od = os.path.join(ROOT, "build", "qr3_test"); os.makedirs(od, exist_ok=True)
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
