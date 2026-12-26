from pathlib import Path
import json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for name in ('decagon',):
        pth=ROOT/name/'demo.html'
        page=browser.new_page(viewport={'width':1150,'height':750})
        errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto(pth.resolve().as_uri())
        q=page.evaluate('Q')
        assert page.locator('canvas#stage').count()==1
        for i in range(q+1):
            page.evaluate('(i)=>{seek.value=i*1000;seek.dispatchEvent(new Event("input"))}',i)
            assert page.evaluate('t')==i
        page.locator('#whole').click()
        assert page.evaluate('whole && t===0')
        page.locator('#play').click()
        page.wait_for_timeout(100)
        assert page.evaluate('playing')
        page.locator('#play').click()
        assert not page.evaluate('playing')
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth <= 390 && document.documentElement.scrollHeight <= 844')
        assert not errors,errors
        print(name,q,'timeline stops, play/pause, mobile layout PASS')
        page.close()
    browser.close()
