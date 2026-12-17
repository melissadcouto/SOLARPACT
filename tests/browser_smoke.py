from playwright.sync_api import sync_playwright, expect
import re

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto("http://127.0.0.1:8000/")
    page.get_by_role("button", name="Begin my solar journey").click()
    expect(page.get_by_role("heading", name="Tell us about your home.")).to_be_visible()
    page.get_by_role("button", name="Continue").click()
    expect(page.get_by_role("heading", name="Will sunlight reach your roof?")).to_be_visible()
    expect(page.get_by_text(re.compile(r"\d+ cached building footprints loaded"))).to_be_visible(timeout=30000)
    page.get_by_role("button", name="Launch one-click shadow demo").click()
    expect(page.get_by_role("img", name="Calculated top-down rooftop shadow")).to_be_visible(timeout=60000)
    expect(page.get_by_text("Without shading", exact=True)).to_be_visible()
    page.get_by_role("checkbox", name="Show shadow").uncheck()
    page.get_by_role("checkbox", name="Show shadow").check()
    page.locator(".leaflet-overlay-pane path").first.dispatch_event("click")
    expect(page.get_by_role("checkbox", name="Check shadows from nearby buildings")).to_be_checked()
    page.get_by_role("button", name="Continue").click()
    expect(page.get_by_role("heading", name="Find a plan you can afford.")).to_be_visible()
    page.get_by_role("button", name="Continue").click()
    expect(page.get_by_role("heading", name="Your solar plan.")).to_be_visible()
    expect(page.get_by_text("Estimated monthly savings", exact=True)).to_be_visible(timeout=60000)
    page.get_by_role("button", name="Continue").click()
    expect(page.get_by_role("heading", name="Take the next step.")).to_be_visible()
    page.goto("http://127.0.0.1:8000/")
    page.get_by_role("button", name="Open Technical Studio").first.click()
    expect(page.get_by_text("HELIO X · TECHNICAL STUDIO", exact=True)).to_be_visible()
    assert not errors, errors
    browser.close()
