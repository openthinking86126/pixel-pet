from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as api:
    browser=api.chromium.launch(channel="chrome",headless=True)
    page=browser.new_page()
    page.goto(Path('docs/index.html').resolve().as_uri())
    for w,h in [(1280,850),(390,844)]:
        page.set_viewport_size({"width":w,"height":h})
        page.reload()
        assert page.locator('#play').is_disabled()
        for action,state in [('move','On the display.'),('play','Play time!'),('nap','Taking a nap.'),('nap','On the display.'),('move','Dot is on your Mac.')]:
            page.locator('#'+action).click()
            page.get_by_text(state,exact=True).wait_for(timeout=3000)
            page.locator('#lcd').evaluate('(img)=>img.decode()')
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
            if action=='play':page.screenshot(path=f'build/demo{w}.png')
    browser.close()
print('PASS browser preview')
