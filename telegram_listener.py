import os
import io
import base64
import asyncio
import aiohttp
from telethon import TelegramClient, events
from telethon.sessions import StringSession

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]
STRING_SESSION = os.environ["STRING_SESSION"]
TARGET_CHAT_ID = int(os.environ["TARGET_CHAT_ID"])
N8N_WEBHOOK_URL = os.environ["N8N_WEBHOOK_URL"]

client = TelegramClient(StringSession(STRING_SESSION), API_ID, API_HASH)


@client.on(events.NewMessage(chats=TARGET_CHAT_ID))
async def handle_new_message(event):
    msg = event.message
    text = msg.message or ""
    is_reply = bool(msg.is_reply)
    image_b64 = ""

    if msg.photo:
        buf = io.BytesIO()
        await client.download_media(msg.photo, file=buf)
        image_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

    payload = {
        "text": text,
        "is_reply": is_reply,
        "image_base64": image_b64,
    }

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(N8N_WEBHOOK_URL, json=payload, timeout=15) as resp:
                print(f"Sent to n8n | Status: {resp.status} | Reply: {is_reply}")
    except Exception as e:
        print(f"Webhook error: {e}")


async def main():
    await client.start()
    print(f"Listening to Chat ID: {TARGET_CHAT_ID}")
    await client.run_until_disconnected()


if __name__ == "__main__":
    asyncio.run(main())
