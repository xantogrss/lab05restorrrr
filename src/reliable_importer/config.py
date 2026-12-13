from pathlib import Path
import yaml

from reliable_importer.exceptions import ConfigurationError
from reliable_importer.models import AppConfig, LoggingConfig, ProcessingConfig


def load_config(path: Path) -> AppConfig:
    try:
        with path.open("r", encoding="utf-8") as file:
            raw = yaml.safe_load(file)
    except FileNotFoundError as error:
        raise ConfigurationError(f"Configuration file not found: {path}") from error
    except yaml.YAMLError as error:
        raise ConfigurationError("Invalid YAML configuration") from error

    if not isinstance(raw, dict):
        raise ConfigurationError("Configuration root must be a mapping")

    try:
        raw_categories = raw["processing"]["allowed_categories"]
        if not isinstance(raw_categories, list) or not raw_categories:
            raise ConfigurationError("allowed_categories must be a non-empty list")

        categories = frozenset(
            str(item).strip().lower() for item in raw_categories if str(item).strip()
        )
        if not categories:
            raise ConfigurationError("allowed_categories cannot contain only empty values")

        config = AppConfig(
            input_path=Path(raw["input"]["path"]),
            output_path=Path(raw["output"]["path"]),
            processing=ProcessingConfig(
                skip_invalid=bool(raw["processing"]["skip_invalid"]),
                allowed_categories=categories,
                min_price=float(raw["processing"]["min_price"]),
                max_price=float(raw["processing"]["max_price"]),
            ),
            logging=LoggingConfig(
                level=str(raw["logging"]["level"]),
                path=Path(raw["logging"]["path"]),
            ),
        )
    except (KeyError, TypeError, ValueError) as error:
        raise ConfigurationError("Configuration structure or field types are invalid") from error

    validate_config(config)
    return config


def validate_config(config: AppConfig) -> None:
    proc = config.processing
    if proc.min_price <= 0:
        raise ConfigurationError("min_price must be greater than 0")
    if proc.max_price <= 0:
        raise ConfigurationError("max_price must be greater than 0")
    if proc.min_price > proc.max_price:
        raise ConfigurationError("min_price cannot be greater than max_price")
    if not config.input_path.exists():
        raise ConfigurationError(f"Input file does not exist: {config.input_path}")
    if not config.input_path.is_file():
        raise ConfigurationError(f"Input path is not a file: {config.input_path}")