from dataclasses import asdict, dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class ProcessingConfig:
    skip_invalid: bool
    allowed_categories: frozenset[str]
    min_price: float
    max_price: float


@dataclass(frozen=True, slots=True)
class LoggingConfig:
    level: str
    path: Path


@dataclass(frozen=True, slots=True)
class AppConfig:
    input_path: Path
    output_path: Path
    processing: ProcessingConfig
    logging: LoggingConfig


@dataclass(frozen=True, slots=True)
class Order:
    order_id: int
    dish: str
    category: str
    price: float
    quantity: int

    @property
    def total_amount(self) -> float:
        return round(self.price * self.quantity, 2)

    def to_dict(self) -> dict[str, object]:
        data = asdict(self)
        data["total_amount"] = self.total_amount
        return data