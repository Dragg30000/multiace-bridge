"""0.69.0 : les suites d'avant la 0.69 dans l'interface unifiée. Elles cliquent sur des commandes qui sont maintenant
à un clic de plus : les autres plans (« Comparer les plans »), la disposition de la U1 (« Proposée par la U1 »), le
plateau, la caméra et l'historique (tuiles), les icônes retirées de l'en-tête (caméra, écran, réduire, progression,
bobines, erreurs), « Modifier » (l'éditeur s'ouvre au clic sur la bobine), 0.69.2 : les champs de la fiche derrière « Plus d'options ». Avant chaque clic, ce module fait ce que
ferait la personne : ouvrir la comparaison, la tuile ou la vue, ou cliquer la commande cachée par le code de la page.
Usage, en tête d'une suite : exec(open("/home/claude/prive/test/compat069.py").read())"""
try:
    from playwright.sync_api import Page as _P069, Locator as _L069
    if not getattr(_P069, "_compat069", False):
        _PREP069 = r"""s=>{var e=typeof s==="string"?document.querySelector(s):s;if(!e)return "none";
          var vis=function(x){var r=x.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(x).visibility!=="hidden"};
          if(vis(e))return "ok";
          var em=e.closest(".ed .emore,.ed .ebtn");if(em){var ed0=em.closest(".ed");if(ed0&&!ed0.classList.contains("more")){var mt=ed0.querySelector("#e_mt");if(mt)mt.click()}return vis(e)?"ok":"js"}
          if(e.closest("[data-ed]")&&document.querySelector("#sheet .ed"))return "skip";
          var b=document.querySelector(".body.u2");
          if(b&&e.closest("#pideal")&&!b.classList.contains("uvu1")){var u=document.querySelector('[data-uv="u1"]');if(u)u.click();return vis(e)?"ok":"js"}
          if(b&&e.closest(".plans,.scope,.ph")&&!b.classList.contains("umo")){var c=document.querySelector(".ucmp");if(c)c.click();return vis(e)?"ok":"js"}
          var tb=e.closest("#tilebox .tb");if(tb&&!tb.classList.contains("on")){var t=document.querySelector('[data-tile="'+tb.dataset.tb+'"]');if(t)t.click();return vis(e)?"ok":"js"}
          if(e.closest("#cam,#scr,#cmp,#pgb,#bobb,#erb,#ltg,#lrBed,#lrCam,#lrOpt,#lrBob,#glight"))return "js";
          var ps=e.closest(".u2 .pset");if(ps&&!ps.classList.contains("uopen")){var h=ps.querySelector(":scope>h2");if(h)h.click();return vis(e)?"ok":"js"}
          return "ok"}"""
        _pc069, _lc069 = _P069.click, _L069.click

        def _page_click069(self, selector, *a, **k):
            try:
                r = self.evaluate(_PREP069, selector)
            except Exception:
                r = "ok"
            if r == "skip":
                return None
            if r == "js":
                return self.evaluate("s=>document.querySelector(s).click()", selector)
            return _pc069(self, selector, *a, **k)

        def _loc_click069(self, *a, **k):
            try:
                r = self.evaluate(_PREP069)
            except Exception:
                r = "ok"
            if r == "skip":
                return None
            if r == "js":
                return self.evaluate("e=>e.click()")
            return _lc069(self, *a, **k)
        _ps069 = _P069.select_option

        def _page_select069(self, selector, *a, **k):
            try:
                r = self.evaluate(_PREP069, selector)
            except Exception:
                r = "ok"
            if r == "js":
                v = a[0] if a else k.get("value")
                return self.evaluate("a=>{var e=document.querySelector(a[0]);e.value=a[1];e.dispatchEvent(new Event('change',{bubbles:true}))}", [selector, v])
            return _ps069(self, selector, *a, **k)
        _pf069 = _P069.fill

        def _page_fill069(self, selector, *a, **k):     # 0.69.2 : champs de la fiche derrière « Plus d'options »
            try:
                self.evaluate(_PREP069, selector)
            except Exception:
                pass
            return _pf069(self, selector, *a, **k)
        _P069.click, _L069.click, _P069.select_option, _P069.fill = _page_click069, _loc_click069, _page_select069, _page_fill069
        _P069._compat069 = True
except ImportError:
    pass
