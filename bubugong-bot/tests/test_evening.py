"""저녁 슬롯(posts/YYYY-MM-DD-pm/) 시나리오 테스트."""
import json

import pytest

import bot.run as R
from tests.test_flow import FakeTG, at, DAY, status  # noqa: F401
from tests.test_flow import sandbox  # noqa: F401  (autouse)

PM = DAY + "-pm"


@pytest.fixture
def pm_dir(sandbox):
    d = sandbox / "posts" / PM
    d.mkdir(parents=True)
    for i in (1, 2, 3):
        (d / f"0{i}.png").write_bytes(b"pm%d" % i)
    (d / "caption.txt").write_text("저녁 캡션", encoding="utf-8")
    (d / "report.txt").write_text("https://example.com/r/pm.html", encoding="utf-8")
    (d / "reel.mp4").write_bytes(b"mp4")
    return d


def pm_status():
    return R.load_state()["days"][PM]["status"]


def pm_msgs(tg):
    return [t for _, t, _ in tg.sent if "저녁 게시물" in t]


def morning_done(tg):
    """아침분은 미리 올려 두고 저녁 흐름만 본다."""
    R.tick(tg, at("07:00"))
    tg.press("ok")
    R.tick(tg, at("07:10"))
    assert status() == "published"


def test_report_at_15_and_auto_publish_at_18(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("14:50"))
    assert pm_status() == "new" and len(tg.albums) == 1
    R.tick(tg, at("15:00"))
    assert pm_status() == "reported" and len(tg.albums) == 2
    head = tg.last()
    assert head.startswith("🌆 [저녁 게시물]") and "18시까지 답이 없으면" in head
    assert "저녁 캡션" in head and "pm.html" in head
    btns = tg.sent[-1][2]
    assert [b["callback_data"] for b in btns] == [f"ok:{PM}", f"edit:{PM}", f"skip:{PM}"]
    R.tick(tg, at("17:50"))
    assert pm_status() == "reported"
    R.tick(tg, at("18:00"))
    assert pm_status() == "published"
    assert "저녁 게시물" in tg.last() and "18시까지 답이 없어 자동 업로드" in tg.last()
    n = len(tg.sent)
    R.tick(tg, at("18:10"))
    assert len(tg.sent) == n  # 한 번만


def test_approve_pm_now(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.press("ok", day=PM)
    R.tick(tg, at("15:10"))
    assert pm_status() == "published" and "승인 즉시" in tg.last()


def test_pm_edit_publishes_at_2030(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.press("edit", day=PM)
    R.tick(tg, at("15:10"))
    assert pm_status() == "editing" and "저녁 8시 30분" in tg.last()
    R.tick(tg, at("18:00"))
    assert pm_status() == "editing"  # 수정 중엔 18시 자동 업로드 안 함
    tg.say("캡션:\n저녁 새 캡션")
    R.tick(tg, at("18:10"))
    assert pm_status() == "revised" and "저녁 새 캡션" in tg.last() and tg.last().startswith("🌆")
    assert tg.sent[-1][2][0]["text"] == "✅ 저녁 8시 30분에 올리기"
    tg.press("ok", day=PM)
    R.tick(tg, at("18:20"))
    assert pm_status() == "evening" and "8시 30분" in tg.last()
    R.tick(tg, at("20:20"))
    assert pm_status() == "evening"
    R.tick(tg, at("20:30"))
    assert pm_status() == "published" and "수정본 저녁 업로드" in tg.last()


def test_pm_image_edit_waits_for_files(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.press("edit", day=PM)
    tg.say("이미지: 3장 숫자 오타")
    R.tick(tg, at("15:10"))
    assert pm_status() == "waiting_images"
    (pm_dir / "03.png").write_bytes(b"fixed")
    R.tick(tg, at("16:00"))
    assert pm_status() == "revised" and len(tg.albums) == 3


def test_pm_unconfirmed_edit_postponed_at_22(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.press("edit", day=PM)
    R.tick(tg, at("15:10"))
    R.tick(tg, at("21:50"))
    assert pm_status() == "editing"
    R.tick(tg, at("22:00"))
    assert pm_status() == "postponed" and "저녁분은 올리지 않았어요" in tg.last()


def test_pm_skip(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.press("skip", day=PM)
    R.tick(tg, at("15:10"))
    assert "저녁 게시물은 올리지 않습니다" in tg.last()
    R.tick(tg, at("18:30"))
    assert pm_status() == "skipped"
    assert status() == "published"  # 아침분은 그대로


def test_no_pm_folder_no_message_no_record():
    tg = FakeTG()
    morning_done(tg)
    n = len(tg.sent)
    for hm in ("15:00", "18:00", "20:30", "22:00", "22:50"):
        R.tick(tg, at(hm))
    assert len(tg.sent) == n
    assert PM not in R.load_state()["days"]


def test_no_morning_folder_still_warns_and_pm_works(sandbox, pm_dir):
    import shutil
    shutil.rmtree(sandbox / "posts" / DAY)
    tg = FakeTG()
    R.tick(tg, at("07:00"))
    assert sum("준비되지 않았어요" in t for _, t, _ in tg.sent) == 1
    R.tick(tg, at("15:00"))
    assert pm_status() == "reported"
    assert sum("준비되지 않았어요" in t for _, t, _ in tg.sent) == 1


def test_morning_evening_overlap(pm_dir):
    """아침분 수정 대기(19:00 업로드) 중 저녁분 보고·자동 업로드, 둘 다 정상."""
    tg = FakeTG()
    R.tick(tg, at("07:00"))
    tg.press("edit")
    tg.say("캡션:\n아침 수정 캡션")
    R.tick(tg, at("09:00"))
    assert status() == "revised"
    R.tick(tg, at("15:00"))
    assert pm_status() == "reported" and status() == "revised"
    tg.press("ok")  # 아침 수정본 확인
    R.tick(tg, at("15:10"))
    assert status() == "evening" and pm_status() == "reported"
    R.tick(tg, at("18:00"))
    assert pm_status() == "published" and status() == "evening"
    R.tick(tg, at("19:00"))
    assert status() == "published"
    st = R.load_state()["days"]
    assert st[DAY]["caption_override"] == "아침 수정 캡션" and "caption_override" not in st[PM]


def test_caption_goes_to_last_edited_slot(pm_dir):
    tg = FakeTG()
    R.tick(tg, at("07:00"))
    tg.press("edit")
    R.tick(tg, at("07:10"))
    R.tick(tg, at("15:00"))
    tg.press("edit", day=PM)
    tg.say("캡션:\n저녁용")
    R.tick(tg, at("15:10"))
    st = R.load_state()["days"]
    assert st[PM]["caption_override"] == "저녁용" and st[PM]["status"] == "revised"
    assert st[DAY]["status"] == "editing"
    tg.say("캡션:\n아침용")  # 저녁은 이미 revised 지만 마지막 수정 대상이 저녁 → 저녁 캡션 갱신
    R.tick(tg, at("15:20"))
    assert R.load_state()["days"][PM]["caption_override"] == "아침용"


def test_both_publish_same_tick(pm_dir):
    tg = FakeTG()
    R.tick(tg, at("07:00"))
    tg.press("edit")
    tg.say("캡션:\n아침 수정")
    R.tick(tg, at("07:10"))
    tg.press("ok")
    R.tick(tg, at("07:20"))
    assert status() == "evening"
    R.tick(tg, at("15:00"))
    tg.press("ok", day=PM)
    # 15:00 보고 후 cron 이 늦어 19:00 에 첫 tick: 저녁 승인 즉시 + 아침 19시 업로드
    R.tick(tg, at("19:00"))
    assert status() == "published" and pm_status() == "published"


def test_old_pm_callback_rejected(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.press("ok", day="2026-12-08-pm")
    R.tick(tg, at("15:10"))
    assert pm_status() == "reported"


def test_status_lists_both(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    tg.say("/status")
    R.tick(tg, at("15:10"))
    assert "업로드 완료" in tg.last() and "18시 자동 업로드" in tg.last()


def test_retry_failed_pm(pm_dir):
    tg = FakeTG()
    morning_done(tg)
    R.tick(tg, at("15:00"))
    st = R.load_state()
    st["days"][PM]["status"] = "failed"
    R.save_state(st)
    tg.say("/retry")
    R.tick(tg, at("15:10"))
    assert pm_status() == "published" and "재시도" in tg.last()


def test_existing_published_records_untouched(pm_dir):
    old = {"status": "published", "permalink": "x", "media_ids": ["1"], "report_url": "u",
           "published_at": "2026-12-08T11:22+09:00", "published_reason": "11시까지 답이 없어 자동 업로드"}
    R.save_state({"offset": 5, "days": {"2026-12-08": dict(old)}})
    tg = FakeTG()
    for hm in ("07:00", "11:00", "15:00", "18:00", "22:00"):
        R.tick(tg, at(hm))
    assert R.load_state()["days"]["2026-12-08"] == old


def test_preview_pm(pm_dir, monkeypatch):
    tg = FakeTG()
    monkeypatch.setattr("bot.telegram.from_env", lambda: tg)
    R.main(["preview-pm", "--now", "2026-12-09T16:00"])
    assert pm_status() == "revised" and tg.last().startswith("🌆")


def test_handle_comments_pm_uses_pm_report(pm_dir, monkeypatch):
    import bot.instagram as IG
    monkeypatch.setenv("DRY_RUN", "0")
    sent = []
    monkeypatch.setattr(IG, "list_comments", lambda mid: [{"id": "c-" + mid, "text": "분석표 주세요"}])
    monkeypatch.setattr(IG, "private_reply", lambda cid, text: sent.append((cid, text)))
    monkeypatch.setattr(IG, "reply_comment", lambda cid, text: None)
    monkeypatch.setattr(IG, "recent_media", lambda limit=20: [{"id": "A", "comments_count": 1}, {"id": "P", "comments_count": 1}])
    st = {"offset": 0, "days": {
        DAY: {"status": "published", "media_ids": ["A"], "report_url": "https://x/am.html"},
        PM: {"status": "published", "media_ids": ["P"], "report_url": "https://x/pm.html"}}}
    R.handle_comments(FakeTG(), st, at("20:00"))
    assert ("c-P", R.DM_TEXT.format(url="https://x/pm.html")) in sent
    assert ("c-A", R.DM_TEXT.format(url="https://x/am.html")) in sent


def test_real_publish_pm_sets_report_url(pm_dir, monkeypatch):
    monkeypatch.setenv("REEL_MODE", "auto")
    import bot.instagram as IG
    monkeypatch.setenv("DRY_RUN", "0")
    calls = []
    def pub(imgs, cap, day, comment=None):
        calls.append(("feed", day, cap))
        IG.LAST_MEDIA_ID = "F-" + day
        return "https://ig/p/" + day
    def reel(path, cap, day):
        calls.append(("reel", day))
        IG.LAST_MEDIA_ID = "R-" + day
        return "https://ig/reel/" + day
    monkeypatch.setattr(IG, "publish", pub)
    monkeypatch.setattr(IG, "publish_reel", reel)
    tg = FakeTG()
    rec = {"status": "reported"}
    R.publish(tg, PM, rec, "테스트")
    assert rec["status"] == "published" and rec["media_ids"] == [f"F-{PM}", f"R-{PM}"]
    assert rec["report_url"] == "https://example.com/r/pm.html"
    assert ("feed", PM, "저녁 캡션") in calls and "저녁 게시물" in tg.last()
