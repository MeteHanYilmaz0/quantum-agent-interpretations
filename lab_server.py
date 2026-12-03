"""Stdlib HTTP server & live simulation API for the Quantum Agent Interpretations Lab."""

from __future__ import annotations

import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import mimetypes
from pathlib import Path
import sys
import threading
import urllib.error
import urllib.request
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
LAB_UI_DIR = (ROOT_DIR / "lab_ui").resolve()

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))


def _read_json_body(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    length = int(handler.headers.get("Content-Length", "0") or 0)
    if length <= 0:
        return {}
    raw = handler.rfile.read(length)
    if not raw:
        return {}
    parsed = json.loads(raw.decode("utf-8"))
    if not isinstance(parsed, dict):
        raise ValueError("JSON request body must be an object.")
    return parsed


class LabRequestHandler(BaseHTTPRequestHandler):
    """Serves lab_ui static files and live JSON simulation endpoints."""

    server_version = "QuantumLabServer/1.0"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Quiet during smoke tests; concise otherwise
        if getattr(self.server, "quiet", False):
            return
        super().log_message(format, *args)

    def _send_cors_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, status: int, payload: Any) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self._send_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self) -> None:  # noqa: N802
        self.send_response(204)
        self._send_cors_headers()
        self.end_headers()

    def do_GET(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        if path == "/api/health":
            self._send_json(200, {"status": "ok", "live_backend": True})
            return

        rel = "index.html" if path in ("/", "") else path.lstrip("/")
        target = (LAB_UI_DIR / rel).resolve()
        try:
            target.relative_to(LAB_UI_DIR)
        except ValueError:
            self._send_json(403, {"error": "Forbidden path"})
            return

        if not target.is_file():
            self._send_json(404, {"error": f"Not found: {path}"})
            return

        ctype, _ = mimetypes.guess_type(str(target))
        if target.suffix == ".js":
            ctype = "application/javascript; charset=utf-8"
        elif target.suffix == ".css":
            ctype = "text/css; charset=utf-8"
        elif target.suffix == ".html":
            ctype = "text/html; charset=utf-8"
        elif target.suffix == ".json":
            ctype = "application/json; charset=utf-8"
        elif not ctype:
            ctype = "application/octet-stream"

        data = target.read_bytes()
        self.send_response(200)
        self._send_cors_headers()
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self) -> None:  # noqa: N802
        path = self.path.split("?", 1)[0]
        try:
            body = _read_json_body(self)
        except Exception as exc:
            self._send_json(400, {"error": f"Invalid JSON: {exc}"})
            return

        try:
            if path == "/api/run/phase1":
                from experiments.phase1_born_betting import run_phase1a_arm

                arm = str(body.get("arm", "zurek_envariance"))
                use_symmetry = bool(body.get("use_symmetry", True))
                use_diachronic = bool(body.get("use_diachronic", True))
                seed = int(body.get("seed", 42))
                n_gens = int(body.get("n_gens", 120))
                if arm == "all":
                    arms = [
                        ("naive_branch_counting", True, True),
                        ("zurek_envariance", True, True),
                        ("deutsch_wallace", True, True),
                        ("deutsch_wallace_no_diachronic", True, False),
                        ("copenhagen_baseline", True, True),
                    ]
                    out = {}
                    for idx, (label, sym, dia) in enumerate(arms):
                        arm_name = "deutsch_wallace" if label.startswith("deutsch_wallace") else label
                        out[label] = run_phase1a_arm(
                            arm_name,  # type: ignore[arg-type]
                            use_symmetry=sym,
                            use_diachronic=dia,
                            seed=seed + idx,
                            n_gens=n_gens,
                        )
                    self._send_json(200, {"arms": out})
                else:
                    res = run_phase1a_arm(
                        arm,  # type: ignore[arg-type]
                        use_symmetry=use_symmetry,
                        use_diachronic=use_diachronic,
                        seed=seed,
                        n_gens=n_gens,
                    )
                    self._send_json(200, res)
                return

            if path == "/api/run/phase2":
                from experiments.phase2_pointer_darwinism import run_phase2_experiment

                n_true = body.get("n_true", [1.0, 1.0, 1.0])
                g = float(body.get("g", math.pi / 4.0))
                k_env = int(body.get("k_env", 6))
                n_states = int(body.get("n_states", 128))
                n_steps = int(body.get("n_steps", 200))
                seed = int(body.get("seed", 42))
                res = run_phase2_experiment(
                    n_true=n_true,
                    g=g,
                    k_env=k_env,
                    n_states=n_states,
                    n_steps=n_steps,
                    seed=seed,
                )
                self._send_json(200, res)
                return

            if path == "/api/run/phase3":
                from experiments.phase3_wigners_friend import (
                    run_phase3a_single_lab,
                    run_phase3b_frauchiger_renner,
                )
                from explain.epistemic_logic import verify_frauchiger_renner_kripke

                gamma = float(body.get("gamma", 0.0))
                grw_scale_n = int(body.get("grw_scale_N", body.get("lab_scale_N", 1)))
                p3a = run_phase3a_single_lab(gammas=[gamma], n_scales=[grw_scale_n])
                p3b = run_phase3b_frauchiger_renner(grw_scale_N=grw_scale_n)
                kripke = verify_frauchiger_renner_kripke(p3b)
                self._send_json(
                    200,
                    {
                        "phase3a": p3a,
                        "phase3b": p3b,
                        "kripke_verification": kripke,
                    },
                )
                return

            if path == "/api/run/phase4":
                from experiments.phase4_double_slit_eraser import run_phase4_custom

                detector_overlap = float(body.get("detector_overlap", 1.0))
                grw_scale_n = int(body.get("grw_scale_N", 1))
                eraser_mode = str(body.get("eraser_mode", "off"))
                res = run_phase4_custom(
                    detector_overlap=detector_overlap,
                    grw_scale_N=grw_scale_n,
                    eraser_mode=eraser_mode,
                )
                self._send_json(200, res)
                return

            if path == "/api/run/phase5":
                from experiments.phase5_bell_chsh import run_phase5_custom

                grw_scale_n = int(body.get("grw_scale_N", 1))
                seed = int(body.get("seed", 42))
                res = run_phase5_custom(grw_scale_N=grw_scale_n, seed=seed)
                self._send_json(200, res)
                return

            if path == "/api/run/phase6":
                from experiments.phase6_everett_stress_test import run_phase6_custom

                max_res = int(body.get("max_resolution", 64))
                seed = int(body.get("seed", 42))
                res = run_phase6_custom(max_resolution=max_res, seed=seed)
                self._send_json(200, res)
                return

            if path == "/api/run/phase7":
                from experiments.phase7_bayesian_occam import run_phase7_custom

                weights = body.get("weights")
                res = run_phase7_custom(weights=weights)
                self._send_json(200, res)
                return

            if path == "/api/run/phase8":
                from experiments.phase8_leggett_garg_grw_bounds import run_phase8_custom

                lam = float(body.get("lam", 0.05))
                seed = int(body.get("seed", 42))
                res = run_phase8_custom(lam=lam, seed=seed)
                self._send_json(200, res)
                return

            self._send_json(404, {"error": f"Unknown API endpoint: {path}"})
        except Exception as exc:
            self._send_json(500, {"error": str(exc)})


def _http_json(url: str, payload: dict[str, Any] | None = None) -> tuple[int, Any]:
    if payload is None:
        req = urllib.request.Request(url, method="GET")
    else:
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=data,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
    with urllib.request.urlopen(req, timeout=60) as resp:
        status = resp.getcode()
        body = json.loads(resp.read().decode("utf-8"))
        return status, body


def run_smoke_test() -> int:
    """Bind port 0 in a thread, hit health/phase4/phase5, verify 200+JSON, shut down cleanly."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), LabRequestHandler)
    server.quiet = True  # type: ignore[attr-defined]
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    base = f"http://127.0.0.1:{port}"
    try:
        st_h, body_h = _http_json(f"{base}/api/health")
        assert st_h == 200 and body_h.get("status") == "ok" and body_h.get("live_backend") is True, body_h

        st_4, body_4 = _http_json(
            f"{base}/api/run/phase4",
            {"detector_overlap": 1.0, "grw_scale_N": 1, "eraser_mode": "off"},
        )
        assert st_4 == 200 and isinstance(body_4, dict), body_4

        st_5, body_5 = _http_json(
            f"{base}/api/run/phase5",
            {"grw_scale_N": 1, "seed": 42},
        )
        assert st_5 == 200 and isinstance(body_5, dict), body_5

        print(f"[smoke-test] PASSED on port {port}: /api/health, /api/run/phase4, /api/run/phase5 -> 200 OK")
        return 0
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=5)


def main() -> None:
    parser = argparse.ArgumentParser(description="Quantum Agent Interpretations Lab HTTP Server")
    parser.add_argument("--host", default="127.0.0.1", help="Bind host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=8765, help="Bind port (default: 8765)")
    parser.add_argument("--smoke-test", action="store_true", help="Run self-contained HTTP smoke test and exit")
    args = parser.parse_args()

    if args.smoke_test:
        raise SystemExit(run_smoke_test())

    server = ThreadingHTTPServer((args.host, args.port), LabRequestHandler)
    print(f"Quantum Lab Server listening at http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down...")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
