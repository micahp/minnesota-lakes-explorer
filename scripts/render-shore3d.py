#!/usr/bin/env python3
"""Record a real Northwoods 3D playthrough (no teleport, mock fish or forced catch).

From repository root:
    python -m pip install playwright
    python -m playwright install chromium
    python scripts/render-shore3d.py --output northwoods-walk-and-catch.mp4

Requires ffmpeg. CHROME_BIN can select a preinstalled Chromium. The browser is
fresh and isolated; --seed stabilizes random encounters, not rendering timing.
"""
import argparse
import asyncio
import base64
import math
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from playwright.async_api import TimeoutError as PlaywrightTimeoutError, async_playwright

ROOT = Path(__file__).resolve().parents[1]
GAME = ROOT / "fishing-game" / "index.html"


class Capture:
    """Capture actual compositor frames, preserving their capture intervals."""

    def __init__(self, cdp, directory):
        self.cdp = cdp
        self.directory = directory
        self.frames = []
        self.pending = set()
        self.active = True

    def on_frame(self, event):
        if self.active:
            path = self.directory / f"{len(self.frames):07d}.jpg"
            path.write_bytes(base64.b64decode(event["data"]))
            timestamp = event["metadata"].get("timestamp", time.time())
            self.frames.append((path, timestamp))
        task = asyncio.create_task(self.cdp.send(
            "Page.screencastFrameAck", {"sessionId": event["sessionId"]}))
        self.pending.add(task)
        task.add_done_callback(self.pending.discard)

    async def start(self, width, height):
        self.cdp.on("Page.screencastFrame", self.on_frame)
        await self.cdp.send("Page.startScreencast", {
            "format": "jpeg", "quality": 93, "maxWidth": width,
            "maxHeight": height, "everyNthFrame": 1,
        })

    async def stop(self):
        await self.cdp.send("Page.stopScreencast")
        self.active = False
        self.cdp.remove_listener("Page.screencastFrame", self.on_frame)
        if self.pending:
            await asyncio.gather(*self.pending, return_exceptions=True)

    def encode(self, output, fps):
        if len(self.frames) < 2:
            raise RuntimeError("Chromium did not produce enough recorded frames")
        listing = self.directory / "frames.txt"
        lines = ["ffconcat version 1.0"]
        for i, (path, timestamp) in enumerate(self.frames):
            duration = (self.frames[i+1][1] - timestamp
                        if i+1 < len(self.frames) else 1/fps)
            lines.extend([f"file '{path.name}'", f"duration {max(.001, duration):.6f}"])
        lines.append(f"file '{self.frames[-1][0].name}'")
        listing.write_text("\n".join(lines)+"\n")
        output.parent.mkdir(parents=True, exist_ok=True)
        # CFR presentation preserves elapsed wall-clock time; duplicated frames
        # compensate for a slow renderer, not invented gameplay.
        temporary = output.with_name(output.stem + ".partial.mp4")
        try:
            subprocess.run([
                "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
                "-f", "concat", "-safe", "0", "-i", str(listing),
                "-vf", f"fps={fps},scale=trunc(iw/2)*2:trunc(ih/2)*2",
                "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(temporary),
            ], check=True)
            temporary.replace(output)
        finally:
            temporary.unlink(missing_ok=True)
        elapsed = self.frames[-1][1] - self.frames[0][1]
        print(f"Captured {len(self.frames)} real frames over {elapsed:.1f}s "
              f"({len(self.frames)/max(.01, elapsed):.1f} source fps); encoded at {fps} fps.")


async def walk(page, direction, seconds):
    # Read camera basis only to map a world-space direction to real drag input.
    # The game's own pointer handlers, movement, camera and collision do the work.
    dx, dz = direction
    length = math.hypot(dx, dz)
    if length < 1e-6:
        return
    basis = await page.evaluate("({f:camF,r:camR})")
    f, r = basis["f"], basis["r"]
    sx = 90*(dx*r[0]+dz*r[2])/length
    sy = -90*(dx*f[0]+dz*f[2])/length
    size = page.viewport_size
    x, y = size["width"]/2, size["height"]*.56
    await page.mouse.move(x, y)
    await page.mouse.down()
    try:
        await page.mouse.move(x+sx, y+sy)
        await page.wait_for_timeout(seconds*1000)
    finally:
        await page.mouse.up()


async def play(page):
    await page.wait_for_function("window.game && game.mode==='idle' && game.fps>0")
    start = await page.evaluate("game.pos()")
    await page.wait_for_timeout(750)
    await walk(page, (.8, .6), .82)
    await page.wait_for_timeout(550)
    await walk(page, (.25, 1), .6)
    await page.wait_for_timeout(550)
    finish = await page.evaluate("game.pos()")
    if math.hypot(finish["x"]-start["x"], finish["z"]-start["z"]) < 1.0:
        raise RuntimeError("The angler did not visibly move")
    print(f"Walked from {start} to {finish}", flush=True)

    # Use the nearest naturally spawned shadow whose distance fits the rod.
    # Aim with a short drag; real physics and fish AI determine the bite.
    for attempt in range(3):
        state = await page.evaluate("""() => ({
            pos:game.pos(), fish:game.fish(), cast:CAST_DIST
        })""")
        p = state["pos"]
        target = min(state["fish"], key=lambda f: abs(math.hypot(
            f["x"]-p["x"], f["z"]-p["z"])-state["cast"]))
        await walk(page, (target["x"]-p["x"], target["z"]-p["z"]), .24)
        await page.wait_for_timeout(220)
        await page.locator("#act").click()
        try:
            await page.wait_for_function("game.mode==='bite'", timeout=14000)
        except PlaywrightTimeoutError:
            if await page.evaluate("['cast','soak','nibble'].includes(game.mode)"):
                await page.locator("#act").click()
            if await page.evaluate("game.mode") != "idle" or attempt == 2:
                raise RuntimeError("No natural bite after three attempts")
            continue
        await page.locator("#act").click()
        await page.wait_for_function("game.mode==='caught'", timeout=10000)
        break
    catches = await page.evaluate("game.record()")
    species = await page.evaluate("game.heldSpecies()")
    if sum(catches.values()) != 1 or not species:
        raise RuntimeError(f"Expected exactly one real catch, got {catches}")
    print(f"Caught {species}; saved record: {catches}", flush=True)
    await page.wait_for_timeout(2500)
    await page.locator("#book").click()
    await page.wait_for_function("document.querySelectorAll('#list figure').length===1")
    await page.wait_for_timeout(2200)


async def render(args, directory):
    errors = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(
            executable_path=args.chrome,
            args=["--use-gl=angle", "--use-angle=swiftshader",
                  "--enable-unsafe-swiftshader", "--disable-dev-shm-usage"],
        )
        try:
            context = await browser.new_context(
                viewport={"width": args.width, "height": args.height},
                device_scale_factor=1, reduced_motion="no-preference",
            )
            # Seed only the normal random source, before game scripts execute.
            await context.add_init_script("""(seed => {
                let state = seed >>> 0;
                Math.random = () => {
                    state = (Math.imul(state,1664525)+1013904223)>>>0;
                    return state/4294967296;
                };
            })(%d);""" % args.seed)
            page = await context.new_page()
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.on("console", lambda msg: errors.append(msg.text)
                    if msg.type == "error" else None)
            url = GAME.as_uri() + ("?lowres" if args.lowres else "")
            await page.goto(url)
            await page.wait_for_function("window.game && game.fps>0", timeout=20000)
            cdp = await context.new_cdp_session(page)
            capture = Capture(cdp, directory)
            await capture.start(args.width, args.height)
            try:
                await play(page)
            finally:
                await capture.stop()
            if errors:
                raise RuntimeError("Browser errors: " + "; ".join(errors))
        finally:
            await browser.close()
    capture.encode(args.output.resolve(), args.fps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("northwoods-walk-and-catch.mp4"))
    parser.add_argument("--width", type=int, default=540)
    parser.add_argument("--height", type=int, default=960)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--chrome", default=os.getenv("CHROME_BIN"))
    parser.add_argument("--lowres", action="store_true", help="Half-resolution WebGL for slower machines")
    args = parser.parse_args()
    if args.width < 360 or args.height < 360 or not 1 <= args.fps <= 60:
        parser.error("Use width and height >=360 and fps between 1 and 60")
    if args.output.suffix.lower() != ".mp4":
        parser.error("--output must be an .mp4 file")
    if not GAME.exists() or not shutil.which("ffmpeg"):
        parser.error("Game entry point and ffmpeg are required")
    with tempfile.TemporaryDirectory(prefix="shore3d-") as tmp:
        asyncio.run(render(args, Path(tmp)))


if __name__ == "__main__":
    main()
