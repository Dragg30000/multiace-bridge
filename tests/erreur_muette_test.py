"""0.70.4 : la fenêtre « Erreur Orca Slicer » de l'annulation normale se ferme toute seule, et seulement elle.
Faux user32 (pas de Windows ici) ; vraie étape de tranchage avec un faux OrcaSlicer."""
import sys, os, types, importlib.util, tempfile, time
FILE = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("MB_FILE", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "multiace_bridge_any.py"))
STORE = tempfile.mkdtemp()
R = types.SimpleNamespace(success=lambda *a: ("ok",) + a, failure=lambda *a: ("fail",) + a, skipped=lambda *a: ("skip",) + a)
PR = types.SimpleNamespace(RecoverableError="RecoverableError", FatalError="FatalError")
class P:
    def __init__(s, d): s.d = d
    def config_value(s, k): return s.d.get(k, "")
bundle = types.SimpleNamespace(current_printer_preset=lambda: P({"printer_model": "Snapmaker U1", "print_host": "192.168.1.50"}),
                               full_config_value=lambda k: "", prints=types.SimpleNamespace(edited_preset=lambda: P({})))
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
  slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object, Step=types.SimpleNamespace(psGCodePostProcess="post")),
  script=types.SimpleNamespace(ScriptPluginCapabilityBase=object), base=object, plugin=lambda c: c, ExecutionResult=R, PluginResult=PR,
  host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: STORE), preset_bundle=lambda: bundle,
  preset=types.SimpleNamespace(process=types.SimpleNamespace(begin_update=lambda preset_name="": None))))
spec = importlib.util.spec_from_file_location("mb", FILE); mb = importlib.util.module_from_spec(spec); spec.loader.exec_module(mb)
fails = []
def ok(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c: fails.append(m)

# ---- faux Windows : fenêtres (hwnd -> titre, enfants, pid, visible), WM_CLOSE noté
WIN = {}
closed = []
class Fn:
    def __init__(s, f): s.f = f; s.restype = None; s.argtypes = None
    def __call__(s, *a): return s.f(*a)
class Ref:
    def __init__(s, o): s._obj = o
class U32:
    def __init__(s):
        s.FindWindowW = Fn(lambda cls, t: next((h for h, w in WIN.items() if w["title"] == t), 0))
        def pid(h, ref): ref._obj.value = WIN[h]["pid"]; return 1
        s.GetWindowThreadProcessId = Fn(pid)
        s.IsWindowVisible = Fn(lambda h: int(WIN.get(h, {}).get("vis", False)))
        def gtext(h, buf, n):
            t = WIN[h]["title"] if h in WIN else CHILD.get(h, "")
            buf.value = t; return len(t)
        s.GetWindowTextW = Fn(gtext)
        s.EnumWindows = Fn(lambda cb, lp: [cb(h, lp) for h in list(WIN)] and 1)
        s.EnumChildWindows = Fn(lambda h, cb, lp: [cb(c, lp) for c in WIN[h]["kids"]] and 1)
        s.PostMessageW = Fn(lambda h, m, w, l: closed.append((h, m)) or 1)
        for n in ("IsWindow", "SetWindowPos", "SetWindowLongPtrW", "GetWindow", "IsIconic", "SetForegroundWindow", "ShowWindow", "GetWindowRect"):
            setattr(s, n, Fn(lambda *a: 0))
class Num:
    def __init__(s, v=0): s.value = v
class Buf:
    def __init__(s, n): s.value = ""
CHILD = {}
fake = types.SimpleNamespace(
    WinDLL=lambda name: U32(), c_void_p=Num, c_uint32=Num, c_int=Num, c_long=Num, c_wchar_p=str,
    POINTER=lambda t: t, byref=Ref, create_unicode_buffer=Buf,
    WINFUNCTYPE=lambda *t: (lambda f: f))

MSG = mb.tr("multiACE : impression préparée par le Preflight de la U1 (envoi direct d'OrcaSlicer annulé, c'est normal).")
ORCA_TEXT = ("Échec du plugin de post-traitement multiACE : envoyer au Preflight.\nErreur : " + MSG)
def wrap(t, n=60):           # le Label d'OrcaSlicer replie le texte (espaces → retours à la ligne)
    out, line = [], ""
    for w in t.split(" "):
        if len(line) + len(w) > n: out.append(line); line = w
        else: line = (line + " " + w) if line else w
    return "\n".join(out + [line])
me = os.getpid()
def setup():
    WIN.clear(); CHILD.clear(); closed.clear()
    WIN[1] = {"title": "*Zephyra - Orca Slicer", "pid": me, "vis": True, "kids": [11]}; CHILD[11] = "multiACE"
    WIN[2] = {"title": "Erreur Orca Slicer", "pid": me, "vis": True, "kids": [21, 22]}
    CHILD[21] = "Orca Slicer a rencontré une erreur"; CHILD[22] = wrap(ORCA_TEXT)
    WIN[3] = {"title": "Erreur Orca Slicer", "pid": me, "vis": True, "kids": [31]}
    CHILD[31] = "Échec du plugin de post-traitement multiACE : envoyer au Preflight.\nErreur : multiACE : adresse de la U1 inconnue"
    WIN[4] = {"title": "Erreur Orca Slicer", "pid": me + 1, "vis": True, "kids": [41]}; CHILD[41] = ORCA_TEXT   # autre programme

head = " ".join(MSG.split())[:28]
setup()
n = mb.win_close_own_dialog(("multiACE : envoyer au Preflight", head), ctypes_mod=fake)
ok(n == 1 and closed == [(2, 0x10)], "seule la fenêtre de l'annulation normale reçoit WM_CLOSE (%s)" % closed)

setup(); WIN[2]["vis"] = False
ok(mb.win_close_own_dialog(("multiACE : envoyer au Preflight", head), ctypes_mod=fake) == 0, "fenêtre cachée : rien fermé")

setup(); CHILD[22] = ""          # texte illisible (OrcaSlicer changé) : on ne ferme rien
ok(mb.win_close_own_dialog(("multiACE : envoyer au Preflight", head), ctypes_mod=fake) == 0, "texte illisible : rien fermé, le message reste")

# l'étape de tranchage lance bien la fermeture (fil) avec ce message
started = []
mb.os = types.SimpleNamespace(**{k: getattr(os, k) for k in dir(os) if not k.startswith("__")}); mb.os.name = "nt"
mb.win_close_own_dialog = lambda markers, ctypes_mod=None: started.append(markers) or 1
g = os.path.join(tempfile.mkdtemp(), "plaque.gcode"); open(g, "w").write("; generated by OrcaSlicer\nG28\n")
mb.gcode_facts = lambda p: {"processed": False, "restorable": False, "u1control": False, "filaments_used": 1}
mb.keep_last_gcode = lambda p, n: None
mb.last_gcode_paths = lambda: (g, g + ".json")
mb.target_host = lambda ctx: "192.168.1.50"
mb.u1_kind = lambda h: "multiace"
mb.note_pipeline_ran = lambda: None
mb._U1PF.start = lambda *a, **k: None
if hasattr(mb, "clean_after_send"): mb.clean_after_send = lambda *a, **k: None
mb.load_settings = lambda: {"u1_code": True, "popup": False}
step = mb.SendToPreflight(); step.get_config = lambda: "{}"
r = step.execute(types.SimpleNamespace(step="post", gcode_path=g, host="U1", output_name="plaque.gcode"))
time.sleep(0.5)
ok(r[0] == "fail" and r[1] == "FatalError", "Imprimer : envoi d'OrcaSlicer toujours bloqué (%s)" % (r[:2],))
ok(started and started[0][0] == "multiACE : envoyer au Preflight" and started[0][1] in " ".join(r[2].split()),
   "fermeture lancée avec le nom de l'étape et le début du message (%s)" % (started[:1],))
started.clear(); mb._recent_sends.clear()
r = step.execute(types.SimpleNamespace(step="post", gcode_path=g, host="File", output_name="plaque2.gcode")); time.sleep(0.3)
ok(r[0] == "ok" and not started, "Exporter : pas d'erreur, rien à fermer")
started.clear(); mb._recent_sends.clear(); mb.target_host = lambda ctx: ""
r = step.execute(types.SimpleNamespace(step="post", gcode_path=g, host="U1", output_name="plaque3.gcode")); time.sleep(0.3)
ok(r[0] == "fail" and r[1] == "RecoverableError" and not started, "vraie erreur (adresse inconnue) : le message reste")
started.clear(); mb._recent_sends.clear(); mb.target_host = lambda ctx: "192.168.1.50"
mb.load_settings = lambda: {"u1_code": True, "popup": False, "hide_cancel_popup": False}
r = step.execute(types.SimpleNamespace(step="post", gcode_path=g, host="U1", output_name="plaque4.gcode")); time.sleep(0.3)
ok(r[1] == "FatalError" and not started, "réglage hide_cancel_popup=false : le message reste")
print("ÉCHECS : %d" % len(fails)); sys.exit(1 if fails else 0)
