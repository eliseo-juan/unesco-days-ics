#!/usr/bin/env python3
"""
Raspa https://www.unesco.org/es/days/list y actualiza data/dias.json.

Requiere: pip install playwright && playwright install chromium

Uso:
    python scripts/scrape_unesco.py           # actualiza dias.json
    python scripts/scrape_unesco.py --dry-run # muestra resultado sin guardar
"""

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_FILE = ROOT / "data" / "dias.json"
URL = "https://www.unesco.org/es/days/list"

MONTH_ES = {
    "enero": 1, "febrero": 2, "marzo": 3, "abril": 4,
    "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
    "septiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12,
}

# Patrón: "23 de abril" o "23 abril"
DATE_PATTERN = re.compile(
    r"(\d{1,2})\s+(?:de\s+)?(" + "|".join(MONTH_ES.keys()) + r")",
    re.IGNORECASE,
)


def parse_date(text: str) -> tuple[int, int] | None:
    """Extrae (mes, día) de un string con fecha en español."""
    m = DATE_PATTERN.search(text.lower())
    if not m:
        return None
    day = int(m.group(1))
    month = MONTH_ES[m.group(2)]
    return month, day


def scrape() -> list[dict]:
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("❌ Playwright no instalado. Ejecuta:")
        print("   pip install playwright && playwright install chromium")
        sys.exit(1)

    days = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()

        print(f"🌐 Cargando {URL} ...")
        page.goto(URL, wait_until="networkidle", timeout=30000)

        # Esperar a que cargue el contenido dinámico
        page.wait_for_timeout(2000)

        # Buscar todos los elementos que contengan días
        # La estructura de UNESCO usa tarjetas/artículos con fecha y nombre
        items = page.query_selector_all("article, .card, .day-item, [class*='day']")

        if not items:
            # Fallback: buscar por texto con fecha
            items = page.query_selector_all("li, .item")

        print(f"   Encontrados {len(items)} elementos candidatos...")

        seen = set()
        for item in items:
            text = item.inner_text().strip()
            if not text:
                continue

            date_result = parse_date(text)
            if not date_result:
                continue

            month, day = date_result

            # El nombre del día suele estar en el texto limpio sin la fecha
            name = DATE_PATTERN.sub("", text).strip(" \n,.-")
            name = re.sub(r"\s+", " ", name).strip()

            if not name or len(name) < 5:
                continue

            # URL del día individual
            link = item.query_selector("a")
            url = link.get_attribute("href") if link else ""
            if url and url.startswith("/"):
                url = "https://www.unesco.org" + url

            key = (month, day, name[:30])
            if key in seen:
                continue
            seen.add(key)

            days.append({
                "month": month,
                "day": day,
                "name": name,
                "url": url or f"https://www.unesco.org/es/days",
            })

        browser.close()

    days_sorted = sorted(days, key=lambda d: (d["month"], d["day"]))
    return days_sorted


def load_existing() -> list[dict]:
    if DATA_FILE.exists():
        with open(DATA_FILE, encoding="utf-8") as f:
            return json.load(f)
    return []


def save(days: list[dict]):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(days, f, ensure_ascii=False, indent=2)
    print(f"✅ Guardado: {DATA_FILE} ({len(days)} eventos)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true",
                        help="Muestra resultado sin guardar")
    parser.add_argument("--merge", action="store_true",
                        help="Combina con datos existentes en lugar de reemplazar")
    args = parser.parse_args()

    scraped = scrape()

    if not scraped:
        print("⚠️  No se encontraron días. La estructura del HTML puede haber cambiado.")
        print("   Prueba a actualizar días.json manualmente o con el prompt LLM.")
        sys.exit(1)

    if args.merge:
        existing = load_existing()
        existing_keys = {(d["month"], d["day"], d["name"][:30]) for d in existing}
        new_days = [d for d in scraped
                    if (d["month"], d["day"], d["name"][:30]) not in existing_keys]
        final = sorted(existing + new_days, key=lambda d: (d["month"], d["day"]))
        print(f"   {len(new_days)} días nuevos añadidos al calendario existente.")
    else:
        final = scraped
        print(f"   {len(final)} días encontrados.")

    if args.dry-run:
        print(json.dumps(final, ensure_ascii=False, indent=2))
    else:
        save(final)
        print("\n▶ Ahora ejecuta: python scripts/generate_ics.py")


if __name__ == "__main__":
    main()
