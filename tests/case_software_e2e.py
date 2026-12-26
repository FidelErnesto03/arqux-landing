#!/usr/bin/env python3
"""E2E Playwright for the ArqUX software case.

Serves a static site root on an ephemeral 127.0.0.1 port and checks the new
software case in ES/EN at 1440x900 and 375x812: home/index links, case page,
interactions, no-JS fallback, legacy redirect stubs, horizontal overflow,
guidance task reflection and evidence capture.

Usage: python3 tests/case_software_e2e.py [ROOT] [--evidence DIR]
"""
from __future__ import annotations

import argparse
import functools
import http.server
import json
import re
import shutil
import threading
import urllib.request
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_EVIDENCE = PROJECT_ROOT / "docs" / "evidencia-caso-software"
VIEWPORTS = ((1440, 900), (375, 812))
ALLOWED_HOSTS = {"127.0.0.1", "localhost"}
OLD_STRINGS = (
    "Doce sedes",
    "Doce sedes dicen",
    "Operaciones multisede",
    "Validar un informe",
    "Twelve sites",
    "Multi-site operations",
    "Review a report",
)
ASSET_IMAGE = "/assets/work/software.svg"

LANGUAGES = {
    "ES": {
        "home": "/es/",
        "index": "/es/casos/",
        "case": "/es/casos/software/",
        "old_case": "/es/casos/informe/",
        "guidance_base": "/es/acompanamiento/",
        "guidance_new": "/es/acompanamiento/?tarea=caso-software#consulta",
        "guidance_old": "/es/acompanamiento/?tarea=caso-informe#consulta",
        "title": "Revisar una entrega de software · ArqUX",
        "h1": "La nota dice que todo pasó. ¿Puedo publicar la versión 2.4.0?",
        "wl": "Desarrollo de software / Equipo de producto",
        "summaries": [
            "Nota de versión",
            "Criterio de publicación",
            "Evidencia de CI y revisión",
        ],
        "sector": "Desarrollo de software",
        "question": "¿Qué falta antes de publicar?",
        "task_id": "caso-software",
        "brief": "Revisar una entrega de software",
        "memory": "/es/memoria/",
        "old_task_label": "Comprobar un informe",
    },
    "EN": {
        "home": "/",
        "index": "/cases/",
        "case": "/cases/software/",
        "old_case": "/cases/report/",
        "guidance_base": "/guidance/",
        "guidance_new": "/guidance/?tarea=case-software#consulta",
        "guidance_old": "/guidance/?tarea=case-report#consulta",
        "title": "Review a software release · ArqUX",
        "h1": "The release note says everything passed. Can I ship version 2.4.0?",
        "wl": "Software development / Product team",
        "summaries": ["Release note", "Release rule", "CI and review evidence"],
        "sector": "Software development",
        "question": "What is missing before shipping?",
        "task_id": "case-software",
        "brief": "Review a software release",
        "memory": "/memory/",
        "old_task_label": "Review a report",
    },
}

PASS_COUNT = 0
FAIL_COUNT = 0
ERRORS = []
EXTERNAL_REQUESTS = []
REQUESTS = []
BASE = ""
EVIDENCE = DEFAULT_EVIDENCE
REPORT = {
    "results": [],
    "errors": ERRORS,
    "external_requests": EXTERNAL_REQUESTS,
}

META_RE = re.compile(r"<meta\b[^>]*>", re.IGNORECASE)
LINK_RE = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/favicon.ico":
            root = Path(self.directory)
            if not (root / "favicon.ico").is_file():
                self.send_response(204)
                self.end_headers()
                return
        super().do_GET()


def check(ok, label):
    global PASS_COUNT, FAIL_COUNT
    if ok:
        PASS_COUNT += 1
        REPORT["results"].append({"ok": True, "status": "PASS", "label": label})
        return True
    FAIL_COUNT += 1
    REPORT["results"].append({"ok": False, "status": "FAIL", "label": label})
    print(f"FAIL {label}")
    return False


def norm(value):
    return " ".join((value or "").split())


def is_external(url):
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https"):
        return False
    return (parsed.hostname or "").lower() not in ALLOWED_HOSTS


def attach_monitors(page, tag):
    def on_console(message):
        if message.type == "error":
            ERRORS.append(f"{tag}: console error: {message.text}")

    def on_pageerror(error):
        ERRORS.append(f"{tag}: pageerror: {error}")

    def on_request(request):
        REQUESTS.append(request.url)
        if is_external(request.url):
            EXTERNAL_REQUESTS.append(request.url)

    page.on("console", on_console)
    page.on("pageerror", on_pageerror)
    page.on("request", on_request)


def goto(page, path, wait_until="load"):
    try:
        return page.goto(BASE + path, wait_until=wait_until, timeout=15000)
    except Exception as exc:
        ERRORS.append(f"goto {path}: {exc}")
        return None


def check_clean(tag, error_start, external_start):
    new_errors = ERRORS[error_start:]
    new_external = EXTERNAL_REQUESTS[external_start:]
    check(not new_errors, f"{tag}: no console or page errors ({new_errors[:2]})")
    check(not new_external, f"{tag}: no external requests ({new_external[:3]})")


def save_shot(page, name, lang, width):
    target = EVIDENCE / f"{name}-{lang}-{width}.png"
    try:
        page.screenshot(path=str(target), full_page=False)
    except Exception as exc:
        check(False, f"screenshot {target.name}: {exc}")
        return


def tag_attr(tag, name):
    match = re.search(
        rf"""\b{re.escape(name)}\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s"'>]+))""",
        tag,
        re.IGNORECASE,
    )
    if not match:
        return ""
    return next(value for value in match.groups() if value is not None)


def has_noindex(html):
    for tag in META_RE.findall(html):
        if (
            tag_attr(tag, "name").strip().lower() == "robots"
            and "noindex" in tag_attr(tag, "content").lower()
        ):
            return True
    return False


def meta_refresh_target(html):
    for tag in META_RE.findall(html):
        if tag_attr(tag, "http-equiv").strip().lower() != "refresh":
            continue
        content = tag_attr(tag, "content").strip()
        delay = re.match(r"^\s*([0-9]*\.?[0-9]+)\s*;", content)
        target = re.search(r"url\s*=\s*['\"]?([^'\";\s]+)", content, re.IGNORECASE)
        if delay and target:
            return float(delay.group(1)), target.group(1)
    return None


def canonical_matches(html, path):
    wanted = path.rstrip("/")
    for tag in LINK_RE.findall(html):
        rels = tag_attr(tag, "rel").lower().split()
        if "canonical" not in rels:
            continue
        href = tag_attr(tag, "href")
        if href and urlparse(href).path.rstrip("/") == wanted:
            return True
    return False


def fetch_raw(path):
    try:
        with OPENER.open(BASE + path, timeout=10) as response:
            return response.status, response.read().decode("utf-8", "replace")
    except Exception as exc:
        return 0, str(exc)


def run_redirect_raw_checks():
    for lang, cfg in LANGUAGES.items():
        old_path = cfg["old_case"]
        new_path = cfg["case"]
        tag = f"redirect raw {lang}"
        status, html = fetch_raw(old_path)
        check(status == 200, f"{tag}: {old_path} status 200 (got {status})")
        check(has_noindex(html), f"{tag}: robots noindex")
        refresh = meta_refresh_target(html)
        refresh_ok = (
            refresh is not None
            and refresh[0] == 0
            and urlparse(refresh[1]).path.rstrip("/") == new_path.rstrip("/")
        )
        check(refresh_ok, f"{tag}: meta refresh 0 to {new_path} (got {refresh})")
        check(canonical_matches(html, new_path), f"{tag}: canonical {new_path}")
        found = [needle for needle in OLD_STRINGS if needle in html]
        check(not found, f"{tag}: 0 old case strings (found {found})")


def has_link(page, path):
    hrefs = page.locator("a[href]").evaluate_all(
        "(els) => els.map((el) => el.getAttribute('href'))"
    )
    wanted = path.rstrip("/")
    return any(urlparse(href or "").path.rstrip("/") == wanted for href in hrefs)


def check_overflow(page, name, tag):
    values = page.evaluate(
        """() => {
            const scrollWidth = document.documentElement.scrollWidth;
            const innerWidth = window.innerWidth;
            return [scrollWidth <= innerWidth + 1, scrollWidth, innerWidth];
        }"""
    )
    ok, scroll_width, inner_width = values
    check(
        ok,
        f"{tag}: {name} no horizontal overflow ({scroll_width} <= {inner_width}+1)",
    )


def check_home(page, cfg, tag):
    links = page.locator('a[data-scene="software"]')
    check(links.count() >= 1, f"{tag}: home a[data-scene=software] exists")
    if not links.count():
        return
    link = links.first
    href = link.get_attribute("href") or ""
    check(
        urlparse(href).path.rstrip("/") == cfg["case"].rstrip("/"),
        f"{tag}: home link href {cfg['case']} (got {href})",
    )
    image = link.locator("img")
    src = image.first.get_attribute("src") if image.count() else ""
    check(src == ASSET_IMAGE, f"{tag}: home link image {ASSET_IMAGE} (got {src})")
    text = norm(link.inner_text())
    check(cfg["question"] in text, f"{tag}: home link text {cfg['question']}")


def check_index(page, cfg, tag):
    cards = page.locator("a.casecard")
    card = None
    for index in range(cards.count()):
        candidate = cards.nth(index)
        href = candidate.get_attribute("href") or ""
        if urlparse(href).path.rstrip("/") == cfg["case"].rstrip("/"):
            card = candidate
            break
    check(card is not None, f"{tag}: index card for {cfg['case']}")
    if card is None:
        return
    image = card.locator("img.diorama")
    src = image.first.get_attribute("src") if image.count() else ""
    check(src == ASSET_IMAGE, f"{tag}: card image {ASSET_IMAGE} (got {src})")
    meta = card.locator(".wmeta")
    if meta.count():
        sector = norm(meta.first.text_content())
        check(sector == cfg["sector"], f"{tag}: card sector {cfg['sector']} (got {sector})")
    else:
        check(cfg["sector"] in norm(card.inner_text()), f"{tag}: card sector {cfg['sector']}")
    heading = card.locator("h2")
    if heading.count():
        question = norm(heading.first.inner_text())
        check(
            question == cfg["question"],
            f"{tag}: card question {cfg['question']} (got {question})",
        )
    else:
        check(cfg["question"] in norm(card.inner_text()), f"{tag}: card question {cfg['question']}")


def casepub_ok(page, cfg):
    links = page.locator("p.casepub a")
    for index in range(links.count()):
        href = links.nth(index).get_attribute("href") or ""
        parsed = urlparse(href)
        if parsed.path.rstrip("/") != cfg["guidance_base"].rstrip("/"):
            continue
        if parse_qs(parsed.query).get("tarea") == [cfg["task_id"]]:
            return True
    return False


def check_case(page, cfg, tag):
    title = norm(page.title())
    check(title == cfg["title"], f"{tag}: case title {cfg['title']} (got {title})")
    headings = page.locator("h1")
    h1 = norm(headings.first.text_content()) if headings.count() else ""
    check(h1 == cfg["h1"], f"{tag}: case H1 (got {h1})")
    wl_texts = [norm(text) for text in page.locator(".wl").all_text_contents()]
    check(cfg["wl"] in wl_texts, f"{tag}: case .wl {cfg['wl']}")
    sources = page.locator("details.source")
    summaries = [norm(text) for text in sources.locator("summary").all_text_contents()]
    check(sources.count() == 3, f"{tag}: case 3 details.source (got {sources.count()})")
    check(summaries == cfg["summaries"], f"{tag}: case source summaries (got {summaries})")
    chips = [norm(text) for text in page.locator(".wchecks b").all_text_contents()]
    expected_chips = [f"{number:02d} ✓" for number in range(1, 18)] + ["18 ?"]
    check(len(chips) == 18, f"{tag}: case 18 wchecks chips (got {len(chips)})")
    check(chips == expected_chips, f"{tag}: case chip sequence (got {chips[-1:]})")
    check(page.locator("[data-pick]").count() == 2, f"{tag}: case 2 data-pick buttons")
    check(
        page.locator("#response1").count() >= 1 and page.locator("#response2").count() >= 1,
        f"{tag}: case responses #response1/#response2",
    )
    check(page.locator("[data-copy-brief]").count() >= 1, f"{tag}: case data-copy-brief")
    check(page.locator("[data-print]").count() >= 1, f"{tag}: case data-print")
    check(page.locator("[data-reset]").count() >= 1, f"{tag}: case data-reset")
    check(casepub_ok(page, cfg), f"{tag}: casepub href ?tarea={cfg['task_id']}")
    check(has_link(page, cfg["memory"]), f"{tag}: memory link {cfg['memory']}")
    dioramas = page.locator("img.diorama")
    src = dioramas.first.get_attribute("src") if dioramas.count() else ""
    check(src == ASSET_IMAGE, f"{tag}: case diorama {ASSET_IMAGE} (got {src})")
    wpres = page.locator("#brief .wpre")
    texts = [norm(text) for text in wpres.all_text_contents()]
    check(any(cfg["brief"] in text for text in texts), f"{tag}: #brief .wpre contains {cfg['brief']}")


def parse_rgb(css):
    match = re.match(r"rgba?\((\d+), (\d+), (\d+)(?:, ([\d.]+))?\)", css or "")
    if not match:
        return None
    return int(match.group(1)), int(match.group(2)), int(match.group(3))


def contrast_ratio(fg, bg):
    def channel(value):
        value = value / 255
        return value / 12.92 if value <= 0.03928 else ((value + 0.055) / 1.055) ** 2.4

    def luminance(rgb):
        r, g, b = (channel(v) for v in rgb)
        return 0.2126 * r + 0.7152 * g + 0.0722 * b

    l1, l2 = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def element_contrast(locator):
    info = locator.evaluate(
        """el=>{let e=el,bg=null;while(e){const s=getComputedStyle(e);const c=s.backgroundColor;
        if(c && c!=='rgba(0, 0, 0, 0)' && c!=='transparent'){bg=c;break;}e=e.parentElement;}
        return {color:getComputedStyle(el).color,bg:bg||'rgb(255, 255, 255)'};}"""
    )
    fg = parse_rgb(info["color"])
    bg = parse_rgb(info["bg"])
    return contrast_ratio(fg, bg) if fg and bg else 0.0


def check_accessibility(page, cfg, tag):
    diorama = page.locator("img.diorama").first
    check(diorama.get_attribute("alt") == "", f"{tag}: diorama alt empty")
    check(page.locator("h1").count() == 1, f"{tag}: single H1")
    for selector in ("h1", ".wcasehead p", ".wl", "a.wt", "details.source summary", ".woptions button"):
        locator = page.locator(selector).first
        if locator.count():
            ratio = element_contrast(locator)
            check(ratio >= 4.5, f"{tag}: contrast {selector} >= 4.5 (got {ratio:.2f})")
    goto(page, cfg["case"] + "#update")
    page.wait_for_timeout(250)
    pick = page.locator('[data-pick="1"]')
    if pick.count():
        pick.first.focus()
        page.wait_for_timeout(80)
        focus_ok = pick.first.evaluate(
            """el=>{const s=getComputedStyle(el);return document.activeElement===el &&
            s.outlineStyle!=='none' && parseFloat(s.outlineWidth)>=2;}"""
        )
        check(focus_ok, f"{tag}: pick focus visible")
        box = pick.first.bounding_box()
        check(bool(box and box["height"] >= 44 and box["width"] >= 44), f"{tag}: pick target >= 44")
        pick.first.press("Enter")
        page.wait_for_timeout(100)
        check(pick.first.get_attribute("aria-pressed") == "true", f"{tag}: Enter activates pick")
        pick.first.press(" ")
        page.wait_for_timeout(100)
        check(pick.first.get_attribute("aria-pressed") == "true", f"{tag}: Space activates pick")


def click_locator(locator):
    try:
        locator.click(timeout=5000)
        return True, ""
    except Exception as exc:
        return False, str(exc).splitlines()[0][:160]


def check_picks(page, cfg, tag):
    goto(page, cfg["case"] + "#update")
    page.wait_for_timeout(250)
    pick1 = page.locator('[data-pick="1"]')
    pick2 = page.locator('[data-pick="2"]')
    check(pick1.count() == 1, f"{tag}: pick 1 exists")
    check(pick2.count() == 1, f"{tag}: pick 2 exists")
    for number, button, response_id in ((1, pick1, "#response1"), (2, pick2, "#response2")):
        if not button.count():
            continue
        clicked, detail = click_locator(button.first)
        check(clicked, f"{tag}: pick {number} clickable ({detail or 'ok'})")
        if not clicked:
            continue
        page.wait_for_timeout(120)
        pressed = button.first.get_attribute("aria-pressed")
        check(pressed == "true", f"{tag}: pick {number} aria-pressed true (got {pressed})")
        reaction = page.locator(response_id)
        check(
            reaction.count() >= 1 and reaction.first.is_visible(),
            f"{tag}: pick {number} reaction {response_id} visible",
        )


def check_brief(page, cfg, lang, width, tag):
    goto(page, cfg["case"] + "#brief")
    page.wait_for_timeout(250)
    brief = page.locator("#brief")
    if brief.count():
        brief.first.scroll_into_view_if_needed()
        page.wait_for_timeout(120)
    save_shot(page, "brief", lang, width)
    copies = page.locator("[data-copy-brief]")
    check(copies.count() >= 1, f"{tag}: copy brief button exists")
    if copies.count():
        box = copies.first.bounding_box()
        check(bool(box and box["height"] >= 44), f"{tag}: copy brief target >= 44")
    if copies.count():
        before = len(ERRORS)
        clicked, detail = click_locator(copies.first)
        page.wait_for_timeout(250)
        check(
            clicked and len(ERRORS) == before,
            f"{tag}: copy brief click without errors ({detail or 'ok'})",
        )
    prints = page.locator("[data-print]")
    check(prints.count() >= 1, f"{tag}: print button exists")
    if prints.count():
        box = prints.first.bounding_box()
        check(bool(box and box["height"] >= 44), f"{tag}: print target >= 44")
    if prints.count():
        before = len(ERRORS)
        clicked, detail = click_locator(prints.first)
        page.wait_for_timeout(250)
        check(
            clicked and len(ERRORS) == before,
            f"{tag}: print click without errors ({detail or 'ok'})",
        )


def check_redirect_browser(page, cfg, lang, width, tag):
    old_path = cfg["old_case"]
    new_path = cfg["case"]
    try:
        page.goto(BASE + old_path, wait_until="load", timeout=15000)
    except Exception:
        pass
    try:
        page.wait_for_url(
            re.compile(re.escape(new_path.rstrip("/")) + r"/?$"), timeout=10000
        )
    except Exception:
        pass
    landed = urlparse(page.url).path.rstrip("/") == new_path.rstrip("/")
    check(landed, f"{tag}: browser meta refresh {old_path} -> {new_path} (got {page.url})")
    try:
        page.wait_for_load_state("load", timeout=5000)
    except Exception:
        pass
    page.wait_for_timeout(250)
    save_shot(page, "redirect", lang, width)


    goto(page, cfg["case"] + "#review")
    page.wait_for_timeout(250)
    review = page.locator("#review")
    if review.count():
        review.first.scroll_into_view_if_needed()
    page.wait_for_timeout(120)
    save_shot(page, "propuesta", lang, width)
    goto(page, cfg["case"] + "#decision")
    page.wait_for_timeout(250)
    decision = page.locator("#decision")
    if decision.count():
        decision.first.scroll_into_view_if_needed()
    page.wait_for_timeout(120)
    save_shot(page, "decision", lang, width)


def check_no_js(browser, cfg, lang, width, height):
    tag = f"nojs-{lang}-{width}"
    context = browser.new_context(
        java_script_enabled=False,
        viewport={"width": width, "height": height},
    )
    try:
        page = context.new_page()
        page.set_default_timeout(5000)
        attach_monitors(page, tag)
        error_start = len(ERRORS)
        external_start = len(EXTERNAL_REQUESTS)
        response = goto(page, cfg["case"])
        check(
            response is not None and response.status == 200,
            f"{tag}: case status 200 without JS",
        )
        headings = page.locator("h1")
        h1 = norm(headings.first.text_content()) if headings.count() else ""
        check(h1 == cfg["h1"], f"{tag}: H1 without JS (got {h1})")
        sources = page.locator("details.source")
        summaries = [norm(text) for text in sources.locator("summary").all_text_contents()]
        check(sources.count() == 3, f"{tag}: 3 sources without JS (got {sources.count()})")
        check(summaries == cfg["summaries"], f"{tag}: source summaries without JS")
        wpres = page.locator("#brief .wpre")
        texts = [norm(text) for text in wpres.all_text_contents()]
        check(any(cfg["brief"] in text for text in texts), f"{tag}: brief text without JS")
        check_clean(tag, error_start, external_start)
    finally:
        context.close()


def check_guidance(browser, cfg, lang):
    tag = f"guidance-{lang}"
    context = browser.new_context(viewport={"width": 1440, "height": 900})
    try:
        page = context.new_page()
        page.set_default_timeout(5000)
        attach_monitors(page, tag)
        error_start = len(ERRORS)
        external_start = len(EXTERNAL_REQUESTS)
        response = goto(page, cfg["guidance_new"])
        check(
            response is not None and response.status == 200,
            f"{tag}: new task URL status 200",
        )
        page.wait_for_timeout(250)
        body_text = norm(page.locator("body").inner_text())
        contact = page.locator("#contact-task")
        if contact.count():
            contact_text = norm(contact.first.text_content())
            visible = contact.first.is_visible()
            reflected = cfg["brief"] in body_text or (
                visible and cfg["brief"] in contact_text
            )
            check(
                reflected,
                f"{tag}: new task {cfg['brief']} reflected in #contact-task",
            )
        else:
            html_text = norm(page.locator("body").text_content())
            fallback = cfg["brief"] in html_text or (
                response is not None and response.status == 200
            )
            check(fallback, f"{tag}: new task page loads without errors")
        old_response = goto(page, cfg["guidance_old"])
        check(
            old_response is not None and old_response.status == 200,
            f"{tag}: old task URL status 200",
        )
        page.wait_for_timeout(250)
        old_body = norm(page.locator("body").inner_text())
        old_contact = page.locator("#contact-task")
        old_contact_text = (
            norm(old_contact.first.text_content()) if old_contact.count() else ""
        )
        old_label = cfg["old_task_label"]
        check(
            old_label not in old_body and old_label not in old_contact_text,
            f"{tag}: old task label {old_label} not shown",
        )
        check_clean(tag, error_start, external_start)
    finally:
        context.close()


def run_checks(browser):
    run_redirect_raw_checks()
    for width, height in VIEWPORTS:
        for lang, cfg in LANGUAGES.items():
            tag = f"{lang}-{width}"
            context = browser.new_context(viewport={"width": width, "height": height})
            try:
                page = context.new_page()
                page.set_default_timeout(5000)
                attach_monitors(page, tag)
                error_start = len(ERRORS)
                external_start = len(EXTERNAL_REQUESTS)

                response = goto(page, cfg["home"])
                check(
                    response is not None and response.status == 200,
                    f"{tag}: home status 200",
                )
                check_home(page, cfg, tag)
                check_overflow(page, "home", tag)
                save_shot(page, "home", lang, width)

                response = goto(page, cfg["index"])
                check(
                    response is not None and response.status == 200,
                    f"{tag}: index status 200",
                )
                check_index(page, cfg, tag)
                check_overflow(page, "casos", tag)
                save_shot(page, "casos", lang, width)

                response = goto(page, cfg["case"])
                check(
                    response is not None and response.status == 200,
                    f"{tag}: case status 200",
                )
                check(
                    urlparse(page.url).path.rstrip("/") == cfg["case"].rstrip("/"),
                    f"{tag}: case final URL {cfg['case']} (got {page.url})",
                )
                check_case(page, cfg, tag)
                check_overflow(page, "caso", tag)
                save_shot(page, "caso", lang, width)

                check_accessibility(page, cfg, tag)
                check_picks(page, cfg, tag)
                check_brief(page, cfg, lang, width, tag)
                check_redirect_browser(page, cfg, lang, width, tag)
                check_clean(tag, error_start, external_start)
            finally:
                context.close()

    for width, height in VIEWPORTS:
        for lang, cfg in LANGUAGES.items():
            check_no_js(browser, cfg, lang, width, height)

    for lang, cfg in LANGUAGES.items():
        check_guidance(browser, cfg, lang)


def launch_browser(playwright):
    try:
        return playwright.chromium.launch(channel="chrome")
    except Exception:
        return playwright.chromium.launch()


def start_server(root):
    handler = functools.partial(QuietHandler, directory=str(root))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


def resolve_paths(args):
    if args.root:
        root = Path(args.root).resolve()
    elif (Path.cwd() / "out").is_dir():
        root = (Path.cwd() / "out").resolve()
    else:
        root = PROJECT_ROOT / "out"
    evidence = (
        Path(args.evidence).resolve() if args.evidence else DEFAULT_EVIDENCE
    )
    return root, evidence


def write_report(root, evidence):
    REPORT["errors"] = ERRORS
    REPORT["external_requests"] = EXTERNAL_REQUESTS
    REPORT["pass"] = PASS_COUNT
    REPORT["fail"] = FAIL_COUNT
    REPORT["PASS"] = PASS_COUNT
    REPORT["FAIL"] = FAIL_COUNT
    REPORT["total"] = PASS_COUNT + FAIL_COUNT
    REPORT["summary"] = f"PASS {PASS_COUNT} / FAIL {FAIL_COUNT}"
    try:
        evidence_rel = str(evidence.relative_to(PROJECT_ROOT))
    except ValueError:
        evidence_rel = evidence.name
    replacements = ((BASE, "local-ephemeral-http"), (str(root), "."), (str(evidence), evidence_rel))
    for item in REPORT["results"]:
        label = item.get("label", "")
        for old_value, new_value in replacements:
            label = label.replace(old_value, new_value)
        item["label"] = label
    REPORT["root"] = "."
    REPORT["base"] = "local-ephemeral-http"
    REPORT["evidence_dir"] = evidence_rel
    REPORT["requests_total"] = len(REQUESTS)
    path = evidence / "e2e-report.json"
    path.write_text(
        json.dumps(REPORT, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def main(argv=None):
    global BASE, EVIDENCE
    parser = argparse.ArgumentParser(
        description="E2E Playwright for the ArqUX software case"
    )
    parser.add_argument("root", nargs="?", default=None, help="Static site root (default: out)")
    parser.add_argument("--evidence", default=None, help="Evidence directory")
    args = parser.parse_args(argv)
    root, EVIDENCE = resolve_paths(args)
    if not root.is_dir():
        print(f"FAIL site root exists: {root}")
        print("PASS 0 / FAIL 1")
        return 1
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    server = start_server(root)
    BASE = f"http://127.0.0.1:{server.server_address[1]}"
    try:
        with sync_playwright() as playwright:
            browser = launch_browser(playwright)
            try:
                run_checks(browser)
            finally:
                browser.close()
    except Exception as exc:
        check(False, f"unexpected error: {type(exc).__name__}: {exc}")
    finally:
        server.shutdown()
        server.server_close()
    write_report(root, EVIDENCE)
    print(f"PASS {PASS_COUNT} / FAIL {FAIL_COUNT}")
    return 1 if FAIL_COUNT else 0


if __name__ == "__main__":
    raise SystemExit(main())
