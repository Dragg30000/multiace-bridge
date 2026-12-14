"""0.70.0 (relance_sechage.py) : la relance du séchage est vérifiée avant d'être annoncée, et réessayée.
Tommy, 14/12 à 5 h 24 : « MMU 1 revenu : séchage relancé (45 °C, 94 min restantes) », « pourquoi il ne l'a pas
relancé ? », « c'est moi qui l'ai relancé ».
1. Logique du garde-fou (sans réseau) : vérification après 1 min, essais toutes les 2 min, 5 en tout, puis échec ;
   l'ACE qui sèche -> « séchage relancé » ; « Arrêter » ; reste trop court.
2. En vrai (fil du garde-fou, fausse U1) : coupure pendant le séchage, l'ACE refuse deux fois (sécheur qui refroidit),
   sèche au troisième essai : notification seulement à ce moment-là ; ACE qui refuse toujours : question avec
   « Relancer le séchage » ; « Relancer le séchage » de la question : vérifié aussi."""
import copy, importlib.util, json, os, sys, tempfile, threading, time, types
S0 = tempfile.mkdtemp()
NOTES = []
ui = types.SimpleNamespace(NotificationLevel=types.SimpleNamespace(RegularNotificationLevel="R", WarningNotificationLevel="W"),
                           push_notification=lambda lv, text, *a: NOTES.append((lv, text)))
sys.modules["orca"] = types.SimpleNamespace(pages=types.SimpleNamespace(PagesPluginCapabilityBase=object),
    slicing=types.SimpleNamespace(SlicingPipelineCapabilityBase=object), script=types.SimpleNamespace(ScriptPluginCapabilityBase=object),
    base=object, plugin=lambda c: c, host=types.SimpleNamespace(plugin=types.SimpleNamespace(storage=lambda: S0), ui=ui))
sp = importlib.util.spec_from_file_location("mb", "/home/claude/prive/multiace_bridge_any.py"); mb = importlib.util.module_from_spec(sp); sp.loader.exec_module(mb)
mb._LANG["v"] = "fr"
fails = 0


def check(c, m):
    global fails
    print(("PASS " if c else "FAIL ") + m, flush=True)
    fails += 0 if c else 1


def ace(i, conn=True, dry=None, auto=False):
    d = {"status": "drying", "target_temp": dry[0], "remain_time": dry[1]} if dry else {"status": "stop"}
    return {"idx": i, "connected": conn, "dryer": d, "feed_assist": -1, "auto_dry_running": auto}


def st(*aces):
    return {"aces": list(aces), "printer_state": "ready", "toolheads": [], "active_device": 0}


kinds = lambda acts: [a[0] for a in acts if a[0] != "note"]

# ---------------------------------------------------------------- 1. logique
g = mb.AceGuard()
g.step(st(ace(0, dry=(45, 5700))), None, 0)
g.step(st(ace(0, conn=False)), None, 2)
g.step(st(ace(0)), None, 4)
acts = g.step(st(ace(0)), None, 13)
check(kinds(acts) == ["dry"] and acts[-1][2:] == (45, 95), "coupure en plein séchage : relance (45 °C, 95 min) %s" % acts)
g.arm(0, 45, 95 * 60, 13)                       # ce que fait le fil après l'envoi
check(kinds(g.step(st(ace(0)), None, 40)) == [], "pas de vérification avant 1 min")
acts = g.step(st(ace(0)), None, 74)
check(kinds(acts) == ["dry_retry"] and acts[-1][1:] == (0, 45, 94, 2), "l'ACE ne sèche pas après 1 min : 2e essai (94 min) %s" % acts)
check(kinds(g.step(st(ace(0)), None, 120)) == [], "pas d'essai avant 2 min")
acts = g.step(st(ace(0)), None, 195)
check(kinds(acts) == ["dry_retry"] and acts[-1][4] == 3, "3e essai 2 min plus tard")
acts = g.step(st(ace(0, dry=(45, 5300))), None, 230)
check(kinds(acts) == ["dry_ok"] and acts[-1][1:] == (0, 45, 89), "l'ACE sèche : « séchage relancé » (89 min restantes) %s" % acts)
check(kinds(g.step(st(ace(0, dry=(45, 5290))), None, 240)) == [] and kinds(g.step(st(ace(0)), None, 900)) == [],
      "une seule annonce, plus rien ensuite")
g = mb.AceGuard()
g.arm(1, 50, 3 * 3600, 0)
seen = []
for t in range(0, 1200, 5):
    seen += [(a[0], a[-1]) for a in g.step(st(ace(1)), None, t) if a[0] != "note"]
check(seen == [("dry_retry", 2), ("dry_retry", 3), ("dry_retry", 4), ("dry_retry", 5), ("dry_fail", 5)],
      "l'ACE refuse toujours : essais 2 à 5 puis échec (une seule fois) %s" % seen)
g = mb.AceGuard()
g.arm(0, 50, 3600, 0)
g.expect_stop(0, 30)
check(kinds(g.step(st(ace(0)), None, 61)) == [] and g.aces[0]["redo"] is None, "« Arrêter » dans le panneau : plus d'essai")
g = mb.AceGuard()
g.arm(0, 50, 200, 0)
check(kinds(g.step(st(ace(0)), None, 61)) == [] and g.aces[0]["redo"] is None, "il ne restait presque rien : pas d'essai")
g = mb.AceGuard()
g.arm(0, 50, 3600, 0)
g.step(st(ace(0, conn=False)), None, 30)
check(kinds(g.step(st(ace(0, conn=False)), None, 70)) == [], "ACE de nouveau coupé : rien tant qu'il est absent")
check(kinds(g.step(st(ace(0)), None, 75)) == ["dry_retry"], "revenu : l'essai reprend")

# ---------------------------------------------------------------- 2. en vrai
HOST = "10.9.8.7"
s = mb.load_settings()
s.update(printers=[{"host": HOST, "name": "", "nozzles": ["", "", "", ""]}], host=HOST, ace_guard=True)
mb.save_settings(s)
STATE = {"aces": [ace(0, dry=(45, 5700))], "printer_state": "ready", "toolheads": [], "active_device": 0}
MACROS, REFUSE = [], {"n": 2}
LOCK = threading.Lock()


class FakeMA:
    def __init__(self, host, *a, **k):
        self.host = host

    def state(self, timeout=None):
        with LOCK:
            return copy.deepcopy(STATE)

    def active_head(self):
        return None

    def macro(self, name, args=None, timeout=None):
        with LOCK:
            MACROS.append((name, dict(args or {})))
            if name == "ACE_DRY":
                if REFUSE["n"] > 0:
                    REFUSE["n"] -= 1          # l'ACE répond « busy » : multiACE l'écrit dans la console, rien ne remonte
                else:
                    STATE["aces"][0]["dryer"] = {"status": "drying", "target_temp": args["TEMP"], "remain_time": args["DURATION"] * 60}
        return {}


mb.MultiAce = FakeMA
POSTS = []
mb._PANEL._post = POSTS.append
mb.GUARD_POLL, mb.GUARD_SETTLE, mb.GUARD_REDO_WAIT, mb.GUARD_REDO_EVERY = 0.1, 0.3, 0.5, 0.5


def wait(cond, t=6.0):
    end = time.time() + t
    while time.time() < end and not cond():
        time.sleep(0.05)
    return cond()


mb._GUARD.ensure(); time.sleep(0.5)
with LOCK:
    STATE["aces"][0]["connected"] = False
time.sleep(0.4)
with LOCK:
    STATE["aces"][0].update(connected=True, dryer={"status": "stop"})
check(wait(lambda: any(m[0] == "ACE_DRY" for m in MACROS)), "ACE revenu : relance envoyée")
texts = lambda: [p["text"] for p in POSTS if p.get("command") == "guard"]
check(wait(lambda: any(t.startswith("ACE 1 : relance du séchage envoyée (45 °C,") for t in texts())), "panneau : « relance envoyée, vérification dans 1 min »")
check(not any("ACE 1" in n[1] and "relancé" in n[1] for n in NOTES), "pas de notification « relancé » tant que l'ACE ne sèche pas")
check(wait(lambda: any("nouvel essai 2/5" in t for t in texts())), "l'ACE refuse (sécheur qui refroidit) : 2e essai")
check(wait(lambda: len([m for m in MACROS if m[0] == "ACE_DRY"]) == 3), "3e envoi")
check(wait(lambda: any(n[1].startswith("ACE 1 : séchage relancé, l’ACE sèche (45 °C") for n in NOTES)),
      "l'ACE sèche au 3e essai : notification « séchage relancé, l'ACE sèche » %s" % NOTES[-1:])
time.sleep(1.5)
check(len([m for m in MACROS if m[0] == "ACE_DRY"]) == 3, "plus d'envoi une fois l'ACE en séchage")
# ACE qui refuse toujours
NOTES.clear(); POSTS.clear(); MACROS.clear()
REFUSE["n"] = 99
with LOCK:
    STATE["aces"][0]["connected"] = False
time.sleep(0.4)
with LOCK:
    STATE["aces"][0].update(connected=True, dryer={"status": "stop"})
check(wait(lambda: any("le séchage ne repart pas après 5 essais" in n[1] for n in NOTES), 10),
      "refus à chaque fois : notification « le séchage ne repart pas après 5 essais » %s" % NOTES[-1:])
q = [p for p in POSTS if p.get("command") == "guard" and p.get("ask") == 0]
check(q and len([m for m in MACROS if m[0] == "ACE_DRY"]) == 5, "question avec « Relancer le séchage », 5 envois")
# « Relancer le séchage » de la question : vérifié aussi
NOTES.clear(); POSTS.clear(); MACROS.clear(); REFUSE["n"] = 1
mb._GUARD.redo_dry(0, HOST)
check(wait(lambda: len([m for m in MACROS if m[0] == "ACE_DRY"]) == 1) and wait(lambda: any("relance du séchage envoyée" in t for t in texts())),
      "« Relancer le séchage » : envoyé, annoncé « vérification dans 1 min »")
check(wait(lambda: any("séchage relancé, l’ACE sèche" in n[1] for n in NOTES)) and len([m for m in MACROS if m[0] == "ACE_DRY"]) == 2,
      "refusé une fois, réessayé, puis notification quand l'ACE sèche")
mb._STOP.set()
# traductions
for lang, want in (("en", "ACE 1: drying restarted, the ACE is drying (45 °C, 89 min left)."),
                   ("de", "ACE 1: Trocknung neu gestartet, die ACE trocknet (45 °C, noch 89 Min.).")):
    mb._LANG["v"] = lang
    got = mb.tr("ACE 1 : séchage relancé, l’ACE sèche (45 °C, 89 min restantes).")
    check(got in (want, want.replace("ACE", "MMU")), "%s : %s" % (lang, got))
print("ÉCHECS", fails)
sys.exit(1 if fails else 0)
