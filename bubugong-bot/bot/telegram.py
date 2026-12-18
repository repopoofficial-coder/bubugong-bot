"""Minimal Telegram Bot API client (requests only)."""
import json
import os

import requests


class Telegram:
    def __init__(self, token, chat_id, timeout=30):
        self.base = f"https://api.telegram.org/bot{token}/"
        self.chat_id = str(chat_id)
        self.timeout = timeout

    def _call(self, method, data=None, files=None):
        r = requests.post(self.base + method, data=data, files=files, timeout=self.timeout)
        body = r.json()
        if not body.get("ok"):
            raise RuntimeError(f"Telegram {method} failed: {body.get('description')}")
        return body["result"]

    def send_message(self, text, buttons=None):
        data = {"chat_id": self.chat_id, "text": text, "disable_web_page_preview": "true"}
        if buttons:
            data["reply_markup"] = json.dumps({"inline_keyboard": [buttons]})
        return self._call("sendMessage", data)["message_id"]

    def send_album(self, image_paths):
        """Send up to 10 images as one album. Returns list of message ids."""
        ids = []
        for start in range(0, len(image_paths), 10):
            chunk = image_paths[start:start + 10]
            if len(chunk) == 1:
                with open(chunk[0], "rb") as f:
                    res = self._call("sendPhoto", {"chat_id": self.chat_id}, {"photo": f})
                ids.append(res["message_id"])
                continue
            media, files = [], {}
            for i, p in enumerate(chunk):
                key = f"img{i}"
                media.append({"type": "photo", "media": f"attach://{key}"})
                files[key] = open(p, "rb")
            try:
                res = self._call("sendMediaGroup", {"chat_id": self.chat_id, "media": json.dumps(media)}, files)
            finally:
                for f in files.values():
                    f.close()
            ids += [m["message_id"] for m in res]
        return ids

    def send_video(self, path, caption=""):
        with open(path, "rb") as f:
            return self._call("sendVideo", {"chat_id": self.chat_id, "caption": caption[:1000],
                                            "supports_streaming": "true"}, {"video": f})["message_id"]

    def send_document(self, path, caption=""):
        """원본 그대로(텔레그램이 다시 압축하지 않게) 파일로 보낸다."""
        with open(path, "rb") as f:
            return self._call("sendDocument", {"chat_id": self.chat_id, "caption": caption[:1000],
                                               "disable_content_type_detection": "true"}, {"document": f})["message_id"]

    def remove_buttons(self, message_id):
        try:
            self._call("editMessageReplyMarkup", {"chat_id": self.chat_id, "message_id": message_id,
                                                  "reply_markup": json.dumps({"inline_keyboard": []})})
        except RuntimeError:
            pass  # message too old or already edited: not important

    def answer_callback(self, callback_id, text=""):
        try:
            self._call("answerCallbackQuery", {"callback_query_id": callback_id, "text": text})
        except RuntimeError:
            pass

    def get_updates(self, offset):
        return self._call("getUpdates", {"offset": offset, "timeout": 0,
                                         "allowed_updates": json.dumps(["message", "callback_query"])})


def from_env():
    return Telegram(os.environ["TELEGRAM_TOKEN"], os.environ["TELEGRAM_CHAT_ID"])
