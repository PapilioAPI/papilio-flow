import json
import os
from hashlib import sha256
from pathlib import Path

import httpx

from ..domain.notice import Delivery, DeliveryError, Notice


def render(asset: Path) -> bytes | None:
    if not asset.is_file():
        return None
    if asset.suffix == ".png":
        return asset.read_bytes()
    try:
        from resvg_py import svg_to_bytes
    except ImportError:
        return None
    return svg_to_bytes(svg_string=asset.read_text(), width=1200)


def request(token: str, method: str, fields: dict, photo: bytes | None = None) -> dict:
    files = {"photo": ("release.png", photo, "image/png")} if photo else None
    try:
        response = httpx.post(
            f"https://api.telegram.org/bot{token}/{method}",
            data=fields,
            files=files,
            timeout=25,
        )
        payload = response.json()
    except (httpx.HTTPError, ValueError):
        raise DeliveryError("Delivery unknown. Check the chat before retrying.") from None
    return payload


def send(token: str, chat: str, notice: Notice, message_id: int | None) -> int:
    buttons = [{"text": k, "url": v} for k, v in notice.links.items()]
    fields = {"chat_id": chat, "parse_mode": "HTML"}
    if buttons:
        fields["reply_markup"] = json.dumps({"inline_keyboard": [buttons]})
    if message_id:
        fields["message_id"] = str(message_id)
    if notice.photo:
        method = "editMessageCaption" if message_id else "sendPhoto"
        result = request(
            token,
            method,
            {**fields, "caption": notice.text},
            None if message_id else notice.photo,
        )
        if result.get("ok"):
            return result["result"]["message_id"]
        if message_id or result.get("error_code") != 400:
            raise DeliveryError(result.get("description", "Telegram rejected photo"))
    method = "editMessageText" if message_id else "sendMessage"
    result = request(token, method, {**fields, "text": notice.text})
    if not result.get("ok"):
        raise DeliveryError(result.get("description", "Telegram rejected message"))
    return result["result"]["message_id"]


def deliver(folder: Path, delivery: Delivery, message_id: int | None) -> dict:
    key, notice, private = delivery.key, delivery.notice, delivery.private
    if message_id:
        key += f"/{message_id}/{notice.text}/{notice.links}"
    chat = os.environ["TELEGRAM_PR_CHAT_ID" if private else "TELEGRAM_CHAT_ID"]
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    if private and chat == os.getenv("TELEGRAM_CHAT_ID"):
        raise DeliveryError("Provide a separate review chat")
    folder.mkdir(exist_ok=True, parents=True)
    identity = sha256(f"{chat}/{key}".encode()).hexdigest()
    receipt = folder / f"{identity}.json"
    try:
        with receipt.open("x") as handle:
            handle.write('{"state":"pending"}')
    except FileExistsError:
        previous = json.loads(receipt.read_text())
        if previous["state"] != "sent":
            raise DeliveryError(
                "Pending receipt. Reconcile delivery with Telegram before retrying."
            ) from None
        return previous
    mid = send(token, chat, notice, message_id)
    record = {"state": "sent", "message_id": mid}
    temp = receipt.with_suffix(".tmp")
    temp.write_text(json.dumps(record))
    temp.replace(receipt)
    return record
