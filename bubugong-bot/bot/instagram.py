"""Instagram API with Instagram Login: 캐러셀(또는 단일 이미지) 게시.

필요한 값 (GitHub Secrets / 환경변수)
  IG_TOKEN         앱 대시보드에서 받은 토큰
                   - 통합 로그인(Unified login, 새 앱): 만료 없는 시스템 사용자 토큰 → IG_USER_ID 필요
                   - Instagram 로그인(구 앱): 60일 토큰
  IG_USER_ID       (통합 로그인일 때) 인스타 계정 ID 숫자. 있으면 graph.facebook.com 사용
  IMAGE_BASE_URL   (선택) 이미지 공개 주소의 앞부분. 비우면 이 저장소(공개)의
                   raw.githubusercontent.com 주소를 씁니다.
  IG_API_VERSION   (선택) 기본 v25.0

흐름: PNG → JPEG 변환 → 저장소 media/ 폴더에 커밋·푸시(공개 주소 생성)
      → 이미지 컨테이너 → 캐러셀 컨테이너(캡션) → 처리 완료 대기 → 게시 → 링크 반환
"""
import hashlib
import os
import subprocess
import time
from pathlib import Path

import requests

IG_HOST = "https://graph.instagram.com"
FB_HOST = "https://graph.facebook.com"


def _host():
    return FB_HOST if os.environ.get("IG_USER_ID", "").strip() else IG_HOST
ROOT = Path(__file__).resolve().parent.parent


def _ver():
    return os.environ.get("IG_API_VERSION", "v25.0")


def _token():
    return os.environ["IG_TOKEN"]


def _get(path, **params):
    params["access_token"] = _token()
    r = requests.get(f"{_host()}/{_ver()}/{path}", params=params, timeout=60)
    return _check(r)


def _post(path, **data):
    data["access_token"] = _token()
    r = requests.post(f"{_host()}/{_ver()}/{path}", data=data, timeout=60)
    return _check(r)


def _check(r):
    try:
        body = r.json()
    except ValueError:
        raise RuntimeError(f"Instagram HTTP {r.status_code}: {r.text[:200]}")
    if r.status_code >= 400 or "error" in body:
        err = body.get("error", {})
        raise RuntimeError(f"Instagram 오류: {err.get('message', body)} (code {err.get('code')})")
    return body


_ME = {}


def me():
    """토큰 확인: {'user_id': ..., 'username': ...}. 한 번 실행에서 한 번만 호출(API 호출 수 절약)."""
    if _ME:
        return _ME
    _ME.update(_me())
    return _ME


def _me():
    uid = os.environ.get("IG_USER_ID", "").strip()
    if uid:  # 통합 로그인: 시스템 사용자 토큰 + 인스타 계정 ID
        info = _get(uid, fields="id,username")
        return {"user_id": info.get("id", uid), "username": info.get("username")}
    try:
        return _get("me", fields="user_id,username")
    except RuntimeError as e:
        raise RuntimeError(f"{e} — 통합 로그인 토큰이면 GitHub Secrets에 IG_USER_ID(인스타 계정 ID 숫자)를 추가하세요")


# ---------------------------------------------------------------- images → public URLs
def _git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, check=True, capture_output=True, text=True).stdout.strip()


def to_jpeg(images, day):
    from PIL import Image
    out_dir = ROOT / "media" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    outs = []
    for i, p in enumerate(images, 1):
        data = Path(p).read_bytes()
        tag = hashlib.sha256(data).hexdigest()[:10]
        dst = out_dir / f"{i:02d}_{tag}.jpg"
        if not dst.exists():
            im = Image.open(p).convert("RGB")
            im.save(dst, "JPEG", quality=92, optimize=True)
        outs.append(dst)
    return outs


def public_urls(jpgs):
    base = os.environ.get("IMAGE_BASE_URL", "").rstrip("/")
    rel = [p.relative_to(ROOT).as_posix() for p in jpgs]
    if not base:
        repo = os.environ["GITHUB_REPOSITORY"]
        branch = os.environ.get("GITHUB_REF_NAME", "main")
        prefix = _git("rev-parse", "--show-prefix")  # 저장소 안의 하위 폴더 경로
        base = f"https://raw.githubusercontent.com/{repo}/{branch}/{prefix}".rstrip("/")
    # 커밋·푸시해서 공개 주소에 올림
    _git("add", *rel)
    if _git("status", "--porcelain", "media"):
        _git("commit", "-m", f"media {jpgs[0].parent.name}")
        _git("push")
    urls = [f"{base}/{r}" for r in rel]
    for u in urls:  # 공개 주소가 열릴 때까지 최대 2분 대기
        for _ in range(24):
            if requests.head(u, timeout=20).status_code == 200:
                break
            time.sleep(5)
        else:
            raise RuntimeError(f"이미지 공개 주소가 열리지 않습니다: {u} (저장소가 공개인지 확인)")
    return urls


# ---------------------------------------------------------------- publishing
LAST_MEDIA_ID = None


def _wait_ready(container_id, tries=30, every=4):
    time.sleep(2)
    for _ in range(tries):
        st = _get(container_id, fields="status_code").get("status_code")
        if st == "FINISHED":
            return
        if st in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram 컨테이너 상태 {st}")
        time.sleep(every)
    raise RuntimeError("Instagram 처리 대기 시간 초과")


def publish(images, caption, day="post", comment=None):
    if not images:
        raise RuntimeError("올릴 이미지가 없습니다")
    if len(images) > 10:
        raise RuntimeError("캐러셀은 최대 10장입니다")
    ig = me()["user_id"]
    urls = public_urls(to_jpeg(images, day))
    if len(urls) == 1:
        cid = _post(f"{ig}/media", image_url=urls[0], caption=caption)["id"]
    else:
        children = []
        for u in urls:
            children.append(_post(f"{ig}/media", image_url=u, is_carousel_item="true")["id"])
        for c in children:
            _wait_ready(c)
        cid = _post(f"{ig}/media", media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
    _wait_ready(cid)
    media_id = _post(f"{ig}/media_publish", creation_id=cid)["id"]
    global LAST_MEDIA_ID
    LAST_MEDIA_ID = media_id
    return _finish(media_id, comment)


def _finish(media_id, comment):
    note = ""
    if comment:  # 첫 댓글(해시태그 등). 실패해도 게시는 성공으로 둔다
        try:
            _post(f"{media_id}/comments", message=comment)
            note = "\n💬 첫 댓글 등록 완료"
        except RuntimeError as e:
            note = f"\n⚠️ 첫 댓글 실패: {str(e)[:120]}"
    try:
        link = _get(media_id, fields="permalink").get("permalink") or f"(media {media_id})"
    except RuntimeError:
        link = f"(게시 완료, media id {media_id})"
    return link + note


# ---------------------------------------------------------------- reels
def publish_story(images, day="post"):
    """9:16 이미지를 스토리로 차례로 올린다(스티커·링크는 API로 못 붙임). 반환: 올린 스토리 id 목록."""
    ig = me()["user_id"]
    urls = public_urls(to_jpeg(images, f"{day}-story"))
    ids = []
    for u in urls:
        cid = _post(f"{ig}/media", media_type="STORIES", image_url=u)["id"]
        _wait_ready(cid)
        ids.append(_post(f"{ig}/media_publish", creation_id=cid)["id"])
    return ids


def publish_reel(video, caption, day="post", comment=None):
    """mp4(1080x1920) → 릴스 게시. 기본은 릴스 탭에만(같은 내용 카드뉴스와 피드 그리드에 겹치지 않게).
    피드에도 올리려면 REEL_TO_FEED=1. 반환: 링크(+첫 댓글 메모)."""
    global LAST_MEDIA_ID
    data = Path(video).read_bytes()
    out_dir = ROOT / "media" / day
    out_dir.mkdir(parents=True, exist_ok=True)
    dst = out_dir / f"reel_{hashlib.sha256(data).hexdigest()[:10]}.mp4"
    if not dst.exists():
        dst.write_bytes(data)
    url = public_urls([dst])[0]
    ig = me()["user_id"]
    cid = _post(f"{ig}/media", media_type="REELS", video_url=url, caption=caption,
                share_to_feed="true" if os.environ.get("REEL_TO_FEED") == "1" else "false")["id"]
    _wait_ready(cid, tries=40, every=10)  # 영상 처리는 최대 약 7분, 10초 간격(호출 수 절약)
    media_id = _post(f"{ig}/media_publish", creation_id=cid)["id"]
    LAST_MEDIA_ID = media_id
    return _finish(media_id, comment)


# ---------------------------------------------------------------- 호출 한도
def is_rate_limit(err):
    """앱/계정 호출 한도 오류인지(code 4·17·32·613). 이때는 실패로 두지 않고 잠시 뒤 다시 시도."""
    t = str(err)
    return any(f"(code {c})" in t for c in (4, 17, 32, 613)) or "request limit" in t.lower()


def recent_media(limit=20):
    """최근 게시물 [{id, caption, comments_count, timestamp, permalink}] — 호출 1번."""
    ig = me()["user_id"]
    return _get(f"{ig}/media", fields="id,caption,comments_count,timestamp,permalink", limit=limit).get("data", [])


# ---------------------------------------------------------------- comments → 분석표 DM
def list_comments(media_id):
    """[{'id','text','timestamp','username'?}] 최근 댓글 (최대 100개)."""
    out, after = [], None
    for _ in range(2):
        params = {"fields": "id,text,timestamp,username", "limit": 50}
        if after:
            params["after"] = after
        body = _get(f"{media_id}/comments", **params)
        out += body.get("data", [])
        after = body.get("paging", {}).get("cursors", {}).get("after")
        if not body.get("paging", {}).get("next"):
            break
    return out


def private_reply(comment_id, text):
    """댓글 단 사람에게 DM 1회 (댓글 작성 7일 안에만 가능)."""
    ig = me()["user_id"]
    r = requests.post(f"{_host()}/{_ver()}/{ig}/messages", params={"access_token": _token()},
                      json={"recipient": {"comment_id": comment_id}, "message": {"text": text}}, timeout=60)
    return _check(r)


def reply_comment(comment_id, text):
    return _post(f"{comment_id}/replies", message=text)


# ---------------------------------------------------------------- 좋아요·댓글 추천 (해시태그 최근 게시물)
def hashtag_recent(tag, limit=25):
    """해시태그 최근 게시물 [{permalink, caption, timestamp, like_count, comments_count}]. 7일에 해시태그 30개 제한."""
    ig = me()["user_id"]
    found = _get("ig_hashtag_search", user_id=ig, q=tag).get("data", [])
    if not found:
        return []
    body = _get(f"{found[0]['id']}/recent_media", user_id=ig, limit=limit,
                fields="id,permalink,caption,timestamp,like_count,comments_count,media_type")
    return body.get("data", [])


def _try_metrics(path, metrics, **params):
    """지표를 하나씩 요청해 되는 것만 모은다(권한·미디어 종류마다 지원 지표가 달라서)."""
    out, errs = {}, {}
    for m in metrics:
        try:
            for d in _get(path, metric=m, **params).get("data", []):
                tv = d.get("total_value")
                if tv is not None:
                    out[d["name"]] = tv.get("value")
                    if tv.get("breakdowns"):
                        out[d["name"] + "_breakdown"] = tv["breakdowns"]
                else:
                    vals = d.get("values") or []
                    out[d["name"]] = vals[-1].get("value") if vals else None
        except RuntimeError as e:
            errs[m] = str(e)[:160]
    return out, errs


def account_insights(days=7, n_media=12):
    """계정 기본 정보 + 최근 N일 계정 지표 + 최근 게시물 지표. 호출 수를 줄이려 지표를 한 번에 묶어 요청
    (작은 계정은 시간당 호출 한도가 작아서, 이 명령이 업로드를 막지 않게)."""
    import time as _t
    uid = os.environ.get("IG_USER_ID", "").strip()
    res = {"profile": _get(uid, fields="username,name,biography,website,profile_picture_url,followers_count,follows_count,media_count"), "account_errors": {}}
    until = int(_t.time())
    try:
        body = _get(f"{uid}/insights", metric="reach,views,profile_views,website_clicks,accounts_engaged,total_interactions,"
                    "likes,comments,saves,shares,follows_and_unfollows,profile_links_taps",
                    period="day", metric_type="total_value", since=until - days * 86400, until=until)
        res["account"] = {d["name"]: (d.get("total_value") or {}).get("value") for d in body.get("data", [])}
    except RuntimeError as e:
        res["account"], res["account_errors"] = {}, {"all": str(e)[:200]}
    media = _get(f"{uid}/media", fields="id,caption,media_type,media_product_type,timestamp,permalink,like_count,comments_count",
                 limit=n_media).get("data", [])
    for m in media:
        m["caption"] = (m.get("caption") or "")[:60]
        if m.get("comments_count"):  # 댓글 확인용(DM 진단): 내용 앞부분만
            try:
                m["comments"] = [{"text": (c.get("text") or "")[:30], "username": c.get("username"), "timestamp": c.get("timestamp")}
                                 for c in list_comments(m["id"])]
            except RuntimeError as e:
                m["comments_error"] = str(e)[:160]
        if res["account_errors"]:  # 권한이 없으면 게시물 지표도 안 됨: 호출하지 않는다
            continue
        mets = "reach,views,saved,shares,likes,comments,total_interactions"
        if m.get("media_product_type") == "REELS":
            mets += ",ig_reels_avg_watch_time"
        try:
            m["insights"] = {d["name"]: (d.get("values") or [{}])[-1].get("value", (d.get("total_value") or {}).get("value"))
                             for d in _get(f"{m['id']}/insights", metric=mets).get("data", [])}
        except RuntimeError as e:
            m["insight_error"] = str(e)[:160]
    res["media"] = media
    return res
