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
    R.tick(tg, at("11:00"))
    assert status() == "failed" and "업로드 실패" in tg.last()
    tg.say("/retry")
    R.tick(tg, at("11:30"))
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


def _setup_post(extra):
    d = R.POSTS / DAY
    for name, text in extra.items():
        (d / name).write_text(text, encoding="utf-8") if isinstance(text, str) else (d / name).write_bytes(text)


def test_publish_with_reel_and_report(monkeypatch):
    monkeypatch.setenv("REEL_MODE", "auto")
    monkeypatch.setenv("DRY_RUN", "0")
    _setup_post({"reel.mp4": b"vid", "report.txt": "https://x.github.io/r/a.html", "comment.txt": "#부부공"})

    def pub(imgs, cap, day, comment=None):
        IG.LAST_MEDIA_ID = "CAR1"
        assert comment == "#부부공"
        return "https://www.instagram.com/p/car/"

    def reel(path, cap, day, comment=None):
        IG.LAST_MEDIA_ID = "REEL1"
        return "https://www.instagram.com/reel/r/"
    monkeypatch.setattr(IG, "publish", pub)
    monkeypatch.setattr(IG, "publish_reel", reel)
    monkeypatch.setattr(IG, "list_comments", lambda mid: [])
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    assert tg.videos and "분석표" in tg.sent[-1][1] and "릴스" in tg.sent[-1][1]
    R.tick(tg, at("11:00"))
    rec = R.load_state()["days"][DAY]
    assert rec["status"] == "published" and rec["media_ids"] == ["CAR1", "REEL1"]
    assert rec["report_url"].endswith("a.html") and any("릴스 업로드 완료" in t for _, t, _ in tg.sent)


def test_reel_failure_keeps_carousel(monkeypatch):
    monkeypatch.setenv("REEL_MODE", "auto")
    monkeypatch.setenv("DRY_RUN", "0")
    _setup_post({"reel.mp4": b"vid"})
    monkeypatch.setattr(IG, "publish", lambda *a, **k: "https://www.instagram.com/p/car/")
    def boom(*a, **k):
        raise RuntimeError("video too long")
    monkeypatch.setattr(IG, "publish_reel", boom)
    tg = FakeTG()
    R.tick(tg, at("07:30")); R.tick(tg, at("11:00"))
    assert status() == "published" and any("릴스 업로드 실패" in t for _, t, _ in tg.sent)


def test_any_comment_sends_dm_once_per_person(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    st = {"offset": 0, "days": {DAY: {"status": "published", "media_ids": ["M1"], "report_url": "https://r/a.html",
                                       "published_at": "2026-12-09T10:00"}}}
    R.save_state(st)
    monkeypatch.setattr(IG, "me", lambda: {"user_id": "1", "username": "bubugong_official"})
    comments = [{"id": "c1", "text": "분석표 부탁해요!", "username": "a"}, {"id": "c2", "text": "좋은 정보 감사", "username": "b"},
                {"id": "c3", "text": "또 남겨요", "username": "a"}, {"id": "c4", "text": "#부부공", "username": "bubugong_official"}]
    dms, replies = [], []
    monkeypatch.setattr(IG, "list_comments", lambda mid: comments)
    monkeypatch.setattr(IG, "private_reply", lambda cid, text: dms.append((cid, text)))
    monkeypatch.setattr(IG, "reply_comment", lambda cid, text: replies.append(cid))
    tg = FakeTG()
    R.tick(tg, at("11:00"))
    assert [d[0] for d in dms] == ["c1", "c2"] and "https://r/a.html" in dms[0][1]  # 아무 댓글이나, 사람당 한 번, 우리 계정 제외
    assert replies == ["c1", "c2"] and "DM 2건" in tg.last()
    R.tick(tg, at("12:00"))
    assert len(dms) == 2  # 같은 댓글에 두 번 보내지 않음


def test_comment_dm_uses_post_dm_txt(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    R.save_state({"offset": 0, "days": {DAY: {"status": "published", "media_ids": ["M1"], "report_url": "https://r/a.html",
                                               "published_at": "2026-12-09T10:00"}}})
    (R.post_dir(DAY) / "dm.txt").write_text("■ 한 줄 결론\n세부 내용\nhttps://r/a.html\n", encoding="utf-8")
    dms = []
    monkeypatch.setattr(IG, "list_comments", lambda mid: [{"id": "d1", "text": "분석표"}])
    monkeypatch.setattr(IG, "private_reply", lambda cid, text: dms.append(text))
    monkeypatch.setattr(IG, "reply_comment", lambda cid, text: None)
    R.tick(FakeTG(), at("11:00"))
    assert dms and dms[0].startswith("■ 한 줄 결론") and "https://r/a.html" in dms[0]


def test_comment_dm_error_reported_once_per_day(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    R.save_state({"offset": 0, "days": {DAY: {"status": "published", "media_ids": ["M1"], "report_url": "u",
                                               "published_at": "2026-12-09T10:00"}}})
    n = {"c": 0}
    def lc(mid):
        n["c"] += 1
        return [{"id": f"x{n['c']}", "text": "분석표"}]
    def fail(cid, text):
        raise RuntimeError("(#10) Application does not have permission")
    monkeypatch.setattr(IG, "list_comments", lc)
    monkeypatch.setattr(IG, "private_reply", fail)
    tg = FakeTG()
    R.tick(tg, at("11:00")); R.tick(tg, at("12:00"))
    errs = [t for _, t, _ in tg.sent if "자동 DM 오류" in t]
    assert len(errs) == 1 and "permission" in errs[0]


def test_dry_run_skips_comments(monkeypatch):
    R.save_state({"offset": 0, "days": {DAY: {"status": "published", "media_ids": ["M1"], "report_url": "u",
                                               "published_at": "2026-12-09T10:00"}}})
    monkeypatch.setattr(IG, "list_comments", lambda mid: (_ for _ in ()).throw(AssertionError("called")))
    R.tick(FakeTG(), at("11:00"))


def test_reco_links_once_a_day(monkeypatch):
    monkeypatch.setenv("IG_TOKEN", "x")
    posts = [{"permalink": f"https://www.instagram.com/p/{i}/", "caption": f"부산 아파트 {i}", "timestamp": "2026-12-08T23:00:00+0000",
              "comments_count": i} for i in range(15)]
    posts.append({"permalink": "https://www.instagram.com/p/old/", "caption": "old", "timestamp": "2026-12-01T00:00:00+0000", "comments_count": 0})
    monkeypatch.setattr(IG, "hashtag_recent", lambda tag: posts)
    tg = FakeTG()
    R.tick(tg, at("06:40"))
    reco = [t for _, t, _ in tg.sent if "좋아요·댓글 추천" in t]
    assert len(reco) == 1 and "/p/0/" in reco[0] and "/p/old/" not in reco[0] and reco[0].count("instagram.com/p/") == 10
    R.tick(tg, at("07:40"))
    assert len([t for _, t, _ in tg.sent if "좋아요·댓글 추천" in t]) == 1


def test_reco_fallback_to_hashtag_pages(monkeypatch):
    monkeypatch.setenv("IG_TOKEN", "x")
    def boom(tag):
        raise RuntimeError("Instagram 오류: Unsupported request (code 100)")
    monkeypatch.setattr(IG, "hashtag_recent", boom)
    tg = FakeTG()
    R.tick(tg, at("06:40"))
    reco = [t for _, t, _ in tg.sent if "좋아요·댓글 추천" in t][0]
    assert "explore/tags/부산아파트" in reco and "code 100" in reco


def test_rate_limit_waits_and_retries(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    n = {"c": 0}
    def flaky(imgs, cap, day, comment=None):
        n["c"] += 1
        if n["c"] == 1:
            raise RuntimeError("Instagram 오류: Application request limit reached (code 4)")
        return "https://www.instagram.com/p/ok/"
    monkeypatch.setattr(IG, "publish", flaky)
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    R.tick(tg, at("11:00"))
    assert status() == "retry_wait" and "30분 뒤" in tg.last()
    R.tick(tg, at("11:10"))
    assert n["c"] == 1  # 30분 전에는 다시 시도하지 않음
    R.tick(tg, at("11:40"))
    assert status() == "published" and n["c"] == 2


def test_retry_skips_when_already_posted(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    calls = []
    monkeypatch.setattr(IG, "publish", lambda *a, **k: calls.append(1) or "x")
    monkeypatch.setattr(IG, "recent_media", lambda limit=20: [{"id": "OLD", "caption": "원래 캡션\n#태그", "permalink": "https://p/old"}])
    R.save_state({"offset": 0, "days": {DAY: {"status": "retry_wait", "error": "limit (code 4)", "retries": 1,
                                               "retry_at": "2026-12-09T11:00", "buttons_msg": 1}}})
    R.tick(FakeTG(), at("11:30"))
    assert status() == "published" and not calls


def test_comment_on_pinned_post_gets_report_list(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    R.save_state({"offset": 0, "days": {DAY: {"status": "published", "media_ids": ["M1"], "report_url": "https://r/a.html",
                                               "published_at": "2026-12-09T10:00"}}})
    monkeypatch.setattr(IG, "recent_media", lambda limit=20: [{"id": "PIN", "comments_count": 1}, {"id": "M1", "comments_count": 0}])
    monkeypatch.setattr(IG, "list_comments", lambda mid: [{"id": "p1", "text": "분석표 주세요", "timestamp": "2026-12-09T01:00:00+0000"}])
    dms = []
    monkeypatch.setattr(IG, "private_reply", lambda cid, text: dms.append((cid, text)))
    monkeypatch.setattr(IG, "reply_comment", lambda cid, text: None)
    R.tick(FakeTG(), at("11:00"))
    assert dms and dms[0][0] == "p1" and "https://r/a.html" in dms[0][1]


def test_manual_reel_mode_sends_video_and_skips_publish(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    (R.post_dir(DAY) / "reel.mp4").write_bytes(b"x")
    reels = []
    monkeypatch.setattr(IG, "publish", lambda *a, **k: "https://p/1")
    monkeypatch.setattr(IG, "publish_reel", lambda *a, **k: reels.append(1) or "r")
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    assert tg.videos and any("릴스" in str(x) for x in tg.sent)
    R.tick(tg, at("11:00"))
    assert status() == "published" and not reels and "직접 올려" in tg.last()


def test_stories_published_after_carousel(monkeypatch):
    monkeypatch.setenv("DRY_RUN", "0")
    (R.post_dir(DAY) / "story_01.png").write_bytes(b"x")
    (R.post_dir(DAY) / "story_02.png").write_bytes(b"x")
    got = []
    monkeypatch.setattr(IG, "publish", lambda *a, **k: "https://p/1")
    monkeypatch.setattr(IG, "publish_story", lambda imgs, day: got.append(len(imgs)) or ["s1", "s2"])
    tg = FakeTG()
    R.tick(tg, at("07:30")); R.tick(tg, at("11:00"))
    assert status() == "published" and got == [2] and "스토리 2장" in tg.last()
    assert all(not p.name.startswith("story_") for p in R.images_of(DAY))  # 스토리 이미지가 카드뉴스에 섞이지 않는다
