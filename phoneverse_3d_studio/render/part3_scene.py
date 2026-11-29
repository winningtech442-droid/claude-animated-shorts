"""part3_scene.py: "Cheers, Biscuit" Part 3, "Free Upgrade". Blender 5 / bpy, Cycles CPU. Same characters, faces and lip
sync as Parts 1-2 (shared helpers in rig.py), timed to Part 3's own voice timeline (drafts/phoneverse-cheers-biscuit-part3/
audio/out). Global frame numbers from 0.

Sets (far apart in one Blender scene):
  STREET (x -60..60)  Oxford Street on Black Friday (Part 1's street, new opening shot and camera path): You and Jess walk
                      with shopping bags; Jess takes the "free upgrade" call; they stop by the pigeons.
  DEN    (x=200)      the hooded figure in a call-centre corner: headset, laptop on a "Replace SIM" page, a cheap phone.
The camera dives into Jess's phone speaker and comes out of his headset mic (compose_part3.py hides the cut with a
sound-wave tunnel) and adds the CODE READ OUT boxes.

  .venv/bin/python render/part3_scene.py --test                 # one still per shot -> build/p3_test/
  .venv/bin/python render/part3_scene.py --one 500              # one frame
  .venv/bin/python render/part3_scene.py --frames 0 900         # a range (resumable) -> build/p3/NNNN.png
"""
import os, sys
HERE_ = os.path.dirname(os.path.abspath(__file__))
os.environ["PV_EP"] = os.path.join(HERE_, "..", "..", "drafts", "phoneverse-cheers-biscuit-part3", "audio", "out")
sys.path.insert(0, HERE_)
import rig
from rig import *          # noqa: F401,F403  (resets Blender to an empty scene)
import part3_ui as UI

ap = argparse.ArgumentParser()
ap.add_argument("--test", action="store_true"); ap.add_argument("--one", type=int); ap.add_argument("--frames", nargs=2, type=int)
ap.add_argument("--list", nargs="*", type=int)
ap.add_argument("--samples", type=int, default=16); ap.add_argument("--res", nargs=2, type=int, default=[540, 960])
ap.add_argument("--step", type=int, default=1); ap.add_argument("--out", default="build/p3"); ap.add_argument("--shots", nargs="*"); ap.add_argument("--threads", type=int, default=0)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else None)
TL = {r["id"]: r for r in json.load(open(os.path.join(EP, "timeline.json")))}
S = {k: v["start"] for k, v in TL.items()}; E = {k: v["end"] for k, v in TL.items()}
WORDS = json.load(open(os.path.join(EP, "words.json")))
def W(line, word, nth=0, end=False):
    k = lambda x: x["word"].lower().strip(".,!?'\"…")
    hits = [x for x in WORDS if x["line"] == line and k(x) == word]
    return hits[nth]["end"] if end else hits[nth]["start"]
T_END = E["L31"] + 0.7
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
# props and helpers (as in part2_scene.py)
def img_mat(name, strength=1.6):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for nd in list(nt.nodes): nt.nodes.remove(nd)
    tx = nt.nodes.new("ShaderNodeTexImage"); em = nt.nodes.new("ShaderNodeEmission"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
    tx.image = bpy.data.images.new(name + "_img", 8, 8)
    nt.links.new(tx.outputs["Color"], em.inputs["Color"]); em.inputs["Strength"].default_value = strength; nt.links.new(em.outputs[0], ou.inputs[0])
    return m, tx
SCREEN_KEY = {}
def show(tx, key, make):
    if SCREEN_KEY.get(tx.name) == key: return
    p = os.path.join(UIC, "p3_" + key.replace(" ", "_") + ".png")
    if not os.path.exists(p):
        im = make(); (im if key.startswith(("lap", "poster")) else im.resize((540, 960))).save(p)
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
    for dx, dy, w_, d_ in ((sx / 2, 0, 0.1, sy), (-sx / 2, 0, 0.1, sy), (0, sy / 2, sx, 0.1), (0, -sy / 2, sx, 0.1)):
        box("wall", (w_, d_, sz), (cx + dx, cy + dy, cz + sz / 2), wall_m)
def poster_plane(name, key, loc, w, h, rot_z=0.0, strength=1.3):
    m, tx = img_mat(name, strength); bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=(math.radians(90), 0, rot_z))
    o = bpy.context.active_object; o.name = name; o.scale = (w, h, 1); o.data.materials.append(m)
    show(tx, key, lambda: UI.poster(int(key[-1]))); return o

JPH, JPH_TX = make_phone("jessphone", (0.92, 0.82, 0.3))        # Jess's phone (yellow case, as in Part 2)
NEW, NEW_TX = make_phone("newphone", (0.35, 0.75, 0.62))        # You's new phone (mint case)
HPH, HPH_TX = make_phone("hisphone", (0.05, 0.05, 0.06))        # his cheap phone in the den

# =====================================================================================================================
# STREET: Oxford Street (Part 1's layout). Road along X; kerb at y=1.5; near pavement y 1.5..5.6; shop fronts at y=5.6
# facing -Y; far pavement y -8.4..-5. Late afternoon, low warm sun + the Christmas lights. Black Friday posters added.
Wd = bpy.data.worlds.new("w"); sc.world = Wd; Wd.use_nodes = True
bg = Wd.node_tree.nodes["Background"]; bg.inputs[0].default_value = (0.42, 0.55, 0.78, 1); bg.inputs[1].default_value = 0.9
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = 3.6; sun.color = (1.0, 0.82, 0.62); sun.angle = math.radians(2.5)
so = bpy.data.objects.new("sun", sun); col.objects.link(so); so.rotation_euler = Euler((math.radians(62), 0, math.radians(-115)))
asphalt = noise_mat("asphalt", (0.05, 0.05, 0.055), (0.12, 0.12, 0.125), 60, 0.9)
slabs = brick_mat("slabs", (0.55, 0.53, 0.5), (0.48, 0.47, 0.45), (0.32, 0.31, 0.3), scale=1.4, rough=0.85)
kerbm = mat("kerb", (0.6, 0.6, 0.58), 0.8)
box("road", (120, 13.4, 0.1), (0, -1.7, -0.05), asphalt)
box("pave_n", (120, 4.1, 0.14), (0, 3.55, 0.07), slabs); box("pave_s", (120, 3.4, 0.14), (0, -6.7, 0.07), slabs)
box("kerb_n", (120, 0.15, 0.16), (0, 1.5, 0.08), kerbm); box("kerb_s", (120, 0.15, 0.16), (0, -5.0, 0.08), kerbm)
box("buslane", (120, 3.1, 0.004), (0, -0.1, 0.002), mat("buslane", (0.42, 0.07, 0.06), 0.85))
white = mat("paint", (0.85, 0.85, 0.82), 0.6)
box("lane_line", (120, 0.2, 0.006), (0, -1.75, 0.003), white)
for x in range(-60, 60, 6): bbox((3.0, 0.12, 0.006), (x, -3.4, 0.003), white)
text("BUS LANE", (-14, -0.1, 0.006), 0.9, white, rot=(0, 0, math.radians(90)), extrude=0.0)
FACADES = [((0.86, 0.80, 0.68), "stone"), ((0.55, 0.22, 0.15), "brick"), ((0.78, 0.76, 0.72), "stone"), ((0.35, 0.36, 0.38), "dark"),
           ((0.88, 0.84, 0.76), "stone"), ((0.62, 0.28, 0.2), "brick"), ((0.92, 0.9, 0.86), "white")]
SIGNS = [("CAFE", (0.05, 0.3, 0.22)), ("SHOES", (0.08, 0.08, 0.1)), ("BOOKS", (0.4, 0.06, 0.08)), ("PHONES", (0.05, 0.12, 0.4)),
         ("BAKERY", (0.55, 0.32, 0.08)), ("GIFTS", (0.35, 0.05, 0.35)), ("OPTICIAN", (0.06, 0.06, 0.08)), ("DESIGN", (0.12, 0.3, 0.45))]
win_dark = mat("win_dark", (0.05, 0.07, 0.1), 0.05, 0.3); win_lit = emit_mat("win_lit", (1.0, 0.78, 0.5), 2.5)
shopglass = emit_mat("shop_glow", (1.0, 0.8, 0.6), 1.6); shopwin = glass_mat("shopwin", (0.85, 0.9, 0.95))
shelfm = mat("shelf", (0.55, 0.45, 0.35), 0.6)
GOODS = [mat(f"good{i}", c, 0.5) for i, c in enumerate([(0.8, 0.1, 0.1), (0.1, 0.35, 0.7), (0.9, 0.75, 0.1), (0.1, 0.5, 0.25), (0.85, 0.85, 0.85), (0.6, 0.2, 0.6), (0.15, 0.15, 0.15)])]
signtxt = emit_mat("sign_txt", (1.0, 0.95, 0.85), 4.0)
NPOST = [0]
def building(x0, width, y_face, facing, k):
    color, kind = FACADES[k % len(FACADES)]; h = rnd.uniform(15, 21); depth = 8.0
    yc = y_face + (depth / 2) * (1 if facing < 0 else -1)
    fm = brick_mat(f"fac{k}", color, tuple(c * 0.92 for c in color), tuple(min(1, c * 1.15) for c in color), 3.0) if kind == "brick" else mat(f"fac{k}", color, 0.85)
    box(f"bld{k}", (width - 0.15, depth, h), (x0 + width / 2, yc, h / 2), fm)
    yf = y_face + 0.02 * facing
    box(f"shop{k}", (width - 1.0, 0.03, 2.6), (x0 + width / 2, yf + 0.03 * facing, 1.45), shopwin)
    yi = yf - 1.4 * facing
    bbox((width - 1.0, 0.05, 2.8), (x0 + width / 2, yi, 1.45), shopglass)
    for g in range(int(width * 1.6)):
        gx = x0 + 0.7 + rnd.uniform(0, width - 1.4); gz = rnd.choice([0.55, 1.15, 1.75]); gm = GOODS[rnd.randrange(len(GOODS))]
        bbox((rnd.uniform(0.15, 0.35), 0.2, rnd.uniform(0.18, 0.45)), (gx, yi + 0.35 * facing, gz), gm)
    for sz in (0.4, 1.0, 1.6): bbox((width - 1.2, 0.5, 0.03), (x0 + width / 2, yi + 0.3 * facing, sz), shelfm)
    word, scol = SIGNS[k % len(SIGNS)]
    box(f"signb{k}", (width - 0.8, 0.12, 0.7), (x0 + width / 2, yf + 0.08 * facing, 3.2), mat(f"sb{k}", scol, 0.5))
    text(word, (x0 + width / 2, yf + 0.16 * facing, 3.2), 0.42, signtxt, rot=(math.radians(90), 0, 0 if facing < 0 else math.radians(180)))
    # Black Friday posters stuck inside the shop windows (near side, along the walk)
    if facing < 0 and -32 < x0 < 14:
        for j, fx in enumerate((0.28, 0.72)):
            px = x0 + width * fx; kind_ = (k + j) % 3
            poster_plane(f"poster{k}_{j}", f"poster_{kind_}", (px, yf + 0.06 * facing, 1.55), 1.0, 1.375, 0.0)
    n = max(2, int(width / 2.2)); sillm = mat(f"sill{k}", tuple(min(1, c * 1.1) for c in color), 0.8)
    for fl in range(int((h - 4.5) / 3.2)):
        for i in range(n):
            wx = x0 + (i + 0.5) * width / n; wz = 5.2 + fl * 3.2
            bbox((1.1, 0.08, 1.7), (wx, yf + 0.02 * facing, wz), win_lit if rnd.random() < 0.28 else win_dark)
            bbox((1.3, 0.18, 0.08), (wx, yf + 0.06 * facing, wz - 0.9), sillm)
    box(f"corn{k}", (width - 0.1, 0.35, 0.3), (x0 + width / 2, yf + 0.12 * facing, h - 0.3), mat(f"cn{k}", tuple(min(1, c * 1.08) for c in color), 0.8))
x = -60.0; k = 0
while x < 60:
    w_ = rnd.choice([7.0, 8.5, 10.0, 12.0]); building(x, w_, 5.6, -1, k); x += w_; k += 1
x = -60.0
while x < 60:
    w_ = rnd.choice([7.0, 8.5, 10.0, 12.0]); building(x, w_, -8.4, +1, k); x += w_; k += 1
black = mat("black_metal", (0.02, 0.02, 0.025), 0.4, 0.6); red = mat("pillar_red", (0.7, 0.02, 0.02), 0.35)
lampglow = emit_mat("lamp", (1.0, 0.85, 0.6), 6)
for x in range(-54, 60, 16):
    for y, s in ((1.85, 1), (-5.35, -1)):
        cyl(f"lp{x}{y}", 0.07, 7.0, (x, y, 3.5), black); tube(f"lpa{x}{y}", (x, y, 6.9), (x, y - 0.9 * s, 6.9), 0.04, black)
        sphere(f"lpl{x}{y}", 0.16, (x, y - 0.9 * s, 6.75), lampglow)
shelter = empty("shelter", (8.5, 2.35, 0))
for dx in (-1.5, 1.5): box(f"sh_post{dx}", (0.06, 0.06, 2.5), (dx, 0.55, 1.25), black, parent=shelter)
box("sh_roof", (3.2, 1.5, 0.08), (0, 0.3, 2.52), black, parent=shelter)
box("sh_back", (3.0, 0.03, 1.9), (0, 0.95, 1.3), glass_mat("sh_glass"), parent=shelter)
box("sh_ad", (1.1, 0.06, 1.7), (1.55, 0.3, 1.2), emit_mat("ad", (0.95, 0.85, 0.7), 2.5), parent=shelter)
box("phone_box", (0.95, 0.95, 2.5), (19.0, 2.1, 1.25), red, bevel=0.03)
for x in range(-50, 60, 3):
    if abs(x) > 14 and not (-17 < x < -12): bbox((0.11, 0.11, 0.9), (x + 0.5, 1.72, 0.45), black)
bark = mat("bark", (0.12, 0.09, 0.07), 0.9)
for x in range(-56, 60, 11):
    tube(f"tr{x}", (x, -6.2, 0), (x + 0.2, -6.2, 5.0), 0.16, bark)
    for j in range(6):
        ang = rnd.uniform(0, 6.28); L_ = rnd.uniform(1.2, 2.2); z0 = rnd.uniform(3.0, 4.8)
        p0_, p1_ = Vector((x + 0.1, -6.2, z0)), Vector((x + 0.1 + L_ * math.cos(ang), -6.2 + L_ * math.sin(ang), z0 + rnd.uniform(0.8, 1.6)))
        bbox((0.08, 0.08, (p1_ - p0_).length), (p0_ + p1_) / 2, bark, (p1_ - p0_).to_track_quat("Z", "Y").to_euler())
bulb = emit_mat("bulb", (1.0, 0.82, 0.45), 14); gold = emit_mat("bauble_g", (1.0, 0.7, 0.25), 6); redb = emit_mat("bauble_r", (1.0, 0.15, 0.12), 6)
for x in range(-52, 60, 9):
    for z_off in (0.0, 0.7):
        for i in range(0, 45):
            u = i / 44; y = lerp(5.6, -8.4, u); z = 10.5 + z_off - 1.6 * math.sin(math.pi * u)
            bsphere(0.06, (x, y, z), bulb, seg=6)
    for i, u in enumerate((0.3, 0.5, 0.7)):
        y = lerp(5.6, -8.4, u); z = 10.5 - 1.6 * math.sin(math.pi * u) - 0.8
        bsphere(0.38, (x, y, z), gold if i != 1 else redb, seg=14)
flush_batches()
# red double-decker bus (no logos), in the bus lane
bus = empty("bus", (-200, -0.1, 0))
busred = mat("busred", (0.72, 0.03, 0.03), 0.3, 0.1); busglass = mat("busglass", (0.04, 0.05, 0.07), 0.05, 0.4)
box("bus_body", (11.0, 2.5, 4.0), (0, 0, 2.3), busred, bevel=0.15, parent=bus)
for z in (1.9, 3.6):
    for side in (-1, 1): box(f"bus_win{z}{side}", (9.6, 0.05, 0.85), (0.3, side * 1.27, z), busglass, parent=bus)
for side in (-1, 1): box(f"bus_front{side}", (0.05, 2.2, 0.9 if side > 0 else 0.7), (side * 5.52, 0, 2.0 if side > 0 else 3.6), busglass, parent=bus)
box("bus_dest", (0.06, 1.6, 0.35), (-5.53, 0, 3.1), emit_mat("dest", (1, 0.75, 0.2), 4), parent=bus)
box("bus_stripe", (11.05, 2.55, 0.12), (0, 0, 1.25), mat("bus_stripe", (0.9, 0.85, 0.75), 0.4), parent=bus)
tyre = mat("tyre", (0.02, 0.02, 0.02), 0.9)
for wx in (-3.6, 3.4):
    for side in (-1, 1): cyl(f"bus_wh{wx}{side}", 0.5, 0.3, (wx, side * 1.15, 0.5), tyre, rot=(math.radians(90), 0, 0), verts=20, parent=bus)
# the cyclist's bike (blue, no delivery box: not the Part 1 thief)
bike = empty("bike", (0, -200, 0))
bblue = mat("bike_blue", (0.08, 0.25, 0.7), 0.35, 0.3)
for wx in (-0.55, 0.55):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.34, minor_radius=0.025, location=(wx, 0, 0.36), rotation=(math.radians(90), 0, 0))
    o = bpy.context.active_object; o.data.materials.append(tyre); o.parent = bike
for p0, p1 in [((-0.55, 0, 0.36), (-0.05, 0, 0.42)), ((-0.05, 0, 0.42), (-0.18, 0, 0.82)), ((-0.18, 0, 0.82), (0.42, 0, 0.88)),
               ((-0.05, 0, 0.42), (0.42, 0, 0.88)), ((0.42, 0, 0.88), (0.55, 0, 0.36)), ((0.42, 0, 0.88), (0.38, 0, 1.08)), ((-0.55, 0, 0.36), (-0.18, 0, 0.82))]:
    tube("bkf", p0, p1, 0.024, bblue, parent=bike)
box("bike_seat", (0.26, 0.13, 0.05), (-0.2, 0, 0.86), black, bevel=0.02, parent=bike)
tube("bike_bars", (0.38, -0.28, 1.08), (0.38, 0.28, 1.08), 0.022, black, parent=bike)
# Jess's shopping bags (generic, no brands): a red one and a white one, swinging from her right hand
bagm = [mat("bag_red", (0.75, 0.06, 0.08), 0.55), mat("bag_white", (0.9, 0.9, 0.88), 0.6)]
BAGS = []
for i in range(2):
    e_ = empty(f"bag{i}")
    box(f"bagbody{i}", (0.30 - 0.04 * i, 0.11, 0.36 - 0.04 * i), (0, 0, -0.26 + 0.02 * i), bagm[i], bevel=0.008, parent=e_)
    tube(f"baghandle{i}a", (-0.07, 0, -0.08), (0.0, 0, 0.0), 0.006, bagm[i], parent=e_); tube(f"baghandle{i}b", (0.07, 0, -0.08), (0.0, 0, 0.0), 0.006, bagm[i], parent=e_)
    BAGS.append(e_)
# pigeons on the pavement where they stop (fly off on "My BANK?!")
pig_body = mat("pigeon", (0.45, 0.46, 0.52), 0.8); pig_neck = mat("pigeon_neck", (0.2, 0.32, 0.3), 0.5, 0.3); pig_wing = mat("pigeon_wing", (0.38, 0.39, 0.45), 0.8)
PIGEONS = []

# =====================================================================================================================
# DEN (x=200): bench, laptop facing him, shelves of boxes, the hooded figure in a headset, his cheap phone + a SIM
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
for i in range(4):   # a stack of cheap SIM-card packets on the bench (the call-centre corner)
    box(f"dn_simpack{i}", (0.12, 0.08, 0.01), OD + Vector((-0.75 + 0.02 * i, -0.62, 0.79 + 0.011 * i)), mat(f"dn_simp{i}", (0.85, 0.85, 0.9), 0.5), rot=(0, 0, 0.15 * i))
LAP_C = OD + Vector((0.05, -0.62, 0.79))
lapm = mat("dn_lap", (0.035, 0.035, 0.04), 0.65, 0.2)
box("dn_lap_base", (0.36, 0.25, 0.018), LAP_C, lapm, bevel=0.004)
box("dn_trackpad", (0.1, 0.065, 0.002), LAP_C + Vector((0.0, 0.075, 0.0095)), mat("dn_pad", (0.12, 0.12, 0.14), 0.3, 0.3))
LID_C = OD + Vector((0.05, -0.76, 0.905)); LID_R = Euler((math.radians(14), 0, 0))
box("dn_lap_lid", (0.36, 0.012, 0.24), LID_C, lapm, rot=tuple(LID_R), bevel=0.004)
SCR_N = (LID_R.to_matrix() @ Vector((0, 1, 0))).normalized()
SCR_C = LID_C + SCR_N * 0.0072
lm_, LAP_TX = img_mat("dn_lapscr", 2.0); bpy.ops.mesh.primitive_plane_add(size=1, location=SCR_C, rotation=(math.radians(76), 0, math.radians(180)))
lap_scr = bpy.context.active_object; lap_scr.scale = (0.33, 0.21, 1); lap_scr.data.materials.append(lm_)
TRACKPAD = LAP_C + Vector((0.0, 0.075, 0.012))
HPH_REST = OD + Vector((0.42, -0.55, 0.79))         # his phone lies flat on the bench, screen up
box("dn_sim", (0.025, 0.015, 0.001), OD + Vector((0.32, -0.5, 0.786)), mat("dn_simcard", (0.9, 0.9, 0.92), 0.4))
cyl("dn_stool", 0.2, 0.5, OD + Vector((0, 0.15, 0.25)), mat("dn_stoolm", (0.04, 0.04, 0.045), 0.5), verts=20)
HOOD = load_char("Male_Adult_06", False, "tex")
hood_m = mat("hood_fabric", (0.035, 0.035, 0.04), 0.95)
for m_ in HOOD["meshes"]:
    for sl in m_.material_slots: sl.material = hood_m
hood = sphere("hood", 0.14, (0, 0, -60), hood_m, seg=32)
for f_ in hood.data.polygons: f_.use_smooth = True
# headset: a rigid group in its own frame (x = his right, y = forward, z = up), placed on the hood every frame
HS = empty("headset"); hsm = mat("headset", (0.08, 0.08, 0.09), 0.4, 0.3); hsmic = mat("headset_mic", (0.02, 0.02, 0.02), 0.5)
for i in range(8):   # the band: a half circle over the top of the head, ear to ear
    a0, a1 = math.pi * i / 8, math.pi * (i + 1) / 8
    tube(f"hs_band{i}", (0.155 * math.cos(a0), 0, 0.155 * math.sin(a0)), (0.155 * math.cos(a1), 0, 0.155 * math.sin(a1)), 0.011, hsm, parent=HS)
for sx in (-1, 1): cyl(f"hs_cup{sx}", 0.055, 0.035, (sx * 0.15, 0, -0.02), hsm, rot=(0, math.radians(90), 0), verts=20, parent=HS)
tube("hs_boom", (-0.155, 0.0, -0.04), (-0.07, 0.13, -0.11), 0.006, hsmic, parent=HS)
MIC = sphere("hs_mic", 0.016, (-0.065, 0.135, -0.112), hsmic, seg=10, parent=HS)
lamp("dn_tube", "AREA", OD + Vector((0, 0.6, 3.0)), 70, (0.75, 0.9, 1.0), 1.4, OD + Vector((0, -0.6, 0.8)))
box("dn_tube_glow", (1.2, 0.08, 0.04), OD + Vector((0, 0.6, 3.12)), emit_mat("dn_tubem", (0.8, 0.95, 1.0), 6))
lap_glow = lamp("dn_lapglow", "AREA", SCR_C + SCR_N * 0.05, 14, (0.6, 0.7, 1.0), 0.3, SCR_C + SCR_N * 1.0)
lamp("dn_rim", "AREA", OD + Vector((1.4, 1.6, 2.0)), 45, (0.5, 0.6, 1.0), 0.8, OD + Vector((0, 0, 1.2)))
ph_glow = lamp("ph_glow", "POINT", (0, 0, -50), 0.6, (0.75, 0.85, 1.0), 0.05, shadow=False)   # Jess's screen lights her face
ph_glow.visible_camera = False

# =====================================================================================================================
# cast
C = {"YOU": load_char("Female_Adult_01", True, "tex"), "JESS": load_char("Female_Adult_15", True, "tex")}
RIDER = load_char("Male_Adult_16", False, "tex")
EXTRAS = []
ext_specs = [("Male_Adult_01", "m_walk_neutral", 1, 4.75, 1.25), ("Female_Adult_02", "f_walk_neutral_01", -1, 5.05, 1.15),
             ("Male_Adult_03", "m_walk_stroll_01", 1, 4.95, 1.0), ("Female_Adult_08", "f_walk_stroll_01", -1, 4.65, 1.0),
             ("Male_Adult_09", "m_walk_neutral", -1, 4.85, 1.2), ("Female_Adult_12", "f_walk_neutral", 1, 5.1, 1.15),
             ("Male_Adult_07", "m_walk_cool_01", -1, -6.9, 1.1), ("Female_Adult_17", "f_walk_stroll_01", 1, -7.3, 1.0),
             ("Female_Adult_04", "f_walk_fast_01", 1, -7.6, 1.3), ("Male_Adult_18", "m_walk_fast_01", -1, -7.05, 1.25)]
for i, (nm, clip, dirn, y, sp) in enumerate(ext_specs):
    fac = not os.path.exists(os.path.join(rig.A, nm, f"{nm}.fbx"))     # some extras only come as the _facial model
    c = load_char(nm, fac, "tex"); c.update(clip=clip, dirn=dirn, y=y, speed=sp, x0=rnd.uniform(-25, 25)); EXTRAS.append(c)
SIT = "m_sit_chair_idle_neutral_01"
OFFSTAGE = Vector((0, 0, -200))
def head_of(who): return bone_world((C[who] if who in C else HOOD)["arm"], "Bip01 Head")

# =====================================================================================================================
# choreography: key times (all from the voice timeline; the same anchors as sfx_part3.py)
X0, VSPD = 5.0, 0.72                       # they stroll -x along the near pavement
Y_YOU, Y_JESS = 2.55, 3.2
T_STOP = S["L12"] - 0.25                   # You stops dead and spins round
XS = X0 - VSPD * T_STOP                    # where they stop
def walk_x(t): return X0 - VSPD * min(t, T_STOP) - 0.12 * ramp(t, T_STOP, T_STOP + 0.5)
YOU_STAND, JESS_STAND = Vector((XS - 0.5, 2.85, 0)), Vector((XS + 0.45, 2.95, 0))
H_YOU, H_JESS = 53.0, -53.0                # facing each other, three-quarters to the road side
for i in range(6):                          # pigeons behind where Jess will stand
    rp = random.Random(50 + i); PIGEONS.append(dict(base=Vector((XS + rp.uniform(-1.4, 1.8), rp.uniform(3.85, 4.35), 0.14)), h=rp.uniform(0, 6.28),
                                                     dt=rp.uniform(0.0, 0.2), dirv=Vector((rp.uniform(-1, 1), rp.uniform(0.4, 1.0), 0)).normalized(), ph=rp.uniform(0, 6)))
for i, pg in enumerate(PIGEONS):
    e_ = empty(f"pigeon{i}"); pg["obj"] = e_
    b_ = sphere(f"pg_body{i}", 0.1, (0, 0, 0.09), pig_body, seg=12, parent=e_); b_.scale = (0.75, 1.25, 0.75)
    hd_ = sphere(f"pg_head{i}", 0.04, (0, -0.12, 0.16), pig_neck, seg=10, parent=e_)
    tail = box(f"pg_tail{i}", (0.06, 0.1, 0.012), (0, 0.15, 0.09), pig_wing, parent=e_)
    wl = empty(f"pg_wl{i}"); wl.parent = e_; wl.location = (-0.05, 0, 0.13); box(f"pg_wingL{i}", (0.16, 0.12, 0.008), (-0.08, 0, 0), pig_wing, parent=wl)
    wr = empty(f"pg_wr{i}"); wr.parent = e_; wr.location = (0.05, 0, 0.13); box(f"pg_wingR{i}", (0.16, 0.12, 0.008), (0.08, 0, 0), pig_wing, parent=wr)
    pg.update(head=hd_, wl=wl, wr=wr)
T_FLY = S["L22"] + 0.15

T_CYC = S["L03"] - 0.35                    # the cyclist passes You (she clutches her phone)
def cyc_x(t): return walk_x(T_CYC) + 6.0 * (t - T_CYC)
def bus_x(t): x_ = walk_x(S["L04"]) + 22.0 - 12.0 * (t - S["L04"]); return x_ if -60 < x_ < 60 else -200
T_LOWER = S["L05"] - 0.65                  # Jess takes the phone off her ear to read the code (speaker on)
T_TEXT = S["L05"] - 0.55                   # the code text lands
DIGITS = [(W("L05", "four"), 0), (W("L05", "eight"), 1), (W("L08", "two"), 2), (W("L11", "nine"), 3), (W("L17", "one"), 4), (W("L17", "three"), 5)]
def digits_read(t): return sum(1 for tm, _ in DIGITS if t >= tm)
T_NEVER = W("L06", "never") - 0.1
T_TELL = S["L10"]
DIVE = E["L13"] + 0.05                     # into Jess's phone speaker
T_DEN = DIVE + 0.8                         # (inside the sound-wave tunnel) out of his headset mic
T_MUTE, T_UNMUTE = S["L14"] - 0.25, S["L15"] - 0.15
T_BACK = S["L16"]                          # hard cut back to the street
T_TWIRL = S["L17"] - 0.1
T_DONE = W("L17", "three") + 0.8           # his laptop: SIM activated
T_CALLEND = E["L18"] + 0.1
T_DRAIN0, T_DRAIN1 = E["L18"] + 0.45, E["L18"] + 0.95
T_SIMINS = E["L19"] + 0.05                 # den insert: SIM activated, his phone lights up
T_REVEAL = T_SIMINS + 1.1
T_DROP = S["L22"] + 0.05                   # the bags hit the pavement
T_GIVE0, T_GIVE1 = S["L23"] + 0.25, S["L23"] + 0.9   # You holds her phone out ... Jess takes it
T_TAP = S["L24"] + 1.2                     # "Call fraud team"
T_EAR2 = S["L25"] - 0.35                   # Jess: You's phone to her ear
T_DEAD = S["L27"] - 0.5                    # den insert: his SIM dies
T_DEADINS = S["L27"] - 0.6
T_RETURN = E["L27"] + 0.2                  # Jess gives You's phone back
T_BARS = E["L27"] + 0.25
T_RING = S["L28"] - 0.95
T_ANSWER = S["L28"] - 0.15
T_HANG = E["L29"] + 0.05
TUNNEL = (DIVE + 0.5, DIVE + 1.05)          # compose_part3.py: the sound-wave tunnel over the dive cut

def cam_of(loc, tgt, lens, foc=None, roll=0.0): return Vector(loc), Vector(tgt), lens, Vector(foc if foc is not None else tgt), roll
def phone_nup(ph):
    M = ph.matrix_world.to_3x3(); return ph.matrix_world.translation.copy(), (M @ Vector((0, 0, 1))).normalized(), (M @ Vector((0, 1, 0))).normalized()
def jx(t): return walk_x(t) + 0.1
def mid_walk(t): return Vector((walk_x(t) + 0.05, (Y_YOU + Y_JESS) / 2, 1.5))

# ---------------------------------------------------------------- street shots
def sh_open(t):     # NEW opening shot: low, tracking her swinging bags, tilting up to her delighted face
    u = ramp(t, 0.15, S["L02"] - 0.2); hJ = head_of("JESS"); bagp = BAGS[0].matrix_world.translation
    eye = Vector((jx(t) - 1.25, Y_JESS + 0.55, lerp(0.45, 1.35, u)))
    tgt = bagp.lerp(hJ + Vector((0, 0, -0.05)), u)
    return cam_of(eye, tgt, lerp(32, 38, u), tgt)
def sh_walk(t):     # walking two-shot, dolly backwards ahead of them; the cyclist whips past on the kerb side
    m = mid_walk(t); hY, hJ = head_of("YOU"), head_of("JESS"); mm = (hY + hJ) / 2
    return cam_of(Vector((m.x - 2.7, 2.95, 1.42)), mm + Vector((0, 0, -0.2)), 30, mm)
def sh_callside(t): # close on Jess, phone at her ear, shop side; the bus passes behind them
    hJ = head_of("JESS"); u = ramp(t, S["L04"], T_TEXT)
    return cam_of(hJ + Vector((-1.15 + 0.15 * u, 0.75, -0.12)), hJ + Vector((0, -0.05, -0.08)), 42, hJ)
def sh_text(t):     # over her right shoulder onto the code text; slow push-in
    p, n, up = phone_nup(JPH); hJ = head_of("JESS"); u = ramp(t, T_TEXT, S["L06"] + 1.0)
    eye = hJ + (p - hJ) * 0.2 + Vector((0.08, 0.16, 0.1))
    return cam_of(eye.lerp(p + (eye - p) * 0.7, u), p, 34, p)
def sh_charmed(t):  # Jess close, walking, reading off the phone in front of her face
    hJ = head_of("JESS"); u = ramp(t, S["L06"] + 1.0, S["L09"])
    return cam_of(hJ + Vector((-1.0 + 0.15 * u, -0.3, -0.22)), hJ + Vector((0, 0, -0.045)), 42, hJ)   # eyes ~40%: clear of the code boxes
def sh_tell(t):     # medium on Jess juggling her bags; snap push-in on the phone when the voice pushes back
    hJ = head_of("JESS"); p = JPH.matrix_world.translation
    snap = ramp(t, T_TELL - 0.02, T_TELL + 0.22) * (1 - ramp(t, S["L11"] - 0.1, S["L11"] + 0.3))
    tgt = (hJ + Vector((0, 0, -0.2))).lerp(p.lerp(hJ, 0.75), snap)   # her eyes stay below the code boxes
    return cam_of(hJ + Vector((-1.35, -0.5, -0.22)), tgt, lerp(36, 62, snap), tgt)
def sh_clock(t):    # whip round to You: she has stopped dead; on "Oi, camera" she glares straight down the lens
    hY = head_of("YOU"); u = ramp(t, S["L12"] - 0.05, S["L12"] + 0.3)
    base = YOU_STAND + Vector((0.55, -1.15, 1.48))
    return cam_of(base + Vector((0.6 * (1 - u), 0, 0)), hY + Vector((0, 0, -0.06)), 40, hY)
CAM_CLOCK_END = None
def sh_dive(t):     # into Jess's phone speaker (the top of the phone, in front of her face)
    u = ease(clamp((t - DIVE) / (T_DEN - DIVE))) ** 1.3; p, n, up = phone_nup(JPH)
    start = YOU_STAND + Vector((0.55, -1.15, 1.48)); spk = p + up * 0.068
    end = spk + n * 0.012
    return cam_of(start.lerp(end, u), (head_of("YOU")).lerp(spk, min(1.0, u * 1.6)), lerp(40, 22, u), spk)
def sh_toolate(t):  # hard cut back: wide two-shot from the road side; You lunges, Jess twirls away (toward the lens); slow push
    m = (YOU_STAND + JESS_STAND) / 2; u = ease(ramp(t, T_BACK, E["L18"] + 0.3))
    return cam_of(Vector((m.x + 0.1 + 0.1 * u, 0.65, 1.32)), m + Vector((0.05 * u, 0, 1.15 + 0.03 * u)), lerp(27, 28.5, u), m + Vector((0, 0, 1.4)))
def sh_nosvc(t):    # tight on her screen (bars drain, No Service), then up and over the phone to her face
    p, n, up = phone_nup(JPH); hJ = head_of("JESS"); u = ramp(t, E["L18"] + 1.25, S["L19"] + 0.25)
    near = p + n * 0.17 + up * 0.02
    FJ, RJ = body_frame(C["JESS"]); far = hJ + FJ * 0.85 - RJ * 0.12 + Vector((0, 0, -0.04))   # in front of her face, above the phone
    eye = near.lerp(far, u) + Vector((0, 0, 0.18 * math.sin(math.pi * u)))
    return cam_of(eye, p.lerp(hJ + Vector((0, 0, -0.04)), u), lerp(30, 40, u), p.lerp(hJ, u))
def sh_reveal(t):   # slow push-in on You: deadly calm
    hY = head_of("YOU"); u = ramp(t, T_REVEAL, S["L22"])
    return cam_of(hY + Vector((0.6, -0.78 + 0.25 * u, -0.08)), hY + Vector((0.02, 0, 0.02)), lerp(40, 48, u), hY)   # her eyes ~37%: clear of NO SERVICE
def sh_shriek(t):   # whip to Jess: MY BANK?!; the bags drop and the pigeons scatter behind her
    hJ = head_of("JESS"); u = ramp(t, S["L22"] - 0.05, S["L22"] + 0.2)
    return cam_of(hJ + Vector((-0.35 + 0.3 * (1 - u), -1.35, -0.25)), hJ + Vector((0, 0, -0.32)), 30, hJ)
def orbit(t, t0, t1, a0, a1, r=2.0, z=1.42, lens=30):
    m = (YOU_STAND + JESS_STAND) / 2; u = ramp(t, t0, t1); ang = math.radians(lerp(a0, a1, u))
    eye = m + Vector((r * math.sin(ang), -r * math.cos(ang), z)); tgt = m + Vector((0, 0, 1.28))
    return cam_of(eye, tgt, lens, tgt)
def sh_hand(t): return orbit(t, S["L23"], S["L24"], -25, -5)
def sh_site(t):     # insert: You's phone in Jess's hands, the network's fraud page, her thumb taps "Call fraud team"
    p, n, up = phone_nup(NEW); return cam_of(p + n * 0.2 + up * 0.02, p, 30, p)
def sh_fixcall(t): return orbit(t, T_EAR2 - 0.3, T_DEADINS, -5, 25, 1.9)
JREAD = [None]      # where Jess's phone settles to read it (set each frame by the action code)
def sh_ring(t):     # insert over her shoulder: bars back, 'Your Bank?' rings. The eye hangs off the settled phone spot,
    p, n, up = phone_nup(JPH); hJ = head_of("JESS"); q = JREAD[0] if JREAD[0] is not None else p   # so it never sits in her arm while she lifts it
    eye = hJ + (q - hJ) * 0.25 + Vector((0.1, 0.1, 0.1)); return cam_of(eye, q.lerp(p, 0.3), 34, q)
def sh_payoff(t):   # slow push-in on Jess as she answers, then hangs up on the 'bank'
    hJ = head_of("JESS"); u = ramp(t, T_ANSWER, S["L30"])
    return cam_of(hJ + Vector((-0.6, -0.85 + 0.2 * u, -0.08)), hJ + Vector((0, 0, -0.02)), lerp(40, 48, u), hJ)
def sh_horror(t):   # reverse on You: horrified
    hY = head_of("YOU"); return cam_of(hY + Vector((0.6, -0.75, -0.1)), hY + Vector((0.02, 0, -0.02)), 44, hY)
def sh_smug(t):     # Jess, smug for the first time in the series. Hard cut.
    hJ = head_of("JESS"); u = ramp(t, S["L31"], T_END)
    return cam_of(hJ + Vector((-0.62, -0.72 + 0.12 * u, -0.06)), hJ + Vector((0, 0, 0.0)), lerp(46, 52, u), hJ)   # faces ~35%: clear of the app bar
# ---------------------------------------------------------------- den shots
def hs_frame():
    return HS.matrix_world
def hood_ots(): hh = head_of("HOOD"); return hh + Vector((0.5, 0.42, 0.08))
def sh_den(t):      # out of his headset mic, back over his right shoulder onto the Replace SIM page
    u = ease(clamp((t - T_DEN) / 1.1)); M = hs_frame(); mic = M @ MIC.location
    start = mic + (M.to_3x3() @ Vector((0, 1, 0))).normalized() * 0.02
    side = head_of("HOOD") + Vector((0.55, -0.22, 0.05))                    # round his right side, never through the hood
    eye = start.lerp(side, u).lerp(side.lerp(hood_ots(), u), u)
    w = ease(ramp(t, T_DEN + 1.1, T_BACK))      # then a slow push down his sight line onto the page, so the 4 s hold never sits still
    tg = SCR_C.lerp(SCR_C + Vector((0, 0, -0.02)), u); eye = eye.lerp(tg + (eye - tg) * 0.85, w)
    return cam_of(eye, tg, lerp(22, 32, u) + 4 * w, SCR_C)
def sh_simins(t):   # den insert: his phone lights up with Jess's number; the laptop says SIM activated behind it
    u = ramp(t, T_SIMINS, T_REVEAL); p = HPH_REST
    return cam_of(p + Vector((0.12 - 0.04 * u, 0.42 - 0.08 * u, 0.3 - 0.04 * u)), p.lerp(SCR_C, 0.35), 32, p)
def sh_deadins(t):  # den insert over his LEFT shoulder (the phone hand is on the far side, so his arm never fills the frame):
    hd = head_of("HOOD"); _, fdir = face_dir(HOOD); fh = Vector((fdir.x, fdir.y, 0)).normalized()   # his phone dies; he shakes it
    rt = fh.cross(Vector((0, 0, 1))).normalized(); u = ease(ramp(t, T_DEADINS, T_BARS))
    tg = HPH_REST.lerp(hd + fh * 0.32 + Vector((0, 0, -0.18)), ramp(t, T_DEAD, T_DEAD + 0.25))   # the un-shaken spot: the phone shakes in frame
    eye = hd - rt * (0.35 - 0.06 * u) - fh * (0.14 - 0.04 * u) + Vector((0, 0, 0.1))
    return cam_of(eye, tg, lerp(32, 38, u), tg)

SHOTS = [("open", -1, S["L02"] + 0.4, sh_open), ("walk", S["L02"] + 0.4, S["L04"], sh_walk), ("callside", S["L04"], T_TEXT + 0.1, sh_callside),
         ("text", T_TEXT + 0.1, S["L06"] + 1.0, sh_text), ("charmed", S["L06"] + 1.0, S["L09"], sh_charmed), ("tell", S["L09"], S["L12"], sh_tell),
         ("clock", S["L12"], DIVE, sh_clock), ("dive", DIVE, T_DEN, sh_dive), ("den", T_DEN, T_BACK, sh_den),
         ("toolate", T_BACK, E["L18"] + 0.3, sh_toolate), ("nosvc", E["L18"] + 0.3, T_SIMINS, sh_nosvc), ("simins", T_SIMINS, T_REVEAL, sh_simins),
         ("reveal", T_REVEAL, S["L22"], sh_reveal), ("shriek", S["L22"], S["L23"], sh_shriek), ("hand", S["L23"], S["L24"], sh_hand),
         ("site", S["L24"], T_EAR2 - 0.3, sh_site), ("fixcall", T_EAR2 - 0.3, T_DEADINS, sh_fixcall), ("deadins", T_DEADINS, T_BARS, sh_deadins),
         ("ring", T_BARS, T_ANSWER, sh_ring), ("payoff", T_ANSWER, S["L30"], sh_payoff), ("horror", S["L30"], S["L31"], sh_horror),
         ("smug", S["L31"], T_END + 5, sh_smug)]
def shot_at(t):
    for sh in SHOTS:
        if sh[1] <= t < sh[2]: return sh
    return SHOTS[0] if t < SHOTS[0][1] else SHOTS[-1]
DEN_SHOTS = ("den", "simins", "deadins")

# =====================================================================================================================
# screens
def screen_jess(t):
    if t < T_TEXT: s_ = int(31 + t); return f"call_{s_}", lambda: UI.call_screen(s_)
    if t < T_CALLEND:
        p = round(clamp((t - T_TEXT) / 0.35), 2); rd = digits_read(t); s_ = int(31 + t)
        nv = round(0.5 + 0.5 * math.sin((t - T_NEVER) * 8), 1) if T_NEVER <= t < S["L07"] + 1.2 else 0.0
        return f"code_{p}_{rd}_{nv}_{s_}", lambda: UI.code_text(p, rd, nv, s_)
    if t < T_BARS:
        dr = round(clamp((t - T_DRAIN0) / (T_DRAIN1 - T_DRAIN0)), 2); bg_ = round(clamp((t - T_DRAIN1) / 0.3), 2)
        return f"nosvc_{dr}_{bg_}", lambda: UI.no_service(dr, bg_)
    if t < T_RING: n_ = min(4, 1 + int((t - T_BARS) / 0.11)); return f"bars_{n_}", lambda: UI.bars_back(n_)
    if t < T_ANSWER: pl = round(abs(math.sin((t - T_RING) * 4.5)), 1); return f"inc_{pl}", lambda: UI.incoming(pl)
    if t < T_HANG: s_ = int(t - T_ANSWER); return f"bankcall_{s_}", lambda: UI.call_screen(s_, False, "Your Bank?", "mobile")
    return "hungup", UI.hung_up
def screen_you(t):
    if t < S["L24"] - 0.1: return "ylock", lambda: UI.bars_back(4)
    if t < E["L24"] + 0.3: tp = 1.0 if t >= T_TAP else 0.0; return f"site_{tp}", lambda: UI.network_site(tp)
    if t < S["L26"] + 0.4: s_ = int(t - E["L24"]); return f"fraud_{s_}", lambda: UI.dialing(s_)
    s_ = int(t - S["L26"]); return f"bank_{s_}", lambda: UI.dialing(s_, "Your bank")
def screen_lap(t):
    n_ = sum(1 for tm, _ in DIGITS if t >= tm + 0.3); dn = round(clamp((t - T_DONE) / 0.3), 2)
    cr = int(t * 2) % 2 == 0
    return f"lapswap_{n_}_{dn}_{int(cr)}", lambda: UI.lap_swap(n_, dn, cr)
def screen_his(t):
    st = "off" if t < T_DONE + 0.2 else ("on" if t < T_DEAD else "dead"); return f"his_{st}", lambda: UI.his_phone(st)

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
def at_ear(c, side, ph):
    F, Rt = body_frame(c); h = head_of_c(c); s_ = 1 if side == "R" else -1
    ear = h + Rt * 0.105 * s_ + Vector((0, 0, 0.035)) + F * 0.035
    ph.location = ear; aim_screen(ph, ear - Rt * 0.3 * s_); ph.rotation_euler.rotate_axis("Z", math.radians(80 * s_))
    hand_to(c, side, ear + Vector((0, 0, -0.07)) - F * 0.02, (0, 0, -0.6))
    return ear
def head_of_c(c): return bone_world(c["arm"], "Bip01 Head")
def osc(t, f, t0, t1, a=1.0): return math.sin((t - t0) * f) * a * ramp(t, t0, t0 + 0.15) * (1 - ramp(t, t1 - 0.15, t1))

def set_frame(t, cam_loc=None):
    rig.T_NOW = t
    camp = cam_loc
    # ---------------- DEN: the hooded figure on his stool in a headset; types each digit as Jess reads it
    drive(HOOD, "HOOD", OD + Vector((0, 0.16, -0.3)), 0, SIT, t); sit_legs(HOOD)
    rot_bone(HOOD["arm"], "Bip01 Spine2", (0, 0, 7)); bpy.context.view_layer.update()
    shake_ = T_DEAD <= t < T_BARS + 0.3
    look_at(HOOD, (HPH.matrix_world.translation if shake_ else SCR_C + Vector((0, 0, -0.02))), 0.8)
    hd = head_of("HOOD"); hm = HOOD["arm"].matrix_world @ HOOD["arm"].pose.bones["Bip01 Head"].matrix
    hc = hd + hm.to_3x3() @ Vector((0.04, 0, 0)) + Vector((0, 0.03, 0.06))
    hood.matrix_world = Matrix.Translation(hc) @ Matrix.Diagonal((0.95, 1.22, 1.12, 1.0))
    _, fdir = face_dir(HOOD); fh = Vector((fdir.x, fdir.y, 0)).normalized(); up_ = Vector((0, 0, 1)); rt = fh.cross(up_).normalized()
    HS.matrix_world = Matrix(((rt.x, fh.x, up_.x, hc.x), (rt.y, fh.y, up_.y, hc.y), (rt.z, fh.z, up_.z, hc.z + 0.02), (0, 0, 0, 1)))
    tap = sum(0.012 * max(0.0, 1 - abs(t - (tm + 0.3)) / 0.07) for tm, _ in DIGITS)
    muting = T_MUTE <= t < S["L14"] + 0.5 or T_UNMUTE <= t < T_UNMUTE + 0.35
    cup = HS.matrix_world @ Vector((-0.17, 0.0, -0.02))
    if muting:   # taps a mute key at the keyboard's left edge (reaching for the headset cup swung his arm across the lens)
        t0_ = T_MUTE if t < T_UNMUTE else T_UNMUTE; lift = 0.035 * math.sin(min(1.0, (t - t0_) / 0.3) * math.pi)
        hand_to(HOOD, "L", LAP_C + Vector((-0.17, -0.05, 0.035 + lift)), (0, 0, -0.5))
    else: hand_to(HOOD, "L", LAP_C + Vector((-0.08, -0.03, 0.035 - tap)), (0, 0, -0.5))
    if shake_:
        k = ramp(t, T_DEAD, T_DEAD + 0.25); hp = HPH_REST.lerp(hd + fh * 0.32 + Vector((0, 0, -0.18)), k)
        hp = hp + Vector((0.02 * math.sin(t * 40), 0, 0.015 * math.sin(t * 33))) * k
        HPH.location = hp; aim_screen(HPH, hd); hand_to(HOOD, "R", hp + Vector((0, 0.02, -0.03)), (0, 0, -0.5))
    else:
        HPH.location = HPH_REST; HPH.rotation_euler = (0, 0, math.radians(188))   # top away from him: reads upright from his side
        hand_to(HOOD, "R", LAP_C + Vector((0.08, -0.03, 0.035 - tap)), (0, 0, -0.5))
    show(LAP_TX, *screen_lap(t)); show(HPH_TX, *screen_his(t))
    # ---------------- the street: bus, cyclist, extras, pigeons
    bus.location.x = bus_x(t)
    if T_CYC - 2.2 < t < T_CYC + 2.5:
        bike.location = Vector((cyc_x(t), 1.08, 0)); bike.rotation_euler = (0, 0, 0)
        drive(RIDER, "RIDER", bike.location + Vector((-0.22, 0, 0.32)), 90, SIT, t)
        gl, gr = bike.matrix_world @ Vector((0.38, 0.22, 1.08)), bike.matrix_world @ Vector((0.38, -0.22, 1.08))
        for side_, g_ in (("L", gl), ("R", gr)):
            sh_ = bone_world(RIDER["arm"], f"Bip01 {side_} UpperArm"); g2 = gl if (gl - sh_).length < (gr - sh_).length else gr
            hand_to(RIDER, side_, g2, (0, 0, -0.5))
    else:
        bike.location = Vector((0, -200, 0)); place_arm(RIDER, OFFSTAGE, 0)
    for i, c in enumerate(EXTRAS):
        x_ = c["x0"] + c["dirn"] * c["speed"] * t
        x_ = (x_ - (XS - 26)) % 52 + (XS - 26)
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
    # ---------------- You and Jess: walking until the stop, then standing facing each other
    Y, J = C["YOU"], C["JESS"]
    stopped = ramp(t, T_STOP, T_STOP + 0.55)
    wy = Vector((walk_x(t), Y_YOU, 0)); wj = Vector((jx(t), Y_JESS, 0))
    spin = ramp(t, S["L12"] - 0.15, S["L12"] + 0.35)
    locY = wy.lerp(YOU_STAND, stopped); hY_ = lerp(-90, H_YOU, spin)
    twirl = ramp(t, T_TWIRL, T_TWIRL + 0.6) * (1 - ramp(t, E["L18"] - 0.2, E["L18"] + 0.4))
    locJ = wj.lerp(JESS_STAND, stopped); hJ_ = lerp(-90, H_JESS, ramp(t, T_STOP, T_STOP + 0.7)) + 75 * twirl   # turns her phone shoulder away from You, face to the lens
    if t < T_STOP + 0.1:
        drive(Y, "YOU", locY, hY_, "f_walk_stroll_01", t * VSPD / 0.85); drive(J, "JESS", locJ, hJ_, "f_walk_stroll_01", t * VSPD / 0.85 + 0.45)
    else:
        lunge = S["L16"] - 0.05 <= t < E["L17"] + 0.2
        drive(Y, "YOU", locY, hY_, "f_idle_nervous_01" if lunge else "f_idle_neutral_01", t)
        drive(J, "JESS", locJ, hJ_, "f_idle_neutral_01", t + 1.3)
    # You leans in on the lunge
    lk = ramp(t, S["L16"] - 0.05, S["L16"] + 0.2) * (1 - ramp(t, E["L17"], E["L17"] + 0.35))
    if lk > 0: rot_bone(Y["arm"], "Bip01 Spine1", (0, 0, 14 * lk)); bpy.context.view_layer.update()
    # Jess bounces on the shriek
    if S["L22"] <= t < E["L22"] + 0.3:
        rot_bone(J["arm"], "Bip01 Spine1", (0, 0, osc(t, 18, S["L22"], E["L22"] + 0.3, 4))); bpy.context.view_layer.update()
    hY, hJ = head_of("YOU"), head_of("JESS")
    # ---- looks first (the Biped clavicles hang off the neck), then the hands
    pJ_now = JPH.matrix_world.translation.copy()
    cyc = Vector((cyc_x(t), 1.08, 1.4))
    if t < T_CYC - 1.6: lookY = hY + body_frame(Y)[0] * 2 + Vector((0, -1.2 * (0.5 + 0.5 * math.sin(t * 0.9)), -0.4))   # scanning the road
    elif t < T_CYC + 0.9: lookY = cyc                                                                         # the cyclist
    elif t < S["L12"] - 0.2: lookY = hY + body_frame(Y)[0] * 2 + Vector((0, -1.0 * (0.5 + 0.5 * math.sin(t * 1.1 + 1)), -0.35))
    elif t < S["L13"] - 0.1: lookY = pJ_now
    elif t < DIVE + 0.3 and camp is not None: lookY = camp                                                    # "Oi, camera"
    elif t < T_SIMINS: lookY = pJ_now
    elif t < T_GIVE0: lookY = hJ
    elif t < T_GIVE1: lookY = NEW.matrix_world.translation.copy()
    elif t < T_RING: lookY = hJ
    elif t < T_ANSWER + 0.3: lookY = pJ_now
    else: lookY = hJ
    look_at(Y, lookY, 0.85)
    if t < T_LOWER: lookJ = hJ + body_frame(J)[0] * 2 + Vector((0, -0.3, -0.25 + 0.15 * math.sin(t * 0.6)))
    elif t < S["L20"]: lookJ = pJ_now
    elif t < S["L22"]: lookJ = hY
    elif t < E["L22"]: lookJ = hJ + body_frame(J)[0] * 2 + Vector((0, 0, 0.6))
    elif t < T_EAR2: lookJ = NEW.matrix_world.translation.copy() if t >= T_GIVE1 - 0.2 else hY
    elif t < T_RING: lookJ = hY + Vector((0, 0, -0.1))
    elif t < T_ANSWER: lookJ = pJ_now
    elif t < E["L29"] + 0.3: lookJ = hJ + body_frame(J)[0] * 2 + Vector((0, 0, -0.2))
    else: lookJ = hY
    look_at(J, lookJ, 0.85)
    FY, RY = body_frame(Y); FJ, RJ = body_frame(J)
    chY, chJ = bone_world(Y["arm"], "Bip01 Spine2"), bone_world(J["arm"], "Bip01 Spine2")
    # ---- Jess: her phone (left hand), the bags (right hand)
    hJn = head_of("JESS")
    read_p = chJ + FJ * 0.34 - RJ * 0.08 + Vector((0, 0, 0.0))     # chest height: she reads looking down, her mouth stays visible
    JREAD[0] = read_p.copy()
    if t < T_LOWER:
        at_ear(J, "L", JPH)
    elif t < T_RING - 0.1:
        k = ramp(t, T_LOWER, T_LOWER + 0.4)
        if k < 1:
            ear = at_ear(J, "L", JPH); hold(J, "L", JPH, ear.lerp(read_p, k), hJn + Vector((0, 0, 0.03)))
        else:
            low = ramp(t, T_GIVE1 - 0.3, T_GIVE1) if t < T_RING else 0.0       # lowers her own phone when she takes You's
            hold(J, "L", JPH, read_p.lerp(chJ + FJ * 0.12 - RJ * 0.22 + Vector((0, 0, -0.35)), low), hJn + Vector((0, 0, 0.03)))
    elif t < T_ANSWER:
        k = ramp(t, T_RING - 0.1, T_RING + 0.25); hold(J, "L", JPH, (chJ + FJ * 0.12 - RJ * 0.22 + Vector((0, 0, -0.35))).lerp(read_p, k), hJn)
    elif t < T_HANG:
        k = ramp(t, T_ANSWER, T_ANSWER + 0.3)
        if k < 1: ear = at_ear(J, "L", JPH); hold(J, "L", JPH, read_p.lerp(ear, k), hJn)
        else: at_ear(J, "L", JPH)
    else:
        k = ramp(t, T_HANG, T_HANG + 0.35); hold(J, "L", JPH, read_p.lerp(chJ + FJ * 0.1 - RJ * 0.22 + Vector((0, 0, -0.35)), k), hJn)
    pp, pn, _ = phone_nup(JPH); ph_glow.location = pp + pn * 0.12
    # bags in her right hand until she drops them on "My BANK?!"
    swing = math.sin(t * VSPD / 0.85 * 2 * math.pi * 0.9) * (1 - stopped) + 0.6 * osc(t, 7, S["L09"], E["L09"], 1) + 0.8 * osc(t, 9, T_TWIRL, E["L17"] + 0.3, 1)
    if t < T_DROP:
        hj = chJ + RJ * 0.27 + FJ * 0.03 + Vector((0, 0, -0.62 + 0.18 * osc(t, 6, S["L09"], E["L09"], 1)))
        hand_to(J, "R", hj, (0, 0, -0.6)); curl(J["arm"], 60, ("R",))
        hw = bone_world(J["arm"], "Bip01 R Hand")
        for i, bg_ in enumerate(BAGS):
            bg_.location = hw + RJ * (0.03 - 0.06 * i) + Vector((0, 0, -0.06)); bg_.rotation_euler = (math.radians(12 * swing * (1 - 0.3 * i)), 0, math.atan2(FJ.y, FJ.x))
    else:
        tf = t - T_DROP
        for i, bg_ in enumerate(BAGS):
            p0 = JESS_STAND + RJ * (0.3 - 0.06 * i) + FJ * 0.05 + Vector((0, 0, 0.82))   # where her hand was (she is standing still by now)
            zf = max(0.37 - 0.02 * i, p0.z - 4.9 * tf * tf)
            bg_.location = Vector((p0.x + 0.05 * i, p0.y, zf)); bg_.rotation_euler = (0, math.radians(8 + 10 * i) * ramp(t, T_DROP + 0.25, T_DROP + 0.45), math.atan2(FJ.y, FJ.x))
    # Jess's right hand after the drop: to her mouth (shriek), takes You's phone, holds it at her ear, gives it back, hip
    if t >= T_DROP:
        if t < T_GIVE0: hand_to(J, "R", hJn + FJ * 0.1 + RJ * 0.02 + Vector((0, 0, -0.12)), (0, 0, -0.5))
        elif t < T_GIVE1:
            meet = (chY + chJ) / 2 + Vector((0, 0, -0.08)); hand_to(J, "R", bone_world(J["arm"], "Bip01 R Hand").lerp(meet, ramp(t, T_GIVE0, T_GIVE1)), (0, 0, -0.5))
        elif t < T_RETURN:
            rp_ = chJ + FJ * 0.32 + RJ * 0.05 + Vector((0, 0, 0.1)); ke = ramp(t, T_EAR2 - 0.3, T_EAR2)   # reads it, then lifts it to her ear
            if ke <= 0: hold(J, "R", NEW, rp_, hJn + Vector((0, 0, 0.03)))
            elif ke < 1: ear = at_ear(J, "R", NEW); hold(J, "R", NEW, rp_.lerp(ear, ke), hJn + Vector((0, 0, 0.03)))
            else: at_ear(J, "R", NEW)
        else:
            hip = chJ + RJ * 0.2 + FJ * 0.02 + Vector((0, 0, -0.38)); hand_to(J, "R", hip, (0, 0, -0.4))
    # ---- You: her phone clamped to her chest while walking; clutches it at the cyclist; lunges; hands it over
    if t < T_GIVE0 - 0.05 or t >= T_RETURN:
        clutch = ramp(t, T_CYC - 0.3, T_CYC) * (1 - ramp(t, T_CYC + 1.0, T_CYC + 1.6))
        if t >= T_RETURN:   # takes it back from Jess
            k = ramp(t, T_RETURN, T_RETURN + 0.4); p_ = (chJ + FJ * 0.3).lerp(chY + FY * 0.13 + RY * 0.03 + Vector((0, 0, -0.02)), k)
        else:
            p_ = chY + FY * (0.12 + 0.03 * clutch) + RY * 0.03 + Vector((0, 0, -0.02 + 0.06 * clutch))
        hold(Y, "R", NEW, p_, p_ - FY * 0.5 + Vector((0, 0, 0.1)))
        if clutch > 0.05: hand_to(Y, "L", p_ + FY * 0.03 - RY * 0.05, (0, 0, -0.5))
    elif t < T_GIVE1:
        k = ramp(t, T_GIVE0 - 0.05, T_GIVE1 - 0.1); meet = (chY + chJ) / 2 + Vector((0, 0, -0.08))
        hold(Y, "R", NEW, (chY + FY * 0.13).lerp(meet, k), hY)
    # You's left hand: reaches for Jess's phone on the lunge; points at the phone on L24; palms up on L30
    if lk > 0.02: hand_to(Y, "L", bone_world(Y["arm"], "Bip01 L Hand").lerp(pJ_now, 0.85 * lk), (0, 0, -0.4))
    elif S["L24"] <= t < E["L24"]:
        hand_to(Y, "L", chY + FY * 0.35 - RY * 0.05 + Vector((0, 0, 0.05)), (0, 0, -0.5))
    elif S["L30"] - 0.05 <= t < S["L31"] + 0.4:
        k = ramp(t, S["L30"] - 0.05, S["L30"] + 0.25) * (1 - ramp(t, S["L31"], S["L31"] + 0.4))
        hand_to(Y, "L", bone_world(Y["arm"], "Bip01 L Hand").lerp(chY + FY * 0.35 - RY * 0.32 + Vector((0, 0, -0.05)), k), (0, 0, -0.5))
    # ---- screens
    show(JPH_TX, *screen_jess(t)); show(NEW_TX, *screen_you(t))
    # ---- faces
    set_face(Y, t, "YOU", [[0, "focused", 0.8], [T_CYC - 0.25, "shock", 1], [T_CYC + 0.6, "worried", 0.8], [S["L04"], "focused", 0.6],
                           [S["L12"] - 0.1, "dread", 1], [S["L13"], "angry", 1], [S["L16"], "panic", 1], [E["L17"] + 0.2, "dread", 0.9],
                           [S["L20"], "focused", 1], [S["L22"], "surprised", 0.6], [S["L23"], "focused", 1], [T_RING, "worried", 0.7],
                           [S["L30"], "shock", 1], [S["L31"] + 0.5, "incredulous", 0.9], [E["L31"], "happy", 0.4]], lips=True)
    set_face(J, t, "JESS", [[0, "excited", 1], [S["L02"], "proud", 0.9], [S["L04"], "happy", 0.8], [S["L05"], "focused", 0.6],
                            [S["L06"], "puzzled", 0.9], [S["L07"], "sweet", 1], [S["L09"], "happy", 0.7], [S["L10"] + 0.2, "surprised", 0.8],
                            [S["L11"], "panic", 0.5], [S["L12"], "focused", 0.6], [S["L17"], "proud", 1], [E["L18"], "happy", 0.6],
                            [T_DRAIN1, "worried", 0.8], [S["L19"], "dread", 0.9], [S["L22"], "shock", 1], [S["L23"], "panic", 0.6],
                            [S["L25"], "panic", 1], [E["L27"], "worried", 0.5], [T_RING, "surprised", 0.6], [S["L29"], "proud", 0.9],
                            [S["L31"], "smug", 1]], lips=True)
    bpy.context.view_layer.update()

# =====================================================================================================================
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); col.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = "VERTICAL"; cam.data.sensor_height = 36; cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8; cam.data.clip_start = 0.01
cam.data.clip_end = 300.0
fill_d = bpy.data.lights.new("cam_fill", "AREA"); fill_d.energy = 90; fill_d.size = 2.0; fill_d.color = (1.0, 0.9, 0.82); fill_d.use_shadow = False
fill = bpy.data.objects.new("cam_fill", fill_d); col.objects.link(fill); fill.parent = cam; fill.location = (0.35, 0.45, 0.2)
CLOSE = ("text", "dive", "den", "nosvc", "simins", "site", "ring", "deadins")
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
    p = clear_of_heads(p, tg, ("HOOD",) if name in DEN_SHOTS else ("YOU", "JESS"))
    k = (p - tg).length / max(1e-4, (p0 - tg).length); lens *= k ** 0.8
    cam.location = p; cam.rotation_euler = (tg - p).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens; cam.data.dof.focus_distance = max(0.03, (foc - p).length)
    cam.data.dof.aperture_fstop = (8.0 if k < 1.0 else 5.6) if name in CLOSE else 2.8
    fill_d.energy = 3 if name in DEN_SHOTS else (6 if name in CLOSE else 90)
    fill_d.color = (0.92, 0.95, 1.0) if name == "text" else (1.0, 0.9, 0.82)
    if name == "text": fill_d.energy = 60     # her hand under the phone reads as her own skin tone
    if name == "nosvc": fill_d.energy = lerp(6, 90, ramp(t, E["L18"] + 1.25, S["L19"] + 0.25))   # her face gets the full key
    return name

sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 8; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
sc.render.resolution_x, sc.render.resolution_y = a.res; sc.render.fps = FPS
if a.threads: sc.render.threads_mode = "FIXED"; sc.render.threads = a.threads
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Punchy"
for clip in {"f_walk_stroll_01", "f_idle_neutral_01", "f_idle_nervous_01", SIT} | {c["clip"] for c in EXTRAS}: bake(clip)
sc.frame_set(1)

def render_frame(f, path):
    t = f / FPS
    set_frame(t); set_cam(t); set_frame(t, cam.location.copy()); shot = set_cam(t)    # pass 2: looks that aim at the lens
    sc.render.filepath = os.path.abspath(path)
    if os.environ.get("DBG") == "2":
        print("DBG", f, shot, tuple(round(v, 3) for v in cam.location), "dYOU", round((cam.location - head_of("YOU")).length, 3),
              "dJESS", round((cam.location - head_of("JESS")).length, 3), "dHOOD", round((cam.location - head_of("HOOD")).length, 3),
              "dEXTRA", round(min((cam.location - bone_world(c["arm"], b_)).length for c in EXTRAS + [RIDER] for b_ in ("Bip01 Head", "Bip01 Spine2", "Bip01 Pelvis")), 3),
              "dBODY", round(min((cam.location - bone_world(C[w]["arm"], b_)).length for w in ("YOU", "JESS") for b_ in ("Bip01 Spine2", "Bip01 Pelvis", "Bip01 L Hand", "Bip01 R Hand", "Bip01 L Forearm", "Bip01 R Forearm")), 3), flush=True); return
    t0 = time.time(); bpy.ops.render.render(write_still=True); print(f"rendered {path} shot={shot} t={t:.2f} {time.time() - t0:.1f}s", flush=True)

F_END = int(math.ceil(T_END * FPS))
if a.test:
    od = "build/p3_test"; os.makedirs(od, exist_ok=True)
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
    print(f"Part 3: frames 0..{F_END} (this job {f0}..{f1})", flush=True)
    for f in range(max(f0, 0), min(f1, F_END), a.step):
        p = os.path.join(a.out, f"{f:04d}.png")
        if os.path.exists(p): set_frame(f / FPS); continue
        render_frame(f, p)
