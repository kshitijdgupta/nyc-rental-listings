#!/usr/bin/env python3
"""Deploy the exported NYC rental listings page to Vercel production.

This helper is specific to the Muse environment used to maintain the live
snapshot. The exported page inlines its hero photo, map library, fallback map,
and other assets, which makes a single deployment request too large for the
connector command line. This script extracts those assets, compresses images,
splits the large map library into chunks loaded in order by a small inline
loader, uploads every file separately, then creates a production deployment
referencing the uploaded files.

Set VERCEL_TEAM_ID in the environment before running it.
"""
import base64
import hashlib
import io
import json
import os
import pathlib
import re
import subprocess
import sys

from PIL import Image

HTML = pathlib.Path.home() / "workspace/your_files/nyc-rental-apartment-listings/nyc-rental-apartment-listings.html"
TEAM_ID = os.environ.get("VERCEL_TEAM_ID", "")
PROJECT_NAME = "nyc-rental-listings"


def call_tool(name, payload):
    result = subprocess.run(
        [
            "/opt/hatch/bin/vercel",
            "call-tool",
            "--name",
            name,
            "--arguments-json",
            json.dumps(payload),
        ],
        text=True,
        capture_output=True,
        check=False,
    )
    if result.stdout:
        sys.stdout.write(result.stdout)
    if result.stderr:
        sys.stderr.write(result.stderr)
    if result.returncode != 0:
        raise SystemExit(result.returncode)
    return result.stdout


def upload(data: bytes):
    digest = hashlib.sha1(data).hexdigest()
    call_tool(
        "upload_file",
        {
            "teamId": TEAM_ID,
            "contentLength": len(data),
            "xVercelDigest": digest,
            "requestBody": base64.b64encode(data).decode("ascii"),
        },
    )
    return {"sha": digest, "size": len(data)}


def main() -> int:
    if not TEAM_ID:
        print("Set VERCEL_TEAM_ID before running this script.", file=sys.stderr)
        return 1
    if not HTML.exists():
        print(f"Missing exported HTML: {HTML}", file=sys.stderr)
        return 1

    html = HTML.read_text(encoding="utf-8")
    extensions = {
        "text/css": "css",
        "image/jpeg": "jpg",
        "image/png": "png",
        "application/javascript": "js",
        "text/javascript": "js",
    }
    assets = []

    def extract(match):
        mime = match.group(1)
        data = base64.b64decode(match.group(2))
        if mime == "image/jpeg":
            image = Image.open(io.BytesIO(data)).convert("RGB")
            if image.width > 1200:
                height = round(image.height * 1200 / image.width)
                image = image.resize((1200, height), Image.LANCZOS)
            buffer = io.BytesIO()
            image.save(buffer, format="JPEG", quality=72, optimize=True, progressive=True)
            data = buffer.getvalue()
            name = "corner-glass.jpg"
        elif mime == "image/png":
            image = Image.open(io.BytesIO(data)).convert("RGB")
            for width, quality in [(1000, 72), (900, 68), (800, 62), (700, 58)]:
                resized = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
                buffer = io.BytesIO()
                resized.save(buffer, format="JPEG", quality=quality, optimize=True, progressive=True)
                data = buffer.getvalue()
                if len(data) < 88_000:
                    break
            name = f"asset-{len(assets) + 1}.jpg"
        else:
            name = f"asset-{len(assets) + 1}.{extensions.get(mime, 'bin')}"
        assets.append((name, data))
        return name

    def extract_large_script(match):
        data = base64.b64decode(match.group(1))
        if len(data) < 900_000:
            return match.group(0)
        names = []
        for index in range(0, len(data), 80_000):
            name = f"map-library-{len(names) + 1}.txt"
            names.append(name)
            assets.append((name, data[index : index + 80_000]))
        loader = (
            "<script>(function(){var parts="
            + json.dumps(names)
            + ";var code='';for(var i=0;i<parts.length;i++){"
            "var xhr=new XMLHttpRequest();xhr.open('GET',parts[i],false);"
            "xhr.send(null);code+=xhr.responseText;}"
            "(0,eval)(code);})();</script>"
        )
        return loader

    html = re.sub(
        r'<script src="data:application/javascript;base64,([A-Za-z0-9+/=]+)"></script>',
        extract_large_script,
        html,
    )
    html = re.sub(
        r"data:([^;,]+);base64,([A-Za-z0-9+/=]+)",
        extract,
        html,
    )

    def extract_inline(match):
        tag, body = match.group(1), match.group(2)
        if len(body) < 20_000:
            return match.group(0)
        ext = "css" if tag == "style" else "js"
        name = f"inline-{len(assets) + 1}.{ext}"
        assets.append((name, body.encode("utf-8")))
        if tag == "style":
            return f'<link rel="stylesheet" href="{name}">'
        return f'<script src="{name}"></script>'

    html = re.sub(
        r"<(style|script)>(.*?)</\1>",
        extract_inline,
        html,
        flags=re.S,
    )
    if not assets:
        print("No inlined assets found in exported HTML", file=sys.stderr)
        return 1

    files = [{"file": "index.html", **upload(html.encode("utf-8"))}]
    for name, data in assets:
        files.append({"file": name, **upload(data)})

    call_tool(
        "create_deployment",
        {
            "teamId": TEAM_ID,
            "forceNew": "1",
            "requestBody": {
                "name": PROJECT_NAME,
                "target": "production",
                "projectSettings": {"framework": None},
                "files": files,
            },
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
