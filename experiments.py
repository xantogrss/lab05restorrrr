import csv
from pathlib import Path
from time import perf_counter
import tracemalloc

from reliable_importer.config import load_config
from reliable_importer.exceptions import ApplicationError, RecordValidationError
from reliable_importer.exporters import export_orders_json
from reliable_importer.logging_config import configure_logging
from reliable_importer.models import ProcessingConfig
from reliable_importer.services import ImportStatistics, import_orders
from reliable_importer.validators import parse_order


def generate_csv(path: Path, valid_count: int, invalid_count: int = 0) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["order_id", "dish", "category", "price", "quantity"])
        for i in range(1, valid_count + 1):
            writer.writerow([i, f"Страва {i}", "mains", "150.0", "2"])
        for j in range(1, invalid_count + 1):
            writer.writerow([f"bad_{j}", "", "mains", "-10.0", "1"])


def eager_import(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def streaming_import(path: Path):
    with path.open("r", encoding="utf-8", newline="") as file:
        yield from csv.DictReader(file)


def run_memory_experiment() -> None:
    bench_dir = Path("data")
    print("\n--- ЕКСПЕРИМЕНТ 2: Eager vs Streaming ---")
    for size in (10_000, 100_000, 500_000):
        csv_path = bench_dir / f"bench_{size}.csv"
        generate_csv(csv_path, valid_count=size)

        tracemalloc.start()
        t0 = perf_counter()
        rows_eager = eager_import(csv_path)
        consumed_eager = sum(1 for _ in rows_eager)
        eager_time = perf_counter() - t0
        _, eager_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        tracemalloc.start()
        t1 = perf_counter()
        consumed_stream = sum(1 for _ in streaming_import(csv_path))
        stream_time = perf_counter() - t1
        _, stream_peak = tracemalloc.get_traced_memory()
        tracemalloc.stop()

        assert consumed_eager == consumed_stream == size
        print(
            f"Rows={size:>7} | "
            f"Eager: {eager_time:.4f}s, {eager_peak / (1024 * 1024):.2f} MB | "
            f"Stream: {stream_time:.4f}s, {stream_peak / (1024 * 1024):.2f} MB"
        )
        csv_path.unlink(missing_ok=True)


def run_chaining_demo() -> None:
    print("\n--- ЕКСПЕРИМЕНТ 3: Exception chaining ---")
    cfg = ProcessingConfig(
        skip_invalid=False,
        allowed_categories=frozenset({"mains"}),
        min_price=10.0,
        max_price=1000.0,
    )
    bad_row = {
        "order_id": "1",
        "dish": "Борщ",
        "category": "mains",
        "price": "wrong",
        "quantity": "1",
    }
    try:
        parse_order(bad_row, line_number=2, config=cfg)
    except RecordValidationError as exc:
        print("Caught:", type(exc), "->", exc)
        print("Cause (__cause__):", type(exc.__cause__), "->", exc.__cause__)


def run_atomic_failure_demo() -> None:
    print("\n--- ЕКСПЕРИМЕНТ 4: Atomic output on failure ---")
    configure_logging("INFO", Path("logs/exp_atomic.log"))
    out_file = Path("output/atomic_test.json")
    tmp_file = Path("output/atomic_test.json.tmp")
    export_orders_json([], out_file)
    previous_content = out_file.read_text(encoding="utf-8")
    try:
        export_orders_json([], out_file, force_fail=True)
    except ApplicationError as exc:
        print("Expected export error:", exc)
    print("Previous file intact:", out_file.read_text(encoding="utf-8") == previous_content)
    print("Temp file left behind:", tmp_file.exists())


if __name__ == "__main__":
    config = load_config(Path("config.yaml"))
    configure_logging(config.logging.level, config.logging.path)
    stats = ImportStatistics()
    items = list(import_orders(config.input_path, config=config.processing, statistics=stats))
    print("Sample run stats:", stats, "valid items:", len(items))
    run_memory_experiment()
    run_chaining_demo()
    run_atomic_failure_demo()