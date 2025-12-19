import requests
import pandas as pd
from urllib.parse import urljoin

BASE = "https://www.easy.cl"
BUILD_ID = "jsdFUjUzBPFiMiOJvRUl9"
PATH = "/muebles/muebles-de-comedor-y-bar/juegos-de-comedor.json"
DATA_URL = f"{BASE}/_next/data/{BUILD_ID}{PATH}"

PARAMS_BASE = {
    "department": "muebles",
    "category": "muebles-de-comedor-y-bar",
    "products": "juegos-de-comedor",
}

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Accept": "application/json,text/plain,*/*",
    "Referer": f"{BASE}/muebles/muebles-de-comedor-y-bar/juegos-de-comedor?page=1",
}

def fetch_page(page: int) -> list[dict]:
    params = dict(PARAMS_BASE)
    params["page"] = page

    r = requests.get(DATA_URL, headers=HEADERS, params=params, timeout=30)

    # Fin paginación: Easy responde 404 cuando ya no existe esa página
    if r.status_code == 404:
        return []

    r.raise_for_status()
    j = r.json()

    return (
        j.get("pageProps", {})
         .get("serverProductsResponse", {})
         .get("productList", []) or []
    )

rows = []
page = 1

while True:
    products = fetch_page(page)
    print(f"Página {page}: {len(products)} productos")

    if not products:
        break

    for p in products:
        prices = p.get("prices", {}) or {}
        rows.append({
            "productName": p.get("productName"),
            "brand": p.get("brand"),
            "normalPrice": prices.get("normalPrice"),
            "offerPrice": prices.get("offerPrice"),
            "imageUrl": p.get("imageUrl"),
            "url": urljoin(BASE, p.get("linkText", "")),
        })

    page += 1

df = pd.DataFrame(rows).drop_duplicates()
df.to_excel("easy_juegos_de_comedor.xlsx", index=False)
print(f"Excel generado: easy_juegos_de_comedor.xlsx ({len(df)} filas)")
