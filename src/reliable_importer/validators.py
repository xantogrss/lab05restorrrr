from reliable_importer.exceptions import RecordValidationError
from reliable_importer.models import Order, ProcessingConfig


def parse_order(
    row: dict[str, str],
    *,
    line_number: int,
    config: ProcessingConfig,
) -> Order:
    try:
        raw_id = (row["order_id"] or "").strip()
        order_id = int(raw_id)
    except (KeyError, TypeError, ValueError) as error:
        raise RecordValidationError(
            "Invalid order_id (must be an integer)",
            line_number=line_number,
            field="order_id",
        ) from error

    if order_id <= 0:
        raise RecordValidationError(
            "order_id must be positive",
            line_number=line_number,
            field="order_id",
        )

    dish = (row.get("dish") or "").strip()
    if not dish:
        raise RecordValidationError(
            "Dish name cannot be empty",
            line_number=line_number,
            field="dish",
        )

    category = (row.get("category") or "").strip().lower()
    if not category or category not in config.allowed_categories:
        raise RecordValidationError(
            f"Category '{category}' is not allowed",
            line_number=line_number,
            field="category",
        )

    try:
        raw_price = (row["price"] or "").strip()
        price = float(raw_price)
    except (KeyError, TypeError, ValueError) as error:
        raise RecordValidationError(
            "Invalid price (must be numeric)",
            line_number=line_number,
            field="price",
        ) from error

    if price <= 0:
        raise RecordValidationError(
            "Price must be greater than 0",
            line_number=line_number,
            field="price",
        )

    if not (config.min_price <= price <= config.max_price):
        raise RecordValidationError(
            f"Price {price} is outside allowed range [{config.min_price}, {config.max_price}]",
            line_number=line_number,
            field="price",
        )

    try:
        raw_qty = (row["quantity"] or "").strip()
        quantity = int(raw_qty)
    except (KeyError, TypeError, ValueError) as error:
        raise RecordValidationError(
            "Invalid quantity (must be an integer)",
            line_number=line_number,
            field="quantity",
        ) from error

    if quantity <= 0:
        raise RecordValidationError(
            "Quantity must be greater than 0",
            line_number=line_number,
            field="quantity",
        )

    return Order(
        order_id=order_id,
        dish=dish,
        category=category,
        price=price,
        quantity=quantity,
    )