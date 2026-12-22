import json
import urllib.request
import urllib.error

BASE = "http://127.0.0.1:5000"


def req(path, method="GET", body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json"} if body is not None else {}
    r = urllib.request.Request(f"{BASE}{path}", data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(r, timeout=15) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")
        try:
            return e.code, json.loads(raw)
        except Exception:
            return e.code, raw[:140]


tests = [
    ("1. Non-dict JSON list payload (expect 400, currently 500)", "/api/predict", "POST", [1, 2, 3]),
    ("2. Invalid history limit=abc (expect 200/400, currently 500)", "/api/history?limit=abc", "GET", None),
    ("3. Negative history limit=-5 (expect clamped, not all rows)", "/api/history?limit=-5", "GET", None),
    ("4. Missing field rainfall (expect 400)", "/api/predict", "POST", {"N": 90, "P": 42, "K": 43, "temperature": 23, "humidity": 82, "ph": 6.5}),
    ("5. Out-of-bounds pH=18 (expect 400)", "/api/predict", "POST", {"N": 90, "P": 42, "K": 43, "temperature": 23, "humidity": 82, "ph": 18, "rainfall": 220}),
    ("6. Extreme Acidic Desert OOD (check overconfidence)", "/api/predict", "POST", {"N": 0, "P": 0, "K": 0, "temperature": 50, "humidity": 5, "ph": 1.5, "rainfall": 0, "language": "te"}),
    ("7. Rice/Jute Ambiguous Boundary", "/api/predict", "POST", {"N": 80, "P": 47, "K": 40, "temperature": 24.5, "humidity": 81, "ph": 6.5, "rainfall": 195, "language": "hi"}),
    ("8. Unsupported language code 'fr' (expect fallback 'en')", "/api/translations/fr", "GET", None),
]

for title, path, method, payload in tests:
    status, res = req(path, method, payload)
    summary = (
        f"crop={res.get('recommended_crop')} ({res.get('confidence')}%) ood={res.get('ood_warning', 'MISSING')}"
        if isinstance(res, dict) and "recommended_crop" in res
        else str(res)[:110]
    )
    print(f"[{status}] {title}\n      -> {summary}\n")