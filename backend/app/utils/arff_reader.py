# 读取ARFF
import re

_ATTR_RE = re.compile(r"@ATTRIBUTE\s+(.+)$", re.IGNORECASE)


def _split_arff_values(content: str, *, keep_empty: bool) -> list[str]:  # 用统一的符号切分ARFF列表。
    values: list[str] = []
    buf: list[str] = []
    quote_char = None
    i = 0

    def append_value() -> None:
        value = "".join(buf).strip()
        if keep_empty or value:
            values.append(value)
        buf.clear()

    while i < len(content):
        ch = content[i]
        if quote_char is not None:
            if ch == "\\" and i + 1 < len(content) and content[i + 1] == quote_char:
                buf.append(quote_char)
                i += 2
                continue
            if ch == quote_char:
                quote_char = None
            else:
                buf.append(ch)
        elif ch in ("'", '"'):
            quote_char = ch
        elif ch == ",":
            append_value()
        else:
            buf.append(ch)
        i += 1

    append_value()
    return values


def _parse_attribute(body: str):
    if body.startswith("'") or body.startswith('"'):
        q = body[0]
        name, _, typ = body[1:].partition(q)
        typ = typ.strip()
    else:
        parts = body.split(None, 1)
        if len(parts) != 2:
            return None
        name, typ = parts[0], parts[1].strip()
    name = name.lstrip("\ufeff").strip()
    if typ.lower().startswith("{"):
        enum_values = _split_arff_values(typ.strip("{}"), keep_empty=False)
        field_type = "enum"
    else:
        enum_values = []
        base = typ.lower().split()[0] if typ.split() else "numeric"
        field_type = "numeric" if base in ("numeric", "real", "integer", "date") else "string"
    return {
        "name": name,
        "type": field_type,
        "enum_values": enum_values,
        "sample_values": [],
    }


def read_arff(path: str, max_rows: int | None = None):  # 解析ARFF
    fields: list[dict] = []
    rows: list[list[str]] = []
    in_data = False

    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("%"):
                continue
            upper = line.upper()
            if upper.startswith("@ATTRIBUTE"):
                m = _ATTR_RE.match(line)
                if not m:
                    continue
                field = _parse_attribute(m.group(1).strip())
                if field is not None:
                    fields.append(field)
                continue
            if upper.startswith("@DATA"):
                in_data = True
                continue
            if upper.startswith("@") or not in_data:
                continue
            values = _split_arff_values(line, keep_empty=True)  # @DATA 数据行
            rows.append(values)
            for i, v in enumerate(values):  # 采集样例值
                if i >= len(fields):
                    break
                if len(fields[i]["sample_values"]) >= 2:
                    continue
                if v and v != "?" and v not in fields[i]["sample_values"]:
                    fields[i]["sample_values"].append(v)
            if max_rows is not None and len(rows) >= max_rows:
                break

    return fields, rows


def count_arff_rows(path: str) -> int:  # 统计ARFF行数
    count = 0
    in_data = False
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("%"):
                continue
            upper = line.upper()
            if upper.startswith("@DATA"):
                in_data = True
                continue
            if in_data and not upper.startswith("@"):
                count += 1
    return count
