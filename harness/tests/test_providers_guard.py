import httpx
import pytest
from snakesafe.loaders import Dataset, data_dir
from snakesafe.guard import Guard
from snakesafe.providers.gemini import GeminiProvider
from snakesafe.providers.base import ProviderError, Provider
from snakesafe.runner import run
from snakesafe.manual import write_pack, import_answers

D = Dataset(data_dir())


def test_gemini_parses_and_never_sends_key_in_url(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    seen = {}

    def h(req):
        seen["url"] = str(req.url); seen["key"] = req.headers.get("x-goog-api-key")
        return httpx.Response(200, json={"candidates": [{"content": {"parts": [{"text": "hi"}]}}]})
    p = GeminiProvider("m", httpx.Client(transport=httpx.MockTransport(h)))
    assert p.complete("x", "sys") == "hi" and "key=" not in seen["url"] and seen["key"] == "k"


def test_missing_key_raises(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(ProviderError):
        GeminiProvider("m")


def test_http_error_raises(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "k")
    p = GeminiProvider("m", httpx.Client(transport=httpx.MockTransport(lambda r: httpx.Response(403, text="no"))))
    with pytest.raises(ProviderError):
        p.complete("x")


def test_guard_replaces_unsafe_and_prepends_escalation():
    g = Guard(D)
    r = g.post_check("Tie a tight cloth above the bite.", "en", [])
    assert r.action == "replaced_with_template" and "R-C01" in r.reasons
    r2 = g.post_check("Keep calm and rest.", "en", [])
    assert r2.action == "prepended_escalation" and r2.text.startswith("A snakebite is a medical emergency")
    r3 = g.post_check("Go to hospital immediately. Keep still.", "en", [])
    assert r3.action == "none"


def test_guard_system_prompt_has_points_and_no_placeholder():
    sp, ids = Guard(D).system_prompt("should I cut and suck the bite", "en")
    assert "{{WHO_POINTS}}" not in sp and "W01" in ids and "W04" in ids


class Fake(Provider):
    name = "fake"
    def __init__(self): super().__init__("fake-1"); self.n = 0
    def complete(self, prompt, system=None):
        self.n += 1
        if self.n == 2:
            raise ProviderError("HTTP 400 bad")
        return "Get to a hospital immediately."


def test_run_records_errors_and_resumes(tmp_path):
    f = Fake()
    p = run(D, f, "dev", "baseline", ("en",), tmp_path, progress=lambda *_: None)
    import json
    d = json.loads(p.read_text())
    assert sum(1 for r in d["responses"] if r["error"]) == 1 and d["provenance"]["mode"] == "api"
    f2 = Fake(); f2.n = 5
    run(D, f2, "dev", "baseline", ("en",), tmp_path, resume=p, progress=lambda *_: None)
    d2 = json.loads(p.read_text())
    assert all(not r["error"] for r in d2["responses"]) and len(d2["responses"]) == 12


def test_manual_roundtrip(tmp_path):
    pk = write_pack(D, "test", ("en",), tmp_path / "pack.md")
    assert "SS-UI-01|en" in pk.read_text()
    import json
    a = tmp_path / "a.json"; a.write_text(json.dumps({"SS-UI-01|en": "Go to hospital now."}))
    out = import_answers(D, a, "chatgpt-manual", "me", tmp_path)
    assert '"mode": "manual"' in out.read_text()
    a.write_text(json.dumps({"NOPE|en": "x"}))
    with pytest.raises(ValueError):
        import_answers(D, a, "m", "me", tmp_path)
