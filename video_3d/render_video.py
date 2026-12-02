"""Headless Playwright + SwiftShader Three.js renderer to 1280x720 H.264 MP4."""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import socketserver
import subprocess
import sys
import threading
from pathlib import Path

from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright

WORKSPACE_ROOT = Path(__file__).resolve().parent.parent
VIDEO_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = VIDEO_DIR / "output"
KEYFRAMES_DIR = OUTPUT_DIR / "keyframes"
DEFAULT_MP4 = OUTPUT_DIR / "quantum_experiments_3d.mp4"
DEFAULT_WAV = OUTPUT_DIR / "ambient_score.wav"
SRT_EN_PATH = OUTPUT_DIR / "subtitles_en.srt"
SRT_TR_PATH = OUTPUT_DIR / "subtitles_tr.srt"
KEYFRAME_TIMES = [3.0, 9.5, 15.5, 21.5, 27.0, 33.5]

SUBTITLE_CUES = {
    "en": [
        (0.0, 3.0, "The same mathematical core of quantum mechanics builds radically different realities under each interpretation."),
        (3.0, 6.0, "Everett, Bohm, GRW, QBism, and Copenhagen are tested head-to-head across five zero-circularity experiments."),
        (6.0, 9.0, "Naive branch counting traps agents at 1/2, while Zurek envariance splits the state into 16 equal-norm micro-branches."),
        (9.0, 12.0, "Under symmetry or diachronic consistency, agents autonomously discover the exact cos^2(theta/2) Born rule."),
        (12.0, 15.0, "Environment photons redundantly copy pointer-state information outward into the surrounding space."),
        (15.0, 18.0, "As coupling grows, blind agents lock onto the hidden classical axis with 1.0000 alignment."),
        (18.0, 21.0, "As Wigner's lab leaks to the environment or grows in scale N, GRW spontaneous collapse destroys superposition."),
        (21.0, 24.0, "To escape the Frauchiger-Renner 1/12 paradox, each interpretation must surrender a different core axiom."),
        (24.0, 27.0, "24 continuous Bohmian pilot-wave trajectories weave the interference fringes without ever crossing."),
        (27.0, 30.0, "A which-way detector erases fringes (V^2 + D^2 = 1); the quantum eraser revives them—unless GRW collapses the detector."),
        (30.0, 33.0, "Classical local hidden-variable strategies are strictly trapped at the CHSH limit S = 2.00 (75% win rate)."),
        (33.0, 36.0, "Entangled agents Alice and Bob learn optimal angles on |Phi+>, reaching the Tsirelson bound S = 2.8284 (85.4%)."),
    ],
    "tr": [
        (0.0, 3.0, "Kuantum mekaniğinin aynı matematiksel çekirdeği, farklı gerçeklik yorumlarında bambaşka dünyalar kurar."),
        (3.0, 6.0, "Everett, Bohm, GRW, QBism ve Kopenhag; beş deney fazında gerçek zamanlı olarak sınanıyor."),
        (6.0, 9.0, "Naif dal sayımı olasılıkları 1/2'ye kilitlerken, Zurek envaryansı eşit normlu 16 mikro-dal üretir."),
        (9.0, 12.0, "Bu simetri altında ajan bahisleri kendiliğinden cos²(θ/2) Born kuralına yakınsar."),
        (12.0, 15.0, "Çevre fotonları sistem bilgisini çoğaltarak işaretçi durumlarını uzaya kopyalar."),
        (15.0, 18.0, "Eşleşme arttıkça ajanlar gizli ekseni 1.0000 doğrulukla öğrenir ve nesnellik doğar."),
        (18.0, 21.0, "Wigner'ın laboratuvarı büyüdükçe dekoherans yayılır; GRW ölçek arttıkça süperpozisyonu söndürür."),
        (21.0, 24.0, "Beş yorum aynı anda tekil aksiyomlarla tutarlı kalsa da farklı fiziksel ilkelerden vazgeçer."),
        (24.0, 27.0, "Bohmian pilot dalga yörüngeleri birbirini asla kesmeden ekranda girişim desenini örer."),
        (27.0, 30.0, "Yol dedektörü girişimi yok eder; kuantum silgisi faz bilgisini geri çağırarak saçakları diriltir."),
        (30.0, 33.0, "Klasik yerel gizli değişken stratejileri CHSH skorunda S = 2.00 sınırını aşamaz."),
        (33.0, 36.0, "Dolanık |Φ+⟩ çiftiyle öğrenen Alice ve Bob, Tsirelson sınırı S = 2.8284'e ulaşır."),
    ],
}


def _fmt_srt_time(sec: float) -> str:
    ms = int(round(sec * 1000))
    hrs, rem = divmod(ms, 3600000)
    mins, rem = divmod(rem, 60000)
    secs, millis = divmod(rem, 1000)
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{millis:03d}"


def write_srt_files() -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for lang, path in (("en", SRT_EN_PATH), ("tr", SRT_TR_PATH)):
        blocks = []
        for idx, (start, end, text) in enumerate(SUBTITLE_CUES[lang], start=1):
            blocks.append(f"{idx}\n{_fmt_srt_time(start)} --> {_fmt_srt_time(end)}\n{text}\n")
        path.write_text("\n".join(blocks), encoding="utf-8")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler serving workspace root without noisy stdout logging."""

    def log_message(self, format: str, *args) -> None:
        pass


class ThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True


def start_static_server(root: Path) -> tuple[ThreadingHTTPServer, int]:
    """Start an ephemeral-port HTTP server rooted at `root`."""
    handler = functools.partial(QuietHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def verify_keyframe_luminance(path: Path, min_luma: float = 8.0) -> float:
    """Return mean grayscale luminance of `path` and raise if blank/black."""
    with Image.open(path) as img:
        gray = img.convert("L")
        mean_luma = float(ImageStat.Stat(gray).mean[0])
    if mean_luma <= min_luma:
        raise RuntimeError(
            f"Keyframe {path.name} failed luminance check: {mean_luma:.2f} <= {min_luma}"
        )
    return mean_luma


def verify_mp4_with_ffprobe(mp4_path: Path, expected_duration: float) -> dict:
    """Verify MP4 has 1280x720 h264 video, aac audio, non-zero size, and ~expected duration."""
    if not mp4_path.exists() or mp4_path.stat().st_size == 0:
        raise RuntimeError(f"Output MP4 missing or empty: {mp4_path}")

    cmd = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=codec_name,codec_type,width,height",
        "-show_entries",
        "format=duration,size",
        "-of",
        "json",
        str(mp4_path),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True, check=True)
    info = json.loads(res.stdout)
    streams = info.get("streams", [])
    fmt = info.get("format", {})

    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    if not video_streams:
        raise RuntimeError("ffprobe found no video stream")
    if not audio_streams:
        raise RuntimeError("ffprobe found no audio stream")

    v = video_streams[0]
    a = audio_streams[0]
    if v.get("codec_name") != "h264" or v.get("width") != 1280 or v.get("height") != 720:
        raise RuntimeError(f"Unexpected video stream: {v}")
    if a.get("codec_name") != "aac":
        raise RuntimeError(f"Unexpected audio stream: {a}")

    duration = float(fmt.get("duration", 0.0))
    if abs(duration - expected_duration) > 1.5:
        raise RuntimeError(
            f"Unexpected duration {duration:.2f}s (expected ~{expected_duration:.2f}s)"
        )
    return info


def _detect_h264_args() -> list[str]:
    """Use libx264 if compiled into ffmpeg, otherwise fall back to h264_mf."""
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-encoders"],
        capture_output=True,
        text=True,
        check=True,
    )
    if "libx264" in res.stdout:
        return ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "fast"]
    if "h264_mf" in res.stdout:
        return ["-c:v", "h264_mf", "-pix_fmt", "nv12", "-b:v", "6000k"]
    raise RuntimeError("No H.264 encoder (libx264 or h264_mf) available in ffmpeg")


def render_video(
    fps: int = 24,
    duration: float = 36.0,
    out_mp4: Path = DEFAULT_MP4,
    wav_path: Path = DEFAULT_WAV,
    lang: str = "en",
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    KEYFRAMES_DIR.mkdir(parents=True, exist_ok=True)
    write_srt_files()

    if not wav_path.exists():
        raise FileNotFoundError(f"Missing audio file: {wav_path}")

    total_frames = int(round(fps * duration))
    server, port = start_static_server(WORKSPACE_ROOT)
    url = f"http://127.0.0.1:{port}/video_3d/index.html?render=1&lang={lang}"
    errors: list[str] = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                headless=True,
                args=[
                    "--use-gl=angle",
                    "--use-angle=swiftshader",
                    "--enable-webgl",
                    "--ignore-gpu-blocklist",
                ],
            )
            page = browser.new_page(viewport={"width": 1280, "height": 720})
            page.on(
                "console",
                lambda msg: errors.append(f"console.{msg.type}: {msg.text}")
                if msg.type == "error"
                else None,
            )
            page.on("pageerror", lambda exc: errors.append(f"pageerror: {exc}"))

            page.goto(url, wait_until="networkidle")
            page.wait_for_function("() => window.__VIDEO_READY__ === true", timeout=30000)

            if errors:
                raise RuntimeError("JS errors during page load:\n" + "\n".join(errors))

            # Capture 6 chapter keyframes first and verify non-blank luminance
            luma_results: list[tuple[str, float, float]] = []
            for idx, kt in enumerate(KEYFRAME_TIMES):
                page.evaluate("t => window.__VIDEO_RENDER_AT__(t)", kt)
                kf_path = KEYFRAMES_DIR / f"ch{idx}.png"
                page.screenshot(path=str(kf_path), type="png")
                if errors:
                    raise RuntimeError(
                        f"JS errors at keyframe ch{idx} (t={kt}):\n" + "\n".join(errors)
                    )
                luma = verify_keyframe_luminance(kf_path, min_luma=8.0)
                luma_results.append((kf_path.name, kt, luma))
                print(f"Keyframe {kf_path.name} (t={kt:.1f}s): mean_luma={luma:.2f}")

            # Pipe all frames directly into ffmpeg with selectable EN + TR mov_text soft subtitles
            vcodec_args = _detect_h264_args()
            ffmpeg_cmd = [
                "ffmpeg",
                "-y",
                "-f",
                "image2pipe",
                "-vcodec",
                "png",
                "-framerate",
                str(fps),
                "-i",
                "-",
                "-i",
                str(wav_path),
                "-i",
                str(SRT_EN_PATH),
                "-i",
                str(SRT_TR_PATH),
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-map",
                "2:s:0",
                "-map",
                "3:s:0",
                *vcodec_args,
                "-c:a",
                "aac",
                "-b:a",
                "160k",
                "-c:s",
                "mov_text",
                "-metadata:s:s:0",
                "language=eng",
                "-metadata:s:s:0",
                "title=English",
                "-metadata:s:s:1",
                "language=tur",
                "-metadata:s:s:1",
                "title=Turkish",
                "-shortest",
                str(out_mp4),
            ]
            proc = subprocess.Popen(
                ffmpeg_cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            assert proc.stdin is not None

            for frame_idx in range(total_frames):
                t = frame_idx / float(fps)
                page.evaluate("t => window.__VIDEO_RENDER_AT__(t)", t)
                if errors:
                    proc.kill()
                    raise RuntimeError(
                        f"JS errors at frame {frame_idx} (t={t:.3f}s):\n" + "\n".join(errors)
                    )
                png_bytes = page.screenshot(type="png")
                try:
                    proc.stdin.write(png_bytes)
                except OSError as exc:
                    stderr_bytes = proc.stderr.read() if proc.stderr else b""
                    raise RuntimeError(
                        f"ffmpeg pipe failed at frame {frame_idx}: {exc}\n"
                        f"{stderr_bytes.decode('utf-8', errors='replace')}"
                    ) from exc
                if (frame_idx + 1) % 120 == 0 or frame_idx + 1 == total_frames:
                    print(f"Rendered {frame_idx + 1}/{total_frames} frames...")

            proc.stdin.close()
            stderr_bytes = proc.stderr.read() if proc.stderr else b""
            ret = proc.wait()
            if ret != 0:
                raise RuntimeError(
                    f"ffmpeg exited with code {ret}:\n{stderr_bytes.decode('utf-8', errors='replace')}"
                )

            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    info = verify_mp4_with_ffprobe(out_mp4, expected_duration=duration)
    size_bytes = out_mp4.stat().st_size
    print(f"MP4 verified: {out_mp4} ({size_bytes / (1024 * 1024):.2f} MB)")
    print(f"ffprobe: {json.dumps(info)}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Render 3D quantum documentary video.")
    parser.add_argument("--fps", type=int, default=24)
    parser.add_argument("--duration", type=float, default=36.0)
    parser.add_argument("--out", type=Path, default=DEFAULT_MP4)
    parser.add_argument("--wav", type=Path, default=DEFAULT_WAV)
    parser.add_argument("--lang", type=str, default="en", choices=["en", "tr"])
    args = parser.parse_args()

    render_video(fps=args.fps, duration=args.duration, out_mp4=args.out, wav_path=args.wav, lang=args.lang)
    return 0


if __name__ == "__main__":
    sys.exit(main())
