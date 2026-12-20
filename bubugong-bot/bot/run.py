"""부부공 보고 봇: 10분마다 실행되는 한 번의 'tick'.

하루 규칙 (한국 시간)
  06:30~  오늘 게시물 미리보기를 텔레그램으로 보고 → 11:00까지 답 없으면 자동 업로드
  보고 후 ✅ 올리기  → 즉시 업로드
           ✏️ 수정    → 수정 내용 접수, 수정본 확인 후 19:00 업로드
           ⏸ 오늘 쉬기 → 오늘은 올리지 않음
  10:00까지 무응답  → 자동 업로드
  21:00까지 수정본 미확인 → 오늘은 올리지 않고 알림

저녁 슬롯 (posts/YYYY-MM-DD-pm/, state 키 'YYYY-MM-DD-pm'. 폴더가 없으면 아무것도 안 함)
  15:00~  미리보기 보고 → 18:00까지 답 없으면 자동 업로드
  ✏️ 수정 → 수정본 확인 후 20:30 업로드, 22:00까지 미확인이면 저녁분은 쉬고 알림

usage: python -m bot.run tick            (GitHub Actions가 10분마다 실행)
       python -m bot.run tick --now 2026-12-09T08:05   (시간을 정해 시험)
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

KST = ZoneInfo("Asia/Seoul")
ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
STATE_FILE = ROOT / "state" / "state.json"

REPORT_FROM = time(6, 30)
AUTO_PUBLISH_AT = time(11, 0)
EVENING_PUBLISH_AT = time(19, 0)
EDIT_DEADLINE = time(21, 0)
IMAGE_EXT = {".png", ".jpg", ".jpeg"}
PM = "-pm"

# 슬롯별 일정·문구. 아침 슬롯은 기존 동작 그대로.
SLOTS = {
    "am": {"suffix": "", "report_from": REPORT_FROM, "auto_at": AUTO_PUBLISH_AT,
           "edit_publish_at": EVENING_PUBLISH_AT, "deadline": EDIT_DEADLINE,
           "tag": "", "auto_txt": "11시", "edit_txt": "저녁 7시", "skip_btn": "⏸ 오늘 쉬기",
           "skip_msg": "⏸ 오늘 게시물은 올리지 않습니다.", "skip_ans": "오늘은 쉬어요",
           "postpone_msg": "🌙 수정본이 확인되지 않아 오늘은 올리지 않았어요. 내일 다시 보고드릴게요."},
    "pm": {"suffix": PM, "report_from": time(15, 0), "auto_at": time(18, 0),
           "edit_publish_at": time(20, 30), "deadline": time(22, 0),
           "tag": "🌆 [저녁 게시물] ", "auto_txt": "18시", "edit_txt": "저녁 8시 30분", "skip_btn": "⏸ 저녁분 쉬기",
           "skip_msg": "🌆 ⏸ 오늘 저녁 게시물은 올리지 않습니다.", "skip_ans": "저녁분은 쉬어요",
           "postpone_msg": "🌆 🌙 저녁 게시물 수정본이 확인되지 않아 오늘 저녁분은 올리지 않았어요."},
}


def slot_of(key):
    return SLOTS["pm"] if key.endswith(PM) else SLOTS["am"]


def today_keys(today):
    return [today, today + PM]

GUIDE_EDIT = ("✏️ 수정할 내용을 보내주세요.\n"
              "• 캡션을 바꾸려면 → '캡션:' 다음 줄부터 새 캡션 전체\n"
              "• 이미지를 고쳐야 하면 → '이미지:' 뒤에 고칠 내용\n"
              "수정본을 확인하시면 오늘 저녁 7시에 올립니다.")


def guide_edit(key):
    sl = slot_of(key)
    return sl["tag"] + GUIDE_EDIT.replace("저녁 7시", sl["edit_txt"])


# ---------------------------------------------------------------- state
def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    return {"offset": 0, "days": {}}


def save_state(st):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")


# ---------------------------------------------------------------- post files
def post_dir(day):
    return POSTS / day


def images_of(day):
    d = post_dir(day)
    if not d.exists():
        return []
    return sorted(p for p in d.iterdir() if p.suffix.lower() in IMAGE_EXT and not p.name.startswith("story_"))  # 스토리용 이미지는 카드뉴스에서 제외


def caption_of(day, rec):
    if rec.get("caption_override"):
        return rec["caption_override"]
    f = post_dir(day) / "caption.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


def images_hash(day):
    h = hashlib.sha256()
    for p in images_of(day):
        h.update(p.name.encode())
        h.update(p.read_bytes())
    return h.hexdigest()[:16]


# ---------------------------------------------------------------- publishing
_NOW = [None]  # tick 시각(테스트에서 시간을 흉내 낼 때 씀)


def publish(tg, day, rec, reason):
    """DRY_RUN=1이면 실제로 올리지 않고 알림만. DRY_RUN=0이면 인스타그램에 게시."""
    imgs = images_of(day)
    cap = caption_of(day, rec)
    reason = slot_of(day)["tag"] + reason
    if os.environ.get("DRY_RUN", "1") != "0":
        tg.send_message(f"🧪 [테스트 모드] {reason}\n지금 인스타에 업로드됐을 시점입니다. (이미지 {len(imgs)}장, 캡션 {len(cap)}자)")
        rec["permalink"] = None
    else:
        from bot import instagram
        instagram.LAST_MEDIA_ID = None  # 같은 tick의 앞 게시물 id가 섞이지 않게
        try:
            dup = _already_posted(instagram, cap) if rec.get("error") else None
            if dup:  # 지난 시도가 실제로는 올라갔던 경우: 다시 올리지 않는다
                rec["permalink"], instagram.LAST_MEDIA_ID = dup.get("permalink"), dup["id"]
                if comment_of(day) and not dup.get("comments_count"):  # 지난 시도에서 첫 댓글을 못 달았으면 지금 단다
                    try:
                        instagram._post(f"{dup['id']}/comments", message=comment_of(day))
                    except Exception:
                        pass
            else:
                rec["permalink"] = instagram.publish([str(p) for p in imgs], cap, day, comment=comment_of(day))
        except Exception as e:
            rec["error"] = str(e)[:300]
            if instagram.is_rate_limit(e) and rec.get("retries", 0) < 6:  # 호출 한도: 30분 뒤 자동 재시도
                rec["retries"] = rec.get("retries", 0) + 1
                rec["status"] = "retry_wait"
                rec["retry_at"] = ((_NOW[0] or datetime.now(KST)) + timedelta(minutes=30)).isoformat(timespec="minutes")
                if rec["retries"] == 1:
                    tg.send_message(f"⏳ 인스타 호출 한도에 걸려 30분 뒤 자동으로 다시 올릴게요 ({reason})")
                return
            rec["status"] = "failed"
            tg.send_message(f"❌ 인스타 업로드 실패 ({reason})\n{rec['error']}\n\n문제를 고친 뒤 /retry 를 보내면 다시 올립니다.")
            return
        rec["media_ids"] = [getattr(instagram, "LAST_MEDIA_ID", None)]
        msg = f"✅ 인스타 업로드 완료 ({reason})\n{rec['permalink']}"
        reel = reel_of(day) if not reel_manual() else None  # 수동 모드: 릴스는 사용자가 앱에서 음악과 함께 올린다
        if reel_of(day) and reel_manual():
            msg += "\n🎬 릴스는 직접 올려 주세요 (아침 보고의 영상 + 릴스 캡션, 음악 넣기)"
        if reel:  # 릴스는 실패해도 카드뉴스 게시는 성공으로 둔다
            instagram.LAST_MEDIA_ID = None
            try:
                rec["reel_link"] = instagram.publish_reel(str(reel), reel_caption_of(day, rec), day)
                rec["media_ids"].append(getattr(instagram, "LAST_MEDIA_ID", None))
                msg += f"\n🎬 릴스 업로드 완료\n{rec['reel_link']}"
            except Exception as e:
                msg += f"\n⚠️ 릴스 업로드 실패: {str(e)[:200]}"
                rec["reel_error"] = str(e)[:300]
        stories = sorted(post_dir(day).glob("story_*.png"))
        if stories and os.environ.get("STORY_MODE", "auto") != "off":  # 스토리 실패해도 게시는 성공으로 둔다
            try:
                rec["story_ids"] = instagram.publish_story([str(p) for p in stories], day)
                msg += f"\n📱 스토리 {len(rec['story_ids'])}장 올렸어요 (게시물 공유 스티커는 앱에서 직접 붙이면 더 좋아요)"
            except Exception as e:
                msg += f"\n⚠️ 스토리 업로드 실패: {str(e)[:150]}"
        rec["media_ids"] = [m for m in rec["media_ids"] if m]
        rec["report_url"] = report_url_of(day)
        rec["published_at"] = datetime.now(KST).isoformat(timespec="minutes")
        tg.send_message(msg)
    rec["status"] = "published"
    rec["published_reason"] = reason


def _already_posted(instagram, cap):
    """최근 게시물 중 캡션 첫 줄이 같은 것(지난 시도가 실제로는 성공한 경우)."""
    head = cap.strip().split("\n")[0][:40]
    for m in instagram.recent_media(10):
        if (m.get("caption") or "").strip().startswith(head):
            return m
    return None


def retry_waiting(tg, st, today, now):
    """호출 한도로 미뤄 둔 오늘 게시물을 시간이 되면 다시 올린다."""
    for k in today_keys(today):
        rec = st["days"].get(k) or {}
        if rec.get("status") == "retry_wait" and now >= datetime.fromisoformat(rec["retry_at"]).replace(tzinfo=KST):
            publish(tg, k, rec, f"자동 재시도 {rec.get('retries', 1)}회차")
            save_state(st)


def token_reminder(tg, st, now):
    issued = os.environ.get("IG_TOKEN_ISSUED", "")
    if os.environ.get("DRY_RUN", "1") != "0" or not issued:
        return
    try:
        age = (now.date() - datetime.fromisoformat(issued).date()).days
    except ValueError:
        return
    today = now.strftime("%Y-%m-%d")
    if age >= 50 and st.get("token_reminded") != today:
        st["token_reminded"] = today
        tg.send_message(f"🔑 인스타 토큰이 {age}일째예요 (60일 만료). Meta 앱 대시보드에서 Generate token으로 새로 받아 "
                        "GitHub Secrets의 IG_TOKEN과 IG_TOKEN_ISSUED(오늘 날짜)를 바꿔 주세요.")


# ---------------------------------------------------------------- reporting
def buttons(day, evening=False):
    sl = slot_of(day)
    ok = f"✅ {sl['edit_txt']}에 올리기" if evening else "✅ 지금 올리기"
    return [{"text": ok, "callback_data": f"ok:{day}"},
            {"text": "✏️ 수정", "callback_data": f"edit:{day}"},
            {"text": sl["skip_btn"], "callback_data": f"skip:{day}"}]


def comment_of(day):
    f = POSTS / day / "comment.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


def reel_manual():
    """REEL_MODE=manual(기본): 봇은 카드뉴스만, 릴스는 사용자가 앱에서 인기 음원을 붙여 직접 올린다(2026-12-17).
    API로 올린 릴스는 나중에 음악을 넣을 수 없어서. REEL_MODE=auto 면 예전처럼 봇이 릴스도 올림."""
    return os.environ.get("REEL_MODE", "manual") != "auto"


def reel_of(day):
    f = post_dir(day) / "reel.mp4"
    return f if f.exists() else None


def reel_caption_of(day, rec):
    f = post_dir(day) / "reel_caption.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else caption_of(day, rec)


def report_url_of(day):
    f = post_dir(day) / "report.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


DM_TEXT = ("안녕하세요, 부산부동산공부방(부부공)이에요 😊\n요청하신 분석표예요 👉 {url}\n"
           "궁금한 점은 DM으로 편하게 물어보세요. 같이 공부해요!")
REPLY_TEXT = "댓글 고마워요! 이 게시물의 세부 분석을 DM으로 보내드렸어요 📩 메시지함(요청함)을 확인해 주세요!"
KEYWORD = "분석표"


def dm_text_of(day, rec):
    """posts/DAY/dm.txt(게시물에 못 담은 세부 내용 + 분석표 링크)가 있으면 그것, 없으면 기본 문구."""
    f = post_dir(day) / "dm.txt"
    if f.exists():
        return f.read_text(encoding="utf-8").strip()[:990]
    return DM_TEXT.format(url=rec["report_url"])


def general_dm(st, n=6):
    """봇이 올리지 않은 글(고정 게시물 등)에 '분석표' 댓글이 달리면: 최근 분석표 모음."""
    recs = sorted(((k, r) for k, r in st["days"].items() if r.get("status") == "published" and r.get("report_url")),
                  key=lambda kr: kr[1].get("published_at") or kr[0], reverse=True)[:n]
    lines = []
    for k, r in recs:
        f = post_dir(k) / "caption.txt"
        head = f.read_text(encoding="utf-8").split("\n")[0][:40] if f.exists() else k
        lines.append(f"· {head}\n  {r['report_url']}")
    return ("안녕하세요, 부산부동산공부방(부부공)이에요 😊\n최근 올린 게시물의 상세 분석표를 모아 드려요.\n\n" + "\n".join(lines) +
            "\n\n게시물마다 댓글을 남기면 그 주제의 세부 분석을 바로 보내 드려요. 같이 공부해요!")[:990]


def handle_comments(tg, st, now):
    """최근 게시물(직접 올린 고정 게시물 포함) 댓글에서 '분석표'를 찾아 DM(비공개 답장) + 공개 답글. DRY_RUN=0일 때만."""
    if os.environ.get("DRY_RUN", "1") != "0":
        return
    from bot import instagram
    done = st.setdefault("dm_done", [])
    seen = st.setdefault("comment_counts", {})
    users = st.setdefault("dm_users", [])
    try:
        own = instagram.me().get("username") or ""
    except Exception:
        own = ""
    sent, errors = 0, []
    try:
        media = instagram.recent_media(25)
        counts = {m["id"]: m.get("comments_count", 0) for m in media}
    except Exception as e:
        media, counts = [], {}
        errors.append(f"게시물 목록 읽기 실패: {str(e)[:150]}")
    owner = {}  # media id → (day, rec): 봇이 올린 게시물
    for day, rec in st["days"].items():
        if rec.get("status") == "published" and rec.get("report_url"):
            for mid in rec.get("media_ids") or []:
                owner[mid] = (day, rec)
    by_caption = {}  # 직접 올린 릴스: 캡션 첫 줄이 같은 날의 분석을 보낸다
    heads = {}
    for day, rec in st["days"].items():
        if rec.get("status") == "published" and rec.get("report_url"):
            heads[reel_caption_of(day, rec).strip().split("\n")[0][:30]] = (day, rec)
    for m in media:
        if m["id"] not in owner:
            h = (m.get("caption") or "").strip().split("\n")[0][:30]
            if h in heads:
                by_caption[m["id"]] = heads[h]
    for mid, n in counts.items():  # 고정 게시물처럼 직접 올린 글도 포함(댓글 단 사람에게 분석표 모음)
        if n <= seen.get(mid, 0):
            continue  # 새 댓글이 없으면 댓글 목록을 읽지 않는다(호출 수 절약)
        try:
            comments = instagram.list_comments(mid)
            seen[mid] = n
        except Exception as e:
            errors.append(f"댓글 읽기 실패: {str(e)[:150]}")
            continue
        day, rec = owner.get(mid) or by_caption.get(mid) or (None, None)
        for c in comments:
            # 2026-12-17 사용자 결정: '분석표'가 아니어도 댓글을 달면 모두 DM. 우리 계정 댓글·같은 사람 두 번째 댓글은 제외
            user = c.get("username") or ""
            if c["id"] in done or (own and user == own) or (user and f"{mid}:{user}" in users):
                continue
            try:  # 비공개 답장은 댓글 단 지 7일 안에만 가능
                if now - datetime.fromisoformat(c["timestamp"].replace("+0000", "+00:00")) > timedelta(days=7):
                    done.append(c["id"])
                    continue
            except (KeyError, ValueError):
                pass
            try:
                instagram.private_reply(c["id"], dm_text_of(day, rec) if rec else general_dm(st))
                sent += 1
                if user:
                    users.append(f"{mid}:{user}")
            except Exception as e:
                errors.append(f"DM 실패({c.get('username') or c['id']}): {str(e)[:150]}")
                done.append(c["id"])  # 같은 댓글로 계속 실패하지 않게
                continue
            try:
                instagram.reply_comment(c["id"], REPLY_TEXT)
            except Exception as e:
                errors.append(f"답글 실패: {str(e)[:120]}")
            done.append(c["id"])
    st["dm_done"] = done[-2000:]
    st["dm_users"] = users[-2000:]
    if sent:
        tg.send_message(f"📩 댓글 단 분께 세부 분석 DM {sent}건 보냈어요.")
    if errors and st.get("dm_error_day") != now.strftime("%Y-%m-%d"):
        st["dm_error_day"] = now.strftime("%Y-%m-%d")  # 오류 알림은 하루 한 번
        tg.send_message("⚠️ 분석표 자동 DM 오류\n" + "\n".join(errors[:5]))


RECO_TAGS = ["부산아파트", "부산부동산", "부산임장", "부산내집마련"]


def send_reco(tg, st, now):
    """하루 한 번, 좋아요·댓글 누를 만한 게시물 링크 추천. API가 안 되면 해시태그 페이지 링크로 대신."""
    today = now.strftime("%Y-%m-%d")
    if st.get("reco_day") == today or not os.environ.get("IG_TOKEN"):
        return
    st["reco_day"] = today
    seen = st.setdefault("reco_seen", [])
    picks, err = [], None
    try:
        from bot import instagram
        cut = now - timedelta(hours=48)
        for tag in RECO_TAGS:
            for m in instagram.hashtag_recent(tag):
                link = m.get("permalink")
                try:
                    ts = datetime.strptime(m["timestamp"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                except (KeyError, ValueError):
                    continue
                if not link or link in seen or ts < cut or link in [p[0] for p in picks]:
                    continue
                cap = " ".join((m.get("caption") or "").split())[:40]
                picks.append((link, cap, m.get("comments_count") or 0, tag))
    except Exception as e:
        err = str(e)[:150]
    picks.sort(key=lambda p: p[2])  # 댓글 적은 글 먼저: 내 댓글이 눈에 띄기 쉬움
    picks = picks[:10]
    st["reco_seen"] = (seen + [p[0] for p in picks])[-500:]
    if picks:
        lines = [f"{i}. {cap or '(캡션 없음)'}\n{link}" for i, (link, cap, _, _) in enumerate(picks, 1)]
        tg.send_message("👍 오늘의 좋아요·댓글 추천 (최근 48시간 · 댓글 적은 순)\n\n" + "\n\n".join(lines) +
                        "\n\n💡 2~3개엔 한 줄 댓글도 달아 주세요. 좋아요는 몰아서 누르지 말고 천천히!")
    else:
        links = "\n".join(f"#{t} https://www.instagram.com/explore/tags/{t}/" for t in RECO_TAGS)
        why = f"\n(자동 추천이 안 돼서 해시태그 페이지로 대신 보내요: {err})" if err else ""
        tg.send_message("👍 오늘의 좋아요·댓글 추천\n최근 글은 아래 해시태그에서 골라 주세요." + why + "\n\n" + links)


def send_preview(tg, day, rec, revised=False):
    imgs = images_of(day)
    tg.send_album([str(p) for p in imgs])
    sl = slot_of(day)
    if sl is SLOTS["am"]:
        head = "✏️ 수정본입니다." if revised else f"📮 {day} 오늘의 게시물 보고"
    else:
        head = sl["tag"] + ("✏️ 수정본입니다." if revised else f"📮 {day[:10]} 저녁 게시물 보고")
    rule = (f"확인되면 오늘 {sl['edit_txt']}에 올립니다." if revised
            else f"{sl['auto_txt']}까지 답이 없으면 자동으로 올립니다.")
    text = f"{head}\n이미지 {len(imgs)}장 · 캡션 아래\n{rule}\n\n────────\n{caption_of(day, rec)}"
    if comment_of(day):
        text += f"\n\n💬 첫 댓글\n{comment_of(day)}"
    if report_url_of(day):
        text += f"\n\n📊 분석표 (댓글 '분석표' → 자동 DM)\n{report_url_of(day)}"
    if reel_of(day) and reel_manual():
        text += "\n\n🎬 릴스는 직접 올려 주세요: 아래 '원본 파일' 저장 → 인스타 앱 릴스 → 인기 음원 → 바로 아래 메시지의 캡션 붙여넣기"
        try:
            tg.send_video(str(reel_of(day)), f"🎬 {day} 릴스 미리보기")
            tg.send_document(str(reel_of(day)), "⬇️ 올리기용 원본 파일 (화질 그대로) — 이 파일을 저장해서 올려 주세요")
            tg.send_message((reel_caption_of(day, rec) + ("\n\n" + comment_of(day) if comment_of(day) else ""))[:4000])  # 길게 눌러 복사(해시태그 포함)
        except Exception as e:
            text += f" — 영상 전송 실패: {str(e)[:80]}"
    elif reel_of(day):
        text += "\n\n🎬 같은 내용 릴스도 함께 올라가요 (영상 위)"
        try:
            tg.send_video(str(reel_of(day)), "릴스 미리보기")
        except Exception as e:
            text += f" — 미리보기 전송 실패: {str(e)[:80]}"
    if len(text) > 4000:
        text = text[:3990] + "\n…(생략)"
    if rec.get("buttons_msg"):
        tg.remove_buttons(rec["buttons_msg"])
    rec["buttons_msg"] = tg.send_message(text, buttons(day, evening=revised))
    rec["images_hash"] = images_hash(day)


def report(tg, day, rec, now):
    if not images_of(day):
        if day.endswith(PM):  # 저녁분은 폴더가 없으면 조용히 넘어감
            return
        if not rec.get("missing_notified"):
            tg.send_message(f"⚠️ {day} 게시물이 아직 준비되지 않았어요. (posts/{day}/ 폴더에 이미지와 caption.txt 필요)")
            rec["missing_notified"] = True
        return
    send_preview(tg, day, rec)
    rec["status"] = "reported"
    rec["reported_at"] = now.isoformat(timespec="minutes")


# ---------------------------------------------------------------- updates
EDITABLE = ("editing", "waiting_images", "revised")


def edit_target(st, today):
    """'캡션:'/'이미지:' 메시지를 받을 슬롯 키. 마지막으로 ✏️수정을 누른 슬롯 우선."""
    cands = [k for k in today_keys(today) if (st["days"].get(k) or {}).get("status") in EDITABLE]
    if st.get("edit_key") in cands:
        return st["edit_key"]
    return cands[-1] if cands else None


def handle_updates(tg, st, today, now):
    updates = tg.get_updates(st.get("offset", 0))
    print(f"telegram updates: {len(updates)} (offset {st.get('offset', 0)})")
    for u in updates:
        st["offset"] = u["update_id"] + 1
        if "callback_query" in u:
            cq = u["callback_query"]
            chat = str(cq.get("message", {}).get("chat", {}).get("id"))
            if chat != tg.chat_id:
                continue
            action, _, day = cq.get("data", "").partition(":")
            rec = st["days"].get(day)
            if day not in today_keys(today) or not rec or rec.get("status") in ("published", "skipped", "postponed", "failed"):
                tg.answer_callback(cq["id"], "이미 처리된 게시물이에요")
                continue
            sl = slot_of(day)
            tg.remove_buttons(rec.get("buttons_msg"))
            if action == "ok":
                if rec["status"] == "revised":
                    rec["status"] = "evening"
                    tg.answer_callback(cq["id"], f"{sl['edit_txt']}에 올릴게요")
                    tg.send_message(f"{sl['tag']}👍 수정본 확인. 오늘 {sl['edit_txt']}에 올립니다.")
                else:
                    tg.answer_callback(cq["id"], "지금 올릴게요")
                    publish(tg, day, rec, "승인 즉시 업로드")
            elif action == "edit":
                rec["status"] = "editing"
                st["edit_key"] = day
                tg.answer_callback(cq["id"], "수정 내용을 보내주세요")
                tg.send_message(guide_edit(day))
            elif action == "skip":
                rec["status"] = "skipped"
                tg.answer_callback(cq["id"], sl["skip_ans"])
                tg.send_message(sl["skip_msg"])
        elif "message" in u:
            m = u["message"]
            if str(m.get("chat", {}).get("id")) != tg.chat_id:
                continue
            text = (m.get("text") or "").strip()
            if text.startswith("/retry"):
                failed = [k for k in today_keys(today) if (st["days"].get(k) or {}).get("status") == "failed"]
                for k in failed:
                    publish(tg, k, st["days"][k], "재시도")
                if failed:
                    continue
            key = edit_target(st, today)
            if not key:
                if text.startswith("/status"):
                    lines = [status_line(today, st["days"].get(today))]
                    if st["days"].get(today + PM):
                        lines.append(status_line(today + PM, st["days"][today + PM]))
                    tg.send_message("\n".join(lines))
                continue
            rec = st["days"][key]
            if text.startswith("캡션:"):
                new_cap = text[len("캡션:"):].strip()
                if not new_cap:
                    tg.send_message("캡션이 비어 있어요. '캡션:' 다음 줄에 새 캡션 전체를 보내주세요.")
                    continue
                rec["caption_override"] = new_cap
                rec["status"] = "revised"
                send_preview(tg, key, rec, revised=True)
            elif text.startswith("이미지:"):
                rec.setdefault("image_requests", []).append({"at": now.isoformat(timespec="minutes"),
                                                             "text": text[len("이미지:"):].strip()})
                rec["status"] = "waiting_images"
                tg.send_message(f"{slot_of(key)['tag']}🖼 이미지 수정 요청 접수. 수정본이 준비되면 다시 보내드릴게요.")
            else:
                tg.send_message("'캡션:' 또는 '이미지:'로 시작해서 보내주세요.")


def status_line(day, rec):
    sl = slot_of(day)
    if not rec:
        return f"{day}: 아직 보고 전"
    names = {"reported": f"보고 후 답 대기 ({sl['auto_txt']} 자동 업로드)", "editing": "수정 내용 대기",
             "waiting_images": "이미지 수정본 대기", "revised": "수정본 확인 대기",
             "evening": f"{sl['edit_txt']} 업로드 예정", "published": "업로드 완료",
             "skipped": "오늘 쉼" if sl is SLOTS["am"] else "저녁분 쉼",
             "postponed": "올리지 않음(수정 미확인)", "failed": "업로드 실패 (/retry 로 재시도)",
             "retry_wait": "호출 한도로 잠시 대기 (30분 뒤 자동 재시도)"}
    return f"{day}: {names.get(rec.get('status'), rec.get('status'))}"


# ---------------------------------------------------------------- time rules
def apply_time_rules(tg, day, rec, now):
    sl = slot_of(day)
    t = now.time()
    s = rec.get("status")
    if s in ("editing", "waiting_images") and images_of(day) and images_hash(day) != rec.get("images_hash"):
        rec["status"] = "revised"
        send_preview(tg, day, rec, revised=True)
        s = "revised"
    if s == "reported" and t >= sl["auto_at"]:
        tg.remove_buttons(rec.get("buttons_msg"))
        publish(tg, day, rec, f"{sl['auto_txt']}까지 답이 없어 자동 업로드")
    elif s == "evening" and t >= sl["edit_publish_at"]:
        publish(tg, day, rec, "수정본 저녁 업로드")
    elif s in EDITABLE and t >= sl["deadline"]:
        tg.remove_buttons(rec.get("buttons_msg"))
        rec["status"] = "postponed"
        tg.send_message(sl["postpone_msg"])


# ---------------------------------------------------------------- tick
def slot_records(st, day):
    """오늘 처리할 (키, 기록). 아침은 항상, 저녁은 폴더나 기록이 있을 때만."""
    out = [(day, st["days"].setdefault(day, {"status": "new"}))]
    pm = day + PM
    if pm in st["days"] or post_dir(pm).is_dir():
        out.append((pm, st["days"].setdefault(pm, {"status": "new"})))
    return out


def tick(tg, now):
    _NOW[0] = now
    st = load_state()
    day = now.strftime("%Y-%m-%d")
    for key, rec in slot_records(st, day):
        if rec["status"] == "new" and now.time() >= slot_of(key)["report_from"]:
            report(tg, key, rec, now)
    handle_updates(tg, st, day, now)
    save_state(st)  # 업로드가 끝날 때마다 저장: 중간에 끊겨도 같은 글을 두 번 올리지 않게
    for key, _ in slot_records(st, day):
        apply_time_rules(tg, key, st["days"][key], now)
        save_state(st)
    retry_waiting(tg, st, day, now)
    token_reminder(tg, st, now)
    handle_comments(tg, st, now)
    if now.time() >= REPORT_FROM:
        send_reco(tg, st, now)
    save_state(st)
    return st


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["tick", "test", "iginfo", "preview", "preview-pm", "insights"])
    ap.add_argument("--now", help="KST time like 2026-12-09T08:05 (for testing)")
    a = ap.parse_args(argv)
    from bot.telegram import from_env
    tg = from_env()
    now = datetime.fromisoformat(a.now).replace(tzinfo=KST) if a.now else datetime.now(KST)
    if a.cmd == "test":
        tg.send_message("👋 부부공 보고봇 연결 성공! 매일 아침 6시 30분에 게시물을 보고드릴게요.")
        return
    if a.cmd == "iginfo":
        from bot import instagram
        try:
            info = instagram.me()
            tg.send_message(f"📸 인스타 연결 확인: @{info.get('username')} (id {info.get('user_id')})\n"
                            f"모드: {'실제 업로드' if os.environ.get('DRY_RUN', '1') == '0' else '테스트(업로드 안 함)'}")
        except Exception as e:
            tg.send_message(f"❌ 인스타 연결 실패: {e}")
            raise
        return
    if a.cmd == "insights":  # 인스타 지표를 state/insights.json 에 저장 + 텔레그램 요약
        from bot import instagram
        data = instagram.account_insights(7)
        data["fetched_at"] = now.isoformat()
        (ROOT / "state" / "insights.json").write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
        p, ac = data["profile"], data["account"]
        tg.send_message(f"📈 최근 7일 인스타 지표\n팔로워 {p.get('followers_count')} · 게시물 {p.get('media_count')}\n"
                        f"도달 {ac.get('reach', '-')} · 조회 {ac.get('views', '-')} · 프로필 방문 {ac.get('profile_views', '-')} · "
                        f"링크 클릭 {ac.get('website_clicks', ac.get('profile_links_taps', '-'))}"
                        + ("\n(통계 권한(instagram_manage_insights)이 없어 도달·방문 지표는 못 읽었어요)" if data["account_errors"] else ""))
        return
    if a.cmd in ("preview", "preview-pm"):  # 오늘 게시물(현재 이미지)을 수정본으로 다시 보내기
        st = load_state()
        today = now.strftime("%Y-%m-%d")
        day = today + (PM if a.cmd == "preview-pm" else "")
        if day == today or images_of(day):  # 저녁 폴더가 없으면 기록을 만들지 않음
            st["days"].setdefault(day, {"status": "new"})
        rec = st["days"].get(day, {"status": "new"})
        handle_updates(tg, st, today, now)
        if not images_of(day):
            tg.send_message(f"⚠️ {day} 게시물 폴더가 비어 있어요.")
        elif rec.get("status") in ("published", "skipped"):
            tg.send_message(f"ℹ️ {day} 게시물은 이미 처리됐어요 ({rec['status']}).")
        else:
            rec["status"] = "revised"
            send_preview(tg, day, rec, revised=True)
        save_state(st)
        return
    tick(tg, now)


if __name__ == "__main__":
    sys.exit(main())
