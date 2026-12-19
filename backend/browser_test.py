"""Browser acceptance checks for the packaged application or a standalone synthetic fixture."""
import os
import shutil
import sys
from playwright.sync_api import sync_playwright

url=sys.argv[1] if len(sys.argv)>1 else "http://127.0.0.1:8080/"
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get("CHROME") or shutil.which("google-chrome"))
    video_dir=os.environ.get('VIDEO_DIR')
    page=browser.new_page(record_video_dir=video_dir,record_video_size={'width':1366,'height':850}) if video_dir else browser.new_page()
    page.set_default_timeout(6000)
    from pathlib import Path
    capture_dir=os.environ.get("SCREENSHOT_DIR")
    def capture(name):
        if capture_dir:
            Path(capture_dir).mkdir(parents=True,exist_ok=True)
            page.screenshot(path=str(Path(capture_dir)/(name+".png")),full_page=True,animations="disabled")
    errors=[]
    requests=[]
    page.on("pageerror",lambda e: errors.append(str(e)))
    page.on("request",lambda req:requests.append(req.url))
    if url.startswith("http"):
        page.goto(url)
        for width in (320,390,768,900,1024,1366):
            page.set_viewport_size({"width":width,"height":850})
            assert page.evaluate("document.documentElement.scrollWidth")<=width,width
        capture('01-landing')
        page.wait_for_selector("#preview-content .preview-list li")
        assert "300 scored candidates" in page.inner_text("#preview-content")
        page.click('[data-preview="review"]')
        assert "29 awaiting evidence" in page.inner_text("#preview-content")
        assert page.get_attribute("#preview-link","href")=="planner.html?view=missing"
        page.click("#preview-link")
        page.wait_for_selector("tr.chosen")
        assert page.inner_text("#title")=="Data review"
        page.click(".brand")
        page.locator("#crews").press("Home")
        page.locator("#crews").press("ArrowRight")
        page.locator("#crews").press("ArrowRight")
        page.locator("#visits").press("Home")
        for _ in range(4): page.locator("#visits").press("ArrowRight")
        assert page.input_value("#crews")=="3"
        assert page.input_value("#visits")=="5"
        assert page.inner_text("#total")=="15 visits"
        page.click("#build")
        page.wait_for_selector("tr.chosen")
        assert page.inner_text("#slots")=="15"
        assert page.input_value("#filter")=="plan"
        page.click("#review")
        page.wait_for_selector("#csv")
        assert "1 workday · 3 crews" in page.inner_text("#content")
        assert "15 selected out of 15 slots" in page.inner_text("#content")
        page.keyboard.press("Escape")
        url+="planner.html"
    page.goto(url)
    page.wait_for_selector("tr.chosen")
    assert page.inner_text("#mode")=="Synthetic demo"
    for width in (320,390,768,900,1024,1366):
        page.set_viewport_size({"width":width,"height":850})
        assert page.evaluate("document.documentElement.scrollWidth")<=width,width
    assert page.evaluate("getComputedStyle(document.querySelector('header')).position")== "fixed"
    assert page.evaluate("document.querySelector('#main-workspace').getBoundingClientRect().left >= document.querySelector('header').getBoundingClientRect().right")
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("getComputedStyle(document.querySelector('header')).position")!="fixed"
    assert page.evaluate("document.querySelector('#queue').getBoundingClientRect().height>=44")
    page.set_viewport_size({"width":1366,"height":850})
    assert "evidence readiness" in page.inner_text("#readiness").lower()
    capture("02-planner")
    page.click("#commandCenter")
    assert page.get_attribute("#commandCenter","aria-pressed")=="true"
    assert page.evaluate("document.activeElement.id")=="dialogTitle"
    capture("03-operations")
    assert "Daily capacity" in page.inner_text("#content")
    assert page.locator("[data-ops-asset]").count()==5
    asset=page.locator("[data-ops-asset]").first.inner_text()
    page.locator("[data-ops-asset]").first.click()
    assert asset in page.inner_text("#detail")
    assert "Evidence timeline" in page.inner_text("#detail")
    page.click("#commandCenter")
    assert "Operations command center" in page.inner_text("#content")
    page.click("#opsReview")
    assert page.inner_text("#title")=="Data review"
    page.click("#commandCenter")
    page.click("#opsQueue")
    assert page.inner_text("#title")=="Inspection planner"
    page.click("#commandCenter")
    page.click("#opsPlan")
    page.wait_for_selector("#csv")
    page.keyboard.press("Escape")
    page.click("#compare")
    capture("04-ranking-comparison")
    assert "At the inspection cutoff" in page.inner_text("#content")
    assert "No verified breakdown results" in page.inner_text("#content")
    assert page.evaluate("document.querySelector('#modal').scrollWidth<=document.querySelector('#modal').clientWidth")
    page.keyboard.press("Escape")
    page.click("#business")
    page.fill("#s-yield","0")
    assert "Undefined" in page.inner_text("#economics")
    page.fill("#s-cost","-1")
    assert "valid value" in page.inner_text("#economics")
    page.click("#restore")
    assert "Conservative" in page.inner_text("#economicsSensitivity")
    assert "Optimistic" in page.inner_text("#economicsSensitivity")
    assert page.locator(".cashflow-row").count()==4
    capture("05-pilot-economics")
    with page.expect_download() as economics_download:
        page.click("#exportEconomics")
    report = economics_download.value.path().read_text(encoding="utf-8")
    assert "Three-year NPV INR" in report
    assert "Illustrative assumptions" in report
    assert "DEMO-" not in report
    page.keyboard.press("Escape")
    page.click("#historyView")
    assert "126 notifications" in page.inner_text("#content")
    page.keyboard.press("Escape")
    page.click("#next")
    assert page.inner_text("#count").startswith("10")
    page.click("#prev")
    page.click("#missing")
    assert "Awaiting evidence" in page.inner_text("#detail")
    assert "Collect a dated peak reading" in page.inner_text("#detail")
    assert page.is_visible("#gapFilter")
    page.select_option("#gapFilter","MISSING_READING")
    page.select_option("#resolutionStatus","1")
    page.select_option("#resolutionFilter","1")
    assert page.locator("tr[data-index]").count()==1
    page.select_option("#resolutionFilter","")
    capture("06-data-review")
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
    assert page.is_visible("#inspectionTracker")
    capture("07-crew-schedule")
    assert page.locator("#crewList div").count()==3
    page.select_option("#crewPick","2")
    assert page.locator("#crewList div").count()==2
    with page.expect_download() as download:
        page.click("#csv")
    import csv
    with download.value.path().open(encoding="utf-8-sig") as stream:
        exported=list(csv.reader(stream))
    assert len(exported)==6 and exported[-1][5:8]==["2","1","1"]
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
        page.keyboard.press("Escape")
        page.route("**/api/v1/inspection-plan?*",lambda route:route.fulfill(status=503,body=""))
        page.click("#review")
        page.wait_for_selector("#retryPlan")
        assert not page.is_visible("#csv")
        page.unroute("**/api/v1/inspection-plan?*")
        page.click("#retryPlan")
        page.wait_for_selector("#csv")
        page.keyboard.press("Escape")
        page.route("**/api/v1/transformers",lambda route:route.fulfill(status=503,body=""))
        page.reload()
        page.wait_for_selector("#retry")
        assert not page.is_visible("#desk")
    else:
        from tempfile import TemporaryDirectory
        from pathlib import Path
        service=Path(__file__).resolve().parents[1]/"ml-service"
        sys.path[:0]=[str(service),str(service/"tests")]
        from test_history import example
        from app.history import prepare
        from app.desktop import standalone
        with TemporaryDirectory() as tmp:
            report=Path(tmp)/"history.html"
            fixture=prepare(example(Path(tmp)))
            fixture["replay"]=[dict(start="2026-03-01",end="2026-03-30",eligible=50,
                                    active=12,model="fitted_snapshot",recent=4,weighted=6,hybrid=5)]
            report.write_text(standalone(fixture))
            page.goto(report.as_uri())
            page.wait_for_selector("tr.chosen")
            for width in (390,1366):
                page.set_viewport_size({"width":width,"height":850})
                page.click("#historyView")
                assert "With anomaly adjustment" in page.inner_text("#content")
                assert "5 / 20" in page.inner_text("#content")
                assert page.evaluate("document.documentElement.scrollWidth")<=width
                page.keyboard.press("Escape")
            assert "Latest activity" in page.inner_text("#detail")
            page.click("#compare")
            assert "Compare rankings" in page.inner_text("#content")
            page.keyboard.press("Escape")
            page.click("#missing")
            assert "Evidence unavailable" in page.inner_text("#detail")
            assert "verified loading link" in page.inner_text("#detail")
        assert not any(x.startswith("http") for x in requests)
    assert not errors,errors
    page.context.close()
    browser.close()
    print("Browser workflow passed across six viewport sizes")

