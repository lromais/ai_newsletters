#!/usr/bin/env python3
"""
HuggingFace Papers Digest
Busca os papers do dia, traduz com Ollama e envia pro Telegram.
"""

import requests
import json
import sys
from datetime import datetime
from config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, OLLAMA_MODEL, OLLAMA_URL, MAX_PAPERS


# ─────────────────────────────────────────
# 1. BUSCAR PAPERS DO HUGGINGFACE
# ─────────────────────────────────────────

def fetch_papers() -> list[dict]:
    """Busca os papers do dia na API do HuggingFace."""
    today = datetime.now().strftime("%Y-%m-%d")
    url = f"https://huggingface.co/api/daily_papers?date={today}"

    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; HFDigestBot/1.0)",
        "Accept": "application/json",
    }

    print(f"📡 Buscando papers de {today}...")
    response = requests.get(url, headers=headers, timeout=20)
    response.raise_for_status()

    papers = response.json()
    print(f"✅ {len(papers)} papers encontrados.")
    return papers[:MAX_PAPERS]


# ─────────────────────────────────────────
# 2. TRADUZIR COM OLLAMA
# ─────────────────────────────────────────

def translate_with_ollama(text: str) -> str:
    """Envia texto para o Ollama traduzir e resumir em português."""
    prompt = f"""Você é um assistente especializado em IA e ML. 
Traduza e resuma o seguinte abstract de paper científico para o português brasileiro.
Seja claro e conciso. Mantenha termos técnicos importantes em inglês entre parênteses quando necessário.
Responda APENAS com a tradução/resumo, sem frases introdutórias.

Abstract:
{text}"""

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
    }

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["response"].strip()


# ─────────────────────────────────────────
# 3. FORMATAR MENSAGEM
# ─────────────────────────────────────────

def format_paper(paper: dict, index: int, translated_abstract: str) -> str:
    """Formata um paper para envio no Telegram (suporta Markdown)."""
    info = paper.get("paper", {})

    title = info.get("title", "Sem título")
    arxiv_id = info.get("id", "")
    upvotes = paper.get("numComments", 0)
    authors = info.get("authors", [])
    author_names = ", ".join(a.get("name", "") for a in authors[:3])
    if len(authors) > 3:
        author_names += f" +{len(authors) - 3}"

    arxiv_url = f"https://arxiv.org/abs/{arxiv_id}" if arxiv_id else ""
    hf_url = f"https://huggingface.co/papers/{arxiv_id}" if arxiv_id else ""

    lines = [
        f"*{index}. {title}*",
        f"👥 {author_names}" if author_names else "",
        f"💬 {upvotes} upvotes" if upvotes else "",
        "",
        f"📝 {translated_abstract}",
        "",
        f"🔗 [HuggingFace]({hf_url}) | [arXiv]({arxiv_url})" if arxiv_url else "",
    ]

    return "\n".join(line for line in lines if line != "" or lines.index(line) not in [1, 2])


# ─────────────────────────────────────────
# 4. ENVIAR PELO TELEGRAM
# ─────────────────────────────────────────

def send_telegram(text: str) -> bool:
    """Envia mensagem para o chat do Telegram."""
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": text,
        "parse_mode": "Markdown",
        "disable_web_page_preview": True,
    }
    response = requests.post(url, json=payload, timeout=15)
    return response.ok


# ─────────────────────────────────────────
# 5. MAIN
# ─────────────────────────────────────────

def main():
    today_str = datetime.now().strftime("%d/%m/%Y")

    # Cabeçalho
    header = (
        f"🤖 *HuggingFace Papers — {today_str}*\n"
        f"Top {MAX_PAPERS} papers do dia, traduzidos com `{OLLAMA_MODEL}`\n"
        f"{'─' * 30}"
    )
    print("📨 Enviando cabeçalho...")
    send_telegram(header)

    # Buscar papers
    try:
        papers = fetch_papers()
    except Exception as e:
        error_msg = f"❌ Erro ao buscar papers: {e}"
        print(error_msg)
        send_telegram(error_msg)
        sys.exit(1)

    if not papers:
        send_telegram("ℹ️ Nenhum paper encontrado hoje.")
        return

    # Processar cada paper
    for i, paper in enumerate(papers, start=1):
        info = paper.get("paper", {})
        title = info.get("title", "Sem título")
        abstract = info.get("summary", info.get("abstract", "Abstract não disponível."))

        print(f"\n[{i}/{len(papers)}] {title[:60]}...")

        # Traduzir
        try:
            print("  🔄 Traduzindo com Ollama...")
            translated = translate_with_ollama(abstract)
        except Exception as e:
            print(f"  ⚠️  Erro no Ollama: {e}")
            translated = f"_(Erro ao traduzir: {e})_"

        # Formatar e enviar
        message = format_paper(paper, i, translated)
        success = send_telegram(message)
        print(f"  {'✅ Enviado' if success else '❌ Falha ao enviar'} no Telegram.")

    # Rodapé
    footer = f"✅ Digest concluído! {len(papers)} papers enviados."
    send_telegram(footer)
    print(f"\n{footer}")


if __name__ == "__main__":
    main()
