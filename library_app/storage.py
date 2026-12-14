import csv
from pathlib import Path

from library_app.models import Book, LibraryData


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


def export_books_csv(data: LibraryData, filename: str) -> int:
    """Write all books to a CSV file (one row per book). Returns how many books were written.

    The columns come from the Book model itself, so a new field in Book
    becomes a new column automatically.
    utf-8-sig lets Excel show Hebrew text correctly.
    """
    columns = list(Book.model_fields)
    with open(filename, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=columns)
        writer.writeheader()
        for book in data.books:
            writer.writerow(book.model_dump())
    return len(data.books)
