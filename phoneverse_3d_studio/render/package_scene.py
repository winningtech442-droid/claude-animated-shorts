"""package_scene.py: Phoneverse EP2 "The Missed Package Text", the full video (lines L01-L23, 66.6 s). Built on qr_scene4.py.
Blender 5 / bpy, Cycles CPU, the series rig (rig.py). Timed to drafts/phoneverse-package/audio/fit (Puck VO, narrator off camera,
so no lip sync). Phone UI exists only on phone screens (package_ui.py). Chips, captions, emoji, sound: compose_package.py.

Set: one suburban street on Christmas Eve at dusk. Road along X (y -9..-3), sidewalk to y -1.8, lawns, house fronts at y=3.2
facing -y: You's house (door at x=0, porch x -2.5..2.5), the neighbour's (door x=7.5), Mom's (door x=-8). Houses across the road
at y=-12. A mailbox at the kerb, two streetlights, a white mail van.
Cast: YOU (Female_Adult_01, the pink dress), the SCAMMER (Male_Adult_01, hood up, face never shown, across the road),
the NEIGHBOUR (Male_Adult_03), MOM (Female_Adult_04), a second neighbour (Female_Adult_12) for "all over town".

  .venv/bin/python render/package_scene.py --test --samples 6     # one still per shot -> build/package_test/
  .venv/bin/python render/package_scene.py --frames 0 1600        # a range (resumable) -> build/package/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-package", "audio", "fit")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403
import package_ui as UI
from PIL import Image, ImageDraw, ImageFont

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--frames", nargs=2, type=int); ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--out", default="build/package"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
ap.add_argument("--testdir", default="build/package_test")
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TLR = json.load(open(os.path.join(EP, "timeline.json"))); S = {r["id"]: r["start"] for r in TLR}; E = {r["id"]: r["end"] for r in TLR}
WORDS = json.load(open(os.path.join(EP, "words.json")))
T_END = round(TLR[-1]["end"] + 0.3, 2)
def _k(x): return x["word"].lower().strip(".,!?'\"…–")
def W(line, word, end=False):
    h = [x for x in WORDS if x["line"] == line and _k(x) == word]
    if not h: raise KeyError((line, word))
    return h[0]["end"] if end else h[0]["start"]
def Wn(line, word, n):
    h = [x for x in WORDS if x["line"] == line and _k(x) == word]
    return h[n]["start"]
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
def rgba_mat(name, path):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; bs = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(path, check_existing=True)
    nt.links.new(tx.outputs["Color"], bs.inputs["Base Color"]); nt.links.new(tx.outputs["Alpha"], bs.inputs["Alpha"])
    bs.inputs["Roughness"].default_value = 0.5; nt.links.new(tx.outputs["Color"], bs.inputs["Emission Color"]); bs.inputs["Emission Strength"].default_value = 1.2
    return m
def cached(key, make):
    p = os.path.join(UIC, "pkg_" + key + ".png")
    if not os.path.exists(p): make().save(p)
    return p
SCREEN_KEY = {}
def show(tx, key, make):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "pkg_" + key + ".png")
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
def label_img(key, txt, bg, fg=(255, 255, 255), size=(1024, 256), fs=150):
    def mk():
        im = Image.new("RGB", size, bg); d = ImageDraw.Draw(im); f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", fs)
        d.text((size[0] // 2, size[1] // 2), txt, fill=fg, font=f, anchor="mm"); return im
    return cached(key, mk)
OFFSTAGE = Vector((0, 0, -200))
PZ = 0.12          # porch / pavement top

# ---------------------------------------------------------------- the street on Christmas Eve
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.24, 0.22, 0.45, 1); bg.inputs[1].default_value = 1.5
box("lawn", (60, 26, 0.1), (0, 3.0, 0.0), noise_mat("lawnm", (0.05, 0.11, 0.05), (0.08, 0.16, 0.07), 18))
box("road", (60, 6.0, 0.05), (0, -6.0, 0.03), mat("roadm", (0.04, 0.04, 0.05), 0.2))
box("line", (60, 0.12, 0.052), (0, -6.0, 0.035), mat("linem", (0.8, 0.75, 0.5), 0.5))
box("walk", (60, 1.2, 0.12), (0, -2.4, 0.06), noise_mat("walkm", (0.25, 0.25, 0.27), (0.31, 0.31, 0.33), 14))
box("kerb", (60, 0.15, 0.14), (0, -3.0, 0.07), mat("kerbm", (0.45, 0.45, 0.46), 0.7))
box("walk2", (60, 1.2, 0.12), (0, -9.6, 0.06), noise_mat("walkm2", (0.25, 0.25, 0.27), (0.31, 0.31, 0.33), 14))
_trim = mat("trimm", (0.85, 0.85, 0.82), 0.5); _roofm = mat("roofm", (0.12, 0.1, 0.1), 0.8)
_lightc = [emit_mat(f"xl{i}", c_, 22) for i, c_ in enumerate(((1, 0.15, 0.1), (1, 0.8, 0.2), (0.2, 1, 0.3), (0.2, 0.4, 1)))]
def house(name, x0, x1, door_x, siding, door_rgb, y=3.2, face=-1, porch=True, xmas=True):
    """a house front along X at y; face=-1: faces the street at -y (this side); +1: across the road"""
    cx = (x0 + x1) / 2; s = face
    box(name + "_wall", (x1 - x0, 0.3, 3.4), (cx, y + 0.15 * -s, 1.7), noise_mat(name + "_sid", siding, tuple(c * 0.9 for c in siding), 30, 0.7))
    box(name + "_roof", (x1 - x0 + 0.6, 2.2, 0.25), (cx, y + 0.6 * -s, 3.55), _roofm, rot=(math.radians(-18 * s), 0, 0))
    fy = y + 0.02 * s
    box(name + "_door", (1.0, 0.08, 2.15), (door_x, fy, 1.07 + PZ), mat(name + "_doorm", door_rgb, 0.4), bevel=0.02)
    box(name + "_frame", (1.2, 0.05, 2.3), (door_x, fy - 0.01 * s * -1, 1.12 + PZ), _trim)
    sphere(name + "_knob", 0.035, (door_x + 0.38, fy + 0.06 * s, 1.05 + PZ), mat("knobm", (0.85, 0.7, 0.3), 0.3, 0.9), seg=10)
    for wx in (door_x - 2.0, door_x + 2.0):
        if x0 + 0.7 < wx < x1 - 0.7:
            box(name + f"_win{wx}", (1.3, 0.06, 1.15), (wx, fy, 1.65), emit_mat(name + f"_winm{wx}", (1.0, 0.68, 0.38), 3.2))
            box(name + f"_wtr{wx}", (1.45, 0.04, 1.3), (wx, fy - 0.01 * -s, 1.65), _trim)
    if porch:
        box(name + "_porch", (4.6, 1.9, PZ), (door_x, y + 0.95 * s, PZ / 2), mat(name + "_pm", (0.42, 0.36, 0.3), 0.7))
        box(name + "_proof", (4.8, 2.0, 0.1), (door_x, y + 1.0 * s, 2.75), _trim)
        for px in (door_x - 2.2, door_x + 2.2): cyl(name + f"_post{px}", 0.06, 2.7, (px, y + 1.85 * s, 1.37), _trim)
        box(name + "_pl", (0.12, 0.08, 0.2), (door_x - 0.8, fy + 0.04 * s, 2.0), emit_mat(name + "_plm", (1.0, 0.82, 0.55), 30))
        lamp(name + "_porchlight", "POINT", (door_x - 0.8, y + 0.4 * s, 2.0), 90, (1.0, 0.78, 0.5), 0.15)
        box(name + "_path", (1.2, 5.0 if face < 0 else 1.0, 0.11), (door_x, y + (1.9 + 2.5) * s, 0.055), mat(name + "_pathm", (0.36, 0.34, 0.32), 0.8))
        if xmas:
            for i in range(26):
                xx = door_x - 2.35 + i * 4.7 / 25
                sphere(name + f"_xl{i}", 0.03, (xx, y + 1.98 * s, 2.68 - 0.07 * math.sin((i % 6) / 5 * math.pi)), _lightc[i % 4], seg=6)
            w_ = empty(name + "_wreath", (door_x, fy + 0.07 * s, 1.75 + PZ))
            bpy.ops.mesh.primitive_torus_add(major_radius=0.25, minor_radius=0.07, location=(0, 0, 0)); t_ = bpy.context.active_object
            t_.data.materials.append(mat("wreathm", (0.03, 0.2, 0.06), 0.8)); t_.parent = w_; t_.rotation_euler = (math.radians(90), 0, 0)
            box(name + "_bow", (0.16, 0.04, 0.09), (0, 0.02 * s, -0.24), mat("bowm", (0.65, 0.04, 0.06), 0.6), parent=w_)
house("you", -3.8, 3.8, 0.0, (0.55, 0.62, 0.7), (0.5, 0.06, 0.08))
house("nb", 4.4, 11.0, 7.5, (0.72, 0.62, 0.48), (0.1, 0.25, 0.18))
house("mom", -11.6, -4.4, -8.0, (0.58, 0.68, 0.56), (0.15, 0.2, 0.45))
house("far1", -9.0, -1.0, -5.0, (0.6, 0.55, 0.62), (0.3, 0.1, 0.1), y=-12.0, face=1, xmas=True)
house("far2", -0.4, 7.0, 3.0, (0.5, 0.5, 0.45), (0.1, 0.1, 0.3), y=-12.0, face=1, xmas=False)
house("far3", 7.6, 15.0, 11.0, (0.65, 0.58, 0.5), (0.35, 0.18, 0.08), y=-12.0, face=1)
for nm_, lx in (("sl1", -4.5), ("sl2", 10.5)):
    L_ = Vector((lx, -2.85, 0)); postm = mat("postm", (0.15, 0.17, 0.16), 0.5, 0.6)
    tube(nm_ + "post", L_, L_ + Vector((0, 0, 4.6)), 0.06, postm); tube(nm_ + "arm", L_ + Vector((0, 0, 4.5)), L_ + Vector((0, -0.6, 4.55)), 0.04, postm)
    box(nm_ + "head", (0.3, 0.45, 0.09), L_ + Vector((0, -0.7, 4.5)), emit_mat(nm_ + "hm", (1.0, 0.8, 0.5), 18))
    lamp(nm_, "SPOT", L_ + Vector((0, -0.7, 4.4)), 1800, (1.0, 0.74, 0.45), 0.25, L_ + Vector((0, 0.4, 0)))
    bpy.data.lights[nm_].spot_size = math.radians(110); bpy.data.lights[nm_].spot_blend = 0.6
lamp("moon", "AREA", (0, -9, 7), 650, (0.6, 0.65, 1.0), 12.0, (0, 1, 1))
_sun = lamp("dusk_sun", "SUN", (0, 0, 10), 1.8, (1.0, 0.62, 0.5), aim=(-3, 6, 0)); _sun.data.angle = math.radians(8)
lamp("porchfill", "AREA", (0.5, 0.2, 2.4), 70, (1.0, 0.8, 0.6), 2.0, (0.4, 2.0, 1.2))
# mailbox at the kerb
MB = Vector((-1.5, -1.75, 0)); cyl("mbpost", 0.04, 1.05, MB + Vector((0, 0, 0.52)), mat("mbpostm", (0.3, 0.22, 0.14), 0.8))
box("mbbox", (0.24, 0.48, 0.24), MB + Vector((0, 0, 1.15)), mat("mbm", (0.12, 0.13, 0.15), 0.35, 0.5), bevel=0.06)
box("mbflag", (0.02, 0.05, 0.22), MB + Vector((0.13, 0.1, 1.3)), mat("mbflagm", (0.8, 0.08, 0.06), 0.5))

# the white mail van: drives through frames 1-12, parked at the kerb on line 8
def van(name, loc):
    o = empty(name, loc); bm = mat(name + "_paint", (0.86, 0.87, 0.88), 0.3, 0.2); gm = mat(name + "_glass", (0.01, 0.012, 0.015), 0.05, 0.3); tm = mat(name + "_tyre", (0.03, 0.03, 0.03), 0.8)
    box(name + "_body", (3.2, 1.9, 2.0), (-0.6, 0, 1.35), bm, bevel=0.06, parent=o)
    box(name + "_cab", (1.2, 1.9, 1.3), (1.6, 0, 1.0), bm, bevel=0.1, parent=o)
    box(name + "_ws", (0.05, 1.7, 0.6), (2.2, 0, 1.35), gm, parent=o)
    box(name + "_sidewin", (0.7, 1.92, 0.5), (1.6, 0, 1.4), gm, parent=o)
    for side in (1, -1):
        box(name + f"_stripe{side}", (3.2, 0.01, 0.16), (-0.6, 0.955 * side, 0.9), mat(name + "_str", (0.1, 0.22, 0.55), 0.4), parent=o)
        p_ = plane(name + f"_lbl{side}", 1.8, 0.45, emit_img_mat(name + f"_lblm{side}", label_img("van_mail", "MAIL", (235, 236, 238), (20, 50, 120)), 0.9), o, (-0.6, 0.957 * side, 1.65))
        p_.rotation_euler = (math.radians(90), 0, math.radians(0 if side < 0 else 180))
    for sx in (1.45, -1.5):
        for sy in (0.86, -0.86): cyl(name + "_wh", 0.36, 0.24, (sx, sy, 0.36), tm, rot=(math.radians(90), 0, 0), parent=o)
    for sy in (0.6, -0.6):
        box(name + "_hl", (0.05, 0.3, 0.12), (2.22, sy, 0.75), emit_mat(name + "_hlm", (1.0, 0.95, 0.85), 30), parent=o)
        box(name + "_tl", (0.05, 0.25, 0.25), (-2.22, sy, 0.8), emit_mat(name + "_tlm", (1.0, 0.05, 0.03), 6), parent=o)
    return o
VAN = van("van", OFFSTAGE)
VAN_PARK = Vector((0.4, -3.95, 0))

# props
DPH, DPH_TX = make_phone("dphone", (0.12, 0.12, 0.14)); NPH, NPH_TX = make_phone("nphone", (0.55, 0.12, 0.1)); MPH, MPH_TX = make_phone("mphone", (0.75, 0.6, 0.2))
XPH, XPH_TX = make_phone("xphone", (0.1, 0.3, 0.2))
CARD = empty("bankcard")
box("card_body", (0.0856, 0.054, 0.0025), (0, 0, 0), mat("cardm", (0.05, 0.2, 0.62), 0.35), bevel=0.003, parent=CARD)
box("card_chip", (0.012, 0.01, 0.001), (-0.025, 0.004, 0.0015), mat("chipm", (0.85, 0.68, 0.25), 0.3, 0.8), parent=CARD)
box("card_strip", (0.06, 0.004, 0.001), (0.0, -0.016, 0.0015), mat("cardnum", (0.85, 0.88, 0.95), 0.5), parent=CARD)
TAG = empty("pricetag", OFFSTAGE)
_tg = plane("tag_face", 0.24, 0.116, rgba_mat("tagm", cached("tag199", UI.price_tag)), TAG, (0.1, 0, 0))
_tg2 = plane("tag_back", 0.24, 0.116, rgba_mat("tagm2", cached("tag199", UI.price_tag)), TAG, (0.1, 0, -0.001)); _tg2.rotation_euler = (0, math.radians(180), 0)
tube("tag_string", (0, 0, 0), (-0.12, 0, 0.1), 0.002, mat("strm", (0.9, 0.9, 0.85), 0.8), parent=TAG)
PKG = empty("package", OFFSTAGE)        # line 21: the real box, on the porch the whole time
box("pkg_box", (0.5, 0.38, 0.34), (0, 0, 0.17), mat("pkgm", (0.62, 0.45, 0.27), 0.85), bevel=0.01, parent=PKG)
box("pkg_tape", (0.51, 0.06, 0.345), (0, 0, 0.17), mat("tapem", (0.75, 0.6, 0.38), 0.4), parent=PKG)
_lbl = plane("pkg_label", 0.2, 0.133, paper_mat("pkglblm", cached("boxlabel", UI.box_label), 0.6), PKG, (0.08, -0.1905, 0.17)); _lbl.rotation_euler = (math.radians(90), 0, 0)
PKG_AT = Vector((-0.95, 2.82, PZ)); PLANTER = Vector((-1.5, 2.85, PZ))
cyl("planter", 0.22, 0.45, PLANTER + Vector((0, 0, 0.22)), mat("planterm", (0.35, 0.18, 0.1), 0.8))
sphere("bush", 0.3, PLANTER + Vector((0, 0, 0.62)), mat("bushm", (0.04, 0.2, 0.07), 0.9), seg=12)

# ---------------------------------------------------------------- cast
DRV = load_char("Female_Adult_01", True, "tex")             # You
STM = load_char("Male_Adult_01", False, "tex")               # the scammer, face never shown
NB = load_char("Male_Adult_03", True, "tex")                 # the neighbour
MOM = load_char("Female_Adult_04", True, "tex")              # Mom
NB2 = load_char("Female_Adult_12", False, "tex")             # another neighbour across the road (all over town)
HOOD = empty("hood"); sphere("hood_cap", 0.125, (0, 0.0, 0.02), mat("hoodm", (0.012, 0.012, 0.016), 1.0), seg=20, parent=HOOD); HOOD.children[0].scale = (1.0, 1.05, 0.85)
def head_of(c): return bone_world(c["arm"], "Bip01 Head")
D_AT = Vector((0.55, 1.95, PZ)); H_D = hdg(Vector((-0.25, -1, 0)))           # You on her porch, facing the street
NB_AT = Vector((7.2, 2.0, PZ)); H_NB = hdg(Vector((-0.6, -1, 0)))
MOM_AT = Vector((-8.2, 2.0, PZ)); H_MOM = hdg(Vector((0.4, -1, 0)))
NB2_AT = Vector((3.6, -2.3, PZ)); H_NB2 = hdg(Vector((1, 0.2, 0)))
STM_AT = Vector((3.2, -10.7, 0.06)); H_STM = hdg(Vector((0.3, 1, 0)))            # across the road, by the far houses

def person_phone(c, key, pos, h_, ph, tx, screen, clip="f_idle_neutral_01", face=None, who="X", raise_=0.0, look=None):
    drive(c, key, pos, h_, clip, rig.T_NOW); bpy.context.view_layer.update()
    hd = head_of(c); F, R = body_frame(c); ch = bone_world(c["arm"], "Bip01 Spine2")
    low = ch + F * 0.32 + R * 0.08 + Vector((0, 0, 0.02)); hi = hd + F * 0.36 + R * 0.06 + Vector((0, 0, -0.12))
    hold(c, "R", ph, low.lerp(hi, raise_), hd + Vector((0, 0, 0.02)))
    hand_to(c, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    if screen: show(tx, screen[0], screen[1])
    look_at(c, look if look is not None else ph.location, 0.9)
    if c.get("face") is not None and face: set_face(c, rig.T_NOW, who, face, lips=False)
    return hd, F, R, ch

def you(t, camp, screen, raise_=0.0, face=None, look=None, card=False):
    hd, F, R, ch = person_phone(DRV, "DRV", D_AT, H_D, DPH, DPH_TX, screen, face=face or [[0, "focused", 0.8]], who="DRV", raise_=raise_, look=look)
    if card:          # the bank card in her left hand, held up beside the phone
        n_, up_, axR_ = phone_frame(DPH); cp = DPH.location - axR_ * 0.11 - up_ * 0.01 + n_ * 0.02
        CARD.location = cp; CARD.rotation_euler = DPH.rotation_euler.copy(); hand_to(DRV, "L", cp - axR_ * 0.035 - n_ * 0.02, (0, 0, -0.5))
    return hd, F, R, ch

def tag_at(t, t0, at, rot_z=180):
    if t < t0 - 0.05: TAG.location = OFFSTAGE; return
    k = clamp((t - t0 + 0.05) / 0.3); s_ = 1 + 0.35 * math.sin(k * math.pi) if k < 1 else 1.0
    s_ *= ease(min(1, k * 2.5)); TAG.location = at; TAG.scale = (s_,) * 3
    sw = math.radians(14 * math.sin(t * 3.1) * math.exp(-(t - t0) * 0.7) - 18)
    TAG.rotation_euler = (math.radians(90), sw, math.radians(rot_z))

# ---------------------------------------------------------------- key times (from the voice)
T_OPEN = W("L01", "says")                      # the notification opens into the text
T_TAG = W("L01", "one")                         # the $1.99 tag pops beside the phone
T_TAP = W("L02", "tap")
T_LOOKS = W("L02", "looks")
T_ADDR = W("L03", "address")
T_FAKE = W("L04", "fake")
T_SEND = W("L04", "text") - 0.1
T_CALL = W("L14", "call")
T_TOWN = W("L17", "all")
T_BOX = W("L21", "box")

# ---------------------------------------------------------------- actions
def a_hook(t, camp=None):
    scr = ("lock%d" % int(ramp(t, -0.2, 0.9) * 20), lambda: UI.lock_notice(ramp(t, -0.2, 0.9))) if t < T_OPEN else \
          ("sms%d" % int(ramp(t, T_OPEN, T_OPEN + 0.4) * 10), lambda: UI.sms_scam(ramp(t, T_OPEN, T_OPEN + 0.4)))
    you(t, camp, scr, raise_=ramp(t, 0.0, 0.9) * 0.6, face=[[0, "focused", 0.8], [T_TAG, "pleased", 0.6]])
    F, R = body_frame(DRV); tag_at(t, T_TAG, DPH.location - R * 0.13 + F * 0.05 + Vector((0, 0, 0.1)), 180 + H_D)
def a_tap(t, camp=None):
    k = ramp(t, T_TAP - 0.05, T_TAP + 0.45)
    if t < T_LOOKS - 0.15: you(t, camp, ("tap%d" % int(k * 12), lambda: UI.sms_scam(1.0, k)), raise_=0.6)
    else: p_ = ramp(t, T_LOOKS - 0.15, S["L03"] - 0.2); you(t, camp, ("site%d" % int(p_ * 20), lambda: UI.fake_site(p_)), raise_=0.6)
def a_type(t, camp=None):
    p_ = ramp(t, S["L03"], E["L03"] - 0.1); you(t, camp, ("form%d" % int(p_ * 30), lambda: UI.card_form(p_)), raise_=0.7, card=True,
                                               face=[[0, "focused", 1.0]])
def a_crack(t, camp=None):
    cr = ramp(t, T_FAKE - 0.05, T_FAKE + 0.4)
    you(t, camp, ("crack%d" % int(cr * 12), lambda: UI.card_form(1.0, cr)), raise_=0.5, card=True, face=[[0, "focused", 0.9], [T_FAKE, "shock", 1.0]])
def scammer(t, camp, screen, card=False):
    drive(STM, "STM", STM_AT, H_STM, "m_idle_neutral_01", t); bpy.context.view_layer.update()
    hd = head_of(STM); F, R = body_frame(STM); ch = bone_world(STM["arm"], "Bip01 Spine2")
    hold(STM, "R", XPH, ch + F * 0.32 + R * 0.06 + Vector((0, 0, 0.12)), hd + Vector((0, 0, 0.02)))
    if card:
        n_, up_, axR_ = phone_frame(XPH); cp = XPH.location - axR_ * 0.075 - up_ * 0.03 + n_ * 0.012
        CARD.location = cp; CARD.rotation_euler = XPH.rotation_euler.copy(); hand_to(STM, "L", cp - axR_ * 0.035 - n_ * 0.02, (0, 0, -0.5))
    else: hand_to(STM, "L", ch - R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
    show(XPH_TX, screen[0], screen[1]); look_at(STM, XPH.location, 0.9); bpy.context.view_layer.update(); wear_head(HOOD, STM, 0.08)
def a_send(t, camp=None):
    p_ = ramp(t, T_SEND, S["L05"] - 0.1); scammer(t, camp, ("bulk%d" % int(p_ * 30), lambda: UI.bulk_send(p_)))
def a_charges(t, camp=None):
    p_ = ramp(t, S["L05"] + 0.2, E["L05"]); scammer(t, camp, ("chg%d" % int(p_ * 30), lambda: UI.scam_charges(p_)), card=True)
def a_alerts(t, camp=None):
    p_ = ramp(t, S["L06"], E["L06"]); you(t, camp, ("night%d" % int(p_ * 25), lambda: UI.night_alerts(p_)), raise_=0.4, face=[[0, "dread", 1.0]])
def a_stop(t, camp=None):
    you(t, camp, ("night25", lambda: UI.night_alerts(1.0)), face=[[0, "shock", 0.8]], look=camp)
def a_van(t, camp=None):
    VAN.location = VAN_PARK; VAN.rotation_euler = (0, 0, 0)
    you(t, camp, ("asked0", lambda: UI.asked_tracking(0.0)), face=[[0, "focused", 0.8]], look=MB + Vector((0, 0, 1.1)))
def a_asked(t, camp=None):
    p_ = ramp(t, W("L08", "unless"), E["L08"]); you(t, camp, ("asked%d" % int(p_ * 20), lambda: UI.asked_tracking(p_)), raise_=0.6)
def a_nolink(t, camp=None):
    p_ = ramp(t, S["L09"], E["L09"] - 0.2); you(t, camp, ("real%d" % int(p_ * 20), lambda: UI.real_tracking(p_)), raise_=0.6)
def a_scam(t, camp=None):
    hl = ramp(t, W("L10", "link") - 0.1, W("L10", "scam") + 0.2); you(t, camp, ("hl%d" % int(hl * 16), lambda: UI.sms_scam(1.0, 0, hl)), raise_=0.7)
def a_store(t, camp=None):
    p_ = ramp(t, W("L11", "open") - 0.1, E["L11"]); you(t, camp, ("store%d" % int(p_ * 20), lambda: UI.store_app(p_)), raise_=0.6, face=[[0, "pleased", 0.6]])
def a_browser(t, camp=None):
    p_ = ramp(t, S["L12"] + 0.1, E["L12"]); you(t, camp, ("brw%d" % int(p_ * 30), lambda: UI.browser_type(p_)), raise_=0.7)
def a_forward(t, camp=None):
    p_ = ramp(t, S["L13"] + 0.1, W("L13", "delete") + 0.4); you(t, camp, ("fwd%d" % int(p_ * 30), lambda: UI.forward_delete(p_)), raise_=0.6)
def a_cardhand(t, camp=None):
    you(t, camp, ("form30", lambda: UI.card_form(1.0)), raise_=0.7, card=True, face=[[0, "dread", 1.0]])
def a_call(t, camp=None):
    p_ = ramp(t, T_CALL, S["L15"]); you(t, camp, ("call%d" % int(p_ * 20), lambda: UI.calling(p_)), raise_=0.6, face=[[0, "dread", 0.6]])
def a_submit(t, camp=None):
    p_ = ramp(t, S["L15"], E["L15"]); you(t, camp, ("never%d" % int(p_ * 10), lambda: UI.never_submit(p_)), raise_=0.6)
def a_report(t, camp=None):
    p_ = ramp(t, S["L16"] + 0.2, E["L16"]); you(t, camp, ("rep%d" % int(p_ * 30), lambda: UI.report(p_)), raise_=0.6)
def a_nb(t, camp=None, tapping=False):
    k = ramp(t, W("L18", "tapped") - 0.1, W("L18", "tapped") + 0.5) if tapping else 0.0
    hd, F, R, ch = person_phone(NB, "NB", NB_AT, H_NB, NPH, NPH_TX, ("nbsms%d" % int(k * 12), lambda: UI.sms_scam(1.0, k, clock="18:51")),
                                clip="m_idle_neutral_01", face=[[0, "pleased", 0.5]], who="NB", raise_=0.5)
    if tapping:      # his left index finger comes up to the screen and taps
        n_, up_, axR_ = phone_frame(NPH); tip = NPH.location + n_ * lerp(0.08, 0.01, k if k < 0.5 else 1 - k) - up_ * 0.02
        hand_to(NB, "L", tip, (0, 0, -0.5), fingers=-n_, across=axR_)
def a_same1(t, camp=None): a_nb(t, camp)
def a_tagmacro(t, camp=None):
    tag_at(t, Wn("L17", "same", 1) - 0.05, TAG_POST, 180)
def a_town(t, camp=None):
    a_nb(t, camp)
    person_phone(MOM, "MOM", MOM_AT, H_MOM, MPH, MPH_TX, ("momsms", lambda: UI.sms_scam(1.0, clock="18:51")), face=[[0, "focused", 0.6]], who="MOM", raise_=0.5)
    person_phone(NB2, "NB2", NB2_AT, H_NB2, XPH, XPH_TX, ("nb2sms", lambda: UI.sms_scam(1.0, clock="18:52")), raise_=0.5)
    you(t, camp, ("store30", lambda: UI.store_app(1.0)), raise_=0.2)
def a_neighbor(t, camp=None):
    a_nb(t, camp, tapping=True)
    you(t, camp, ("store30", lambda: UI.store_app(1.0)), face=[[0, "dread", 0.5]], look=head_of(NB))
def a_youdidnt(t, camp=None):
    you(t, camp, ("store30", lambda: UI.store_app(1.0)), face=[[0, "pleased", 1.0]], look=camp)
def a_share(t, camp=None):
    p_ = ramp(t, S["L20"] + 0.3, W("L20", "tell")); you(t, camp, ("share%d" % int(p_ * 30), lambda: UI.share_mom(p_)), raise_=0.6, face=[[0, "pleased", 0.7]])
def a_mom(t, camp=None):
    tl_ = W("L20", "like"); fo = W("L20", "follow"); p_ = 0.1 if t < tl_ - 0.1 else (0.3 if t < fo else min(1.0, 0.62 + (t - fo) * 0.6))
    person_phone(MOM, "MOM", MOM_AT, H_MOM, MPH, MPH_TX, ("mom%d" % int(p_ * 40), lambda: UI.mom_like(p_)), face=[[0, "pleased", 0.6], [tl_, "pleased", 1.0]], who="MOM", raise_=0.3)
def a_gosh(t, camp=None):
    g = W("L21", "gosh"); you(t, camp, None, face=[[0, "pleased", 0.3], [g, "dread", 1.0]], look=camp); DPH.location = OFFSTAGE
    hd = head_of(DRV); F, R = body_frame(DRV); ch = bone_world(DRV["arm"], "Bip01 Spine2"); k = ramp(t, g - 0.15, g + 0.2)
    hand_to(DRV, "L", (ch - R * 0.2 + Vector((0, 0, -0.4))).lerp(hd + F * 0.12 + Vector((0, 0, 0.06)), k), (0, 0, -0.5) if k < 0.5 else (0, 0, 0.6), fingers=(R if k > 0.5 else None), across=Vector((0, 0, 1)))
    hand_to(DRV, "R", ch + R * 0.2 + Vector((0, 0, -0.4)), (0, 0, -0.4))
def a_porchbox(t, camp=None):
    PKG.location = PKG_AT; PKG.rotation_euler = (0, 0, math.radians(8)); tag_at(t, T_BOX + 0.25, PKG_AT + Vector((0.27, -0.2, 0.3)), 180)
def a_tease(t, camp=None):
    p_ = ramp(t, S["L22"] + 0.2, E["L22"]); you(t, camp, ("tease%d" % int(p_ * 30), lambda: UI.market_tease(p_)), raise_=0.6)
def a_loop(t, camp=None):
    p_ = ramp(t, S["L23"], E["L23"]); you(t, camp, ("saved%d" % int(p_ * 20), lambda: UI.saved(p_)), raise_=lerp(0.6, 0.0, ramp(t, S["L23"], T_END)))
TAG_POST = Vector((2.2, 1.27, 1.5))     # line 17 macro: the tag hangs from the porch post

# ---------------------------------------------------------------- cameras
def cam_of(p, tg, lens, foc): return p, tg, lens, foc
def c_rush(t):       # frames 1-12: the mail van tears past in the foreground; the camera rushes from the road to her porch
    u = 1 - (1 - clamp((t - 0.22) / 1.13)) ** 3; hd = head_of(DRV)
    p = Vector((2.6, -7.4, 0.7)).lerp(Vector((1.25, 0.95, 1.6)), u) + Vector((-0.6, 0.5, 0.2)) * ramp(t, -0.05, 0.22) * (1 - u); tg = hd.lerp(DPH.location, 0.45) + Vector((0, 0, -0.05))
    return cam_of(p, tg, lerp(24, 32, u), hd)
def c_ots(t0, t1):
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(DRV); F, R = body_frame(DRV)
        return cam_of(hd - F * 0.3 + R * 0.22 + Vector((0, 0, 0.1)) + F * 0.1 * u, DPH.location + Vector((0, 0, 0.03)), lerp(46, 52, u), DPH.location)
    return f
def c_phone(t0, t1, d0=0.24, d1=0.19, side=0.07, ph=None):
    def f(t):
        P_ = ph or DPH; u = ramp(t, t0, t1); n, up, axR = phone_frame(P_)
        return cam_of(P_.location + n * lerp(d0, d1, u) + axR * side + up * 0.02, P_.location + up * 0.06, 30, P_.location)
    return f
def c_face(t0, t1, d0=0.9, d1=0.7, snap=False, who=None):
    def f(t):
        c = who or DRV; u = ramp(t, t0, t0 + 0.25) if snap else ramp(t, t0, t1); hd = head_of(c); F, R = body_frame(c)
        return cam_of(hd + F * lerp(d0, d1, ease(u)) + R * 0.1 + Vector((0, 0, -0.1)), hd + Vector((0, 0, -0.12)), 32, hd + F * 0.1)
    return f
def c_hands(t0, t1):     # in front of her, chest height: the card and the phone in her hands, her face above
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(DRV); F, R = body_frame(DRV)
        return cam_of(hd + F * lerp(0.95, 0.75, u) - R * 0.05 + Vector((0, 0, -0.22)), DPH.location.lerp(hd, 0.35) + Vector((0, 0, -0.02)), 30, DPH.location)
    return f
def c_scam(t0, t1, close=False):   # behind the scammer, the hood, his phone; no face
    def f(t):
        u = ramp(t, t0, t1); hd = head_of(STM); F, R = body_frame(STM)
        d = lerp(0.42, 0.36, u) if close else lerp(0.5, 0.42, u)
        return cam_of(hd - F * d + R * 0.24 + Vector((0, 0, 0.06)), XPH.location + Vector((0, 0, 0.0)), 52 if close else 40, XPH.location)
    return f
def c_vanwide(t):        # from across the road: the van at the kerb, the mailbox, You on her porch; slow dolly
    u = ramp(t, S["L08"] - 0.1, W("L08", "unless"))
    return cam_of(Vector((5.6, -0.9, 1.7)).lerp(Vector((5.1, -1.0, 1.65)), u), Vector((0.0, -2.6, 1.2)), 20, MB)
def c_tagmacro(t):
    u = ramp(t, Wn("L17", "same", 1) - 0.05, T_TOWN); bpy.context.view_layer.update(); ctr = _tg.matrix_world.translation.copy()
    return cam_of(ctr + Vector((0.05, -0.7, 0.02)).lerp(Vector((0.04, -0.55, 0.02)), u), ctr + Vector((0, 0, -0.03)), 32, ctr)
def c_town(t):           # high over the road: three porches and a phone glowing on each
    u = ramp(t, T_TOWN - 0.05, S["L18"])
    return cam_of(Vector((12.5, -4.6, 2.8)).lerp(Vector((11.9, -4.3, 2.7)), u), Vector((0.5, 1.3, 1.0)), 22, Vector((5, 1, 1)))
def c_neighbor(t):       # from the lawn between the houses: him tapping in front, You behind on her porch
    u = ramp(t, S["L18"] - 0.1, S["L19"]); hd = head_of(NB)
    return cam_of(Vector((6.0, 0.2, 1.55)).lerp(Vector((6.25, 0.45, 1.55)), u), hd.lerp(NPH.location, 0.5) + Vector((0, 0, -0.05)), 30, NPH.location)
def c_momface(t):
    u = ramp(t, W("L20", "tell"), W("L20", "like")); hd = head_of(MOM); F, R = body_frame(MOM)
    return cam_of(hd + F * lerp(1.1, 0.85, u) + R * 0.25 + Vector((0, 0, -0.15)), hd + Vector((0, 0, -0.25)), 30, hd)
def c_porchbox(t):       # low on the porch: the box by the door, the $1.99 tag swinging on it; a slow push
    u = ramp(t, T_BOX - 0.1, S["L22"]); c_ = PKG_AT + Vector((0, 0, 0.22))
    return cam_of(c_ + Vector((0.55, -1.1, 0.35)).lerp(Vector((0.4, -0.8, 0.28)), u), c_ + Vector((0.08, 0, 0.0)), 30, c_)
def c_loop(t):           # mirrors the opening rush (the loop back to line 1)
    u = 1 - (1 - ramp(t, S["L23"] - 0.1, T_END)) ** 2; hd = head_of(DRV)
    return cam_of(Vector((1.9, -1.8, 1.0)).lerp(Vector((1.25, 0.95, 1.6)), u), hd.lerp(DPH.location, 0.45), lerp(26, 32, u), hd)

L = lambda i: S[f"L{i:02d}"] - 0.1
SHOTS = [("rush", -1, 1.35, a_hook, c_rush),
         ("ots", 1.35, L(2), a_hook, c_ots(1.35, L(2))),
         ("tap", L(2), L(3), a_tap, c_phone(L(2), L(3), 0.25, 0.2)),
         ("type", L(3), T_ADDR - 0.1, a_type, c_ots(L(3), T_ADDR)),
         ("form", T_ADDR - 0.1, T_SEND, a_crack, c_phone(T_ADDR, T_SEND, 0.26, 0.21, -0.06)),
         ("send", T_SEND, L(5), a_send, c_scam(T_SEND, L(5))),
         ("charges", L(5), L(6), a_charges, c_scam(L(5), L(6), close=True)),
         ("alerts", L(6), W("L06", "all") - 0.1, a_alerts, c_phone(L(6), W("L06", "all"))),
         ("nightface", W("L06", "all") - 0.1, L(7), a_alerts, c_face(W("L06", "all"), L(7), 0.85, 0.7)),
         ("stop", L(7), L(8), a_stop, c_face(L(7), L(8), 1.3, 0.62, snap=True)),
         ("van", L(8), W("L08", "unless") - 0.1, a_van, c_vanwide),
         ("asked", W("L08", "unless") - 0.1, L(9), a_asked, c_phone(W("L08", "unless"), L(9), 0.25, 0.2, -0.07)),
         ("nolink", L(9), L(10), a_nolink, c_phone(L(9), L(10))),
         ("scam", L(10), L(11), a_scam, c_ots(L(10), L(11))),
         ("store", L(11), L(12), a_store, c_phone(L(11), L(12), 0.25, 0.2, -0.07)),
         ("browser", L(12), L(13), a_browser, c_ots(L(12), L(13))),
         ("forward", L(13), L(14), a_forward, c_phone(L(13), L(14))),
         ("cardhand", L(14), T_CALL - 0.1, a_cardhand, c_ots(L(14), T_CALL)),
         ("call", T_CALL - 0.1, L(15), a_call, c_phone(T_CALL, L(15), 0.26, 0.21, -0.06)),
         ("submit", L(15), L(16), a_submit, c_phone(L(15), L(16))),
         ("report", L(16), L(17), a_report, c_phone(L(16), L(17), 0.25, 0.2, -0.07)),
         ("same1", L(17), Wn("L17", "same", 1) - 0.05, a_same1, c_phone(L(17), Wn("L17", "same", 1), 0.26, 0.22, 0.06, ph=NPH)),
         ("same2", Wn("L17", "same", 1) - 0.05, T_TOWN - 0.05, a_tagmacro, c_tagmacro),
         ("town", T_TOWN - 0.05, L(18), a_town, c_town),
         ("neighbor", L(18), L(19), a_neighbor, c_neighbor),
         ("youdidnt", L(19), L(20), a_youdidnt, c_face(L(19), L(20), 0.8, 0.68)),
         ("share", L(20), W("L20", "tell") - 0.05, a_share, c_ots(L(20), W("L20", "tell"))),
         ("momface", W("L20", "tell") - 0.05, W("L20", "like") - 0.15, a_mom, c_momface),
         ("momphone", W("L20", "like") - 0.15, L(21), a_mom, c_phone(W("L20", "like"), L(21), 0.26, 0.21, ph=MPH)),
         ("gosh", L(21), T_BOX - 0.1, a_gosh, c_face(L(21), T_BOX, 0.95, 0.8)),
         ("porchbox", T_BOX - 0.1, L(22), a_porchbox, c_porchbox),
         ("tease", L(22), L(23), a_tease, c_phone(L(22), L(23))),
         ("loop", L(23), T_END + 1, a_loop, c_loop)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[-1]

def set_frame(t, camp=None):
    rig.T_NOW = t; name, _, _, act, _ = shot_at(t)
    for c in (DRV, STM, NB, MOM, NB2): place_arm(c, OFFSTAGE, 0)
    for o in (CARD, TAG, PKG, HOOD, DPH, NPH, MPH, XPH, VAN): o.location = OFFSTAGE
    if t < 0.75: VAN.location = Vector((lerp(5.0, -14.0, clamp(t / 0.75)), -4.6, 0)); VAN.rotation_euler = (0, 0, math.radians(180))
    if name == "porchbox" or name == "gosh": PKG.location = PKG_AT
    act(t, camp); bpy.context.view_layer.update()
    if name == "porchbox":       # You stays on the porch, out of focus behind the box
        drive(DRV, "DRV", D_AT, H_D, "f_idle_neutral_01", t)
    return name

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.clip_start = 0.01; cam.data.clip_end = 300
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 40; fill_d.size = 2.0; fill_d.color = (1.0, 0.86, 0.72); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
CLOSE = ("type", "cardhand", "ots", "scam", "browser", "share", "tap", "form", "alerts", "asked", "nolink", "store", "forward", "call", "submit", "report", "same1", "same2", "momphone", "tease", "charges")
def set_cam(t):
    name = shot_at(t)[0]; p, tg, lens, foc = shot_at(t)[4](t)
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler(); cam.data.lens = lens
    cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = 4.0 if name in CLOSE else (8.0 if name in ("van", "town") else 2.4)
    fill_d.energy = 25 if name in CLOSE else (0 if name in ("van", "town", "rush") else 110)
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
    od = os.path.join(ROOT, a.testdir); os.makedirs(od, exist_ok=True)
    for name, t0, t1, *_ in SHOTS:
        if a.shots and name not in a.shots: continue
        tm = max(0.05, t0) + (min(t1, T_END) - max(0.05, t0)) * 0.6
        f = int(round(tm * FPS)); rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}_{name}.png"))
elif a.list:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True)
    for f in a.list: rig.PREV.clear(); render_frame(f, os.path.join(od, f"{f:04d}.png"))
else:
    od = os.path.join(ROOT, a.out); os.makedirs(od, exist_ok=True); f0, f1 = a.frames
    print(f"package: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END + 1)):
        p = os.path.join(od, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
