from pathlib import Path

from library_app.models import LibraryData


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
