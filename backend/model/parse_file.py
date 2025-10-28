# идем по каждой строчке Systeme_Electric.xlsx
# для каждого элемента делаем словарь по ключам: 

# если где-то прочерк или пусто - писать пустую строчку ""
# ниже все в формате элемент header = возможные значения - тип значения
# Кол-во полюсов	=	[1P, 1P+N, 2P, 2P+PE, 3P, 3P+N, 4P] - str
# Ном. ток, А	=	[1, 6, 10, 16, 20, 25, 32, 40, 50, 63] - int
# Откл. способность, кА	=	[4.5, 6, 10] - float
# Тип кривой	=	[B, C, D] - str
# Чувствительность, мА	=	[10, 30, 100, 300] - int
# Тип ВДТ	=	[токовый, напряженческий] - str
# Селективный ВДТ	=	[Да, Нет] - bool
# Ном. рабочее напряжение расцепителя, В пер. ток	=	[230, 400] - int
# Ном. ток AC-7a, А	=	[1, 10, 16, 20] - int
# Ном. ток AC-7b, А	=	[1, 6, 10, 16] - int
# Тип контактов	=	[замкнутые, разомкнутые] - str
# Цвет/тип индикатора	=	[красный, зеленый, синий] - str
# Класс ОПН	=	[A, B, C] - str
# Максимальное рабочее напряжение Uc, В	=	[230, 400, 690] - int
# Максимальный разрядный ток Imax, кА	=	[5, 10, 25] - float
# Кол-во модулей (кратно 9 мм)	=	[1, 2, 3, 4] - int


import re
import json
from pathlib import Path
from typing import Any, Dict, List

import math
import pandas as pd


strictness_schema = [{'name': 'Кол-во полюсов', 'type': 'str', 'rule': 'equal'},
            {'name': 'Ном. ток, А', 'type': 'str', 'rule': 'equal'},
            {'name': 'Откл. способность, кА', 'type': 'str', 'rule': 'greater_or_equal'},
            {'name': 'Тип кривой', 'type': 'str', 'rule': 'equal'},
            {'name': 'Чувствительность, мА', 'type': 'str', 'rule': 'equal'},
            {'name': 'Тип ВДТ', 'type': 'str', 'rule': 'equal'},
            {'name': 'Селективный ВДТ', 'type': 'str', 'rule': 'equal'},
            {'name': 'Ном. рабочее напряжение расцепителя, В пер. ток', 'type': 'str', 'rule': 'equal'},
            {'name': 'Ном. ток AC-7a, А', 'type': 'str', 'rule': 'equal'},
            {'name': 'Ном. ток AC-7b, А', 'type': 'str', 'rule': 'equal'},
            {'name': 'Тип контактов', 'type': 'str', 'rule': 'equal'},
            {'name': 'Цвет/тип индикатора', 'type': 'str', 'rule': 'ignore'},
            {'name': 'Класс ОПН', 'type': 'str', 'rule': 'equal'},
            {'name': 'Максимальное рабочее напряжение Uc, В', 'type': 'str', 'rule': 'greater_or_equal'},
            {'name': 'Максимальный разрядный ток Imax, кА', 'type': 'str', 'rule': 'equal'},
            {'name': 'Кол-во модулей (кратно 9 мм)', 'type': 'str', 'rule': 'equal'},
            {'name': 'Артикул (Аналог)', 'type': 'str', 'rule': 'ignore'}]


TARGET_FIELDS: Dict[str, str] = {}

_NUM_RE = re.compile(r"[-+]?\d+(?:[.,]\d+)?")
_VOLT_RE = re.compile(r"(\d{2,4})\s*([vв])\b", flags=re.IGNORECASE)
_CLASS_AFTER_WORD_RE = re.compile(r"класс\s*[(:]?\s*([A-Za-zА-Яа-я0-9+-]+)", flags=re.IGNORECASE)
_CLASS_PAREN_END_RE = re.compile(r"\(([A-Za-zА-Яа-я0-9+-]+)\)\s*$")
_CLASS_LAST_UPPER_RE = re.compile(r"\b([A-D])\b\s*$")


def is_empty_like(v: Any) -> bool:
    if v is None:
        return True
    if isinstance(v, float) and math.isnan(v):
        return True
    s = str(v).strip().lower()
    return s in {"", "-", "—", "нет", "n/a", "na", "none"}


def extract_number(v: Any) -> float | None:
    if v is None:
        return None
    if isinstance(v, (int, float)) and not (isinstance(v, float) and math.isnan(v)):
        return float(v)
    m = _NUM_RE.search(str(v))
    if not m:
        return None
    return float(m.group(0).replace(",", "."))


def extract_voltage_from_text(s: Any) -> int | None:
    """Ищет напряжение в тексте по шаблонам вида 230В / 400V / 690 В.
    Возвращает целое значение или None, если не найдено.
    """
    if not s:
        return None
    text = str(s)
    matches = list(_VOLT_RE.finditer(text))
    if not matches:
        return None
    # берем последнее вхождение
    num = matches[-1].group(1)
    try:
        return int(num)
    except Exception:
        try:
            return int(float(num.replace(',', '.')))
        except Exception:
            return None


def cast_value(v: Any, typ: str) -> Any | None:
    if typ == "bool":
        if is_empty_like(v):
            return ""
        s = str(v).strip().lower()
        if s in {"да", "yes", "true", "истина", "+"}:
            return True
        if s in {"нет", "no", "false", "ложь", "-"}:
            return False
        return ""
    if typ == "int":
        num = extract_number(v)
        return int(round(num)) if num is not None else ""
    if typ == "float":
        num = extract_number(v)
        return float(num) if num is not None else ""
    # str по умолчанию
    return "" if is_empty_like(v) else str(v).strip()


def build_row_dict(row: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for field, ftype in TARGET_FIELDS.items():
        if field not in row:
            # поля нет в исходной таблице — ставим пустую строку
            out[field] = ""
            continue
        val = cast_value(row[field], ftype)
        # всегда добавляем ключ; если пусто/прочерк — пустая строка
        out[field] = val if val is not None else ""
    # Наименование — берем напрямую (последний столбец по ТЗ, всегда есть)
    name_val = out["Наименование "]
    # Вольтаж — всегда извлекаем из Наименования, независимо от наличия колонки Вольтаж
    volt = extract_voltage_from_text(name_val)
    out["Вольтаж, В"] = volt if volt is not None else ""
    return out


def parse_excel_to_dicts(xlsx_path: Path) -> List[Dict[str, Any]]:
    global TARGET_FIELDS
    df = pd.read_excel(str(xlsx_path))
    results: List[Dict[str, Any]] = []
    headers = list(df.columns)
    first_data_row = df.iloc[0]  # Первая строка с данными (после заголовков)

    for col in headers:
        val = first_data_row[col]

        # Определяем тип по фактическому значению в первой строке
        if pd.isna(val):
            # Если пусто - используем str
            TARGET_FIELDS[col] = "str"
        elif isinstance(val, bool):
            TARGET_FIELDS[col] = "bool"
        elif isinstance(val, int):
            TARGET_FIELDS[col] = "int"
        elif isinstance(val, float):
            TARGET_FIELDS[col] = "float"
        else:
            # Анализируем строковое значение
            str_val = str(val).strip()
            if str_val.lower() in ["да", "нет", "yes", "no", "true", "false"]:
                TARGET_FIELDS[col] = "bool"
                # Пробуем распознать число
            elif re.match(r'^-?\d+$', str_val):
                TARGET_FIELDS[col] = "int"
            elif re.match(r'^-?\d+[.,]\d+$', str_val):
                TARGET_FIELDS[col] = "float"
            else:
                TARGET_FIELDS[col] = "str"
        # Наименование всегда str
    TARGET_FIELDS["Наименование "] = "str"

    print(TARGET_FIELDS)

    for _, r in df.iterrows():
        row = {col: r[col] for col in df.columns}
        # Жёстко берём Наименование из последнего столбца, чтобы избежать
        # рассинхрона по названию заголовка (пробелы/регистры).
        last_val = r.iloc[-1]
        # if isinstance(last_val, float) and math.isnan(last_val):
        #     row["Наименование"] = ""
        # else:
        #     row["Наименование"] = str(last_val).strip()
        results.append(build_row_dict(row))
    print(results[0:2])
    return results


def save_dicts_to_json(dicts: List[Dict[str, Any]], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(dicts, f, ensure_ascii=False, indent=2)


def parse_file() -> list[dict[str, Any]]:
    base_dir = Path(__file__).parent
    excel_path = (base_dir / ".." / "catalogs" / "Systeme_Electric.xlsx").resolve()
    data = parse_excel_to_dicts(excel_path)
    return data


if __name__ == "__main__":
    data = parse_file()
    base_dir = Path(__file__).parent
    out_json_path = (base_dir / ".." / "catalogs" / "Systeme_Electric_parsed.json").resolve()
    save_dicts_to_json(data, out_json_path)
