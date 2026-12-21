"""Собрать data/courses.json для сайта из НАСТОЯЩЕГО каталога бота.

Источник правды — 34_Бот_курсы/каталог_курсов.ПРОДУКТЫ и навигация.
Никаких значений руками: названия, цены, сроки, нагрузка, для_кого, что_входит
берутся из кода бота. Картинки сайта (img/cNN.jpg) подбираются по номеру курса.

Запуск:
  env -u PYTHONPATH 34_Бот_курсы/.venv/Scripts/python.exe -X utf8 \
       "2026-11-25/ЗАДАЧА-DEXI-PAGES/build/_собрать_courses_js.py"
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ЗДЕСЬ = Path(__file__).resolve().parent
КОРЕНЬ = ЗДЕСЬ.parents[2]
БОТ = КОРЕНЬ / "34_Бот_курсы"
sys.path.insert(0, str(БОТ))

import каталог_курсов as К  # noqa: E402
import навигация as Н       # noqa: E402
import config                # noqa: E402

# Группы бота → категории сайта (id категорий сайта: adults/student/market).
ГРУППА_КАТ = {"взрослые": "adults", "студенты": "student", "маркетплейс": "market"}
КАТЕГОРИИ = [
    {"id": "adults", "title": "Для взрослых"},
    {"id": "student", "title": "Я студент"},
    {"id": "market", "title": "Маркетплейсы и Китай"},
]


def чистый_текст(текст: str) -> str:
    """Убираем HTML-теги из текста каталога (на сайте это обычный текст)."""
    import re
    return re.sub(r"<[^>]+>", "", текст or "").replace("\u200b", "").strip()


def _свободно() -> int:
    """Свободные места = факт из бота (оплаченные заявки), не выдумка.

    Источник — facts.seats_left() (storage.seats_left), тот же счётчик,
    что бот показывает в своих экранах. Если база недоступна — 0, а не
    «undefined» на странице.
    """
    try:
        import facts
        return int(facts.seats_left())
    except Exception:
        return 0


def main() -> int:
    курсы = []
    for п in sorted(К.ПРОДУКТЫ, key=lambda x: К.номер(x["id"])):
        номер = int(К.номер(п["id"]))
        цена = п.get("цена")
        курсы.append({
            "n": номер,
            "title": чистый_текст(п["короткое"]),
            "full": чистый_текст(п["название"]),
            "price": цена if (цена or 0) > 0 else None,
            "duration": п["длительность"],
            "load": п["нагрузка"],
            "cats": [ГРУППА_КАТ[п["группа"]]],
            "summary": чистый_текст(п.get("для_кого", "")),
            "audience": чистый_текст(п.get("для_кого", "")),
            "outcomes": [чистый_текст(x) for x in п.get("что_входит", ())],
            "img": f"img/c{номер:02d}.jpg",
            "flagship": п["id"] == "agent",
            "confirmed": True,
        })

    данные = {
        "_note": "Собрано из каталога бота 15.12.2026: каталог_курсов.ПРОДУКТЫ. "
                 "Цены и названия не правятся руками — только через каталог.",
        "bot": {"username": "DEXI_agents_bot",
                "url": "https://t.me/DEXI_agents_bot"},
        "seats": {"total": config.SEATS_TOTAL, "free": _свободно(),
                  "note": "по оплаченным заявкам"},
        "legal": {"line": ""},
        "categories": КАТЕГОРИИ,
        "cats_confirmed": True,
        "free_lesson": {
            "title": "Расчёт маржи за 30 секунд",
            "text": "Бесплатный мини-урок: посчитайте, сколько реально остаётся "
                    "с продажи товара на маркетплейсе.",
            "img": "img/free-margin.jpg",
            "payload": "site_margin",
        },
        "courses": курсы,
    }
    out = ЗДЕСЬ / "data" / "courses.json"
    out.write_text(json.dumps(данные, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8")
    print(f"курсов: {len(курсы)} → {out}")
    for к in курсы:
        print(f"  {к['n']:02d} · {к['title']} · {к['price']} · {к['duration']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
