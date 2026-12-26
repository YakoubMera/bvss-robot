from flask import Flask, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import re

app = Flask(__name__)
CORS(app)

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

def extraire_eur_ligne(soup, min_v=1.48, max_v=1.68):
    for row in soup.find_all(["tr", "div", "li"]):
        txt = row.get_text(" ", strip=True).upper()
        if len(txt) > 120:
            continue
        if ("EUR" in txt or "EURO" in txt) and "GBP" not in txt and "CHF" not in txt:
            nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", txt)]
            valides = [x for x in nums if min_v <= x <= max_v]
            if valides:
                return max(valides)
    return 0.0

def lire_atlas():
    try:
        r = requests.get("https://atlasfx.ca/", headers=HEADERS, timeout=10)
        return extraire_eur_ligne(BeautifulSoup(r.text, "html.parser"))
    except Exception:
        return 0.0

def lire_nour():
    try:
        r = requests.get("https://nourfx.com/en/rates", headers=HEADERS, timeout=10)
        return extraire_eur_ligne(BeautifulSoup(r.text, "html.parser"))
    except Exception:
        return 0.0

def lire_lucky_chan():
    try:
        r = requests.get("https://luckychan.ca/taux.php", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        lignes_taux = []
        for row in soup.find_all("tr"):
            txt = row.get_text(" ", strip=True)
            nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+\.\d{4}", txt)]
            if len(nums) >= 2:
                lignes_taux.append(nums)
        if len(lignes_taux) >= 2:
            return lignes_taux[1][1]
    except Exception:
        pass
    return 0.0

def lire_globex():
    try:
        r = requests.get("https://globex2000.ca/", headers=HEADERS, timeout=10)
        return extraire_eur_ligne(BeautifulSoup(r.text, "html.parser"))
    except Exception:
        return 0.0

def lire_devises_quebec():
    try:
        r = requests.get("https://devises-quebec.com/taux-de-change/", headers=HEADERS, timeout=10)
        return extraire_eur_ligne(BeautifulSoup(r.text, "html.parser"))
    except Exception:
        return 0.0

def lire_sharif():
    for url in ["https://sharifxchange.com/en/exchange-rate/", "https://sharifxchange.com/taux-de-change/"]:
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            soup = BeautifulSoup(r.text, "html.parser")
            for row in soup.find_all(["tr", "div"]):
                txt = row.get_text(" ", strip=True)
                if ("EUR" in txt.upper() or "EURO" in txt.upper()) and "GBP" not in txt.upper():
                    m = re.search(r"(?<!debit)\b(?:Sell|Vente)\s*:\s*(\d+[.,]\d+)", txt, re.IGNORECASE)
                    if m:
                        val = float(m.group(1).replace(",", "."))
                        if 1.45 <= val <= 1.75:
                            return val
        except Exception:
            pass
    return 0.0

def lire_yap():
    # Tente de lire l'API interne ou les scripts de données de https://yap.cx/
    try:
        r = requests.get("https://yap.cx/", headers=HEADERS, timeout=10)
        html = r.text
        # 1. Recherche directe dans les données embarquées (Gatsby / page-data / JSON)
        m = re.search(r'"EUR"[^}]{0,300}?"sell"\s*:\s*(\d+\.\d+)', html, re.IGNORECASE)
        if m:
            val = float(m.group(1))
            if 1.45 <= val <= 1.75:
                return val
        # 2. Recherche via les endpoints JSON courants de Gatsby / YAP
        for api_url in [
            "https://yap.cx/page-data/index/page-data.json",
            "https://yap.cx/page-data/rates/page-data.json",
            "https://api.yap.cx/rates",
            "https://yap.cx/api/rates"
        ]:
            try:
                ra = requests.get(api_url, headers=HEADERS, timeout=6)
                if ra.status_code == 200:
                    m2 = re.search(r'"EUR"[^}]{0,300}?(?:sell|weSell|rate)["']?\s*:\s*["']?(\d+\.\d+)', ra.text, re.IGNORECASE)
                    if m2:
                        val = float(m2.group(1))
                        if 1.45 <= val <= 1.75:
                            return val
            except Exception:
                continue
    except Exception:
        pass
    return 0.0

def lire_click():
    for url in ["https://clickexchange.ca/en/exchange-rates", "https://clickexchange.ca/en"]:
        try:
            r = requests.get(url, headers=HEADERS, timeout=10)
            val = extraire_eur_ligne(BeautifulSoup(r.text, "html.parser"))
            if val > 0:
                return val
        except Exception:
            pass
    return 0.0

def lire_orbit():
    return 0.0

def lire_forex_algerie():
    cad_achat, eur_vente = 0.0, 0.0
    try:
        r = requests.get("http://www.forexalgerie.com/", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all("tr"):
            txt = row.get_text(" ", strip=True).upper()
            nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", txt)]
            if ("CANADIEN" in txt or "CAD" in txt) and cad_achat == 0.0:
                valides = [x for x in nums if 140 <= x <= 220]
                if valides:
                    cad_achat = min(valides)
            if "EURO" in txt and eur_vente == 0.0:
                valides = [x for x in nums if 220 <= x <= 320]
                if valides:
                    eur_vente = max(valides)
    except Exception:
        pass
    return cad_achat, eur_vente

def lire_exchangedz():
    cad_achat, eur_vente = 0.0, 0.0
    try:
        r_eur = requests.get("https://www.exchangedz.com/fr/taux/eur-vers-dzd", headers=HEADERS, timeout=10)
        m_eur = re.search(r"Vente\s*[:\-]?\s*(\d+[.,]\d+|\d{3})", r_eur.text, re.IGNORECASE)
        if m_eur:
            eur_vente = float(m_eur.group(1).replace(",", "."))
        else:
            nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", r_eur.text)]
            valides = [x for x in nums if 250 <= x <= 310]
            if valides:
                eur_vente = max(set(valides), key=valides.count)
    except Exception:
        pass

    try:
        r_cad = requests.get("https://www.exchangedz.com/fr/taux/cad-vers-dzd", headers=HEADERS, timeout=10)
        m_cad = re.search(r"Achat\s*[:\-]?\s*(\d+[.,]\d+|\d{3})", r_cad.text, re.IGNORECASE)
        if m_cad:
            cad_achat = float(m_cad.group(1).replace(",", "."))
        else:
            nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", r_cad.text)]
            valides = [x for x in nums if 155 <= x <= 205]
            if valides:
                cad_achat = min(valides)
    except Exception:
        pass
    return cad_achat, eur_vente

def lire_square_algerie():
    cad_achat, eur_vente = 0.0, 0.0
    try:
        r = requests.get("https://squarealgerie.com/", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all("tr"):
            txt = row.get_text(" ", strip=True).upper()
            if ("DOLLAR CANADIEN" in txt or ("CAD" in txt and "C$" in txt)) and cad_achat == 0.0:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", txt)]
                valides = [x for x in nums if 140 <= x <= 210]
                if len(valides) >= 2:
                    cad_achat = valides[1]
                elif valides:
                    cad_achat = valides[0]
            if ("EURO" in txt and "EUR" in txt) and eur_vente == 0.0:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", txt)]
                valides = [x for x in nums if 240 <= x <= 320]
                if valides:
                    eur_vente = valides[0]
    except Exception:
        pass
    return cad_achat, eur_vente

@app.route("/taux", methods=["GET"])
def get_taux():
    f_cad, f_eur = lire_forex_algerie()
    e_cad, e_eur = lire_exchangedz()
    s_cad, s_eur = lire_square_algerie()

    return jsonify({
        "atlasEUR": lire_atlas(),
        "nourEUR": lire_nour(),
        "luckyChanEUR": lire_lucky_chan(),
        "globexEUR": lire_globex(),
        "quebecEUR": lire_devises_quebec(),
        "sharifEUR": lire_sharif(),
        "yapEUR": lire_yap(),
        "clickEUR": lire_click(),
        "orbitEUR": lire_orbit(),
        "forexCAD": f_cad,
        "exchangeDzCAD": e_cad,
        "squareAlgCAD": s_cad,
        "forexEUR": f_eur,
        "exchangeDzEUR": e_eur,
        "squareAlgEUR": s_eur
    })

@app.route("/", methods=["GET"])
def home():
    return "Robot BvsS v14 actif !"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
