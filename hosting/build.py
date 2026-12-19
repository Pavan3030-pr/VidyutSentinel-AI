"""Build a synthetic-only Vercel source directory without accepting input files."""
import json
from pathlib import Path
import shutil
import sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/"ml-service"))
from app.main import demo
from app.desktop import STATIC

def package(dest):
    result=demo()
    assert result["data_mode"]=="synthetic" and all(a["asset_id"].startswith("DEMO-") for a in result["ranking"])
    dest.mkdir(exist_ok=False)
    for name in ["index.html","home.css","home.js","planner.html","desk.css","desk.js","scenario.js"]:
        shutil.copyfile(STATIC/name,dest/name)
    shutil.copytree(root/"hosting/api",dest/"api")
    (dest/"snapshot.json").write_text(json.dumps(result,allow_nan=False,separators=(",",":")))
    (dest/"vercel.json").write_text(json.dumps({"headers":[{"source":"/(.*)","headers":[
        {"key":"X-Content-Type-Options","value":"nosniff"},
        {"key":"Referrer-Policy","value":"no-referrer"},
        {"key":"Content-Security-Policy","value":"default-src 'self'; style-src 'self' 'unsafe-inline'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}]}, {"source":"/(home.css|home.js|desk.css|desk.js|scenario.js)","headers":[
        {"key":"Cache-Control","value":"public, max-age=300, must-revalidate"}]}]}))

if __name__=="__main__":
    package(Path(sys.argv[1]))
