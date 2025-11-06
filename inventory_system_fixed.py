import json
import logging
from datetime import datetime
from typing import Dict, List, Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Global variable storing inventory: item -> qty
stock_data: Dict[str, int] = {}


def add_item(
    item: str = "default",
    qty: int = 0,
    logs: Optional[List[str]] = None
) -> None:
    """Add a quantity of an item to the inventory."""
    if logs is None:
        logs = []

    if not isinstance(item, str) or not isinstance(qty, int):
        logging.warning(
            "add_item called with invalid types: item=%r, qty=%r", item, qty
        )
        return

    previous = stock_data.get(item, 0)
    stock_data[item] = previous + qty
    log_msg = (
        f"{datetime.now()}: Added {qty} of {item} "
        f"(was {previous}, now {stock_data[item]})"
    )
    logs.append(log_msg)
    logging.info(log_msg)


def remove_item(item: str, qty: int) -> None:
    """Remove a quantity of an item from the inventory."""
    if not isinstance(item, str) or not isinstance(qty, int):
        logging.warning(
            "remove_item called with invalid types: item=%r, qty=%r", item, qty
        )
        return

    try:
        current = stock_data[item]
        new_qty = current - qty
        if new_qty <= 0:
            del stock_data[item]
            logging.info(
                "Removed item %s from stock (quantity dropped to %d).",
                item,
                new_qty
            )
        else:
            stock_data[item] = new_qty
            logging.info(
                "Removed %d of %s (was %d, now %d).",
                qty,
                item,
                current,
                new_qty
            )
    except KeyError:
        logging.warning("Attempted to remove item not in stock: %s", item)
    except ValueError as exc:
        logging.error("Value error in remove_item(%r, %r): %s", item, qty, exc)


def get_qty(item: str) -> int:
    """Return the quantity of the given item in stock (0 if not present)."""
    if not isinstance(item, str):
        logging.warning("get_qty called with non-string item: %r", item)
        return 0
    return stock_data.get(item, 0)


def load_data(file: str = "inventory.json") -> None:
    """Load inventory data from a JSON file."""
    try:
        with open(file, "r", encoding="utf-8") as f:
            loaded = json.load(f)

        if isinstance(loaded, dict):
            cleaned: Dict[str, int] = {}
            for k, v in loaded.items():
                try:
                    cleaned_key = str(k)
                    cleaned_val = int(v)
                    cleaned[cleaned_key] = cleaned_val
                except (TypeError, ValueError):
                    logging.warning(
                        "Skipping invalid entry in loaded data: %r: %r", k, v
                    )

            stock_data.clear()
            stock_data.update(cleaned)
            logging.info("Data loaded successfully from %s.", file)
        else:
            logging.error(
                "Loaded JSON is not a dict. Got: %r", type(loaded).__name__
            )
    except FileNotFoundError:
        logging.warning(
            "Inventory file %s not found. Starting with empty inventory.", file
        )
        stock_data.clear()
    except json.JSONDecodeError:
        logging.error("Invalid JSON in %s. Starting empty.", file)
        stock_data.clear()


def save_data(file: str = "inventory.json") -> None:
    """Save current inventory to a JSON file."""
    try:
        with open(file, "w", encoding="utf-8") as f:
            json.dump(stock_data, f, indent=4)
        logging.info("Data saved successfully to %s.", file)
    except OSError as exc:
        logging.error("Failed to save data to %s: %s", file, exc)


def print_data() -> None:
    """Print a simple report of items and their quantities."""
    print("Items Report:")
    for item, quantity in stock_data.items():
        print(f"{item} -> {quantity}")


def check_low_items(threshold: int = 5) -> List[str]:
    """Return a list of item names whose quantity is below the threshold."""
    if not isinstance(threshold, int):
        logging.warning(
            "check_low_items called with non-int threshold: %r", threshold
        )
        return []
    return [item for item, qty in stock_data.items() if qty < threshold]


def main() -> None:
    """Example main routine demonstrating inventory operations."""
    add_item("apple", 10)
    add_item("banana", 2)
    add_item("orange", 1)

    remove_item("apple", 3)
    remove_item("grape", 1)  # not present; logs a warning

    print("Apple stock:", get_qty("apple"))
    print("Low items:", check_low_items())

    save_data()
    load_data()
    print_data()

    print("Note: eval() removed for security reasons.")


if __name__ == "__main__":
    main()