"""Практична робота PP-P04. Варіант 02: Журнал застосунку.

Реалізуйте чотири функції за карткою варіанта. Введення й виведення — лише в блоці __main__.
"""

from pathlib import Path
import re

_TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d$")
_VALID_LEVELS = {"DEBUG", "INFO", "WARN", "ERROR"}


def parse_entry(line: str) -> dict | None:
    """Розбирає один рядок журналу; повертає словник або None для некоректного рядка."""
    stripped = line.rstrip("\r\n")
    if not stripped:
        return None

    parts = stripped.split(maxsplit=2)
    if len(parts) < 3:
        return None

    time_str, level, message = parts
    if not _TIME_RE.match(time_str):
        return None
    if level not in _VALID_LEVELS:
        return None
    if not message.strip():
        return None

    return {
        "time": time_str,
        "level": level,
        "message": message,
    }


def read_entries(path: str) -> tuple[list[dict], int]:
    """Читає файл рядками (with, utf-8); повертає (записи, кількість_некоректних)."""
    entries: list[dict] = []
    skipped = 0

    with open(path, encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue
            parsed = parse_entry(line)
            if parsed is None:
                skipped += 1
            else:
                entries.append(parsed)

    return entries, skipped


def build_report(entries: list[dict], skipped: int) -> str:
    """Формує звіт за шаблоном картки."""
    counts = {"DEBUG": 0, "INFO": 0, "WARN": 0, "ERROR": 0}
    error_times: list[str] = []

    for entry in entries:
        level = entry["level"]
        if level in counts:
            counts[level] += 1
        if level == "ERROR":
            error_times.append(entry["time"])

    lines = [
        f"Записів: {len(entries)}",
        f"DEBUG: {counts['DEBUG']}",
        f"INFO: {counts['INFO']}",
        f"WARN: {counts['WARN']}",
        f"ERROR: {counts['ERROR']}",
    ]

    if error_times:
        lines.append(f"Перша помилка: {error_times[0]}")
        lines.append(f"Остання помилка: {error_times[-1]}")
    else:
        lines.append("Помилок немає")

    lines.append(f"Некоректних рядків: {skipped}")
    return "\n".join(lines)


def process(path: str) -> str:
    """Читає файл і повертає звіт; для відсутнього файла — повідомлення про помилку."""
    file_path = Path(path)
    if not file_path.is_file():
        return f"Помилка: файл '{path}' не знайдено"

    try:
        entries, skipped = read_entries(str(file_path))
    except OSError as exc:
        return f"Помилка читання файла: {exc}"

    return build_report(entries, skipped)


if __name__ == "__main__":
    print(process(input("Введіть шлях до файла журналу: ")))
