from collections.abc import Iterator
from dataclasses import dataclass
import logging
from pathlib import Path

from reliable_importer.exceptions import RecordValidationError
from reliable_importer.models import Order, ProcessingConfig
from reliable_importer.readers import read_csv_rows
from reliable_importer.validators import parse_order

logger = logging.getLogger(__name__)


@dataclass
class ImportStatistics:
    total: int = 0
    valid: int = 0
    invalid: int = 0


def import_orders(
    path: Path,
    *,
    config: ProcessingConfig,
    statistics: ImportStatistics,
) -> Iterator[Order]:
    for line_number, row in read_csv_rows(path):
        statistics.total += 1
        try:
            order = parse_order(
                row,
                line_number=line_number,
                config=config,
            )
        except RecordValidationError as error:
            statistics.invalid += 1
            logger.warning(
                "Invalid record at line %s (field=%s): %s",
                error.line_number,
                error.field,
                error,
            )
            if config.skip_invalid:
                continue
            raise

        statistics.valid += 1
        yield order