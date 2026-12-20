"""0.71.1 (panneau_retour.py) : la notification « Afficher » revient quand le panneau est masqué ou fermé (export,
fin d'impression, fermeture ; une fois par minute au plus), et pas quand il est visible ; bouton ▴ « Enrouler »
(réglage gardé, envoyé au panneau) ; survol de « Masquer » ; textes traduits."""
import importlib.util, os, sys, tempfile, time, types
SRC = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/prive/multiace_bridge_any.py"
S0 = tempfile.mkdtemp()
NOTES = []
class Dock:
    def __init__(self, kw=None): self.shown, self.open_, self.kw = True, True, kw or {}
    def close(self):
        if self.open_:
            self.open_ = False
            cb = self.kw.get("on_close")
            cb and cb()
    def show(self): self.shown = True
    def hide(self): self.shown = False
    def is_open(self): return self.open_
    def post(self, d): POSTS.append(d)
POSTS, DOCKS = [], []
def create_dock_panel(**kw):
    d = Dock(kw); DOCKS.append(d); return d
ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W",
                           ImportantNotificationLevel="I"), create_dock_panel=create_dock_panel,
                           push_notification=lambda lv, text, *a: NOTES.append(text))
Step = types.SimpleNamespace(psGCodePostProcess="pp", psSlice="sl")
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object, Step=Step), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, ExecutionResult=types.SimpleNamespace(success=lambda *a: ("ok",) + a, failure=lambda *a: ("ko",) + a), host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
sp = importlib.util.spec_from_file_location("mb", SRC); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0
def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1
R = "Panneau Bridge masqué : clique « Afficher » pour le rouvrir."
P = mb._PANEL
def reminders(): return sum(1 for n in NOTES if R in n or "Bridge panel hidden" in n)

check(tuple(map(int, mb.VERSION.split("."))) >= (0, 71, 1), "version 0.71.1 ou plus : " + mb.VERSION)
P.open(force=True)
check(P.panel is not None and not P._hidden, "panneau ouvert")
check(P.remind() is False and reminders() == 0, "panneau visible : pas de rappel")
P.hide()
check(P._hidden and any("masqué" in n for n in NOTES), "Masquer : notification habituelle")
check(P.remind() is False, "rappel retenu juste après Masquer (une minute)")
P._remind_t -= 61
check(P.remind() is True and reminders() == 1, "masqué depuis plus d'une minute : rappel")
check(P.remind() is False and reminders() == 1, "pas deux rappels dans la minute")
# export
P._remind_t -= 61
ctx = types.SimpleNamespace(step=Step.psSlice, gcode_path="")
mb.SendToPreflight().execute(ctx)
check(reminders() == 1, "étape autre que l'export : pas de rappel")
ctx.step = Step.psGCodePostProcess
try:
    mb.SendToPreflight().execute(ctx)
except Exception as e:
    print("  (execute :", type(e).__name__, e, ")")
check(reminders() == 2, "export avec panneau masqué : rappel")
# réaffiché par la notification
P._show_from_notification()
check(not P._hidden and DOCKS[-1].shown, "« Afficher » : panneau revenu")
P._remind_t -= 61
check(P.remind() is False and reminders() == 2, "panneau revenu : plus de rappel")
# fermé avec le ✕ d'OrcaSlicer
P.on_close()
check(P.panel is None and P.closed_by_user and reminders() == 3, "fermé : notification tout de suite")
P._remind_t -= 61
check(P.remind() is True and reminders() == 4, "fermé : rappel suivant")
P._show_from_notification()
check(P.panel is not None and not P.closed_by_user, "« Afficher » rouvre le panneau fermé")
P._remind_t -= 61
check(P.remind() is False, "rouvert : plus de rappel")
# fin d'impression (PrintWatch._finish appelle remind après l'alerte)
src = open(SRC, encoding="utf-8").read()
i = src.index("    def _finish(self"); j = src.index("\n    def ", i + 10)
check("_PANEL.remind()" in src[i:j], "fin d'impression : rappel appelé")
# Enrouler : réglage
st = mb.load_settings()
check(st.get("rolled") is False, "Enrouler : non par défaut")
POSTS.clear()
P.on_message({"command": "prefs_set", "rolled": True})
check(mb.load_settings()["rolled"] is True, "Enrouler : réglage gardé")
try:
    P.on_message({"command": "prefs_get"})
except Exception as e:
    print("  (prefs_get :", type(e).__name__, e, ")")
pr = [p for p in POSTS if isinstance(p, dict) and p.get("command") == "prefs"]
check(pr and pr[-1].get("rolled") is True, "Enrouler : envoyé au panneau")
P.on_message({"command": "prefs_set", "rolled": False})
check(mb.load_settings()["rolled"] is False, "Dérouler : réglage gardé")
if hasattr(P, "_roll"):       # 0.71.2 : mini-fenêtre flottante
    P.on_message({"command": "prefs_set", "rolled": True})
    col = [d for d in DOCKS if d.kw.get("dock") == "right"][-1]
    mini = DOCKS[-1]
    check(mini.kw.get("dock") == "float" and mini.kw.get("title") == "multiACE mini" and P.panel is mini, "▴ : mini-fenêtre flottante ouverte")
    check(not col.open_ and P.panel is mini and not P.closed_by_user, "▴ : la colonne est fermée (la place revient au plateau), sans compter comme une fermeture")
    n = len(DOCKS); P.on_message({"command": "prefs_set", "rolled": True})
    check(len(DOCKS) == n, "▴ deux fois : pas de deuxième fenêtre")
    P.on_message({"command": "prefs_set", "rolled": False})
    check(DOCKS[-1].kw.get("dock") == "right" and not mini.open_ and P.panel is DOCKS[-1], "▾ : retour dans la colonne, mini-fenêtre fermée")
    P.on_message({"command": "prefs_set", "rolled": True}); mini = DOCKS[-1]
    nr = reminders(); mini.close()
    check(DOCKS[-1].kw.get("dock") == "right" and P.panel is DOCKS[-1] and not P.closed_by_user and reminders() == nr,
          "✕ de la mini-fenêtre : le panneau reprend sa place dans la colonne")
    check(mb.load_settings()["rolled"] is False, "✕ de la mini-fenêtre : déroulé enregistré")
    P.on_message({"command": "prefs_set", "rolled": True}); P.panel = None; P._mini = False
    st = mb.load_settings(); st["mode_seen"] = mb.VERSION; mb.save_settings(st)
    P.open(force=True)
    check(DOCKS[-1].kw.get("dock") == "float", "enroulé au démarrage : OrcaSlicer rouvre la mini-fenêtre")
    st["mode_seen"] = "0.0.0"; mb.save_settings(st); P.panel = None; P.open(force=True)
    check(DOCKS[-1].kw.get("dock") == "right", "écran Bienvenue à montrer : la colonne, pas la mini-fenêtre")
    col = DOCKS[-1]; col.close()
    check(P.panel is None and P.closed_by_user, "✕ de la colonne : fermé comme avant")
    P.on_message({"command": "prefs_set", "rolled": False})
if hasattr(P, "_roll"):
    P.panel = None; P.open(force=True); col = P.panel; real = ui.create_dock_panel
    def boom(**kw): raise RuntimeError("float refusé")
    ui.create_dock_panel = boom
    P.on_message({"command": "prefs_set", "rolled": True})
    ui.create_dock_panel = real
    check(P.panel is col and col.open_ and not P._mini, "mini-fenêtre impossible : la colonne reste ouverte")
    P.on_message({"command": "prefs_set", "rolled": False})
# HTML et textes
check('id="rol"' in mb.PANEL and "body.rolled>" in mb.PANEL and "function setRolled" in mb.PANEL, "bouton ▴ et style enroulé dans le panneau")
check("Fichier › Plugins › multiACE Bridge" in mb.PANEL, "survol de Masquer : comment rouvrir")
for L in ("EN", "DE", "ZH", "ES", "IT", "JA"):
    d = getattr(mb, "_I18N_" + L)
    check(all(k in d for k in (R, "Remettre le panneau dans la colonne", "Enrouler : la colonne se ferme et le panneau devient une petite fenêtre flottante (état de la U1 et progression)")),
          "textes traduits " + L)
print("ÉCHECS", fails)
sys.exit(1 if fails else 0)
