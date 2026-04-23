#!/usr/bin/env python3
"""
Genera calendario.ics a partir de data/dias.json.
Uso: python scripts/generate_ics.py
"""

import json
import uuid
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
DATA_FILE = ROOT / "data" / "dias.json"
OUTPUT_FILE = ROOT / "calendario.ics"


def load_days() -> list[dict]:
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


def make_uid(month: int, day: int, name: str) -> str:
    slug = name.lower()[:30].replace(" ", "-")
    return f"{month:02d}{day:02d}-{slug}@dias-internacionales"


def format_date(year: int, month: int, day: int) -> str:
    return f"{year}{month:02d}{day:02d}"


def build_vevent(entry: dict, year: int) -> str:
    month = entry["month"]
    day = entry["day"]
    name = entry["name"]
    url = entry.get("url", "")

    dtstart = format_date(year, month, day)
    # All-day events: DTEND is next day
    next_date = date(year, month, day)
    import datetime as dt
    next_day = next_date + dt.timedelta(days=1)
    dtend = f"{next_day.year}{next_day.month:02d}{next_day.day:02d}"

    dtstamp = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    uid = make_uid(month, day, name)

    lines = [
        "BEGIN:VEVENT",
        f"UID:{uid}",
        f"DTSTAMP:{dtstamp}",
        f"DTSTART;VALUE=DATE:{dtstart}",
        f"DTEND;VALUE=DATE:{dtend}",
        "RRULE:FREQ=YEARLY",
        f"SUMMARY:{name}",
        "CATEGORIES:Día Internacional",
    ]
    if url:
        lines.append(f"URL:{url}")
    lines.append("END:VEVENT")
    return "\r\n".join(lines)


def build_ics(days: list[dict]) -> str:
    year = date.today().year
    now = datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

    header = "\r\n".join([
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//Eliseo//Dias Internacionales UNESCO//ES",
        "CALSCALE:GREGORIAN",
        "METHOD:PUBLISH",
        "X-WR-CALNAME:Días Internacionales UNESCO",
        "X-WR-CALDESC:Días internacionales y mundiales según UNESCO/ONU en español",
        "X-WR-TIMEZONE:Europe/Madrid",
        f"X-PUBLISHED-TTL:P1D",
    ])

    vevents = "\r\n".join(build_vevent(entry, year) for entry in days)
    footer = "END:VCALENDAR"

    return f"{header}\r\n{vevents}\r\n{footer}\r\n"


def main():
    days = load_days()
    days_sorted = sorted(days, key=lambda d: (d["month"], d["day"]))
    ics_content = build_ics(days_sorted)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(ics_content)

    print(f"✅ Generado: {OUTPUT_FILE} ({len(days_sorted)} eventos)")
    print(f"   Suscríbete en HA con la URL raw de GitHub.")


if __name__ == "__main__":
    main()
