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
("comparison", "#compare", "Here we compare ranking approaches at the inspection cutoff. Agreement between rankings helps operators understand sensitivity, but does not establish failure prediction accuracy."),
("economics", "#business", "The economics workspace lets utilities explore conservative, base and optimistic assumptions. The projected financial outcomes are illustrative, not guaranteed savings."),
("review", "#missing", "The data review queue identifies candidates that need more evidence. Operators can collect dated readings and verify asset identity before prioritising them."),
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
            if selector:
                await page.click(selector)
            await page.screenshot(path=str(OUT/(name+".png")))
            duration=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(OUT/(name+".mp3"))]))
            await page.wait_for_timeout(int((duration+2)*1000))
            video=page.video
            await context.close()
            raw=await video.path()
            subprocess.run(["ffmpeg","-y","-sseof",str(-duration),"-i",raw,"-i",str(OUT/(name+".mp3")),"-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",str(OUT/(name+".mp4"))],check=True)
        await browser.close()
    manifest=OUT/"concat.txt"
    manifest.write_text("".join("file '"+name+".mp4'\n" for name,_,_ in SCENES))
    subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(manifest),"-c","copy",str(OUT/"VidyutSentinel-Jury.mp4")],check=True)
    subprocess.run(["ffprobe","-v","error","-show_streams","-show_format",str(OUT/"VidyutSentinel-Jury.mp4")],check=True)

if __name__=="__main__":
    asyncio.run(main())
