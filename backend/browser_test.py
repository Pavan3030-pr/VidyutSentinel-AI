"""Browser acceptance checks for the packaged application or a standalone synthetic fixture."""
import os
import shutil
import sys
from playwright.sync_api import sync_playwright

url=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8080/"
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("CHROME") or shutil.which("google-chrome"))
    page=browser.new_page()
    page.set_default_timeout(6000)
    errors=[]
    requests=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("request",lambda req:requests.append(req.url))
    page.goto(url)
    page.wait_for_selector("tr.chosen")
    assert page.inner_text("#mode")=="Synthetic demo"
    for width in (320,390,768,900,1024,1366):
        page.set_viewport_size({"width":width,"height":850})
        assert page.evaluate("document.documentElement.scrollWidth")<=width,width
    page.click("#business")
    page.fill("#s-yield","0")
    assert "Undefined" in page.inner_text("#economics")
    page.fill("#s-cost","-1")
    assert "valid value" in page.inner_text("#economics")
    page.click("#restore")
    page.keyboard.press("Escape")
    page.click("#historyView")
    assert "126 notifications" in page.inner_text("#content")
    page.keyboard.press("Escape")
    page.click("#next")
    assert page.inner_text("#count").startswith("10")
    page.click("#prev")
    page.click("#missing")
    assert "Awaiting evidence" in page.inner_text("#detail")
    page.click("#queue")
    page.fill("#query","nothing-here")
    assert "No matches" in page.inner_text("#items")
    page.fill("#query","")
    page.click("#showOver")
    assert page.input_value("#filter")=="over"
    page.click("#budget")
    page.fill("#custom","0")
    assert page.is_disabled("#apply")
    page.fill("#custom","5")
    page.fill("#crews","0")
    assert page.is_disabled("#apply")
    page.fill("#crews","2")
    page.fill("#visits","2")
    assert "2 workdays" in page.inner_text("#preview")
    page.click("#apply")
    assert page.locator("tr[data-index]").count()==5
    page.click("#review")
    page.wait_for_selector("#print")
    assert "5 selected" in page.inner_text("#content")
    page.evaluate("window.print=()=>window.printed=true")
    page.click("#print")
    assert page.evaluate("window.printed")
    page.emulate_media(media="print")
    assert page.locator("#paper tbody tr").count()==5 and page.is_visible("#paper")
    assert "2 / 1 / 1" in page.inner_text("#paper")
    page.emulate_media(media="screen")
    page.set_viewport_size({"width":390,"height":844})
    page.click('tr[data-index="1"] button')
    assert page.inner_text('tr[data-index="1"] button') in page.inner_text("#detail")
    page.click("#return")
    page.click("#guide")
    page.keyboard.press("Escape")
    if url.startswith("http"):
        page.route("**/api/v1/transformers",lambda route:route.fulfill(status=503,body=""))
        page.reload()
        page.wait_for_selector("#retry")
        assert not page.is_visible("#desk")
    else:
        assert not any(x.startswith("http") for x in requests)
    assert not errors,errors
    browser.close()
    print("Browser workflow passed across six viewport sizes")

