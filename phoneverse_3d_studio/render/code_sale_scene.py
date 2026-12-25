"""code_sale_scene.py: Phoneverse EP3 "The Code Sale" (a fake buyer asks the seller for a verification code). FULL video.
Built on qr_scene4.py (same rig, phone, hold, camera grammar). Timed to drafts/phoneverse-code-sale/audio/ep (Puck VO, off camera).
Phone UI only on phone screens (code_sale_ui.py); every number is fictional.

Sets (one scene, far apart):
  ROOM  (origin)   You's living room: back wall y=3.2 (window), left wall x=-3.6 (front door + clock), gray couch, coffee table,
                    lamp, Christmas tree. "You" = Female_Adult_01. The real buyer (Male_Adult_06) at the door on line 12.
  DEN   (x=+30)    the fake buyer's dark room: desk, laptop, hood up, face never seen (Male_Adult_01).
  HOME2 (x=-30)    another kitchen: the stranger he rips off (Female_Adult_08), the neighbour (Female_Adult_02), Mom (Female_Adult_04) + bread maker.

  .venv/bin/python render/code_sale_scene.py --test --samples 6     # one still per shot -> build/code_sale_test/
  .venv/bin/python render/code_sale_scene.py --frames 0 1700        # resumable -> build/code_sale/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-code-sale", "audio", "ep")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403
import code_sale_ui as UI
import qr_ui2 as UI2
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/code_sale"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json")))
T_END = json.load(open(os.path.join(EP, "meta.json")))["t_end"]
_k = lambda x: x["word"].lower().strip(".,!?'\"…–")
def W(line, word, end=False, n=0):
    h = [x for x in WORDS if x["line"] == line and _k(x) == word]
    return (h[n]["end"] if end else h[n]["start"]) if len(h) > n else (E[line] if end else S[line])
UIC = os.path.join(ROOT, "build", "ui_cache"); os.makedirs(UIC, exist_ok=True)
EXPR.update({"dread": {"browInnerUp": 0.6, "browDownLeft": 0.3, "eyeWideLeft": 0.3, "eyeWideRight": 0.3, "mouthFrownLeft": 0.35, "mouthFrownRight": 0.35},
             "pleased": {"mouthSmileLeft": 0.4, "mouthSmileRight": 0.4, "browInnerUp": 0.1},
             "chatty": {"mouthSmileLeft": 0.5, "mouthSmileRight": 0.5, "jawOpen": 0.25, "browInnerUp": 0.3}})
AU_ADD.update({"dread": {"AU_01_InnerBrowRaiser": 0.7, "AU_04_BrowLowerer": 0.3, "AU_15_LipCornerDepressor": 0.5},
               "pleased": {"AU_12_LipCornerPuller": 0.5}, "chatty": {"AU_12_LipCornerPuller": 0.6, "AU_26_JawDrop": 0.3}})
OFFSTAGE = Vector((0, 0, -200))

# ---------------------------------------------------------------- helpers (from qr_scene4.py)
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
def emit_img_mat(name, im_path, strength=1.3):
    m, tx = img_mat(name, strength); tx.image = bpy.data.images.load(im_path, check_existing=True); return m
def paper_mat(name, im_path, rough=0.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(im_path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); bs.inputs["Roughness"].default_value = rough
    return m
def cached(key, make):
    p = os.path.join(UIC, "cs_" + key + ".png")
    if not os.path.exists(p): make().save(p)
    return p
SCREEN_KEY = {}
def show(tx, key, make):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "cs_" + key + ".png")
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
def head_of(c): return bone_world(c["arm"], "Bip01 Head")
def wear_head(obj, c, along):
    hd = bone_world(c["arm"], "Bip01 Head"); M = (c["arm"].matrix_world @ c["arm"].pose.bones["Bip01 Head"].matrix).to_3x3().normalized()
    up = (M @ Vector((1, 0, 0))).normalized(); obj.location = hd + up * along
    obj.rotation_euler = up.to_track_quat("Z", "Y").to_euler()
def grp(name): return empty(name)
def font_img(txt, size, fg, bg, w, h):
    im = Image.new("RGB", (w, h), bg); d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", size); d.text((w // 2, h // 2), txt, font=f, fill=fg, anchor="mm")
    return im

# ---------------------------------------------------------------- world + ROOM
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.32, 0.3, 0.42, 1); bg.inputs[1].default_value = 0.6
woodm = noise_mat("woodm", (0.32, 0.2, 0.12), (0.42, 0.28, 0.16), 9, 0.5)
box("floor", (8, 8, 0.1), (0, 0, -0.05), woodm)
wallm = mat("wallm", (0.78, 0.7, 0.6), 0.85)
box("backwall", (8, 0.15, 3.0), (0, 3.25, 1.5), wallm)
box("leftwall", (0.15, 8, 3.0), (-3.65, 0, 1.5), mat("wall2m", (0.7, 0.62, 0.55), 0.85))
box("window", (1.6, 0.04, 1.2), (1.4, 3.16, 1.7), emit_mat("winm", (0.35, 0.45, 0.85), 1.6))
for x_ in (0.6, 2.2): box(f"wframe{x_}", (0.06, 0.06, 1.3), (x_, 3.13, 1.7), mat("framem", (0.95, 0.95, 0.93), 0.5))
box("wframe_mid", (1.7, 0.06, 0.06), (1.4, 3.13, 1.7), mat("framem2", (0.95, 0.95, 0.93), 0.5))
box("frontwall", (8, 0.15, 3.0), (0, -3.6, 1.5), wallm)
box("rightwall", (0.15, 8, 3.0), (3.65, 0, 1.5), mat("wall3m", (0.74, 0.66, 0.58), 0.85))
box("ceiling", (8, 8, 0.1), (0, 0, 3.0), mat("ceilm", (0.92, 0.9, 0.86), 0.9))
box("ceil_lamp", (0.5, 0.5, 0.04), (0, 0.6, 2.94), emit_mat("ceillm", (1.0, 0.92, 0.8), 6))
lamp("ceil_light", "AREA", (0, 0.6, 2.85), 220, (1.0, 0.88, 0.72), 1.2, (0, 0.6, 0))
box("tvunit", (1.8, 0.45, 0.5), (0.3, -3.3, 0.25), mat("tvum", (0.3, 0.22, 0.15), 0.5))
box("tv", (1.3, 0.06, 0.75), (0.3, -3.35, 1.0), mat("tvm", (0.03, 0.03, 0.04), 0.15, 0.3))
box("frame1", (0.6, 0.03, 0.45), (-1.6, -3.5, 1.6), mat("fr1", (0.2, 0.35, 0.55), 0.6))
box("frame2", (0.4, 0.03, 0.55), (2.1, -3.5, 1.7), mat("fr2", (0.7, 0.45, 0.2), 0.6))
box("shelf", (0.9, 0.25, 0.04), (-1.6, -3.45, 1.1), mat("shm", (0.35, 0.25, 0.16), 0.5))
for i_, c_ in enumerate(((0.6, 0.2, 0.2), (0.2, 0.4, 0.6), (0.8, 0.7, 0.3))): box(f"book{i_}", (0.06, 0.18, 0.24), (-1.9 + i_ * 0.08, -3.45, 1.24), mat(f"bkm{i_}", c_, 0.7))
box("rframe", (0.03, 0.8, 0.6), (3.56, 0.6, 1.6), mat("rfr", (0.55, 0.3, 0.35), 0.6))
box("rug", (2.6, 1.8, 0.01), (0, 1.1, 0.005), noise_mat("rugm", (0.55, 0.15, 0.15), (0.65, 0.25, 0.2), 30))
# the couch (gray, faces -y), its front edge at y ~ 1.85
COUCH = grp("couch"); CO = Vector((0, 2.35, 0))
cm = mat("couchm", (0.27, 0.29, 0.33), 0.9); cdm = mat("couchdk", (0.2, 0.21, 0.25), 0.9)
box("c_seat", (2.0, 0.85, 0.42), (0, 0, 0.3), cm, bevel=0.06, parent=COUCH)
box("c_back", (2.0, 0.25, 0.55), (0, 0.33, 0.72), cdm, bevel=0.07, parent=COUCH)
for sx in (-1.05, 1.05): box(f"c_arm{sx}", (0.22, 0.9, 0.62), (sx, 0, 0.36), cdm, bevel=0.07, parent=COUCH)
for sx in (-0.5, 0.5): box(f"c_cush{sx}", (0.96, 0.78, 0.12), (sx, -0.04, 0.56), cm, bevel=0.05, parent=COUCH)
box("c_pillow", (0.4, 0.14, 0.35), (-0.6, 0.18, 0.78), mat("pillowm", (0.8, 0.55, 0.2), 0.9), bevel=0.05, rot=(0.2, 0, 0.15), parent=COUCH)
COUCH.location = CO
FREE = grp("freesign")       # line 24: the FREE sign taped to the couch
plane("free_face", 0.5, 0.3, paper_mat("freem", cached("free", lambda: font_img("FREE", 230, (200, 20, 30), (250, 245, 230), 900, 540)), 0.8), FREE)
FREE.rotation_euler = (math.radians(90), 0, 0); FREE_AT = CO + Vector((0.25, 0.19, 0.84))
box("ctable", (1.1, 0.6, 0.05), (0, 1.0, 0.42), mat("tablem", (0.45, 0.3, 0.18), 0.4))
for sx in (-0.5, 0.5):
    for sy in (0.75, 1.25): box(f"tleg{sx}{sy}", (0.05, 0.05, 0.4), (sx, sy, 0.2), mat("tlegm", (0.3, 0.2, 0.12), 0.5))
box("mug", (0.08, 0.08, 0.1), (-0.25, 1.0, 0.5), mat("mugm", (0.9, 0.9, 0.85), 0.3))
LMP = Vector((1.55, 2.6, 0)); tube("lamppole", LMP, LMP + Vector((0, 0, 1.5)), 0.02, mat("lpm", (0.1, 0.1, 0.1), 0.4))
cyl("lampshade", 0.22, 0.3, LMP + Vector((0, 0, 1.55)), emit_mat("shadem", (1.0, 0.85, 0.6), 4))
lamp("lamplight", "POINT", LMP + Vector((0, 0, 1.5)), 140, (1.0, 0.78, 0.5), 0.2)
# Christmas tree, back-left corner
_TR = Vector((-2.7, 2.4, 0)); _gm = mat("treem", (0.03, 0.22, 0.07), 0.8)
cyl("trunk", 0.06, 0.25, _TR + Vector((0, 0, 0.12)), mat("trunkm", (0.25, 0.14, 0.06), 0.8))
for i, (r_, z_) in enumerate(((0.6, 0.55), (0.46, 0.98), (0.3, 1.35))):
    bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=r_, radius2=0.02, depth=0.65, location=_TR + Vector((0, 0, z_))); _o = bpy.context.active_object; _o.data.materials.append(_gm)
sphere("star", 0.07, _TR + Vector((0, 0, 1.72)), emit_mat("starm", (1.0, 0.85, 0.3), 25))
_bulbs = [emit_mat(f"bulb{i}", c_, 30) for i, c_ in enumerate(((1, 0.15, 0.1), (1, 0.8, 0.2), (0.2, 1, 0.3), (0.2, 0.4, 1)))]
for i in range(28):
    a_ = i * 2.4; z_ = 0.3 + i * 0.045; r_ = 0.6 - z_ * 0.33
    sphere(f"tb{i}", 0.022, _TR + Vector((r_ * math.cos(a_), r_ * math.sin(a_), z_)), _bulbs[i % 4], seg=8)
lamp("treeglow", "POINT", _TR + Vector((0.4, -0.5, 1.0)), 40, (1.0, 0.7, 0.4), 0.3)
# the front door on the left wall, a clock above it
DOOR_C = Vector((-3.56, 0.2, 1.05))
box("door", (0.05, 0.95, 2.1), DOOR_C, mat("doorm", (0.55, 0.32, 0.2), 0.5), bevel=0.01)
sphere("knob", 0.035, DOOR_C + Vector((0.05, -0.35, -0.05)), mat("knobm", (0.85, 0.7, 0.3), 0.3, 0.9))
CLK_C = Vector((-3.55, 0.2, 2.45))
cyl("clockface", 0.22, 0.03, CLK_C, mat("clkm", (0.97, 0.97, 0.95), 0.4), rot=(0, math.radians(90), 0))
cyl("clockrim", 0.24, 0.02, CLK_C + Vector((-0.005, 0, 0)), mat("clkr", (0.1, 0.1, 0.12), 0.4), rot=(0, math.radians(90), 0))
HAND_H = empty("hand_h", CLK_C + Vector((0.03, 0, 0))); HAND_M = empty("hand_m", CLK_C + Vector((0.035, 0, 0)))
box("hh", (0.012, 0.02, 0.12), (0, 0, 0.05), mat("hhm", (0.1, 0.1, 0.1), 0.4), parent=HAND_H)
box("mh", (0.01, 0.014, 0.18), (0, 0, 0.08), mat("mhm", (0.1, 0.1, 0.1), 0.4), parent=HAND_M)
def clock(hours):   # 18:42 + hours
    HAND_M.rotation_euler = (math.radians(-(42 + 60 * hours) * 6), 0, 0); HAND_H.rotation_euler = (math.radians(-((6 + hours) * 30 + 21)), 0, 0)
clock(0)
lamp("room_key", "AREA", (1.5, -2.5, 2.8), 260, (1.0, 0.9, 0.8), 3.0, (0, 1.5, 0.8))
lamp("room_fill", "AREA", (-2.0, -1.5, 2.6), 120, (0.9, 0.85, 1.0), 3.0, (-1, 2, 0.5))
# the big FOR SALE sign that swings across the lens in frames 1-12
SALE = grp("salesign")
plane("sale_face", 0.9, 0.55, paper_mat("salem", cached("sale", lambda: (lambda im: (ImageDraw.Draw(im).text((450, 160), "FOR SALE", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 150), fill=(255, 255, 255), anchor="mm"), ImageDraw.Draw(im).text((450, 380), "$150", font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 210), fill=(255, 214, 60), anchor="mm"), im)[2])(Image.new("RGB", (900, 550), (200, 30, 40)))), 0.6), SALE, (0, -0.3, 0))
SALE.location = OFFSTAGE
# a cash envelope (line 12)
CASH = grp("cash")
box("cash_env", (0.18, 0.09, 0.012), (0, 0, 0), mat("envm", (0.95, 0.92, 0.82), 0.7), parent=CASH)
box("cash_bills", (0.16, 0.075, 0.006), (0, 0.012, 0.007), mat("billm", (0.35, 0.6, 0.35), 0.6), parent=CASH)
CASH.location = OFFSTAGE

# ---------------------------------------------------------------- DEN (x=+30): the fake buyer
DX = Vector((30, 0, 0))
box("d_floor", (6, 6, 0.1), DX + Vector((0, 0, -0.05)), mat("dfm", (0.12, 0.12, 0.14), 0.7))
box("d_wall", (6, 0.15, 3.0), DX + Vector((0, 1.6, 1.5)), brick_mat("dbrick", (0.25, 0.14, 0.12), (0.2, 0.12, 0.1), (0.35, 0.33, 0.3), 6.0))
box("d_wall2", (0.15, 6, 3.0), DX + Vector((1.8, 0, 1.5)), mat("dw2", (0.2, 0.2, 0.24), 0.8))
box("d_ceil", (6, 6, 0.1), DX + Vector((0, 0, 2.9)), mat("dceil", (0.15, 0.15, 0.17), 0.9))
box("d_wall3", (0.15, 6, 3.0), DX + Vector((-1.9, 0, 1.5)), mat("dw3", (0.2, 0.2, 0.24), 0.8))
box("desk", (1.4, 0.7, 0.05), DX + Vector((0, 1.0, 0.76)), mat("deskm", (0.18, 0.13, 0.1), 0.5))
for sx in (-0.65, 0.65): box(f"dleg{sx}", (0.05, 0.6, 0.74), DX + Vector((sx, 1.0, 0.37)), mat("dlegm", (0.1, 0.1, 0.1), 0.5))
LAP = grp("laptop"); LAP.location = DX + Vector((-0.25, 1.05, 0.79))
box("lap_base", (0.36, 0.25, 0.015), (0, 0, 0.007), mat("lapm", (0.15, 0.15, 0.17), 0.3, 0.6), parent=LAP)
LAPS = grp("lap_lid"); LAPS.parent = LAP; LAPS.location = (0, 0.12, 0.012); LAPS.rotation_euler = (math.radians(-15), 0, 0)
box("lap_lid_b", (0.36, 0.01, 0.24), (0, 0.006, 0.12), mat("lapm2", (0.15, 0.15, 0.17), 0.3, 0.6), parent=LAPS)
_lm, LAP_TX = img_mat("lapscr", 2.2); _ls = plane("lap_screen", 0.33, 0.21, _lm, LAPS, (0, -0.001, 0.12)); _ls.rotation_euler = (math.radians(90), 0, math.radians(180))
box("monitor", (0.6, 0.04, 0.36), DX + Vector((0.35, 1.3, 1.1)), emit_mat("monm", (0.25, 0.45, 0.9), 2.5))
box("can", (0.06, 0.06, 0.12), DX + Vector((0.45, 0.85, 0.85)), mat("canm", (0.7, 0.1, 0.1), 0.3, 0.6))
lamp("d_mon", "AREA", DX + Vector((0.2, 0.9, 1.4)), 90, (0.45, 0.6, 1.0), 0.8, DX + Vector((0, -0.3, 1.2)))
lamp("d_key", "AREA", DX + Vector((-1.6, -1.2, 2.4)), 180, (1.0, 0.7, 0.45), 2.0, DX + Vector((0, 0.6, 1.0)))
lamp("d_rim", "SPOT", DX + Vector((1.2, 1.4, 2.4)), 260, (0.6, 0.7, 1.0), 0.3, DX + Vector((0, 0.2, 1.4)))
KEY = grp("goldkey")         # line 7: the key
_km = mat("keym", (1.0, 0.75, 0.2), 0.25, 1.0)
bpy.ops.mesh.primitive_torus_add(major_radius=0.05, minor_radius=0.014, location=(0, 0, 0)); _t = bpy.context.active_object; _t.data.materials.append(_km); _t.parent = KEY; _t.rotation_euler = (math.radians(90), 0, 0)
cyl("key_shaft", 0.011, 0.16, (0.13, 0, 0), _km, rot=(0, math.radians(90), 0), parent=KEY)
for i, x_ in enumerate((0.17, 0.2)): box(f"key_tooth{i}", (0.014, 0.008, 0.04 - i * 0.012), (x_, 0, -0.022), _km, parent=KEY)
KEY.location = OFFSTAGE
lamp("key_glow", "POINT", OFFSTAGE, 8, (1.0, 0.85, 0.5), 0.1)

# ---------------------------------------------------------------- HOME2 (x=-30): another kitchen
KX = Vector((-30, 0, 0))
box("k_floor", (6, 6, 0.1), KX + Vector((0, 0, -0.05)), noise_mat("kfm", (0.75, 0.75, 0.72), (0.65, 0.65, 0.62), 20, 0.4))
box("k_wall", (6, 0.15, 3.0), KX + Vector((0, 1.6, 1.5)), mat("kwm", (0.55, 0.7, 0.68), 0.8))
box("k_wall2", (0.15, 6, 3.0), KX + Vector((-1.8, 0, 1.5)), mat("kw2m", (0.62, 0.74, 0.72), 0.8))
box("k_ceil", (6, 6, 0.1), KX + Vector((0, 0, 3.0)), mat("kceil", (0.92, 0.92, 0.9), 0.9))
box("k_wall3", (0.15, 6, 3.0), KX + Vector((2.6, 0, 1.5)), mat("kw3m", (0.62, 0.74, 0.72), 0.8))
box("counter", (2.4, 0.6, 0.9), KX + Vector((0.2, 1.2, 0.45)), mat("ctrm", (0.9, 0.9, 0.88), 0.5))
box("ctop", (2.45, 0.65, 0.04), KX + Vector((0.2, 1.2, 0.92)), mat("ctopm", (0.25, 0.25, 0.28), 0.3))
box("cabinet", (2.4, 0.35, 0.7), KX + Vector((0.2, 1.35, 2.0)), mat("cabm", (0.85, 0.85, 0.82), 0.5))
box("k_window", (1.0, 0.04, 0.8), KX + Vector((-1.0, 1.52, 1.5)), emit_mat("kwinm", (0.4, 0.5, 0.85), 1.6))
box("plant", (0.18, 0.18, 0.18), KX + Vector((1.1, 1.15, 1.03)), mat("potm", (0.7, 0.35, 0.2), 0.7))
sphere("plantleaf", 0.17, KX + Vector((1.1, 1.15, 1.25)), mat("leafm", (0.15, 0.45, 0.15), 0.8))
BREAD = grp("breadmaker")    # line 22: Mom's bread maker on the counter
box("bm_body", (0.34, 0.26, 0.3), (0, 0, 0.15), mat("bmm", (0.92, 0.92, 0.94), 0.3), bevel=0.03, parent=BREAD)
box("bm_lid", (0.3, 0.22, 0.03), (0, 0, 0.31), mat("bml", (0.6, 0.6, 0.65), 0.3), bevel=0.01, parent=BREAD)
box("bm_panel", (0.16, 0.01, 0.07), (0, -0.131, 0.2), emit_mat("bmp", (0.3, 0.8, 1.0), 2), parent=BREAD)
plane("bm_tag", 0.16, 0.08, paper_mat("bmtag", cached("tag40", lambda: font_img("$40", 120, (200, 20, 30), (255, 250, 230), 400, 200)), 0.7), BREAD, (0.2, -0.13, 0.36))
BREAD.children[-1].rotation_euler = (math.radians(90), 0, math.radians(-10))
BREAD.location = KX + Vector((-0.35, 1.15, 0.94))
lamp("k_key", "AREA", KX + Vector((1.5, -1.8, 2.6)), 260, (1.0, 0.92, 0.82), 3.0, KX + Vector((0, 1.0, 1.0)))
lamp("k_fill", "AREA", KX + Vector((-1.4, -1.2, 2.2)), 110, (0.9, 0.9, 1.0), 2.0, KX + Vector((0, 1, 1)))

# ---------------------------------------------------------------- cast
YOU = load_char("Female_Adult_01", True, "tex")
FAKE = load_char("Male_Adult_01", False, "tex")     # the fake buyer, hood up, face unseen
REAL = load_char("Male_Adult_06", False, "tex")     # line 12: a real buyer
VIC = load_char("Female_Adult_08", False, "tex")    # line 9: the stranger he rips off
NB = load_char("Female_Adult_02", False, "tex")     # line 19: a neighbour
MOM = load_char("Female_Adult_04", True, "tex")     # lines 21-23
HOOD = empty("hood"); sphere("hood_cap", 0.125, (0, 0.0, 0.02), mat("hoodm", (0.025, 0.025, 0.03), 0.9), seg=20, parent=HOOD); HOOD.children[0].scale = (1.0, 1.05, 0.85)
PH, PH_TX = make_phone("yphone", (0.85, 0.45, 0.6))      # You's phone (pink case) on every You shot
PH2, PH2_TX = make_phone("ophone", (0.12, 0.12, 0.14))   # everyone else's phone
CAST = (YOU, FAKE, REAL, VIC, NB, MOM)

# ---------------------------------------------------------------- key times
T_SALE = 0.0
T_MSG = W("L01", "messages")
T_CODE = W("L03", "code")
T_SEND = W("L04", "send")
T_NEVER = W("L05", "never")
T_KEY = W("L07", "key")
T_STOP = W("L11", "stop")
T_EVER = W("L13", "ever")

# ---------------------------------------------------------------- poses
YOU_AT = Vector((0.55, 0.55, 0)); H_YOU = 180.0 + 20      # by the coffee table, facing the couch side, three-quarter to the lens
def idle_hands(c):
    F, R = body_frame(c); ch = bone_world(c["arm"], "Bip01 Spine2")
    for sd, s_ in (("L", -1), ("R", 1)): hand_to(c, sd, ch + R * 0.2 * s_ + Vector((0, 0, -0.4)), (0, 0, -0.4))
def holder(c, key, ph, tx, pos, h_, screen, raise_=0.0, face=None, look=None, clip=None, t=0.0, two=False):
    clip = clip or ("m_idle_neutral_01" if c["name"].startswith("Male") else "f_idle_neutral_01")
    drive(c, key, pos, h_, clip, t); bpy.context.view_layer.update()
    hd = head_of(c); F, R = body_frame(c); ch = bone_world(c["arm"], "Bip01 Spine2")
    low = ch + F * 0.32 + R * 0.08 + Vector((0, 0, 0.02)); hi = hd + F * 0.36 + R * 0.06 + Vector((0, 0, -0.12))
    hold(c, "R", ph, low.lerp(hi, raise_), hd + Vector((0, 0, 0.02)))
    if two:
        n, up, axR = phone_frame(ph); hand_to(c, "L", ph.location - axR * 0.05 - n * 0.025 - up * 0.04, (0, 0, -0.6), fingers=axR * 0.7 - n * 0.7 + up * 0.2, across=-up)
    else: hand_to(c, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    if screen: show(tx, screen[0], screen[1])
    look_at(c, look if look is not None else ph.location, 0.9)
    if c.get("face") is not None: set_face(c, t, c["name"], face or [[0, "focused", 0.8]], lips=False)
def you(t, screen, raise_=0.0, face=None, look=None, pos=None, h_=None, two=False):
    holder(YOU, "YOU", PH, PH_TX, pos or YOU_AT, H_YOU if h_ is None else h_, screen, raise_, face, look, t=t, two=two)

def a_open(t, camp=None):      # line 1: the sign swings through the lens, You with the listing
    p_ = ramp(t, T_MSG - 0.2, E["L01"]); you(t, (f"list{int(p_ * 20)}", lambda: UI.listing(p_)), face=[[0, "pleased", 0.9]])
    k = clamp(t / 0.55)
    if t < 0.75 and camp is not None:
        F_ = (head_of(YOU) - camp).normalized(); R_ = F_.cross(Vector((0, 0, 1))).normalized()
        SALE.location = camp + F_ * 0.75 + R_ * lerp(0.75, -1.1, ease(k)) + Vector((0, 0, lerp(0.45, 0.1, k)))
        SALE.rotation_euler = (-F_).to_track_quat("Z", "Y").to_euler(); SALE.rotation_euler.y += math.radians(lerp(-35, 25, k))
def a_list(t, camp=None):
    p_ = ramp(t, T_MSG - 0.2, E["L01"]); you(t, (f"list{int(p_ * 20)}", lambda: UI.listing(p_)), raise_=0.3)
def a_chat(stage, t0, t1):
    def f(t, camp=None):
        p_ = ramp(t, t0, t1); you(t, (f"chat{stage}_{int(p_ * 20)}", lambda: UI.chat(stage, p_)), raise_=0.3)
    return f
def a_fake_type(t, camp=None):   # line 2: the buyer typing, hood up, his laptop open
    p_ = ramp(t, S["L02"], E["L02"]); holder(FAKE, "FAKE", PH2, PH2_TX, DX + Vector((0.0, 0.45, 0)), 180.0, (f"fchat{int(p_ * 20)}", lambda: UI.chat(1, p_)), two=True, t=t)
    show(LAP_TX, "lap_list", lambda: UI.listing(1.0).resize((1080, 680)) if False else UI.listing(1.0)); bpy.context.view_layer.update(); wear_head(HOOD, FAKE, 0.08)
def a_sms(t, camp=None):
    p_ = ramp(t, T_CODE - 0.15, T_CODE + 0.6); you(t, (f"sms{int(p_ * 20)}", lambda: UI.code_sms(p_)), raise_=0.4)
def a_shrug(t, camp=None):
    you(t, ("chat2_20", lambda: UI.chat(2, 1.0)), face=[[0, "pleased", 1.0]], look=camp)
def a_send(t, camp=None):
    p_ = ramp(t, T_SEND - 0.6, E["L04"] + 0.2); you(t, (f"chat3_{int(p_ * 20)}", lambda: UI.chat(3, p_)), raise_=0.3, two=True)
def a_wait(t, camp=None):        # line 5: the door stays shut, the clock runs, she waits by the couch
    h = 5.0 * ramp(t, S["L05"] - 0.1, E["L05"] + 0.2); clock(h)
    you(t, (f"ghost{int(ramp(t, S['L05'], E['L05']) * 20)}", lambda: UI.ghosted(ramp(t, S['L05'], E['L05']))), pos=Vector((0.9, 1.3, 0)), h_=hdg(DOOR_C - Vector((0.9, 1.3, 0))) + 25,
        face=[[0, "focused", 0.6], [T_NEVER, "dread", 0.8]], look=DOOR_C)
def a_ghost(t, camp=None):
    p_ = ramp(t, S["L05"], E["L05"] + 0.2); you(t, (f"ghost{int(p_ * 20)}", lambda: UI.ghosted(p_)), raise_=0.3)
def a_proof(t, camp=None):
    you(t, ("sms20", lambda: UI.code_sms(1.0)), raise_=0.15, face=[[0, "dread", 1.0]])
def a_key(t, camp=None):         # line 7: on his phone the code is accepted; a gold key spins up beside it
    p_ = ramp(t, S["L07"] + 0.1, E["L07"]); holder(FAKE, "FAKE", PH2, PH2_TX, DX + Vector((0.0, 0.45, 0)), 180.0, (f"link{int(p_ * 20)}", lambda: UI.linked(p_)), raise_=0.3, t=t)
    bpy.context.view_layer.update(); wear_head(HOOD, FAKE, 0.08)
    n, up, axR = phone_frame(PH2); k = ramp(t, T_KEY - 0.15, T_KEY + 0.3)
    KEY.location = PH2.location + axR * 0.13 + n * 0.05 + up * (0.02 + 0.03 * k); KEY.scale = (0.2 + 0.8 * k,) * 3
    KEY.rotation_euler = (math.radians(90), 0, t * 3.0); bpy.data.objects["key_glow"].location = KEY.location + n * 0.08
def a_den(t, camp=None):
    holder(FAKE, "FAKE", PH2, PH2_TX, DX + Vector((0.0, 0.45, 0)), 180.0, ("link20", lambda: UI.linked(1.0)), raise_=0.2, t=t)
    show(LAP_TX, "lap_link", lambda: UI.linked(1.0)); bpy.context.view_layer.update(); wear_head(HOOD, FAKE, 0.08)
def a_scamout(t, camp=None):
    p_ = ramp(t, S["L09"], W("L09", "hiding")); holder(FAKE, "FAKE", PH2, PH2_TX, DX + Vector((0.0, 0.45, 0)), 180.0, (f"out{int(p_ * 20)}", lambda: UI.scam_out(p_)), raise_=0.3, t=t, two=True)
    bpy.context.view_layer.update(); wear_head(HOOD, FAKE, 0.08)
VIC_AT = KX + Vector((0.3, 0.45, 0))
def a_victim(t, camp=None):      # line 9: a stranger gets his text from the number tied to yours
    holder(VIC, "VIC", PH2, PH2_TX, VIC_AT, -15.0, ("vic", lambda: (lambda im: im)(UI.scam_out(0.2))), raise_=0.6, t=t)
def a_accounts(t, camp=None):
    p_ = ramp(t, W("L10", "open") - 0.3, E["L10"] + 0.1); holder(FAKE, "FAKE", PH2, PH2_TX, DX + Vector((0.0, 0.45, 0)), 180.0, (f"acc{int(p_ * 20)}", lambda: UI.accounts(p_)), raise_=0.3, t=t)
    bpy.context.view_layer.update(); wear_head(HOOD, FAKE, 0.08)
def a_stop(t, camp=None):
    you(t, ("sms20", lambda: UI.code_sms(1.0)), face=[[0, "shock", 0.8]], look=camp)
DOOR_IN = DOOR_C + Vector((0.9, -0.1, -1.05))
def a_real(t, camp=None):        # line 12: a real buyer at the door hands over cash; no code
    drive(REAL, "REAL", DOOR_IN, hdg(Vector((1, 0.35, 0))), "m_idle_neutral_01", t); bpy.context.view_layer.update()
    F, R = body_frame(REAL); ch = bone_world(REAL["arm"], "Bip01 Spine2")
    pos = DOOR_IN + Vector((0.95, 0.35, 0)); drive(YOU, "YOUR", pos, hdg(DOOR_IN - pos), "f_idle_neutral_01", t); bpy.context.view_layer.update()
    Fy, Ry = body_frame(YOU); chy = bone_world(YOU["arm"], "Bip01 Spine2")
    mid = (ch + chy) / 2 + Vector((0, 0, 0.0)); k = ramp(t, S["L12"] + 0.2, W("L12", "buy"))
    hp = (ch + R * 0.1 + F * 0.25).lerp(mid, k); hand_to(REAL, "R", hp, (0, 0, -0.5)); hand_to(REAL, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    CASH.location = hp + Vector((0, 0, 0.03)); CASH.rotation_euler = (0, 0, math.radians(hdg(Fy)))
    hand_to(YOU, "L", (chy - Ry * 0.2 + Vector((0, 0, -0.4))).lerp(mid + Fy * -0.05, ramp(t, W("L12", "buy") - 0.4, W("L12", "buy"))), (0, 0, -0.5))
    hand_to(YOU, "R", chy + Ry * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4)); look_at(REAL, head_of(YOU), 0.9); look_at(YOU, head_of(REAL), 0.9)
    set_face(YOU, t, "YOU", [[0, "pleased", 1.0]], lips=False)
def a_onlyyou(t, camp=None):
    p_ = ramp(t, S["L13"] + 0.1, W("L13", "so")); you(t, (f"only{int(p_ * 20)}", lambda: UI.only_you(p_)), raise_=0.4)
def a_dont(t, camp=None):
    x = ramp(t, W("L13", "share") - 0.25, T_EVER + 0.2); you(t, (f"strike{int(x * 20)}", lambda: UI.code_sms(1.0, x)), raise_=0.4)
def a_ftc(t, camp=None):
    p_ = ramp(t, W("L14", "scam") - 0.4, E["L14"]); you(t, (f"ftc{int(p_ * 20)}", lambda: UI.ftc_card(p_)), raise_=0.3)
def a_reclaim(t, camp=None):
    p_ = ramp(t, W("L15", "use") - 0.1, E["L15"] + 0.1); you(t, (f"recl{int(p_ * 20)}", lambda: UI.reclaim(p_)), raise_=0.3, two=True)
def a_report(t, camp=None):
    p_ = ramp(t, S["L16"] + 0.2, E["L16"]); you(t, (f"rep{int(p_ * 20)}", lambda: UI.report(p_)), raise_=0.3, two=True)
def a_empty(t, camp=None): pass
def a_same_code(t, camp=None):
    you(t, ("sms20", lambda: UI.code_sms(1.0)), raise_=0.4)
NB_AT = KX + Vector((0.7, 0.45, 0))
def a_neighbor(t, camp=None):
    p_ = ramp(t, S["L17"] + 0.1, E["L17"]); holder(NB, "NB", PH2, PH2_TX, NB_AT, 15.0, (f"nb{int(p_ * 20)}", lambda: UI.neighbor(p_)), raise_=0.5, t=t, two=True)
def a_notyou(t, camp=None):
    you(t, None, face=[[0, "pleased", 1.0]], look=camp); PH.location = OFFSTAGE; idle_hands(YOU)
def a_share(t, camp=None):
    p_ = ramp(t, S["L19"] + 0.2, W("L19", "tell")); you(t, (f"share{int(p_ * 20)}", lambda: UI2.share_mom(p_)), raise_=0.3)
MOM_AT = KX + Vector((0.2, 0.5, 0))
def a_mom(t, camp=None):
    tl_ = W("L19", "like"); fo = W("L19", "follow"); p_ = 0.1 if t < tl_ - 0.1 else (0.3 if t < fo else min(1.0, 0.62 + (t - fo) * 0.6))
    holder(MOM, "MOM", PH2, PH2_TX, MOM_AT, -20.0, (f"mom{int(p_ * 40)}", lambda: UI.mom_like(p_)), t=t, face=[[0, "pleased", 0.6], [tl_, "pleased", 1.0]])
def a_mom_sell(t, camp=None):
    p_ = ramp(t, S["L20"] + 0.3, E["L21"]); holder(MOM, "MOM", PH2, PH2_TX, MOM_AT, -20.0, (f"msell{int(p_ * 20)}", lambda: UI.mom_sell(p_)), raise_=0.2, t=t,
                                                 face=[[0, "pleased", 0.8], [S["L21"], "chatty", 1.0]], look=BREAD.location if t < S["L21"] else None)
def a_mycouch(t, camp=None):     # line 24: the FREE sign on the couch, You beside it with the listing
    p_ = ramp(t, S["L22"] + 0.3, W("L22", "nobody")); FREE.location = FREE_AT
    you(t, (f"myc{int(p_ * 20)}", lambda: UI.my_couch(p_)), pos=CO + Vector((1.45, -0.55, 0)), h_=hdg(Vector((-0.6, -1, 0))), face=[[0, "pleased", 0.4], [W("L22", "nobody"), "dread", 1.0]], look=camp if t > W("L22", "nobody") else None)
def a_tease(t, camp=None):
    p_ = ramp(t, S["L23"], E["L23"]); you(t, (f"call{int(p_ * 30)}", lambda: UI.bank_call(p_)), raise_=0.35, face=[[0, "dread", 0.8]])

# ---------------------------------------------------------------- cameras
def cam_of(p, tg, lens, foc): return p, tg, lens, foc
def c_rush(t):        # frames 1-12: low and fast from the rug up to her, the couch behind
    u = 1 - (1 - clamp(t / 1.4)) ** 3; hd = head_of(YOU)
    p = Vector((1.55, 2.05, 0.55)).lerp(Vector((0.62, 1.42, 1.42)), u); return cam_of(p, hd.lerp(PH.location, 0.45) + Vector((0, 0, -0.05)), lerp(22, 30, u), hd)
def c_phone(t0, t1, d0=0.24, d1=0.19, side=0.07, ph=None):
    def f(t):
        P = ph or PH; u = ramp(t, t0, t1); n, up, axR = phone_frame(P)
        return cam_of(P.location + n * lerp(d0, d1, u) + axR * side + up * 0.02, P.location + up * 0.06, 30, P.location)
    return f
def c_face(c, t0, t1, d0=0.9, d1=0.7, snap=False, side=0.1):
    def f(t):
        u = ramp(t, t0, t0 + 0.25) if snap else ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd + F * lerp(d0, d1, ease(u)) + R * side + Vector((0, 0, -0.1)), hd + Vector((0, 0, -0.12)), 32, hd + F * 0.1)
    return f
def c_ots(c, ph, t0, t1):
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd - F * 0.3 + R * 0.22 + Vector((0, 0, 0.1)) + F * 0.1 * u, ph.location + Vector((0, 0, 0.12)), lerp(32, 36, u), ph.location)
    return f
def c_den(t0, t1):     # the den from the side: hood, phone glow, laptop, monitor
    def f(t):
        u = ramp(t, t0, t1); return cam_of((DX + Vector((1.25, -1.1, 1.55))).lerp(DX + Vector((1.0, -0.85, 1.5)), u), head_of(FAKE) + Vector((-0.05, 0.1, -0.35)), 28, head_of(FAKE))
    return f
def c_den_back(t0, t1):   # behind his shoulder: the phone in his hands, the laptop beyond; no face
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(FAKE); F, R = body_frame(FAKE)
        return cam_of(hd - F * lerp(0.6, 0.45, u) + R * 0.3 + Vector((0, 0, 0.12)), PH2.location + Vector((0, 0, 0.0)), 30, PH2.location)
    return f
def c_wait(t):         # wide: the door, the clock spinning, You waiting beside the couch
    u = ramp(t, S["L05"] - 0.1, S["L06"]); return cam_of(Vector((2.4, -1.6, 1.6)).lerp(Vector((2.1, -1.3, 1.55)), u), Vector((-1.6, 1.0, 1.25)), 22, Vector((-1.0, 0.8, 1.2)))
def c_real(t):         # the door: a real buyer hands over cash
    u = ramp(t, S["L12"] - 0.1, S["L13"]); m_ = DOOR_IN + Vector((0.48, 0.17, 1.2))
    return cam_of((m_ + Vector((0.7, -1.8, 0.1))).lerp(m_ + Vector((0.55, -1.5, 0.05)), u), m_ + Vector((0, 0, -0.15)), 26, m_)
def c_couch(t0, t1):   # line 18 "same couch": the couch, slow push
    def f(t):
        u = ramp(t, t0, t1); return cam_of((CO + Vector((0.5, -2.2, 0.9))).lerp(CO + Vector((0.35, -1.8, 0.85)), u), CO + Vector((0, 0, 0.5)), 28, CO)
    return f
def c_kitchen(c, t0, t1, d0=1.4, d1=1.15):   # someone else's kitchen, three-quarter on her and her phone
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd + F * lerp(d0, d1, u) + R * 0.45 + Vector((0, 0, -0.15)), hd.lerp(PH2.location, 0.4) + Vector((0, 0, -0.05)), 28, hd)
    return f
def c_bread(t):        # Mom, the bread maker with its $40 tag in the foreground
    u = ramp(t, S["L20"] - 0.1, W("L20", "this")); b_ = BREAD.location + Vector((0, 0, 0.18))
    return cam_of((b_ + Vector((-0.75, -0.95, 0.3))).lerp(b_ + Vector((-0.6, -0.8, 0.28)), u), b_.lerp(head_of(MOM), 0.4), 26, b_)
def c_mycouch(t):
    u = ramp(t, S["L22"] - 0.1, W("L22", "nobody")); m_ = CO + Vector((1.1, -0.5, 0.95))
    return cam_of((m_ + Vector((0.4, -2.3, 0.2))).lerp(m_ + Vector((0.3, -1.9, 0.15)), u), m_ + Vector((0, 0, -0.1)), 26, m_)

# ---------------------------------------------------------------- shots: (id, t0, t1, action, camera)
L = lambda i: f"L{i:02d}"
SHOTS = [("rush", -1, 1.4, a_open, c_rush),
         ("list", 1.4, S["L02"] - 0.1, a_list, c_phone(1.4, S["L02"], 0.26, 0.2)),
         ("den_type", S["L02"] - 0.1, W("L02", "real") - 0.1, a_fake_type, c_den(S["L02"], S["L03"])),
         ("chat1", W("L02", "real") - 0.1, S["L03"] - 0.1, a_chat(1, S["L02"], E["L02"]), c_ots(YOU, PH, S["L02"], S["L03"])),
         ("sms", S["L03"] - 0.1, W("L03", "asks") - 0.1, a_sms, c_phone(S["L03"], W("L03", "asks"), 0.25, 0.2, -0.06)),
         ("chat2", W("L03", "asks") - 0.1, S["L04"] - 0.1, a_chat(2, W("L03", "asks") - 0.2, E["L03"]), c_phone(W("L03", "asks"), S["L04"], 0.26, 0.22)),
         ("shrug", S["L04"] - 0.1, T_SEND - 0.25, a_shrug, c_face(YOU, S["L04"] - 0.1, T_SEND, 0.95, 0.75)),
         ("send", T_SEND - 0.25, S["L05"] - 0.1, a_send, c_phone(T_SEND - 0.25, S["L05"], 0.25, 0.2, 0.06)),
         ("wait", S["L05"] - 0.1, W("L05", "couch") - 0.1, a_wait, c_wait),
         ("ghost", W("L05", "couch") - 0.1, S["L06"] - 0.1, a_ghost, c_phone(W("L05", "couch"), S["L06"], 0.25, 0.21)),
         ("proof", S["L06"] - 0.1, S["L07"] - 0.1, a_proof, c_face(YOU, S["L06"] - 0.1, S["L07"], 1.1, 0.8, side=0.2)),
         ("key", S["L07"] - 0.1, S["L08"] - 0.1, a_key, c_phone(S["L07"], S["L08"], 0.3, 0.24, 0.1, PH2)),
         ("den", S["L08"] - 0.1, S["L09"] - 0.1, a_den, c_den(S["L08"], S["L09"])),
         ("scamout", S["L09"] - 0.1, W("L09", "hiding") - 0.1, a_scamout, c_den_back(S["L09"], W("L09", "hiding"))),
         ("victim", W("L09", "hiding") - 0.1, S["L10"] - 0.1, a_victim, c_kitchen(VIC, W("L09", "hiding"), S["L10"])),
         ("den2", S["L10"] - 0.1, S["L10"] + 0.45, a_accounts, c_den(S["L10"] - 0.1, S["L10"] + 0.45)),   # QC pass 2: phone close-up opened dark
         ("accounts", S["L10"] + 0.45, S["L11"] - 0.1, a_accounts, c_phone(S["L10"], S["L11"], 0.26, 0.2, 0.0, PH2)),
         ("stop", S["L11"] - 0.1, S["L12"] - 0.1, a_stop, c_face(YOU, S["L11"] - 0.1, S["L12"], 1.3, 0.62, snap=True)),
         ("real", S["L12"] - 0.1, S["L13"] - 0.1, a_real, c_real),
         ("onlyyou", S["L13"] - 0.1, W("L13", "so") - 0.1, a_onlyyou, c_phone(S["L13"], W("L13", "so"), 0.25, 0.2, -0.06)),
         ("dont", W("L13", "so") - 0.1, S["L14"] - 0.1, a_dont, c_ots(YOU, PH, W("L13", "so"), S["L14"])),
         ("ftc", S["L14"] - 0.1, S["L15"] - 0.1, a_ftc, c_phone(S["L14"], S["L15"], 0.26, 0.2)),
         ("reclaim", S["L15"] - 0.1, S["L16"] - 0.1, a_reclaim, c_phone(S["L15"], S["L16"], 0.25, 0.2, -0.07)),
         ("report", S["L16"] - 0.1, S["L17"] - 0.1, a_report, c_phone(S["L16"], S["L17"], 0.25, 0.2)),
         ("neighbor", S["L17"] - 0.1, W("L17", "sending") - 0.05, a_neighbor, c_kitchen(NB, S["L17"], W("L17", "sending"))),
         ("nbphone", W("L17", "sending") - 0.05, S["L18"] - 0.1, a_neighbor, c_phone(W("L17", "sending"), S["L18"], 0.25, 0.21, 0.0, PH2)),
         ("notyou", S["L18"] - 0.1, S["L19"] - 0.1, a_notyou, c_face(YOU, S["L18"] - 0.1, S["L19"], 0.8, 0.66)),
         ("share", S["L19"] - 0.1, W("L19", "tell") - 0.05, a_share, c_ots(YOU, PH, S["L19"], W("L19", "tell"))),
         ("mom_face", W("L19", "tell") - 0.05, W("L19", "like") - 0.15, a_mom, c_kitchen(MOM, W("L19", "tell"), W("L19", "like"), 1.0, 0.85)),
         ("mom_phone", W("L19", "like") - 0.15, S["L20"] - 0.1, a_mom, c_phone(W("L19", "like"), S["L20"], 0.26, 0.21, 0.0, PH2)),
         ("bread", S["L20"] - 0.1, W("L20", "this") + 0.3, a_mom_sell, c_bread),
         ("mom_sell", W("L20", "this") + 0.3, S["L21"] - 0.1, a_mom_sell, c_phone(W("L20", "this"), S["L21"], 0.26, 0.21, 0.0, PH2)),
         ("mom_talk", S["L21"] - 0.1, W("L21", "please") - 0.3, a_mom_sell, c_kitchen(MOM, S["L21"], W("L21", "please"), 0.95, 0.8)),
         ("mom_please", W("L21", "please") - 0.3, S["L22"] - 0.1, a_mom_sell, c_phone(W("L21", "please") - 0.3, S["L22"], 0.25, 0.22, 0.0, PH2)),
         ("mycouch", S["L22"] - 0.1, W("L22", "nobody") - 0.1, a_mycouch, c_mycouch),
         ("nobody", W("L22", "nobody") - 0.1, S["L23"] - 0.1, a_mycouch, c_face(YOU, W("L22", "nobody") - 0.1, S["L23"], 0.9, 0.72)),
         ("tease", S["L23"] - 0.1, T_END + 1, a_tease, c_phone(S["L23"], T_END, 0.27, 0.2, 0.05))]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    for c in CAST: place_arm(c, OFFSTAGE, 0)
    for o in (SALE, CASH, KEY, FREE, HOOD, PH, PH2): o.location = OFFSTAGE
    bpy.data.objects["key_glow"].location = OFFSTAGE; clock(0)
    act(t, camp); bpy.context.view_layer.update()
    return name

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.01; cam.data.clip_end = 300
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 40; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
CLOSE = ("list", "chat1", "sms", "chat2", "send", "ghost", "key", "scamout", "accounts", "onlyyou", "dont", "ftc", "reclaim", "report", "same3", "nbphone", "share", "mom_phone", "mom_sell", "mom_please", "tease")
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
    if os.environ.get("CS_DEBUG"): print("CAM", tuple(round(v, 2) for v in cam.location), "lens", cam.data.lens, "FAKE", tuple(round(v, 2) for v in head_of(FAKE)), flush=True)
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = os.path.join(ROOT, "build", "code_sale_test"); os.makedirs(od, exist_ok=True)
    for name, t0, t1, *_ in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}.png"))
else:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True); f0, f1 = a.frames
    print(f"code sale: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END + 1)):
        p = os.path.join(od, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
