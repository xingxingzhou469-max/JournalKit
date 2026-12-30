"""Shared input checks. Python >= 3.9, standard library only."""
import json
import re
from datetime import date
from urllib.parse import urlsplit


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def load(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(value):
    return json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"


def write_new(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="") as stream:
        stream.write(body)


def text(value, name):
    require(isinstance(value, str) and value.strip(), f"缺少文本 {name}")
    return value.strip()


def url(value):
    parsed = urlsplit(text(value, "URL"))
    require(parsed.scheme in ("https", "http") and parsed.hostname and not parsed.username
            and not re.search(r"\s", value), f"无效的来源网址 {value}")
    return value


def doi(value):
    ident = re.sub(r"^(?:https?://(?:dx\.)?doi\.org/|doi:\s*)", "",
                   text(value, "DOI").lower())
    require(re.fullmatch(r"10\.\d{4,9}/[^\s<>]+", ident), f"无效 DOI {value}")
    return ident


def issn(value):
    code = text(value, "ISSN").upper().replace("-", "")
    require(re.fullmatch(r"\d{7}[0-9X]", code), f"无效 ISSN {value}")
    total = sum((10 if ch == "X" else int(ch)) * (8-i) for i, ch in enumerate(code))
    require(total % 11 == 0, f"ISSN 校验位不符 {value}")
    return code[:4] + "-" + code[4:]


def day(value):
    result = date.fromisoformat(text(value, "YYYY-MM-DD"))
    require(result.isoformat() == value, "日期需用 YYYY-MM-DD")
    return value


def window(start, end):
    require(day(start) <= day(end), "起止日期颠倒")
    return [start, end]


def count(value, name, minimum=0):
    require(type(value) is int and value >= minimum, f"{name} 应为 ≥ {minimum} 的整数")
    return value
