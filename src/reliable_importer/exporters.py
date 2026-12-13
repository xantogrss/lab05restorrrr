from collections.abc import Iterable
import json
from pathlib import Path

from reliable_importer.exceptions import DataExportError
from reliable_importer.models import Order


def export_orders_json(
    orders: Iterable[Order],
    path: Path,
    *,
    force_fail: bool = False,
) -> int:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f"{path.name}.tmp")
    count = 0

    try:
        with temporary.open("w", encoding="utf-8") as file:
            file.write("[\n")
            first = True
            for order in orders:
                if force_fail:
                    raise OSError("Simulated export failure during streaming write")
                if not first:
                    file.write(",\n")
                json.dump(order.to_dict(), file, ensure_ascii=False, indent=2)
                first = False
                count += 1
            file.write("\n]\n")

        temporary.replace(path)
    except (OSError, TypeError, ValueError) as error:
        temporary.unlink(missing_ok=True)
        raise DataExportError(f"Cannot export orders to {path}") from error

    return count