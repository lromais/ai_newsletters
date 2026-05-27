# 📰 HuggingFace Papers Digest

Busca os papers do dia do HuggingFace, traduz com seu LLM local (Ollama) e envia pelo Telegram.

---

## 🚀 Setup (5 minutos)

### 1. Instale as dependências

```bash
pip install requests beautifulsoup4
```

### 2. Crie o bot no Telegram

1. Abra o Telegram e procure por **@BotFather**
2. Envie `/newbot` e siga as instruções
3. Copie o **token** que ele te der

### 3. Descubra seu Chat ID

1. Cole o token em `config.py` no campo `TELEGRAM_BOT_TOKEN`
2. Abra o Telegram e **envie qualquer mensagem** pro seu novo bot
3. Rode:
   ```bash
   python3 get_chat_id.py
   ```
4. Copie o `chat_id` que aparecer

### 4. Configure o `config.py`

```python
TELEGRAM_BOT_TOKEN = "7123456789:AAF..."   # token do BotFather
TELEGRAM_CHAT_ID   = "123456789"           # do get_chat_id.py
OLLAMA_MODEL       = "llama3"              # modelo instalado no Ollama
MAX_PAPERS         = 8                     # quantos papers por dia
```

### 5. Verifique se o Ollama está rodando

```bash
ollama serve          # se não estiver rodando ainda
ollama list           # para ver os modelos instalados
```

### 6. Rode!

```bash
python3 hf_digest.py
```

---

## 📁 Estrutura

```
hf-digest/
├── hf_digest.py      # script principal
├── config.py         # suas configurações
├── get_chat_id.py    # helper para achar o chat_id
└── README.md
```

---

## ⏰ Automatizar com cron (opcional)

Para rodar todo dia às 9h, adicione ao crontab (`crontab -e`):

```
0 9 * * * cd /caminho/para/hf-digest && python3 hf_digest.py >> digest.log 2>&1
```

---

## 🛠 Problemas comuns

| Problema | Solução |
|---|---|
| `403` no HuggingFace | API com rate limit, tente novamente em alguns minutos |
| `Connection refused` no Ollama | Rode `ollama serve` antes |
| Mensagem não chega | Verifique token e chat_id; envie uma msg pro bot primeiro |
| Tradução lenta | Normal para LLMs locais. `llama3` leva ~10s por paper |
