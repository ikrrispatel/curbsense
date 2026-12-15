"""Small secure JSON API and evidence viewer for local CurbSense runs."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from .dataset import load_manifest, manifest_stats
from .inference import GaussianFeatureClassifier

MAX_REQUEST_BYTES = 1_048_576

INDEX_HTML = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CurbSense / Vision Lab</title>
<style>
:root{color-scheme:dark;--ink:#e9f0eb;--muted:#94a79b;--line:#274239;--panel:#10231d;--accent:#cbff69;--warn:#ffc857;--bg:#07110e}*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at 85% 0,#1b3d2d 0,#07110e 45%);color:var(--ink);font:15px ui-monospace,SFMono-Regular,Menlo,monospace;min-height:100vh}main{max-width:1180px;margin:auto;padding:44px 24px}.eyebrow{color:var(--accent);letter-spacing:.18em;font-size:12px}.hero{display:flex;justify-content:space-between;gap:32px;align-items:end;border-bottom:1px solid var(--line);padding-bottom:28px}.hero h1{font:600 clamp(38px,7vw,84px)/.9 Georgia,serif;letter-spacing:-.05em;margin:12px 0}.hero p{color:var(--muted);max-width:600px;line-height:1.6}.badge{border:1px solid var(--accent);color:var(--accent);padding:9px 12px;border-radius:999px;white-space:nowrap}.grid{display:grid;grid-template-columns:1.4fr .8fr;gap:18px;margin-top:22px}.panel{background:color-mix(in srgb,var(--panel) 92%,transparent);border:1px solid var(--line);border-radius:18px;padding:22px;box-shadow:0 16px 60px #0005}.panel h2{margin:0 0 18px;font-size:15px;color:var(--accent)}label{display:block;color:var(--muted);font-size:12px;margin-bottom:8px}input,button{font:inherit;border-radius:10px;padding:12px;border:1px solid var(--line);background:#091812;color:var(--ink)}input{width:100%;margin-bottom:12px}button{cursor:pointer;background:var(--accent);color:#07110e;font-weight:bold}button:hover{filter:brightness(1.1)}pre{white-space:pre-wrap;overflow:auto;line-height:1.55;color:#d9e5dc}.metric{display:flex;justify-content:space-between;padding:10px 0;border-bottom:1px solid var(--line)}.metric span{color:var(--muted)}.unknown{color:var(--warn)}.error{color:#ff8d8d}.note{color:var(--muted);font-size:12px;line-height:1.6}.wide{grid-column:1/-1}@media(max-width:760px){.hero,.grid{display:block}.badge{display:inline-block;margin-top:18px}.panel{margin-top:18px}}
</style></head><body><main><section class="hero"><div><div class="eyebrow">CURBSENSE / CV-01</div><h1>Vision lab<br>for the curb.</h1><p>Real image inference, held-out camera evaluation, confidence calibration, and image-space geometry. This interface never represents a prediction as a legal parking decision.</p></div><div class="badge">CPU / DETERMINISTIC</div></section>
<section class="grid"><div class="panel"><h2>INFERENCE CONSOLE</h2><label for="image">Dataset-relative image path</label><input id="image" placeholder="A/busy/20150703_1425_32.jpg"><button id="run">Run occupancy inference</button><div id="result" class="note" style="margin-top:18px">Ready. Predictions appear here with confidence and abstention state.</div></div>
<div class="panel"><h2>MANIFEST PULSE</h2><div id="stats" class="note">Loading manifest…</div></div>
<div class="panel wide"><h2>OPERATING BOUNDARY</h2><p class="note">The default model is a transparent diagonal-Gaussian classifier over brightness, contrast, edge density, and color spread. The evidence viewer is intentionally local and path-restricted. Use the evaluation reports for camera-held-out metrics; use GeoJSON exports only as image-pixel geometry unless a source supplies a real coordinate reference system.</p></div></section></main>
<script>
const result=document.querySelector('#result'),stats=document.querySelector('#stats');
fetch('/api/manifest').then(r=>r.json()).then(v=>{stats.innerHTML=Object.entries(v.stats).map(([k,x])=>`<div class="metric"><span>${k}</span><b>${typeof x==='object'?JSON.stringify(x):x}</b></div>`).join('')}).catch(e=>stats.textContent='Manifest unavailable: '+e);
document.querySelector('#run').onclick=async()=>{result.className='note';result.textContent='Processing…';try{const response=await fetch('/api/infer',{method:'POST',headers:{'content-type':'application/json'},body:JSON.stringify({image_path:document.querySelector('#image').value})});const value=await response.json();if(!response.ok)throw new Error(value.error||'request failed');result.innerHTML=`<div class="metric"><span>state</span><b class="${value.predicted_label==='unknown'?'unknown':''}">${value.predicted_label}</b></div><div class="metric"><span>occupied probability</span><b>${value.occupied_probability.toFixed(3)}</b></div><div class="metric"><span>confidence</span><b>${value.confidence.toFixed(3)}</b></div><div class="metric"><span>latency</span><b>${value.latency_ms.toFixed(2)} ms</b></div><p class="note">model=${value.model}; abstained=${value.abstained}</p>`}catch(e){result.className='error';result.textContent=e}}</script></body></html>"""


def _safe_path(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    try:
        candidate.relative_to(root.resolve())
    except ValueError as exc:
        raise ValueError("image path escapes data root") from exc
    return candidate


def make_handler(data_root: Path, manifest_path: Path):
    records = load_manifest(manifest_path)
    model = GaussianFeatureClassifier().fit(records, data_root)

    class Handler(BaseHTTPRequestHandler):
        def _json(self, value: dict, status: int = 200) -> None:
            body = json.dumps(value, sort_keys=True).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            route = urlparse(self.path).path
            if route == "/":
                body = INDEX_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            elif route == "/api/health":
                self._json({"status": "ok", "model": model.name})
            elif route == "/api/manifest":
                self._json({"stats": manifest_stats(records), "model": model.name})
            else:
                self._json({"error": "not found"}, 404)

        def do_POST(self) -> None:
            if urlparse(self.path).path != "/api/infer":
                self._json({"error": "not found"}, 404)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length <= 0 or length > MAX_REQUEST_BYTES:
                    raise ValueError("request body exceeds limit")
                value = json.loads(self.rfile.read(length))
                relative = value.get("image_path")
                if not isinstance(relative, str) or not relative:
                    raise ValueError("image_path is required")
                path = _safe_path(data_root, relative)
                prediction = model.predict(path, relative)
                self._json({"image_path": prediction.image_path, "predicted_label": prediction.predicted_label, "occupied_probability": prediction.occupied_probability, "confidence": prediction.confidence, "abstained": prediction.abstained, "latency_ms": prediction.latency_ms, "model": prediction.model})
            except Exception as exc:  # noqa: BLE001 - API boundary returns bounded client errors
                self._json({"error": str(exc)[:300]}, 400)

        def log_message(self, *_args) -> None:
            return

    return Handler


def serve(data_root: Path, manifest_path: Path, host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), make_handler(data_root, manifest_path))
    print(f"CurbSense UI: http://{host}:{port}")
    server.serve_forever()
