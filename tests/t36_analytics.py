#!/usr/bin/env python3
"""Contrato de medición v1 (A01-A14) — BLP-001 / CYCLE-07.

Receptor simulado: intercepta el script del proveedor (scriptUrl de prueba) y el
endpoint de recolección, inyecta la configuración mediante la costura
window.__ARQUX_ANALYTICS__ y valida las señales: una vista manual por documento
válido, los cuatro eventos declarados, la atribución UTM permitida y los gates
de privacidad/configuración. El stub solo actúa en el entorno local de prueba.

Requiere `python3 -m http.server 8137` en la raíz del portal.
"""
import csv
import json
import pathlib
import sys
import urllib.parse

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8137"
ROOT = pathlib.Path(__file__).resolve().parent.parent
KIT = ROOT / "tests" / "fixtures"

CONFIG_JS = (
    "window.__ARQUX_ANALYTICS__={enabled:true,"
    "scriptUrl:'/__umami_stub.js',websiteId:'sitio-prueba',"
    "allowedHosts:['127.0.0.1']};"
)
STUB_JS = r"""
(function(){
 var calls=[];
 window.__umamiCalls=calls;
 window.umami={track:function(n,d){
  var payload={url:location.href,referrer:document.referrer,title:document.title,
               name:(n===undefined?null:n),data:(d===undefined?null:d)};
  var h=window.arquxAnalyticsBeforeSend;
  var out=h?h('event',payload):payload;
  if(!out)return;
  calls.push(out);
  try{navigator.sendBeacon('/__umami_collect',JSON.stringify(out))}catch(e){}
 }};
})();
"""

total = failures = 0


def check(ok, label):
    global total, failures
    total += 1
    if not ok:
        failures += 1
        print(f"FAIL {label}")


def launch(p):
    try:
        return p.chromium.launch(channel="chrome")
    except Exception:
        return p.chromium.launch()


class Rec:
    """Receptor simulado: sirve el stub del proveedor y colecciona payloads."""

    def __init__(self, ctx, enabled=True, init_extra=None, fail_script=False):
        self.calls = []
        self.script_hits = 0
        if enabled:
            ctx.add_init_script(CONFIG_JS + (init_extra or ""))
        elif init_extra:
            ctx.add_init_script(init_extra)
        if fail_script:
            def _fail(route):
                self.script_hits += 1
                route.abort()
            ctx.route("**/__umami_stub.js", _fail)
        else:
            ctx.route("**/__umami_stub.js", self._script)
        ctx.route("**/__umami_collect", self._collect)

    def _script(self, route):
        self.script_hits += 1
        route.fulfill(status=200, content_type="application/javascript", body=STUB_JS)

    def _collect(self, route):
        try:
            self.calls.append(json.loads(route.request.post_data or "{}"))
        except Exception:
            self.calls.append({"__parse_error__": True})
        route.fulfill(status=204)

    def views(self):
        return [c for c in self.calls if c.get("name") is None]

    def events(self, name=None):
        return [c for c in self.calls
                if c.get("name") is not None and (name is None or c["name"] == name)]


def wait_signal(pg, n=1, timeout=4000):
    """Espera a que el stub registre n llamadas y deja salir el beacon."""
    try:
        pg.wait_for_function(
            f"window.__umamiCalls && window.__umamiCalls.length>={n}",
            timeout=timeout)
    except Exception:
        pass
    pg.wait_for_timeout(200)


def url_path(u):
    return urllib.parse.urlparse(u).path


def url_query(u):
    return urllib.parse.parse_qs(urllib.parse.urlparse(u).query)


PAIRS = [(r["EN"], r["ES"]) for r in
         csv.DictReader(open(KIT / "rutas.csv", encoding="utf-8"))]
ROUTES = [p for pair in PAIRS for p in pair]
UTM = ("utm_source=linkedin&utm_medium=organic_social"
       "&utm_campaign=arqux_personal_90d&utm_content=l01")
NONAV_JS = (
    "document.addEventListener('click',e=>{"
    "var a=e.target.closest&&e.target.closest('nav.diagram a,a[href*=\"github.com\"]');"
    "if(a)e.preventDefault()},true);"
)


def main():
    errors = []

    with sync_playwright() as p:
        browser = launch(p)

        # ---------- A01: una vista manual por cada una de las rutas canónicas ----------
        ctx = browser.new_context()
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(str(e)))
        for path in ROUTES:
            rec.calls.clear()
            pg.goto(BASE + path, wait_until="load")
            wait_signal(pg)
            v = rec.views()
            check(len(v) == 1, f"A01 vista-unica {path} (got {len(v)})")
            if v:
                check(url_path(v[0]["url"]) == path, f"A01 ruta-canonica {path}")
                check("#" not in v[0]["url"], f"A01 sin-fragmento {path}")
                check(not url_query(v[0]["url"]), f"A01 sin-query {path}")
        pg.close()
        ctx.close()

        # ---------- A02: campaña válida vs entrada limpia ----------
        for suffix, expect_utm in (("?" + UTM, True), ("", False)):
            ctx = browser.new_context()
            rec = Rec(ctx)
            pg = ctx.new_page()
            pg.goto(BASE + "/es/caso/" + suffix, wait_until="load")
            wait_signal(pg)
            v = rec.views()
            check(len(v) == 1, f"A02 vista-unica caso utm={expect_utm}")
            if v:
                q = url_query(v[0]["url"])
                if expect_utm:
                    check(q.get("utm_source") == ["linkedin"]
                          and q.get("utm_medium") == ["organic_social"]
                          and q.get("utm_campaign") == ["arqux_personal_90d"]
                          and q.get("utm_content") == ["l01"],
                          "A02 utm-completo")
                else:
                    check(not q, "A02 vista-limpia")
            pg.close()
            ctx.close()

        # ---------- A03: alias conserva la consulta; vista solo en destino ----------
        ctx = browser.new_context()
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.goto(BASE + "/es/?" + UTM + "#quickstart", wait_until="load")
        try:
            pg.wait_for_url("**/es/empezar/**", timeout=5000)
        except Exception:
            pass
        wait_signal(pg)
        check(pg.url.startswith(BASE + "/es/empezar/"), "A03 redireccion-alias")
        v = rec.views()
        check(len(v) == 1, f"A03 vista-solo-destino (got {len(v)})")
        if v:
            check(url_path(v[0]["url"]) == "/es/empezar/", "A03 destino-empezar")
            check(url_query(v[0]["url"]).get("utm_content") == ["l01"],
                  "A03 utm-conservado")
        check(rec.script_hits == 1, f"A03 script-solo-destino (got {rec.script_hits})")
        pg.close()
        ctx.close()

        # ---------- A04: map_interaction por activación, una señal por hecho ----------
        NODES = {"t-tu": "you", "t-espacio": "workspace", "t-agentes": "agents",
                 "t-definir": "define", "t-ejecutar": "execute",
                 "t-verificar": "verify", "t-memoria": "memory",
                 "t-sesiones": "sessions", "t-proyectos": "projects"}
        for home, lang in (("/", "en"), ("/es/", "es")):
            ctx = browser.new_context()
            rec = Rec(ctx, init_extra=NONAV_JS)
            pg = ctx.new_page()
            pg.goto(BASE + home, wait_until="load")
            wait_signal(pg)
            for cls, node in NODES.items():
                before = len(rec.events("map_interaction"))
                pg.click(f"nav.diagram a.{cls}")
                wait_signal(pg)
                ev = rec.events("map_interaction")
                check(len(ev) == before + 1, f"A04 click {home} {cls}")
                if ev:
                    d = ev[-1]["data"]
                    check(d == {"lang": lang, "page": "index", "node": node},
                          f"A04 props {home} {cls} -> {d}")
            # activación por teclado (Enter sobre foco) — una señal
            before = len(rec.events("map_interaction"))
            pg.focus("nav.diagram a.t-tu")
            pg.keyboard.press("Enter")
            wait_signal(pg)
            check(len(rec.events("map_interaction")) == before + 1,
                  f"A04 teclado {home}")
            # clic en el hijo interno — la delegación cuenta una vez
            before = len(rec.events("map_interaction"))
            pg.click("nav.diagram a.t-espacio img", force=True)
            wait_signal(pg)
            check(len(rec.events("map_interaction")) == before + 1,
                  f"A04 hijo-interno {home}")
            # foco/sin activación no señala
            before = len(rec.events("map_interaction"))
            pg.hover("nav.diagram a.t-agentes")
            pg.wait_for_timeout(200)
            check(len(rec.events("map_interaction")) == before,
                  f"A04 sin-activacion {home}")
            pg.close()
            ctx.close()

        # ---------- A05: language_change sin propagar UTM ----------
        ctx = browser.new_context()
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.goto(BASE + "/es/caso/?" + UTM, wait_until="load")
        wait_signal(pg)
        pg.click("a.language")
        try:
            pg.wait_for_url("**/walkthrough/**", timeout=5000)
        except Exception:
            pass
        wait_signal(pg)
        ev = rec.events("language_change")
        check(len(ev) == 1, f"A05 language_change (got {len(ev)})")
        if ev:
            check(ev[0]["data"] == {"lang": "es", "page": "caso",
                                    "to_lang": "en"},
                  f"A05 props {ev[0]['data']}")
        vv = [x for x in rec.views() if url_path(x["url"]) == "/walkthrough/"]
        check(len(vv) == 1 and not url_query(vv[0]["url"]),
              "A05 destino-sin-utm")
        pg.close()
        ctx.close()

        # ---------- A06: copy_install solo en el bloque de instalación ----------
        for path, lang in (("/es/empezar/", "es"), ("/start/", "en")):
            ctx = browser.new_context()
            ctx.grant_permissions(["clipboard-read", "clipboard-write"],
                                  origin=BASE)
            rec = Rec(ctx)
            pg = ctx.new_page()
            pg.goto(BASE + path, wait_until="load")
            wait_signal(pg)
            for i in range(pg.locator("button.copy").count()):
                pg.locator("button.copy").nth(i).evaluate("e=>e.click()")
                pg.wait_for_timeout(250)
            ev = rec.events("copy_install")
            check(len(ev) == 1, f"A06 copy-unico {path} (got {len(ev)})")
            if ev:
                check(ev[0]["data"] == {"lang": lang, "page": "empezar",
                                        "method": "pypi"},
                      f"A06 props {path} {ev[0]['data']}")
                check("git clone" not in json.dumps(ev[0]),
                      f"A06 sin-comandos {path}")
            pg.close()
            ctx.close()

        # ---------- A07: copia fallida no señala; rastreador caído no rompe ----------
        # Chrome permite clipboard.writeText con gesto de usuario; la denegación
        # real se simula rechazando writeText (el handler de mapa.js cae a la
        # selección manual y no despacha la señal).
        ctx = browser.new_context()
        rec = Rec(ctx, init_extra=(
            "try{Object.defineProperty(navigator,'clipboard',{value:{"
            "writeText:function(){return Promise.reject(new Error('denied'))}"
            "}})}catch(e){}"))
        pg = ctx.new_page()
        pg.goto(BASE + "/es/empezar/", wait_until="load")
        wait_signal(pg)
        pg.click(".via-tab[data-via=manual]")
        pg.locator("button.copy[data-copy-kind='install']").first.click()
        pg.wait_for_timeout(400)
        check(not rec.events("copy_install"), "A07 copia-fallida-sin-senal")
        notice = pg.text_content("#notice") or ""
        check("seleccionad" in notice.lower() or "selected" in notice.lower(),
              "A07 seleccion-manual")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        rec = Rec(ctx, fail_script=True)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(f"A07 {e}"))
        pg.goto(BASE + "/", wait_until="load")
        pg.wait_for_timeout(400)
        pg.click("nav.diagram a.t-tu")
        try:
            pg.wait_for_url("**/you/**", timeout=5000)
        except Exception:
            pass
        check(pg.url.startswith(BASE + "/you/"),
              "A07 pagina-viva-sin-rastreador")
        check(rec.script_hits == 2, f"A07 intento-carga ({rec.script_hits})")
        pg.close()
        ctx.close()

        # ---------- A08: click_github clasificado + exclusiones ----------
        ctx = browser.new_context()
        rec = Rec(ctx, init_extra=NONAV_JS)
        pg = ctx.new_page()
        pg.goto(BASE + "/agents/", wait_until="load")
        wait_signal(pg)
        # clic DOM: e.target es el anchor (la barra fija tapa el centro geométrico)
        pg.locator("header a.gitlink").evaluate("e=>e.click()")
        pg.locator("a[href*='proyectar-agentes']").evaluate("e=>e.click()")
        pg.locator("a[href*='adapters/harness']").evaluate("e=>e.click()")
        pg.locator("footer a[href*='LICENSE']").evaluate("e=>e.click()")
        pg.wait_for_timeout(400)
        ev = rec.events("click_github")
        got = [(e["data"]["target"], e["data"]["placement"]) for e in ev]
        check(("root", "header") in got, f"A08 root-header {got}")
        check(("docs", "content") in got, f"A08 docs-content {got}")
        check(("source", "content") in got, f"A08 source-content {got}")
        check(("license", "footer") in got, f"A08 license-footer {got}")
        check(all(e["data"]["lang"] == "en" and e["data"]["page"] == "agentes"
                  for e in ev), "A08 props-lang-page")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        rec = Rec(ctx, init_extra=NONAV_JS)
        pg = ctx.new_page()
        pg.goto(BASE + "/es/ediciones/", wait_until="load")
        wait_signal(pg)
        pg.locator("a[href*='arqux/issues']").evaluate("e=>e.click()")
        pg.wait_for_timeout(400)
        ev = rec.events("click_github")
        check(len(ev) == 1 and ev[0]["data"]["target"] == "issues",
              f"A08 issues {ev}")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        rec = Rec(ctx, init_extra=NONAV_JS)
        pg = ctx.new_page()
        pg.goto(BASE + "/reference/", wait_until="load")
        wait_signal(pg)
        pg.locator("a[href*='codec-cortex']").evaluate("e=>e.click()")
        pg.wait_for_timeout(400)
        check(not rec.events("click_github"), "A08 codec-cortex-excluido")
        pg.close()
        ctx.close()

        # ---------- A09: solo los 4 UTM válidos; inválidos pierden atribución ----------
        casos = [
            ("/es/caso/?" + UTM + "&email=a%40b.c&fbclid=x#frag", True,
             "extras-eliminados"),
            ("/es/caso/?" + UTM + "&utm_content=l99", False,
             "duplicado-invalido"),
            ("/es/caso/?utm_source=linkedin&utm_medium=organic_social"
             "&utm_campaign=otra&utm_content=l01", False, "campana-invalida"),
            ("/es/caso/?utm_content=l01", False, "parcial-invalido"),
        ]
        for suffix, expect_utm, name in casos:
            ctx = browser.new_context()
            rec = Rec(ctx)
            pg = ctx.new_page()
            pg.goto(BASE + suffix, wait_until="load")
            wait_signal(pg)
            v = rec.views()
            check(len(v) == 1, f"A09 {name} vista")
            if v:
                u = urllib.parse.urlparse(v[0]["url"])
                q = urllib.parse.parse_qs(u.query)
                if expect_utm:
                    check(set(q) == {"utm_source", "utm_medium",
                                     "utm_campaign", "utm_content"},
                          f"A09 {name} solo-4-utm: {sorted(q)}")
                    check("email" not in v[0]["url"]
                          and "fbclid" not in v[0]["url"]
                          and "#" not in v[0]["url"],
                          f"A09 {name} sin-extras")
                else:
                    check(not q, f"A09 {name} vista-limpia: {v[0]['url']}")
            pg.close()
            ctx.close()

        # ---------- A10: sin configuración / exclusión / rutas fuera de catálogo ----------
        ctx = browser.new_context()
        rec = Rec(ctx, enabled=False)
        pg = ctx.new_page()
        pg.goto(BASE + "/es/", wait_until="load")
        pg.wait_for_timeout(600)
        check(not rec.calls and rec.script_hits == 0,
              "A10 enabled=false sin-solicitudes")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        rec = Rec(ctx, init_extra=(
            "try{localStorage.setItem('arqux.analytics.optout','1')}catch(e){}"))
        pg = ctx.new_page()
        pg.goto(BASE + "/", wait_until="load")
        pg.wait_for_timeout(600)
        check(rec.script_hits == 0, "A10 opt-out-sin-script")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        rec = Rec(ctx, init_extra=(
            "try{Object.defineProperty(navigator,'globalPrivacyControl',"
            "{get:function(){return true}})}catch(e){}"))
        pg = ctx.new_page()
        pg.goto(BASE + "/", wait_until="load")
        pg.wait_for_timeout(600)
        check(rec.script_hits == 0, "A10 gpc-sin-script")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.goto(BASE + "/404.html", wait_until="load")
        pg.wait_for_timeout(600)
        check(rec.script_hits == 0 and not rec.calls,
              "A10 404-sin-arranque")
        pg.close()
        ctx.close()

        # ---------- A11: sin duplicar al volver desde el historial ----------
        # Aísla la señal de analítica de las transiciones visuales del navegador.
        ctx = browser.new_context(reduced_motion="reduce")
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(f"A11 {e}"))
        pg.goto(BASE + "/es/", wait_until="load")
        wait_signal(pg)
        pg.click("nav.diagram a.t-tu")
        pg.wait_for_url(BASE + "/es/tu/")
        wait_signal(pg)
        n_before = len(rec.calls)
        pg.go_back()
        pg.wait_for_url(BASE + "/es/")
        pg.wait_for_timeout(800)
        extra = len(rec.calls) - n_before
        check(extra <= 1, f"A11 bfcache-sin-duplicar (extra={extra})")
        pg.close()
        ctx.close()

        # ---------- A12: accesibilidad — movimiento reducido, móvil, sin JS ----------
        ctx = browser.new_context(viewport={"width": 320, "height": 800},
                                  reduced_motion="reduce")
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errors.append(f"A12 {e}"))
        pg.goto(BASE + "/", wait_until="load")
        wait_signal(pg)
        check(pg.locator("nav.diagram a").count() == 9, "A12 enlaces-movil")
        check(len(rec.views()) == 1, "A12 vista-movil")
        pg.close()
        ctx.close()

        ctx = browser.new_context(java_script_enabled=False)
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.goto(BASE + "/es/", wait_until="load")
        pg.wait_for_timeout(400)
        check(pg.locator("nav.diagram a").count() == 9, "A12 sinjs-enlaces")
        check(rec.script_hits == 0 and not rec.calls, "A12 sinjs-sin-senal")
        pg.close()
        ctx.close()

        # ---------- A13: sesión de pieza — entrada atribuida, acciones presentes ----------
        for suffix, name in (("?" + UTM, "campana"), ("", "control")):
            ctx = browser.new_context()
            ctx.grant_permissions(["clipboard-read", "clipboard-write"],
                                  origin=BASE)
            rec = Rec(ctx)
            pg = ctx.new_page()
            pg.goto(BASE + "/es/caso/" + suffix, wait_until="load")
            wait_signal(pg)
            pg.goto(BASE + "/es/empezar/", wait_until="load")
            wait_signal(pg, 2)
            pg.click(".via-tab[data-via=manual]")
            pg.locator("button.copy[data-copy-kind='install']").first.click()
            pg.wait_for_timeout(400)
            v = rec.views()
            ev = rec.events("copy_install")
            check(len(v) == 2, f"A13 {name} vistas (got {len(v)})")
            check(len(ev) == 1 and ev[0]["data"]["page"] == "empezar",
                  f"A13 {name} copy_install")
            if name == "campana":
                check(url_query(v[0]["url"]).get("utm_content") == ["l01"],
                      "A13 campana entrada-atribuida")
                check(not url_query(v[1]["url"]),
                      "A13 campana vista-2-limpia")
                check(set(ev[0]["data"]) == {"lang", "page", "method"},
                      "A13 campana evento-sin-utm")
            else:
                check(all(not url_query(x["url"]) for x in v),
                      "A13 control sin-utm")
            pg.close()
            ctx.close()

        # ---------- A14: huella de la medición ----------
        ctx = browser.new_context()
        reqs = []
        ctx.on("request", lambda r: reqs.append(r.url))
        rec = Rec(ctx, enabled=False)
        pg = ctx.new_page()
        pg.goto(BASE + "/", wait_until="load")
        pg.wait_for_timeout(600)
        n_off = len(reqs)
        check(not any("__umami" in u for u in reqs),
              "A14 disabled-sin-proveedor")
        check(any("analytics.js" in u for u in reqs),
              "A14 modulo-cargado")
        pg.close()
        ctx.close()

        ctx = browser.new_context()
        reqs = []
        ctx.on("request", lambda r: reqs.append(r.url))
        rec = Rec(ctx)
        pg = ctx.new_page()
        pg.goto(BASE + "/", wait_until="load")
        wait_signal(pg)
        check(sum("__umami_stub.js" in u for u in reqs) == 1,
              "A14 script-unico")
        size = (ROOT / "assets/arqux-map/analytics.js").stat().st_size
        check(size < 12000, f"A14 peso analytics.js={size}")
        pg.close()
        ctx.close()

        browser.close()

    check(not errors, f"sin-errores-consola {errors[:3]}")
    print(f"TOTAL {total} FAILURES {failures}")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
