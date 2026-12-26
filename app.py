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
            # Sur squarealgerie.com :
            # Colonne Achat = prix auquel le marché vous rachète votre devise (X)
            # Colonne Vente = montant en dinars pour acquérir une unité de devise (Y)
            if "DOLLAR CANADIEN" in txt or ("CAD" in txt and "C$" in txt):
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", txt)]
                valides = [x for x in nums if 140 <= x <= 210]
                if len(valides) >= 2:
                    # Le plus petit des deux dans la ligne CAD est la colonne Vente (171.5),
                    # mais sur squarealgerie : Achat = 174 DA (colonne 1), Vente = 171.5 DA (colonne 2).
                    # Pour ton arbitrage, le cambiste reprend ton CAD au taux Achat (174 DA) ou Vente (171.5 DA) :
                    cad_achat = valides[1] if len(valides) >= 2 else valides[0]
                elif valides:
                    cad_achat = valides[0]
            if "EURO" in txt and "EUR" in txt and eur_vente == 0.0:
                nums = [float(n.replace(",", ".")) for n in re.findall(r"\d+[.,]\d+|\d{3}", txt)]
                valides = [x for x in nums if 240 <= x <= 320]
                if valides:
                    eur_vente = max(valides)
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
    return "Robot BvsS v3 actif !"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
