"""fetch_rbx.py: pull Microsoft Rocketbox avatars and mocap clips into assets/rbx (the layout rig.py expects).

  python3 tools/fetch_rbx.py --avatars Female_Adult_01 Female_Adult_15 --clips f_walk_stroll_01 f_drink_idle

Layout written:
  assets/rbx/<Name>/<Name>.fbx, <Name>_facial.fbx (whichever exist), assets/rbx/<Name>/tex/*.tga
  assets/rbx/anim/<clip>.fbx          (from Assets/Animations/*/<clip>.max.fbx; each clip lives in exactly one folder)
How: a blobless, sparse clone of github.com/microsoft/Microsoft-Rocketbox in build/rbx_repo, so only the files asked
for are downloaded. Re-running skips files already in place.
"""
import argparse
import os
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.join(ROOT, "build", "rbx_repo")
DST = os.path.join(ROOT, "assets", "rbx")
URL = "https://github.com/microsoft/Microsoft-Rocketbox"


def git(*a, capture=False):
    r = subprocess.run(["git", "-C", REPO, *a], check=True, text=True, capture_output=capture)
    return r.stdout if capture else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--avatars", nargs="*", default=[])
    ap.add_argument("--clips", nargs="*", default=[])
    a = ap.parse_args()
    if not os.path.isdir(os.path.join(REPO, ".git")):
        os.makedirs(os.path.dirname(REPO), exist_ok=True)
        subprocess.run(["git", "clone", "-q", "--filter=blob:none", "--no-checkout", "--depth", "1", URL, REPO], check=True)
        git("sparse-checkout", "init", "--no-cone")
    tree = git("ls-tree", "-r", "HEAD", "--name-only", capture=True).splitlines()
    want, plan = [], []
    for name in a.avatars:
        hit = [p for p in tree if f"/{name}/" in p and p.startswith("Assets/Avatars/")
               and (p.endswith(f"/Export/{name}.fbx") or p.endswith(f"/Export/{name}_facial.fbx") or "/Textures/" in p)]
        if not hit:
            print(f"!! avatar not found: {name}")
        for p in hit:
            sub = "tex" if "/Textures/" in p else ""
            plan.append((p, os.path.join(DST, name, sub, os.path.basename(p))))
    for clip in a.clips:
        hit = [p for p in tree if p.startswith("Assets/Animations/") and p.endswith(f"/{clip}.max.fbx")]
        if not hit:
            print(f"!! clip not found: {clip}")
            continue
        plan.append((hit[0], os.path.join(DST, "anim", f"{clip}.fbx")))
    todo = [(s, d) for s, d in plan if not (os.path.exists(d) and os.path.getsize(d) > 0)]
    if todo:
        cur = set(git("sparse-checkout", "list", capture=True).split())
        git("sparse-checkout", "set", "--no-cone", *sorted(cur | {s for s, _ in todo}))
        git("checkout", "-q", "HEAD")
    for s, d in todo:
        os.makedirs(os.path.dirname(d), exist_ok=True)
        shutil.copyfile(os.path.join(REPO, s), d)
    print(f"{len(plan)} files wanted, {len(todo)} fetched, {len(plan) - len(todo)} already there -> {DST}")


if __name__ == "__main__":
    main()
