# 📅 Días Internacionales UNESCO — Calendario ICS

Calendario ICS con los días internacionales y mundiales según UNESCO/ONU, **en español**, actualizable una vez al año.

Suscríbete directamente en Home Assistant, Google Calendar, Apple Calendar o cualquier app compatible con ICS.

---

## 🔗 URL de suscripción

```
https://raw.githubusercontent.com/TU_USUARIO/unesco-days-ics/main/calendario.ics
```

> Sustituye `TU_USUARIO` por tu usuario de GitHub.

---

## 📁 Estructura

```
├── calendario.ics          ← El calendario listo para suscribir (no editar a mano)
├── data/
│   └── dias.json           ← Fuente de datos — edita aquí
└── scripts/
    ├── generate_ics.py     ← Genera calendario.ics desde dias.json
    └── scrape_unesco.py    ← Raspa la web de UNESCO para actualizar dias.json
```

---

## 🔄 Flujo de actualización anual

### Opción A — Scraper automático (requiere Playwright)

```bash
pip install playwright
playwright install chromium

python scripts/scrape_unesco.py          # actualiza dias.json
python scripts/generate_ics.py           # regenera calendario.ics

git add data/dias.json calendario.ics
git commit -m "chore: actualizar días internacionales $(date +%Y)"
git push
```

### Opción B — Con un LLM (sin instalar nada)

Copia este prompt y pégalo en ChatGPT / Claude:

```
Eres un asistente de datos. Necesito un JSON con los días internacionales
y mundiales reconocidos por UNESCO/ONU para el año actual, en español.

Formato exacto (array JSON):
[
  { "month": 4, "day": 23, "name": "Día Mundial del Libro y del Derecho de Autor", "url": "https://www.unesco.org/es/days/book" },
  ...
]

Incluye todos los días que aparecen en https://www.unesco.org/es/days/list
Ordénalos por mes y día. Solo el JSON, sin explicaciones.
```

Pega la respuesta en `data/dias.json`, luego:

```bash
python scripts/generate_ics.py
git add data/dias.json calendario.ics
git commit -m "chore: actualizar días internacionales $(date +%Y)"
git push
```

### Opción C — Manual

Edita `data/dias.json` directamente con cualquier editor.
Cada entrada tiene este formato:

```json
{ "month": 4, "day": 23, "name": "Día Mundial del Libro y del Derecho de Autor", "url": "https://www.unesco.org/es/days/book" }
```

---

## 🏠 Añadir a Home Assistant

En `configuration.yaml`:

```yaml
# No necesitas nada especial — usa la integración nativa iCalendar
```

En Settings → Integrations → Add Integration → **"iCalendar"**:
- URL: `https://raw.githubusercontent.com/TU_USUARIO/unesco-days-ics/main/calendario.ics`

O si prefieres añadirlo como fuente en tu automatización:

```yaml
{% set dia_especial = state_attr('calendar.dias_internacionales_unesco', 'message') %}
```

---

## 🛠 Requisitos

```bash
# Solo para generate_ics.py (sin dependencias externas)
python 3.11+

# Solo para scrape_unesco.py
pip install playwright
playwright install chromium
```

---

## 📝 Licencia

MIT — Los datos son de dominio público (UNESCO/ONU).
