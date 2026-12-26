#!/usr/bin/env python3
"""Open the dashboard in your own browser with sample data. No Claude, no Garmin.

  python3 tools/preview.py [--port 8000]
"""
import argparse
import datetime as dt
import functools
import http.server
import json
from pathlib import Path

from make_sample import build

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8000)
    a = ap.parse_args()
    out = ROOT / "sample"
    out.mkdir(exist_ok=True)
    for name, data in build(dt.date.today()).items():
        (out / f"{name}.json").write_text(json.dumps(data, indent=1) + "\n")
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    with http.server.ThreadingHTTPServer(("127.0.0.1", a.port), handler) as srv:
        print(f"Preview: http://127.0.0.1:{a.port}/preview/   (Ctrl+C to stop)")
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
