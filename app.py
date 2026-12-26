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

def extraire_nombre(texte, min_val, max_val):
    if not texte:
        return 0.0
    nombres = re.findall(r"\d+[.,]\d+|\d+", texte)
    for n in nombres:
        try:
            val = float(n.replace(",", "."))
            if min_val <= val <= max_val:
                return val
        except ValueError:
            continue
    return 0.0

def lire_atlas():
    try:
        r = requests.get("https://atlasfx.ca/", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all(["tr", "div"]):
            txt = row.get_text(" ", strip=True).upper()
            if "EUR" in txt and ("SELL" in txt or "VENTE" in txt or "1." in txt):
                val = extraire_nombre(txt, 1.35, 1.85)
                if val > 0:
                    return val
    except Exception:
        pass
    return 0.0

def lire_nour():
    try:
        r = requests.get("https://nourfx.com/en/rates", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all("tr"):
            txt = row.get_text(" ", strip=True).upper()
            if "EUR" in txt:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", txt)]
                valides = [x for x in nums if 1.35 <= x <= 1.85]
                if valides:
                    return max(valides)
    except Exception:
        pass
    return 0.0

def lire_lucky_chan():
    try:
        r = requests.get("https://luckychan.ca/taux.php", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all("tr"):
            txt = row.get_text(" ", strip=True).upper()
            if "EUR" in txt or "EURO" in txt:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", txt)]
                valides = [x for x in nums if 1.35 <= x <= 1.85]
                if valides:
                    return max(valides)
    except Exception:
        pass
    return 0.0

def lire_globex():
    try:
        r = requests.get("https://globex2000.ca/", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all(["tr", "div", "li"]):
            txt = row.get_text(" ", strip=True).upper()
            if "EUR" in txt:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", txt)]
                valides = [x for x in nums if 1.35 <= x <= 1.85]
                if valides:
                    return max(valides)
    except Exception:
        pass
    return 0.0

def lire_devises_quebec():
    try:
        r = requests.get("https://devises-quebec.com/taux-de-change/", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all(["tr", "div"]):
            txt = row.get_text(" ", strip=True).upper()
            if "EUR" in txt:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", txt)]
                valides = [x for x in nums if 1.35 <= x <= 1.85]
                if valides:
                    return max(valides)
    except Exception:
        pass
    return 0.0

def lire_orbit():
    try:
        r = requests.get("https://orbitmoney.com/ca/en/rates", headers=HEADERS, timeout=10)
        soup = BeautifulSoup(r.text, "html.parser")
        for row in soup.find_all(["tr", "div"]):
            txt = row.get_text(" ", strip=True).upper()
            if "EUR" in txt:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+", txt)]
                valides = [x for x in nums if 1.35 <= x <= 1.85]
                if valides:
                    return max(valides)
    except Exception:
        pass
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
        m_eur = re.search(r"Vente\s*(\d+[.,]\d+|\d{3})", r_eur.text, re.IGNORECASE)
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
        m_cad = re.search(r"Achat\s*(\d+[.,]\d+|\d{3})", r_cad.text, re.IGNORECASE)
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
        texte_complet = soup.get_text(" ", strip=True).upper()
        # Sur squarealgerie, format "EUR 279/277 DA" -> 279 = achat client, 277 = vente client (ou inverse selon sens)
        m_eur = re.search(r"EUR\s*(\d+[.,]?\d*)\s*/\s*(\d+[.,]?\d*)", texte_complet)
        if m_eur:
            v1 = float(m_eur.group(1).replace(",", "."))
            v2 = float(m_eur.group(2).replace(",", "."))
            # Vente de l'euro au Square (prix le plus élevé pour acheter 1 EUR en DA)
            eur_vente = max(v1, v2)
        m_cad = re.search(r"CAD\s*(\d+[.,]?\d*)\s*/\s*(\d+[.,]?\d*)", texte_complet)
        if m_cad:
            c1 = float(m_cad.group(1).replace(",", "."))
            c2 = float(m_cad.group(2).replace(",", "."))
            cad_achat = min(c1, c2)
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
    return "Robot BvsS v2 actif !"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
