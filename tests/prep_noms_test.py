"""0.60.0 : « Avant de trancher » : une bobine du même nom de couleur compte comme trouvée (prep_noms.py)."""
exec(open("/home/claude/prive/test/compat069.py").read())   # 0.69.0 : interface unifiée
import sys, types, importlib.util, random, re, tempfile
S = tempfile.mkdtemp()
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object), slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S)))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
from playwright.sync_api import sync_playwright
BAD = []
def check(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: BAD.append(m)

# 1. noms : le calcul Python donne le même nom que cname() de la page, sur 3000 couleurs au hasard et des cas limites
src = re.search(r'function cname\(h\)\{.*?return \(s>0\.6&&l<0\.55\)\?"Magenta":"Rose"\}', mb.HIST_PAGE, re.S).group(0)
random.seed(7)
cols = ["#%06X" % random.randrange(1 << 24) for _ in range(3000)] + ["#FFFFFF", "#000000", "#808080", "#FF0000", "#8B4513", "#D4AF37", "#00FF00", "#0000FF", "#FF00FF", "#C0C0C0", "#E5E5E5"]
with sync_playwright() as pw:
    br = pw.chromium.launch(executable_path="/usr/bin/google-chrome")
    pg = br.new_page()
    names = pg.evaluate("(cs)=>{function rgb(h){var m=/^#?([0-9a-fA-F]{6})/.exec(String(h||''));h=m?m[1]:'777777';return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]}" + src + ";return cs.map(cname)}", cols)
    br.close()
diff = [(c, n, mb._fr_colour_name(c)) for c, n in zip(cols, names) if mb._fr_colour_name(c) != n]
check(not diff, "même nom que la page sur %d couleurs %s" % (len(cols), diff[:5]))

# 2. Avant de trancher : la capture de Tommy (Orca Marron / Vert / Rouge loin des codes des bobines, mêmes noms)
def state(slots):
    return {"aces": [{"idx": a, "slots": [{"idx": s, "state": "ready", "source": "rfid", "material": "PLA", "color": c} for s, c in ss]} for a, ss in slots]}
st = state([(0, [(0, "#101010"), (1, "#f2d21b"), (2, "#e8291c"), (3, "#ffffff")]), (1, [(0, "#6b4226"), (1, "#1f9e3a")])])
orca = ["#A0522DFF", "#5EE07A", "#B01020", "#FFFFFF"]
for o, sl in zip(orca, ["#6b4226", "#1f9e3a", "#e8291c", "#ffffff"]):
    print("   ", o, mb._fr_colour_name(o), "<->", sl, mb._fr_colour_name(sl), "écart", round(mb._colour_dist(o, sl)))
adv = mb.slicing_advice(st, ["Standard"] * 4, orca, ["Standard"] * 4)
rows = adv["rows"]
check(all(r["found"] for r in rows), "Marron, Vert, Rouge, Blanc trouvés dans les ACE : %s" % [(r["t"], r["found"]) for r in rows])
check([(r.get("ace"), r.get("slot")) for r in rows] == [(1, 0), (1, 1), (0, 2), (0, 3)], "chaque filament sur la bonne bobine : %s" % [(r.get("ace"), r.get("slot")) for r in rows])
# toujours « absent » quand aucune bobine du même nom ni proche
adv = mb.slicing_advice(st, ["Standard"] * 4, ["#2040E0", "#9040C0"], ["Standard"] * 2)
check([r["found"] for r in adv["rows"]] == [False, False], "Bleu et Violet absents : toujours signalés")
# la plus proche gagne quand il y en a deux du même nom
st2 = state([(0, [(0, "#6b4226"), (1, "#8a5a2b")])])
adv = mb.slicing_advice(st2, ["Standard"] * 4, ["#8B5A2B"], ["Standard"])
check(adv["rows"][0].get("slot") == 1, "deux Marron : la plus proche")
print("\nTOUT OK" if not BAD else "\nÉCHECS : %d" % len(BAD))
