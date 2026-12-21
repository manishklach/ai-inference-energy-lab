"""Optional browser check. Requires local Playwright and Chromium or Edge."""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, runpy
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
demo = runpy.run_path(str(root / "verification/inspector.py"))
cli = argparse.ArgumentParser()
cli.add_argument("--screens", type=Path)
cli.add_argument("--channel", default="chromium")
args = cli.parse_args()
with TemporaryDirectory() as temp, sync_playwright() as api:
    browser = api.chromium.launch(channel=args.channel, headless=True)
    page = browser.new_page(viewport=dict(width=1220, height=900))
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on(
        "request",
        lambda req: errors.append(req.url) if not req.url.startswith("file:") else None,
    )
    page.set_default_timeout(3000)
    path = Path(temp) / "trace.html"
    path.write_text(demo["render"](demo["fixture"](), paired=True), encoding="utf8")
    page.goto(path.as_uri())

    def check(text):
        assert text in page.inner_text("#content"), (
            text,
            errors,
            page.inner_text("body")[:250],
        )

    check("Trace XB")
    page.click('button[data-index][data-view="3"]')
    check("XA → XB")
    page.click("#content td button")
    check("Service timeline")
    for i, title in enumerate(
        [
            "Model and configuration",
            "Model and configuration",
            "Service timeline",
            "Upstream chain",
            "Reported power",
            "Device allocation",
            "Tokens",
            "Recovery",
            "Signed gap",
            "Recommended verification",
        ]
    ):
        page.click(f'nav button[data-view="{i}"]')
        check(title)
    page.select_option("#outcome", "late")
    page.click('nav button[data-view="0"]')
    check("4")
    assert page.locator(".stats strong").all_text_contents() == ["4", "0", "4", "1"]
    page.fill("#lat", "500")
    check("No matching requests")
    page.click("#reset")
    for name in [
        "run",
        "model",
        "config",
        "hardware",
        "family",
        "workload",
        "status",
        "source",
    ]:
        page.select_option("#" + name, index=1)
        check("Model and configuration")
        page.click("#reset")
    page.fill("#due", "70")
    page.click('nav button[data-view="7"]')
    check("84 ms")
    page.click("#reset")
    page.click('nav button[data-view="10"]')
    check("Added wait 80 ms")
    check("3 of 9 qualified")
    check("meter disagreement")
    page.click('button[data-jump="A"]')
    check("A · arrival 0 ms")
    for label, key in zip(
        ["Invalid format", "Truncation", "Cancellation", "Timeout", "Signs"], "EFGID"
    ):
        page.select_option("#pf", label)
        check(key + " · arrival")
    page.select_option("#pf", "Peer delay")
    page.select_option("#pi", "B")
    if args.screens:
        args.screens.mkdir(parents=True, exist_ok=True)
        page.screenshot(path=args.screens / "desktop.png", full_page=True)
    page.set_viewport_size(dict(width=375, height=800))
    for i in range(11):
        page.click(f'nav button[data-view="{i}"]')
        assert page.evaluate("document.body.scrollWidth<=innerWidth"), i
    if args.screens:
        page.screenshot(path=args.screens / "phone.png", full_page=True)
    assert not errors, errors
    browser.close()
    print(
        "PASS · eleven views, peer link, nine categorical filters, two numeric filters, narrow layout, no network"
    )
