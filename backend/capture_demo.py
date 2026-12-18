"""Capture only the synthetic loopback app. Never point this at private reports."""
import os
from pathlib import Path
import shutil
import sys
from playwright.sync_api import sync_playwright

def capture():
    base="http://127.0.0.1:"+str(int(sys.argv[1]) if len(sys.argv)>1 else 8080)+"/"
    folder=Path(__file__).resolve().parents[1]/"docs"/"screenshots"
    folder.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as runner:
        browser=runner.chromium.launch(executable_path=os.environ.get("CHROME") or shutil.which("google-chrome"))
        page=browser.new_page(viewport={"width":1440,"height":960})
        page.set_default_timeout(10000)
        errors=[]
        page.on('pageerror',lambda err:errors.append(str(err)))
        def save(name,full=False):
            page.mouse.move(1,1)
            page.screenshot(path=folder/(name+".png"),full_page=full,animations="disabled")
        page.goto(base)
        page.wait_for_selector("#machine path")
        page.set_viewport_size({"width":1440,"height":855})
        save("home")
        page.set_viewport_size({"width":1440,"height":960})
        page.click("a.primary")
        page.wait_for_selector("tr.chosen")
        assert page.inner_text("#mode")=="Synthetic demo"
        assert page.inner_text("tr.chosen button")=="DEMO-0276"
        save("planner",True)
        page.click("#compare")
        assert page.locator(".stats strong").all_inner_texts()==["18","2","8"]
        page.set_viewport_size({"width":1440,"height":1320})
        save("comparison")
        page.set_viewport_size({"width":1440,"height":960})
        page.locator(".jump").first.click()
        assert page.inner_text("tr.chosen button")=="DEMO-0134"
        page.click("#missing")
        assert "Awaiting evidence" in page.inner_text("#detail")
        save("review",True)
        page.click("#queue")
        page.click("#review")
        page.wait_for_selector("#csv")
        page.select_option("#crewPick","2")
        assert page.locator("#crewList div").count()==10
        save("crews")
        page.keyboard.press("Escape")
        page.click("#business")
        assert "1.27 events" in page.inner_text("#economics")
        page.keyboard.press("Escape")
        page.set_viewport_size({"width":390,"height":844})
        page.goto(base+"planner.html?crews=3&visits=5")
        page.wait_for_selector("tr.chosen")
        assert page.inner_text("#slots")=="15"
        save("mobile")
        assert not errors,errors
        browser.close()

if __name__=="__main__":
    capture()
