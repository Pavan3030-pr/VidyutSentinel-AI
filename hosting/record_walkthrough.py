import asyncio
import subprocess
from pathlib import Path
import edge_tts
from playwright.async_api import async_playwright

OUT = Path("jury-video")
OUT.mkdir(exist_ok=True)
BASE = "https://vidyutsentinel.vercel.app/"
SCENES = [
("landing", None, "Welcome to Vidyut Sentinel AI. Distribution utilities need to decide which transformers to inspect first, even when maintenance records are incomplete. Our product turns available evidence into a practical inspection plan."),
("planner", None, "This is the inspection workspace. The public demonstration uses synthetic data: three hundred and twenty nine candidates, three hundred scored and twenty nine awaiting evidence. These are demonstration counts, not verified failure predictions."),
("operations", "#commandCenter", "The operations centre shows evidence coverage and proposed visits. Assets without sufficient evidence are routed to data review instead of receiving invented scores."),
("detail", "tr.chosen", "Each selected transformer has an evidence-based explanation and a practical action checklist. The operator can inspect the reasons behind its priority rather than relying on a black box."),
("comparison", "#compare", "Here we compare ranking approaches at the inspection cutoff. Agreement between rankings helps operators understand sensitivity, but does not establish failure prediction accuracy."),
("economics", "#business", "The economics workspace lets utilities explore conservative, base and optimistic assumptions. The projected financial outcomes are illustrative, not guaranteed savings."),
("review", "#missing", "The data review queue identifies candidates that need more evidence. Operators can collect dated readings and verify asset identity before prioritising them."),
("budget", "#budget", "Inspection capacity is a real constraint. Here the operator can adjust the available crew capacity and visit budget before building a plan. Unscored assets remain outside the ranked selection."),
("schedule", "#review", "The crew schedule turns a selected inspection budget into actionable visits. The plan can be exported for operational review. Vidyut Sentinel is designed for a measured utility pilot, with safety and evidence quality at its centre.")
]

async def main():
    for name, _, narration in SCENES:
        await edge_tts.Communicate(narration, "en-IN-PrabhatNeural", rate="-5%").save(str(OUT / (name+".mp3")))
    async with async_playwright() as p:
        browser = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        for name, selector, _ in SCENES:
            context = await browser.new_context(viewport={"width":1920,"height":1080}, record_video_dir=str(OUT), record_video_size={"width":1920,"height":1080})
            page = await context.new_page()
            await page.goto(BASE if name=="landing" else BASE+"planner.html")
            if name!="landing":
                await page.wait_for_selector("tr.chosen")
            await page.add_style_tag(content="html {scroll-behavior:smooth} :focus-visible {outline:3px solid #b7791f !important}")
            await page.screenshot(path=str(OUT/(name+".png")))
            duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(OUT/(name+".mp3"))]))
            start=asyncio.get_running_loop().time()
            async def click(target):
                loc=page.locator(target).first
                await loc.scroll_into_view_if_needed()
                await loc.hover()
                await page.wait_for_timeout(650)
                await loc.click()
            await page.wait_for_timeout(1400)
            if selector:
                await click(selector)
            await page.wait_for_timeout(2500)
            if name=="landing":
                await page.evaluate("window.scrollBy({top:650,behavior:'smooth'})")
                await page.wait_for_timeout(2500)
                await page.evaluate("window.scrollTo({top:0,behavior:'smooth'})")
            elif name=="operations":
                await click("#opsReview")
                await page.wait_for_timeout(1800)
                await click("#commandCenter")
            elif name=="budget":
                await page.locator("#custom").fill("5")
                await page.locator("#crews").fill("2")
                await page.locator("#visits").fill("2")
                await click("#apply")
                await page.wait_for_selector("tr.chosen")
                assert await page.locator("tr[data-index]").count()==5
                await click("#review")
                await page.wait_for_selector("#csv")
                assert "5 selected" in await page.locator("#content").inner_text()
            elif name=="schedule":
                await page.wait_for_selector("#csv")
                await page.locator("#csv").hover()
            elif name=="detail":
                await page.locator("#detail").scroll_into_view_if_needed()
            elif name=="economics":
                await page.locator("#economicsSensitivity").scroll_into_view_if_needed()
            elapsed=asyncio.get_running_loop().time()-start
            await page.wait_for_timeout(int(max(1,duration+1-elapsed)*1000))
            video=page.video
            await context.close()
            raw=await video.path()
            subprocess.run(["ffmpeg","-y","-sseof",str(-(duration+0.5)),"-i",raw,"-i",str(OUT/(name+".mp3")),"-vf","fps=25,setsar=1,fade=t=in:d=0.25,fade=t=out:st="+str(max(0,duration-0.25))+":d=0.25","-af","loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-ar","48000","-b:a","128k","-shortest",str(OUT/(name+".mp4"))],check=True)
        await browser.close()
    manifest=OUT/"concat.txt"
    manifest.write_text("".join("file '"+name+".mp4'\n" for name,_,_ in SCENES))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(manifest),"-vf","fps=25,setpts=N/(25*TB)","-af","aresample=48000,asetpts=N/SR/TB","-c:v","libx264","-crf","18","-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-movflags","+faststart",str(OUT/"VidyutSentinel-Jury.mp4")],check=True)
    subprocess.run(["ffmpeg","-v","error","-xerror","-i",str(OUT/"VidyutSentinel-Jury.mp4"),"-f","null","-"],check=True)
    subprocess.run(["ffprobe","-v","error","-show_streams","-show_format",str(OUT/"VidyutSentinel-Jury.mp4")],check=True)

if __name__=="__main__":
    asyncio.run(main())
