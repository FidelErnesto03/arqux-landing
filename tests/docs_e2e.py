#!/usr/bin/env python3
"""E2E Playwright for the ArqUX v6 in-site documentation portal (BLP-002).

Requires a local server on port 8137: python3 -m http.server 8137 -d out
Screenshots and report go to DOCS_EVIDENCE_DIR (default /tmp/arqux-docs-evidencia-v6).
Covers 375/1440, ES/EN, search (keyboard/Enter/Esc/focus), copy, TOC, command
builder, local validator PASS/FAIL/invalid, glossary, checklist persistence,
no-JS fallback, zero external requests, zero cookies and LCP/CLS budgets.
"""
from pathlib import Path
import json
import os
import re
import sys
import time

from playwright.sync_api import sync_playwright

BASE = os.environ.get("DOCS_BASE", "http://127.0.0.1:8137")
ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = Path(os.environ.get("DOCS_EVIDENCE_DIR", "/tmp/arqux-docs-evidencia-v6"))
EVIDENCE.mkdir(parents=True, exist_ok=True)

TOTAL = 0
FAILURES = 0
REPORT = {"checks": [], "requests_external": [], "metrics": {}, "console": []}


def check(ok, label):
    global TOTAL, FAILURES
    TOTAL += 1
    if ok:
        REPORT["checks"].append({"ok": True, "label": label})
        return True
    FAILURES += 1
    REPORT["checks"].append({"ok": False, "label": label})
    print("FAIL", label)
    return False


LCP_INIT = """
window.__lcp = 0; window.__cls = 0;
try {
  new PerformanceObserver(list => {
    for (const e of list.getEntries()) window.__lcp = Math.max(window.__lcp, e.startTime || 0);
  }).observe({type: 'largest-contentful-paint', buffered: true});
} catch (e) {}
try {
  new PerformanceObserver(list => {
    for (const e of list.getEntries()) if (!e.hadRecentInput) window.__cls += e.value || 0;
  }).observe({type: 'layout-shift', buffered: true});
} catch (e) {}
"""


def connect_contract():
    reqs = [
        {"id": k, "text": "x"}
        for k in [
            "mcp_server",
            "agents_md_channel",
            "default_workspace",
            "backup_merge",
            "verification",
            "fallback_level1",
        ]
    ]
    return {
        "schema_version": "1",
        "product_version": "1.1.0",
        "launcher": {"path": "/usr/bin/arqux", "args": ["serve"], "transport": "stdio"},
        "workspace": {
            "path": "/tmp/ws",
            "agents_md": "/tmp/ws/AGENTS.md",
            "guide": "/tmp/ws/EMPIEZA-AQUI.md",
            "arqux_dir": "/tmp/ws/.arqux",
        },
        "identity": {
            "env_names": ["ARQUX_AGENT_ID", "ARQUX_AGENT_ROLE"],
            "values": {"ARQUX_AGENT_ID": "alfred", "ARQUX_AGENT_ROLE": "governor"},
            "runtime_file": "/tmp/ws/.arqux/onboarding.identity.json",
            "resolution_order": ["env", "workspace_runtime_file", "none_error"],
            "resolved": {"agent_id": "alfred", "role": "governor"},
        },
        "requirements": reqs,
        "verification": {
            "command": "arqux connect --verify",
            "checks": [
                "launcher_executable",
                "workspace_governed",
                "agents_md",
                "guide",
                "serve_ready",
                "identity_resolution",
            ],
            "handler_count": 176,
            "handler_count_baseline": 176,
            "neutral": True,
        },
        "next_action": {"command": "arqux tour"},
    }


def preflight_report(missing=None):
    missing = set(missing or [])
    ids = [
        "python",
        "pip",
        "ensurepip",
        "venv",
        "uv",
        "git",
        "arqux_in_path",
        "workspace_governed",
        "workspace_guide",
        "identity_resolution",
        "launcher_resolved",
        "serve_ready",
    ]
    checks = []
    for i in ids:
        bad = i in missing
        checks.append(
            {
                "id": i,
                "status": "missing" if bad else "ok",
                "detail": "missing" if bad else "ok",
                "why": "x",
                "remediation": "remediation_action" if bad else None,
            }
        )
    return {
        "schema_version": "1",
        "context": {"path": "/tmp/ws", "os": "linux"},
        "checks": checks,
        "missing": sorted(missing),
        "remediation_plan": [],
        "authorization_required": bool(missing),
        "idempotent": True,
        "next": {"command": "arqux quickstart", "why": "Continue with the guide."},
    }


def contrast_ratio(rgb1, rgb2):
    def channel(c):
        c = c / 255.0
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    def lum(rgb):
        r, g, b = [channel(x) for x in rgb]
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = sorted([lum(rgb1), lum(rgb2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def parse_rgb(value):
    m = re.match(r"rgba?\(([^)]+)\)", value or "")
    if not m:
        return [0, 0, 0]
    return [float(x.strip()) for x in m.group(1).split(",")[:3]]


def attach_monitors(page, requests):
    page.on("request", lambda r: requests.append(r.url))
    page.on("pageerror", lambda e: check(False, f"pageerror: {e}"))
    page.on(
        "console",
        lambda m: REPORT["console"].append(m.text) if m.type == "error" else None,
    )


def main():
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome")
        except Exception:
            browser = p.chromium.launch()

        for width, height in ((1440, 900), (375, 812)):
            for lang, hub, doc, query in (
                ("es", "/es/referencia/", "/es/referencia/guias/primeros-pasos/", "gobernanza"),
                ("en", "/reference/", "/reference/guias/primeros-pasos/", "governance"),
            ):
                tag = f"{width}-{lang}"
                ctx = browser.new_context(viewport={"width": width, "height": height})
                ctx.add_init_script(LCP_INIT)
                ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE)
                requests = []
                page = ctx.new_page()
                attach_monitors(page, requests)
                page.goto(BASE + hub, wait_until="load")
                page.wait_for_timeout(350)
                check(page.locator("h1").count() == 1, f"{tag}: hub has one H1")
                check(page.locator(".docs-card").count() >= 45, f"{tag}: hub cards >= 45")
                check(page.locator(".docs-cat").count() == 6, f"{tag}: hub six Diataxis categories")
                over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                check(over <= 1, f"{tag}: hub no horizontal overflow (got {over})")
                lcp = page.evaluate("window.__lcp || 0")
                cls = page.evaluate("window.__cls || 0")
                REPORT["metrics"][f"hub-{tag}"] = {"lcp_ms": round(lcp, 1), "cls": round(cls, 4)}
                check(lcp <= 2500, f"{tag}: hub LCP <= 2500ms (got {lcp:.0f})")
                check(cls <= 0.1, f"{tag}: hub CLS <= 0.1 (got {cls:.4f})")
                page.screenshot(path=str(EVIDENCE / f"hub-{tag}.png"), full_page=False)

                primary_controls = [".docs-search-btn", ".docs-mini-btn", ".docs-primary-btn", ".docs-checklist-list label"]
                for sel in primary_controls:
                    loc = page.locator(sel).first
                    if loc.count():
                        box = loc.bounding_box()
                        check(box is not None and box["height"] >= 43.5, f"{tag}: target >=44px {sel}")

                fg = page.evaluate("getComputedStyle(document.querySelector('.docs-lead')).color")
                bg = page.evaluate("getComputedStyle(document.body).backgroundColor")
                if bg in ("rgba(0, 0, 0, 0)", "transparent"):
                    bg = "rgb(255, 255, 255)"
                ratio = contrast_ratio(parse_rgb(fg), parse_rgb(bg))
                check(ratio >= 4.5, f"{tag}: lead text contrast AA (got {ratio:.2f})")

                opener = page.locator("[data-docs-search]").first
                opener.click()
                page.wait_for_selector("#docs-search-dialog[open]")
                page.wait_for_timeout(80)
                check(page.evaluate("document.activeElement && document.activeElement.id === 'docs-search-input'"), f"{tag}: search focuses input")
                sbox = page.locator(".docs-search-input").bounding_box()
                check(sbox is not None and sbox["height"] >= 43.5, f"{tag}: search input target >=44px")
                page.fill("#docs-search-input", query)
                page.wait_for_selector(".docs-search-result", timeout=10000)
                first = page.locator(".docs-search-result").first
                text = first.inner_text()
                badges = first.locator(".docs-badge").all_inner_texts()
                check(len(text) > 10, f"{tag}: search result has title/excerpt")
                check(len(badges) >= 2, f"{tag}: search result shows category and language ({badges})")
                check(page.locator(".docs-search-excerpt").first.inner_text().strip() != "", f"{tag}: search result excerpt non-empty")
                all_hrefs = page.locator(".docs-search-result a").evaluate_all("els => els.map(e => e.getAttribute('href'))")
                other_prefix = "/reference/" if lang == "es" else "/es/referencia/"
                check(any(h.startswith(other_prefix) for h in all_hrefs), f"{tag}: bilingual search includes other language")
                page.screenshot(path=str(EVIDENCE / f"search-{tag}.png"), full_page=False)
                page.keyboard.press("ArrowDown")
                active = page.locator(".docs-search-result.is-active").count()
                check(active == 1, f"{tag}: ArrowDown selects a search result")
                page.keyboard.press("Escape")
                page.wait_for_timeout(120)
                check(not page.locator("#docs-search-dialog").evaluate("d => d.open"), f"{tag}: Esc closes search dialog")
                check(page.evaluate("document.activeElement && document.activeElement.hasAttribute('data-docs-search')"), f"{tag}: Esc returns focus to opener")

                page.keyboard.press("Control+k")
                page.wait_for_selector("#docs-search-dialog[open]")
                page.wait_for_timeout(80)
                page.fill("#docs-search-input", query)
                page.wait_for_selector(".docs-search-result", timeout=10000)
                hrefs = page.locator(".docs-search-result a").evaluate_all("els => els.map(e => e.getAttribute('href'))")
                check(all(h.startswith("/") for h in hrefs[:5]), f"{tag}: result links are local ({hrefs[:3]})")
                target_idx = next((i for i, h in enumerate(hrefs) if h.rstrip("/") != hub.rstrip("/")), 0)
                for _ in range(target_idx):
                    page.keyboard.press("ArrowDown")
                page.keyboard.press("Enter")
                target_path = hrefs[target_idx]
                page.wait_for_url(re.compile(re.escape(target_path.rstrip("/"))), timeout=10000, wait_until="load")
                check(target_path.rstrip("/") in page.url and page.locator("main h1").count() == 1, f"{tag}: Enter navigates to doc page")

                page.goto(BASE + doc, wait_until="load")
                page.wait_for_timeout(250)
                check(page.locator(".docs-sidebar").count() == 1, f"{tag}: doc sidebar")
                check(page.locator(".docs-breadcrumb").count() == 1, f"{tag}: doc breadcrumb")
                check(page.locator(".docs-toc").count() == 1, f"{tag}: doc TOC")
                check(page.locator(".docs-prevnext a").count() >= 1, f"{tag}: doc prev/next")
                check(page.locator(".docs-pre-copy").count() >= 1, f"{tag}: code copy button")
                if page.locator(".docs-pre-copy").count():
                    page.locator(".docs-pre-copy").first.click()
                    page.wait_for_timeout(150)
                    label = page.locator(".docs-pre-copy").first.inner_text()
                    check(label.lower() in ("copiado", "copied"), f"{tag}: copy feedback ({label})")
                    clip = page.evaluate("navigator.clipboard.readText()")
                    check("arqux" in clip or "pip" in clip, f"{tag}: clipboard has code")
                over = page.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                check(over <= 1, f"{tag}: doc no horizontal overflow (got {over})")
                page.evaluate("window.scrollTo(0, 0)")
                page.wait_for_timeout(80)
                page.screenshot(path=str(EVIDENCE / f"doc-{tag}.png"), full_page=False)

                gloss = page.locator(".gloss-term").first
                check(gloss.count() == 1, f"{tag}: glossary term linked in body")
                gloss.click()
                check(page.locator(".gloss-pop.open").count() == 1, f"{tag}: glossary popover opens")
                check(gloss.get_attribute("aria-expanded") == "true", f"{tag}: glossary aria-expanded true")
                page.keyboard.press("Escape")
                check(page.locator(".gloss-pop.open").count() == 0, f"{tag}: glossary Esc closes")
                check(gloss.get_attribute("aria-expanded") == "false", f"{tag}: glossary aria-expanded false")
                if width == 1440 and lang == "es":
                    page.screenshot(path=str(EVIDENCE / f"glossary-{tag}.png"), full_page=False)

                page.goto(BASE + hub, wait_until="load")
                page.select_option("[data-cmd-select]", "connect")
                page.check("[data-cmd-opt='--json']")
                page.check("[data-cmd-opt='--verify']")
                out = page.locator("[data-cmd-output]").inner_text()
                check(out == "arqux connect --json --verify", f"{tag}: builder command output ({out})")
                check(page.locator("[data-cmd-summary]").inner_text().strip() != "", f"{tag}: builder explanation")
                check(page.locator("[data-cmd-effect]").inner_text().strip() != "", f"{tag}: builder local effect")
                page.click("[data-cmd-copy]")
                page.wait_for_timeout(150)
                check(page.locator("[data-cmd-copy]").inner_text().lower() in ("copiado", "copied"), f"{tag}: builder copy feedback")

                validator = page.locator("#docs-validator")
                validator.scroll_into_view_if_needed()
                before = len(requests)
                page.fill("#docs-validator-input", "{bad json")
                page.click("[data-validator-run]")
                check("FAIL" in page.locator(".docs-result-card").inner_text(), f"{tag}: invalid JSON rejected")
                page.fill("#docs-validator-input", json.dumps(connect_contract()))
                page.click("[data-validator-run]")
                card = page.locator(".docs-result-card").inner_text()
                check("PASS" in card and "contrato" in card.lower() or "contract" in card.lower(), f"{tag}: connect contract PASS")
                bad_contract = connect_contract()
                bad_contract["launcher"]["args"] = []
                del bad_contract["requirements"][0]
                page.fill("#docs-validator-input", json.dumps(bad_contract))
                page.click("[data-validator-run]")
                card = page.locator(".docs-result-card").inner_text()
                check("FAIL" in card and ("launcher.args" in card and "requirements" in card), f"{tag}: connect contract FAIL lists missing fields")
                page.fill("#docs-validator-input", json.dumps(preflight_report()))
                page.click("[data-validator-run]")
                check("PASS" in page.locator(".docs-result-card").inner_text(), f"{tag}: preflight PASS")
                page.fill("#docs-validator-input", json.dumps(preflight_report(["pip", "identity_resolution"])))
                page.click("[data-validator-run]")
                card = page.locator(".docs-result-card").inner_text()
                check("FAIL" in card and "pip" in card and "identity_resolution" in card, f"{tag}: preflight FAIL shows missing checks")
                check(len(requests) == before, f"{tag}: validator makes no network requests")

                check(page.evaluate("document.cookie") == "", f"{tag}: no cookies")
                if width == 1440 and lang == "es":
                    page.screenshot(path=str(EVIDENCE / f"tools-{tag}.png"), full_page=False)

                checklist = page.locator("[data-docs-checklist]")
                checklist.scroll_into_view_if_needed()
                first_cb = checklist.locator("input[type=checkbox]").first
                first_cb.check()
                status = checklist.locator("[data-checklist-status]").inner_text()
                check(status.startswith("1 / 6"), f"{tag}: checklist status updates ({status})")
                keys = page.evaluate("Object.keys(sessionStorage)")
                check(keys == ["arqux.docs.checklist.v1"], f"{tag}: only checklist sessionStorage key ({keys})")
                page.reload(wait_until="load")
                check(page.locator("[data-docs-checklist] input[type=checkbox]").first.is_checked(), f"{tag}: checklist persists in same tab")
                page.click("[data-docs-checklist] [data-checklist-clear]")
                check(not page.locator("[data-docs-checklist] input[type=checkbox]").first.is_checked(), f"{tag}: checklist resets")

                start_route = "/es/empezar/" if lang == "es" else "/start/"
                page.goto(BASE + start_route, wait_until="load")
                inline = page.locator(".docs-checklist-inline")
                check(inline.count() == 1 and inline.locator("h3").count() == 1, f"{tag}: inline checklist h3 on {start_route}")
                check(page.locator("h2").count() == 8, f"{tag}: start keeps 8 H2 order")

                page.goto(BASE + hub, wait_until="load")
                external = [u for u in requests if not u.startswith(BASE) and not u.startswith("data:")]
                check(not external, f"{tag}: zero external requests ({external[:3]})")
                REPORT["requests_external"].extend(external)
                check(len(ctx.cookies()) == 0, f"{tag}: browser context has no cookies")
                ctx.close()

        rm_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        rm_page = rm_ctx.new_page()
        rm_requests = []
        attach_monitors(rm_page, rm_requests)
        rm_page.goto(BASE + "/es/referencia/", wait_until="load")
        check(rm_page.locator("h1").count() == 1, "reduced-motion: hub loads")
        check(rm_page.locator(".docs-card").count() >= 45, "reduced-motion: navigation usable")
        rm_ctx.close()

        dark_ctx = browser.new_context(viewport={"width": 1440, "height": 900}, color_scheme="dark")
        dark_page = dark_ctx.new_page()
        dark_reqs = []
        attach_monitors(dark_page, dark_reqs)
        dark_page.goto(BASE + "/es/referencia/guias/primeros-pasos/", wait_until="load")
        dark_src = dark_page.evaluate("() => { const i = document.querySelector('.docs-body picture img'); return i ? i.currentSrc : ''; }")
        check(dark_page.evaluate("matchMedia('(prefers-color-scheme: dark)').matches") and dark_src.endswith("/assets/docs/source/brand/arqux-logo-primary-light.svg"), "dark color scheme uses light-background logo")
        dark_ext = [u for u in dark_reqs if not u.startswith(BASE) and not u.startswith("data:")]
        check(not dark_ext, f"dark color scheme zero external requests ({dark_ext[:3]})")
        dark_ctx.close()

        for lang, hub in (("es", "/es/referencia/"), ("en", "/reference/")):
            nojs = browser.new_context(java_script_enabled=False, viewport={"width": 375, "height": 812})
            npage = nojs.new_page()
            npage.goto(BASE + hub, wait_until="load")
            check(npage.locator("h1").count() == 1, f"nojs-{lang}: hub readable")
            check(npage.locator(".docs-card").count() >= 45, f"nojs-{lang}: category cards navigable")
            check(npage.locator("[data-docs-checklist]").count() == 1, f"nojs-{lang}: checklist present")
            check(npage.locator(".docs-cmd-list").count() == 1, f"nojs-{lang}: static command list present")
            over = npage.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(over <= 1, f"nojs-{lang}: no overflow at 375 (got {over})")
            npage.screenshot(path=str(EVIDENCE / f"nojs-375-{lang}.png"), full_page=False)
            doc_route = "/es/referencia/guias/primeros-pasos/" if lang == "es" else "/reference/guias/primeros-pasos/"
            npage.goto(BASE + doc_route, wait_until="load")
            check(npage.locator("h1").count() == 1 and npage.locator(".docs-body").count() == 1, f"nojs-{lang}: doc content readable without JS")
            check(npage.locator(".docs-toc a").count() >= 1, f"nojs-{lang}: TOC links available")
            nojs.close()

        browser.close()

    REPORT["total"] = TOTAL
    REPORT["failures"] = FAILURES
    REPORT["evidence_dir"] = str(EVIDENCE)
    (EVIDENCE / "e2e-report.json").write_text(json.dumps(REPORT, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"E2E TOTAL {TOTAL} FAILURES {FAILURES}")
    print(f"metrics: {json.dumps(REPORT['metrics'], ensure_ascii=False)}")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
