import os
import time
import feedparser
import requests

TOKEN = "8865000763:AAF8ucqOGhlRks-N28oNSMs9Yd7hcNphH4I"
CANALE = "@AbruzzoEconomia"
FILE_MEMORIA = "pubblicati.txt"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

TERRITORIO_ABRUZZO = [
    "abruzzo", "abruzzese", "abruzzesi",
    "l'aquila", "aquilano", "pescara", "pescarese",
    "chieti", "teatino", "teramo", "teramano",
    "valle peligna", "marsica", "val di sangro"
]

TEMI_ECONOMIA = [
    "economia", "economico", "economica",
    "impresa", "imprese", "azienda", "aziende",
    "bando", "bandi", "finanziamento", "finanziamenti", "contributi",
    "lavoro", "assunzioni", "occupazione", "crisi aziendale", "cassa integrazione",
    "pnrr", "zes", "fira", "camera di commercio", "confindustria", "confcommercio", "cna",
    "turismo", "export", "industria", "industriale", "commercio", "artigianato",
    "agricoltura", "agroalimentare", "energia", "rinnovabili", "infrastrutture",
    "investimenti", "pil", "mercato", "startup", "bilancio", "fatturato"
]

FEED_DIRETTI = [
    "https://www.abruzzoeconomiaonline" + ".it/feed/"
]

FEED_REGIONALI = [
    "https://www.rete8" + ".it/feed/",
    "https://www.ilpescara" + ".it/feed/",
    "https://www.ilcapoluogo" + ".it/feed/",
    "https://www.chietitoday" + ".it/feed/",
    "https://www.ilgerme" + ".it/feed/",
    "https://www.reteabruzzo" + ".com/feed/",
    "https://www.buongiornoabruzzo" + ".it/feed/"
]

FEED_NAZIONALI = [
    "https://www.ilsole24ore" + ".com/rss/italia.xml",
    "https://www.ilsole24ore" + ".com/rss/impresa-e-territori.xml",
    "https://www.ansa" + ".it/abruzzo/notizie/abruzzo_rss.xml",
    "https://www.ansa" + ".it/sito/notizie/economia/economia_rss.xml",
    "https://tg24.sky" + ".it/rss/tg24_economia.xml",
    "https://www.agenzianova" + ".com/feed/"
]

if os.path.exists(FILE_MEMORIA):
    with open(FILE_MEMORIA, "r", encoding="utf-8") as f:
        link_pubblicati = set(f.read().splitlines())
else:
    link_pubblicati = set()

def invia_notizia(titolo, link):
    url = "https://api.telegram" + f".org/bot{TOKEN}/sendMessage"
    testo = f"📈 <b>{titolo}</b>\n\n👉 <a href='{link}'>Leggi l'articolo completo</a>"
    dati = {
        "chat_id": CANALE,
        "text": testo,
        "parse_mode": "HTML"
    }
    for tentativo in range(3):
        try:
            risposta = requests.post(url, data=dati, timeout=20)
            if risposta.status_code == 200:
                return True
            print(f"Risposta Telegram {risposta.status_code}: {risposta.text}")
        except Exception as e:
            print(f"Tentativo {tentativo + 1} fallito: {e}")
            time.sleep(2)
    return False

def estrai_testo_completo(notizia):
    parti = [
        notizia.get("title", ""),
        notizia.get("summary", "")
    ]
    if "content" in notizia:
        for blocco in notizia.content:
            parti.append(blocco.get("value", ""))
    return " ".join(parti).lower()

def match_economia(testo):
    return any(parola in testo for parola in TEMI_ECONOMIA)

def match_abruzzo(testo):
    return any(luogo in testo for luogo in TERRITORIO_ABRUZZO)

def processa_feed(url, livello_filtro="nessuno"):
    print(f"Controllo: {url}")
    try:
        resp = requests.get(url, headers=HEADERS, timeout=25)
        feed = feedparser.parse(resp.content)
    except Exception as e:
        print(f"Sito lento o non raggiungibile ({url}): {e}")
        return

    for notizia in reversed(feed.entries[:20]):
        if notizia.link in link_pubblicati:
            continue
        
        testo = estrai_testo_completo(notizia)

        if livello_filtro == "solo_economia":
            if not match_economia(testo):
                continue
        elif livello_filtro == "abruzzo_ed_economia":
            if not (match_abruzzo(testo) and match_economia(testo)):
                continue

        if invia_notizia(notizia.title, notizia.link):
            print(f"Inviata: {notizia.title}")
            link_pubblicati.add(notizia.link)
            with open(FILE_MEMORIA, "a", encoding="utf-8") as f:
                f.write(notizia.link + "\n")
            time.sleep(3)

for url in FEED_DIRETTI:
    processa_feed(url, livello_filtro="nessuno")

for url in FEED_REGIONALI:
    processa_feed(url, livello_filtro="solo_economia")

for url in FEED_NAZIONALI:
    processa_feed(url, livello_filtro="abruzzo_ed_economia")
