#!/usr/bin/env python3
"""
Rode este script para descobrir seu TELEGRAM_CHAT_ID.

Passos:
1. Configure TELEGRAM_BOT_TOKEN em config.py
2. Abra o Telegram e envie qualquer mensagem pro seu bot
3. Rode: python3 get_chat_id.py
4. Copie o chat_id que aparecer e cole em config.py
"""

import requests
from config import TELEGRAM_BOT_TOKEN

url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
r = requests.get(url, timeout=10)
data = r.json()

if not data.get("ok"):
    print("❌ Token inválido ou bot não configurado.")
    print(data)
    exit(1)

results = data.get("result", [])
if not results:
    print("⚠️  Nenhuma mensagem encontrada.")
    print("👉 Abra o Telegram, envie qualquer mensagem pro seu bot e rode de novo.")
    exit(0)

for update in results:
    msg = update.get("message") or update.get("channel_post", {})
    chat = msg.get("chat", {})
    chat_id = chat.get("id")
    chat_name = chat.get("first_name") or chat.get("title") or chat.get("username", "?")
    print(f"✅ Chat encontrado: {chat_name}  →  chat_id = {chat_id}")
    print(f'\nCole em config.py:\n  TELEGRAM_CHAT_ID = "{chat_id}"')
    break
