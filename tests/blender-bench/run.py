# Renders the same brief without and with the skill, into ./renders
# Blender Python console:  exec(open(r"<this folder>\run.py", encoding="utf-8").read(), {"HERE": r"<this folder>"})
import os, traceback
HERE = globals().get("HERE") or os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "renders")
KIT = os.path.normpath(os.path.join(HERE, "..", "..", "plugins", "make-it-realistic", "skills", "make-it-realistic", "scripts"))
os.makedirs(OUT, exist_ok=True)
log = open(os.path.join(OUT, "log.txt"), "w", encoding="utf-8")
for script, name in (("basic_scene.py", "without_skill.png"), ("real_scene.py", "with_skill.png")):
    g = dict(HERE=HERE, KIT=KIT, OUT=OUT, SAMPLES=128, RES=(1600, 1000), NAME=name,
             SKY_STRENGTH=0.12, EXPOSURE=-1.9, SUN_EL=44, SUN_AZ=205)
    try:
        import time
        t = time.time()
        exec(compile(open(os.path.join(HERE, script), encoding="utf-8").read(), script, "exec"), g)
        log.write(f"OK {name} {time.time() - t:.0f}s device={g['scene'].cycles.device}\n")
    except Exception:
        log.write(f"FAIL {name}\n{traceback.format_exc()}\n")
    log.flush()
log.close()
