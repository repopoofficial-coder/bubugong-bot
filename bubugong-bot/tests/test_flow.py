"""시나리오 테스트: 가짜 텔레그램으로 하루 흐름을 시간 순서대로 돌려 본다."""
import shutil
from datetime import datetime
from pathlib import Path

import pytest

import bot.run as R

KST = R.KST
DAY = "2026-12-09"


class FakeTG:
    chat_id = "111"

    def __init__(self):
        self.sent, self.albums, self.removed, self.queue, self.next_id, self.uid = [], [], [], [], 100, 1000

    def send_message(self, text, buttons=None):
        self.next_id += 1
        self.sent.append((self.next_id, text, buttons))
        return self.next_id

    def send_album(self, paths):
        self.albums.append(paths)
        return [1]

    def send_video(self, path, caption=""):
        self.videos = getattr(self, "videos", []) + [path]
        return 1

    def send_document(self, path, caption=""):
        self.videos = getattr(self, "videos", []) + [path]
        return 1

    def remove_buttons(self, mid):
        self.removed.append(mid)

    def answer_callback(self, cid, text=""):
        pass

    def get_updates(self, offset):
        out = [u for u in self.queue if u["update_id"] >= offset]
        self.queue = []
        return out

    # helpers
    def press(self, action, day=DAY, chat="111"):
        self.uid += 1; uid = self.uid
        self.queue.append({"update_id": uid, "callback_query": {"id": "c", "data": f"{action}:{day}",
                                                                "message": {"chat": {"id": int(chat)}}}})

    def say(self, text, chat="111"):
        self.uid += 1; uid = self.uid
        self.queue.append({"update_id": uid, "message": {"chat": {"id": int(chat)}, "text": text}})

    def last(self):
        return self.sent[-1][1]


@pytest.fixture(autouse=True)
def sandbox(tmp_path, monkeypatch):
    monkeypatch.setattr(R, "POSTS", tmp_path / "posts")
    monkeypatch.setattr(R, "STATE_FILE", tmp_path / "state" / "state.json")
    monkeypatch.setenv("DRY_RUN", "1")
    from bot import instagram as IG
    monkeypatch.setattr(IG, "_ME", {})  # me() 캐시가 테스트끼리 섞이지 않게
    monkeypatch.setattr(IG, "time", __import__("types").SimpleNamespace(sleep=lambda s: None, time=__import__("time").time))
    def media(limit=20):  # 게시된 글마다 '새 댓글 있음'으로 보이게(댓글 목록은 각 테스트가 따로 흉내 냄)
        st = R.load_state() if R.STATE_FILE.exists() else {"days": {}}
        return [{"id": m, "comments_count": 99, "caption": ""} for r in st["days"].values() for m in (r.get("media_ids") or [])]
    monkeypatch.setattr(IG, "recent_media", media)
    d = tmp_path / "posts" / DAY
    d.mkdir(parents=True)
    for i in (1, 2):
        (d / f"0{i}.png").write_bytes(b"img%d" % i)
    (d / "caption.txt").write_text("원래 캡션", encoding="utf-8")
    yield tmp_path


def at(hm):
    h, m = map(int, hm.split(":"))
    return datetime(2026, 12, 9, h, m, tzinfo=KST)


def status():
    return R.load_state()["days"][DAY]["status"]


def test_no_report_before_0630():
    tg = FakeTG()
    R.tick(tg, at("06:20"))
    assert tg.albums == [] and status() == "new"


def test_silence_publishes_at_11():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    assert len(tg.albums) == 1 and status() == "reported"
    assert "11시까지 답이 없으면" in tg.last()
    R.tick(tg, at("10:50"))
    assert status() == "reported"
    R.tick(tg, at("11:00"))
    assert status() == "published" and "자동 업로드" in tg.last()
    n = len(tg.sent)
    R.tick(tg, at("10:10"))
    assert len(tg.sent) == n  # 한 번만 올림


def test_approve_publishes_now():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("ok")
    R.tick(tg, at("08:20"))
    assert status() == "published" and "승인 즉시" in tg.last()


def test_skip():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("skip")
    R.tick(tg, at("08:20"))
    R.tick(tg, at("11:30"))
    assert status() == "skipped"


def test_caption_edit_goes_to_evening():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("edit")
    R.tick(tg, at("08:10"))
    assert status() == "editing"
    R.tick(tg, at("11:30"))
    assert status() == "editing"  # 수정 중엔 10시 자동 업로드 안 함
    tg.say("캡션:\n새 캡션입니다")
    R.tick(tg, at("10:40"))
    assert status() == "revised" and len(tg.albums) == 2 and "새 캡션입니다" in tg.last()
    tg.press("ok")
    R.tick(tg, at("11:00"))
    assert status() == "evening"
    R.tick(tg, at("18:50"))
    assert status() == "evening"
    R.tick(tg, at("19:00"))
    assert status() == "published" and "저녁" in tg.last()


def test_image_edit_waits_for_new_files(sandbox):
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("edit")
    tg.say("이미지: 2장 제목 오타")
    R.tick(tg, at("08:10"))
    assert status() == "waiting_images"
    R.tick(tg, at("09:00"))
    assert len(tg.albums) == 1  # 파일이 안 바뀌면 재전송 없음
    (sandbox / "posts" / DAY / "02.png").write_bytes(b"fixed")
    R.tick(tg, at("12:00"))
    assert status() == "revised" and len(tg.albums) == 2


def test_unconfirmed_edit_postponed_at_21():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("edit")
    R.tick(tg, at("08:10"))
    R.tick(tg, at("21:00"))
    assert status() == "postponed"


def test_approve_revision_after_19_publishes_immediately():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("edit")
    tg.say("캡션:\n늦은 수정")
    R.tick(tg, at("18:00"))
    tg.press("ok")
    R.tick(tg, at("19:30"))
    assert status() == "published"


def test_other_chat_ignored():
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    tg.press("ok", chat="999")
    tg.say("캡션:\n해킹", chat="999")
    R.tick(tg, at("08:10"))
    assert status() == "reported"


def test_missing_post_notifies_once(sandbox):
    shutil.rmtree(sandbox / "posts" / DAY)
    tg = FakeTG()
    R.tick(tg, at("07:30"))
    R.tick(tg, at("07:40"))
    assert sum("준비되지 않았어요" in t for _, t, _ in tg.sent) == 1
    assert status() == "new"


def test_preview_resends_as_revised(monkeypatch):
    tg = FakeTG()
    monkeypatch.setattr("bot.telegram.from_env", lambda: tg)
    R.main(["preview", "--now", "2026-12-09T10:58"])
    st = R.load_state()
    assert st["days"][DAY]["status"] == "revised"
    assert tg.albums and any("수정본" in t for _, t, _ in tg.sent)
