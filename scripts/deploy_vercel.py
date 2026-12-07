#!/usr/bin/env python3
"""Deploy the exported rental listings page to Vercel production.

This helper is specific to the Muse environment used to maintain the live
snapshot. It reads the exported HTML, extracts and compresses the inlined
hero photo, uploads the HTML and photo separately, then creates a production
deployment referencing the uploaded files.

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

HTML = (
    pathlib.Path.home()
    / "workspace/your_files/nyc-rental-apartment-listings"
    / "nyc-rental-apartment-listings.html"
)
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
    match = re.search(r"data:image/jpeg;base64,([A-Za-z0-9+/=]+)", html)
    if not match:
        print("Hero photo data URI not found in exported HTML", file=sys.stderr)
        return 1

    image = Image.open(io.BytesIO(base64.b64decode(match.group(1)))).convert("RGB")
    if image.width > 1200:
        height = round(image.height * 1200 / image.width)
        image = image.resize((1200, height), Image.LANCZOS)

    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=72, optimize=True, progressive=True)
    photo = buffer.getvalue()

    html = html[: match.start()] + "corner-glass.jpg" + html[match.end() :]

    photo_ref = upload(photo)
    html_ref = upload(html.encode("utf-8"))

    call_tool(
        "create_deployment",
        {
            "teamId": TEAM_ID,
            "forceNew": "1",
            "requestBody": {
                "name": PROJECT_NAME,
                "target": "production",
                "projectSettings": {"framework": None},
                "files": [
                    {"file": "index.html", **html_ref},
                    {"file": "corner-glass.jpg", **photo_ref},
                ],
            },
        },
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
