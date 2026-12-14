import csv
from pathlib import Path

from library_app.models import Book, LibraryData, User


def load_data(filename: str) -> LibraryData:
    """Load the library from a JSON file.

    Returns an empty library if the file does not exist.
    A broken file or invalid data raises ValidationError on purpose:
    deciding what to do about it belongs to main.py.
    """
    path = Path(filename)
    if not path.exists():
        return LibraryData(books=[], users=[])
    return LibraryData.model_validate_json(path.read_text(encoding="utf-8"))


def save_data(data: LibraryData, filename: str) -> None:
    """Write the whole library to a JSON file."""
    Path(filename).write_text(data.model_dump_json(indent=2), encoding="utf-8")


def write_csv(filename: str, columns: list[str], rows: list[dict]) -> None:
    """Write rows (dicts) to a CSV file. utf-8-sig lets Excel show Hebrew correctly."""
    with open(filename, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)


def export_csv(data: LibraryData, books_file: str, users_file: str) -> None:
    """Export books and users to two CSV files."""
    # isbn -> user_id of the user who borrowed it
    borrowed_by = {isbn: user.user_id for user in data.users for isbn in user.borrowed_isbns}

    book_rows = [
        book.model_dump() | {"borrowed_by": borrowed_by.get(book.isbn, "")}
        for book in data.books
    ]
    user_rows = [
        user.model_dump() | {"borrowed_isbns": ", ".join(user.borrowed_isbns)}
        for user in data.users
    ]

    write_csv(books_file, [*Book.model_fields, "borrowed_by"], book_rows)
    write_csv(users_file, list(User.model_fields), user_rows)
