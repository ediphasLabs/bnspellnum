#!/usr/bin/env python3
"""Build web/index.html: inline the browser (IIFE) build of the JS package.

    cd packages/js && npm ci && npm run build && cd ../.. && python web/build.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
bundle = (ROOT / "packages/js/dist/index.global.js").read_text(encoding="utf-8")
pkg = json.loads((ROOT / "packages/js/package.json").read_text(encoding="utf-8"))
spec = (ROOT / "spec/VERSION").read_text(encoding="utf-8").strip()
html = (Path(__file__).parent / "template.html").read_text(encoding="utf-8")
html = (html.replace("/*__BNSPELLNUM__*/", bundle.replace("</script", "<\\/script"))
            .replace("__VERSION__", pkg["version"]).replace("__SPEC__", spec))
(Path(__file__).parent / "index.html").write_text(html, encoding="utf-8")
print(f"wrote web/index.html ({len(html.encode()) // 1024} KB)")
