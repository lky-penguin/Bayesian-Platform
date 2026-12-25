"""dataset_file_reader.py — 数据集文件格式识别与解析（ARFF / CSV）。

服务「上传数据集」功能：自动识别文件格式（按扩展名），解析出统一字段结构
fields（[{name, type, enum_values, sample_values}]）与样本数，供 DatasetService
登记为 fields_schema（角色 role 由调用方按 label_field 标记）。

字段类型约定（与 app/utils/arff_reader.py 一致）：
- numeric：数值列（含 real/integer/date）
- enum：枚举列（有界值域，CSV 按去重值推断）
- string：自由文本列
"""
import csv
import logging
import tempfile
from pathlib import Path


# CSV 枚举推断阈值：去重值数量 <= 该值视为枚举（类别型），否则视为自由文本
_ENUM_MAX_DISTINCT = 50
# 类型推断采样上限：超大 CSV 只扫前 N 行推断类型，避免拖慢上传
_TYPE_SAMPLE_LIMIT = 5000

logger = logging.getLogger(__name__)


def detect_format(filename: str) -> str:
    """按扩展名识别格式，返回 "arff" / "csv"，未知返回 "unknown"。"""
    suffix = Path(filename).suffix.lstrip(".").lower()
    if suffix == "arff":
        return "arff"
    if suffix == "csv":
        return "csv"
    return "unknown"


def _is_float(value: str) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


def read_csv(path: str, sample_limit: int | None = _TYPE_SAMPLE_LIMIT):
    """解析 CSV，返回 (fields, rows)。

    - fields: [{name, type, enum_values, sample_values}]，类型按前 sample_limit 行推断
    - rows: list[list[str]]（最多 sample_limit 行；sample_limit=None 表示全量）
    """
    fields: list[dict] = []
    rows: list[list[str]] = []
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if not header:
            return fields, rows
        header = [str(h).strip() for h in header]
        for row in reader:
            rows.append(row)
            if sample_limit is not None and len(rows) >= sample_limit:
                break

    n = len(header)
    for i in range(n):
        name = header[i] or f"col_{i}"
        col = [r[i] for r in rows if i < len(r)]
        nonempty = [v for v in col if v is not None and str(v).strip() != ""]
        distinct = set(nonempty)
        if nonempty and all(_is_float(str(v)) for v in nonempty):
            ftype, enum = "numeric", []
        elif 0 < len(distinct) <= _ENUM_MAX_DISTINCT:
            ftype, enum = "enum", sorted(distinct)
        else:
            ftype, enum = "string", []
        fields.append(
            {
                "name": name,
                "type": ftype,
                "enum_values": enum,
                # 取「按行序出现的前 2 个不同值」，与 arff_reader 的样例值口径一致。
                # 不能写 list(distinct)[:2]：set 的迭代顺序受 PYTHONHASHSEED 影响，
                # 同一份 CSV 每次上传会得到不同的 sample_values。
                "sample_values": list(dict.fromkeys(nonempty))[:2],
            }
        )
    return fields, rows


def count_csv_rows(path: str) -> int:
    """统计 CSV 数据行数（不含表头）。"""
    count = 0
    with open(path, encoding="utf-8-sig", errors="replace", newline="") as f:
        reader = csv.reader(f)
        header = next(reader, None)
        if header is None:
            return 0
        for _ in reader:
            count += 1
    return count


