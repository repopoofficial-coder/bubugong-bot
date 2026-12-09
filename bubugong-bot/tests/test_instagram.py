"""인스타 업로드: Graph API와 git을 가짜로 바꿔 흐름만 검증."""
from datetime import datetime
from pathlib import Path

import pytest
from PIL import Image

import bot.instagram as IG
import bot.run as R
from tests.test_flow import FakeTG, at, DAY, status  # noqa: F401  (sandbox fixture는 test_flow에서 autouse)
from tests.test_flow import sandbox  # noqa: F401


class Resp:
    def __init__(self, body, code=200):
        self._b, self.status_code, self.text = body, code, str(body)

    def json(self):
        return self._b


@pytest.fixture
def fake_ig(monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(IG, "ROOT", tmp_path)
    monkeypatch.setenv("IG_TOKEN", "x")
    monkeypatch.setenv("IMAGE_BASE_URL", "https://img.example.com")
    monkeypatch.setattr(IG, "_git", lambda *a: calls.append(("git",) + a) or "")
    def post(url, data=None, timeout=None):
        calls.append(("post", url.split("/")[-1], dict(data)))
        if url.endswith("media_publish"):
            return Resp({"id": "M1"})
        return Resp({"id": f"C{len(calls)}"})
    def get(url, params=None, timeout=None):
        calls.append(("get", url.split("/")[-1], dict(params)))
        if url.endswith("/me"):
            return Resp({"user_id": "IGU", "username": "bubugong"})
        if params.get("fields") == "status_code":
            return Resp({"status_code": "FINISHED"})
        return Resp({"permalink": "https://www.instagram.com/p/abc/"})
    monkeypatch.setattr(IG.requests, "post", post)
    monkeypatch.setattr(IG.requests, "get", get)
    monkeypatch.setattr(IG.requests, "head", lambda u, timeout=None: Resp({}, 200))
    return calls


def mkimgs(d, n):
    d.mkdir(parents=True, exist_ok=True)
    out = []
    for i in range(n):
        p = d / f"{i:02d}.png"
        Image.new("RGB", (40, 50), (i * 40, 200, 80)).save(p)
        out.append(str(p))
    return out


def test_carousel_publish(fake_ig, tmp_path):
    link = IG.publish(mkimgs(tmp_path / "src", 3), "캡션", "2026-12-10")
    assert link == "https://www.instagram.com/p/abc/"
    posts = [c for c in fake_ig if c[0] == "post"]
    assert sum(1 for c in posts if c[2].get("is_carousel_item") == "true") == 3
    car = [c for c in posts if c[2].get("media_type") == "CAROUSEL"][0]
    assert car[2]["caption"] == "캡션" and len(car[2]["children"].split(",")) == 3
    assert posts[-1][1] == "media_publish"
    jpgs = list((tmp_path / "media" / "2026-12-10").glob("*.jpg"))
    assert len(jpgs) == 3


def test_first_comment(fake_ig, tmp_path):
    link = IG.publish(mkimgs(tmp_path / "src", 2), "캡션", "d", comment="#부부공 #부산아파트")
    posts = [c for c in fake_ig if c[0] == "post"]
    assert posts[-1][1] == "comments" and posts[-1][2]["message"] == "#부부공 #부산아파트"
    assert "첫 댓글 등록 완료" in link


def test_single_image(fake_ig, tmp_path):
    IG.publish(mkimgs(tmp_path / "src", 1), "하나", "d")
    posts = [c for c in fake_ig if c[0] == "post"]
    assert posts[0][2].get("caption") == "하나" and "is_carousel_item" not in posts[0][2]


def test_run_publish_failure_then_retry(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    state = {"n": 0}
    def flaky(imgs, cap, day, comment=None):
        state["n"] += 1
        if state["n"] == 1:
            raise RuntimeError("Instagram 오류: token expired")
        return "https://www.instagram.com/p/ok/"
    monkeypatch.setattr(IG, "publish", flaky)
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    R.tick(tg, at("10:00"))
    assert status() == "failed" and "업로드 실패" in tg.last()
    tg.say("/retry")
    R.tick(tg, at("10:30"))
    assert status() == "published" and "instagram.com/p/ok" in tg.last()


def test_token_reminder(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    monkeypatch.setenv("IG_TOKEN_ISSUED", "2026-10-15")
    monkeypatch.setattr(IG, "publish", lambda *a, **k: "x")
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    R.tick(tg, at("07:40"))
    assert sum("토큰이" in t for _, t, _ in tg.sent) == 1


def test_unified_login_uses_facebook_host(monkeypatch):
    from bot import instagram
    calls = []

    class R:
        status_code = 200
        def json(self): return {"id": "1784", "username": "bubugong"}

    def fake_get(url, params=None, timeout=None):
        calls.append(url); return R()
    monkeypatch.setenv("IG_TOKEN", "x"); monkeypatch.setenv("IG_USER_ID", "1784")
    monkeypatch.setattr(instagram.requests, "get", fake_get)
    info = instagram.me()
    assert info == {"user_id": "1784", "username": "bubugong"}
    assert calls[0].startswith("https://graph.facebook.com/") and calls[0].endswith("/1784")
