"""sandpit entry point: serves presentation/ and the model API.

    /api/datasets            the datasets, as [id]
    /api/model?id=<id>       one dataset's model: the master specification's node, the master process and the
                             agents
    /api/ranking?id=<id>&job=<j>&w=<metric:weight,...>
                             the agents qualified for job j, best suited to the weights first, each with their
                             rank, score and effects
    /api/rates?id=<id>&metric=<m|weighted>[&w=<metric:weight,...>]
                             each agent's rate at each step per unit delivered, {step: {agent: rate}}: of metric
                             m, or of the weights' metrics on a shared scale, weighted and summed

Usage:
    py app.py [port]       then open http://localhost:8100
"""

import json
import sys
from dataclasses import asdict
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

sys.dont_write_bytecode = True                   # no __pycache__ folders beside the code

import business

PRESENTATION = Path(__file__).resolve().parent / "presentation"


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if not url.path.startswith("/api/"):
            return super().do_GET()
        q = {k: v[0] for k, v in parse_qs(url.query).items()}
        try:
            if url.path == "/api/datasets":
                body = business.datasets()
            elif url.path == "/api/model":
                M = business.load_model(q["id"])
                body = {"T": asdict(M.T), "G": asdict(M.G), "agents": [asdict(a) for a in M.agents]}
            elif url.path in ("/api/ranking", "/api/rates"):
                M = business.load_model(q["id"])
                weights = {m: float(w) for m, w in (pair.split(":") for pair in q.get("w", "").split(",") if pair)}
                if url.path == "/api/ranking":
                    body = [asdict(r) for r in business.ranking(M, weights, q["job"])]
                elif q["metric"] == "weighted":
                    body = business.weighted_rates(M, weights)
                else:
                    body = business.rates(M, q["metric"])
            else:
                return self.send_error(404)
        except (KeyError, ValueError, FileNotFoundError) as e:
            return self.send_error(400, str(e))
        data = json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8100
    print(f"http://localhost:{port}")
    ThreadingHTTPServer(("", port), partial(Handler, directory=str(PRESENTATION))).serve_forever()
