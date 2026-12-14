from pydantic import ValidationError

from library_app.library import Library, LibraryError
from library_app.models import Book, User
from library_app.storage import export_csv, load_data, save_data

DATA_FILE = "library.json"
BOOKS_CSV = "books.csv"
USERS_CSV = "users.csv"

MENU = """===== Library Menu =====
1. Add book
2. Add user
3. Borrow book
4. Return book
5. Show available books
6. Search books
7. Save and exit
8. Export to CSV
========================"""


def add_book(library: Library) -> None:
    raw = {
        "isbn": input("ISBN (13 digits): "),
        "title": input("Title: "),
        "author": input("Author: "),
        "pages": input("Pages: "),  # Pydantic turns "464" into 464
        "category": input("Category (fiction/science/history): "),
    }
    book = Book.model_validate(raw)
    library.add_book(book)
    print(f"Book added: {book}")


def add_user(library: Library) -> None:
    raw = {
        "user_id": input("User ID: "),
        "name": input("Name: "),
    }
    user = User.model_validate(raw)
    library.add_user(user)
    print(f"User added: {user}")


def borrow_book(library: Library) -> None:
    user_id = input("User ID: ")
    isbn = input("ISBN: ")
    book = library.borrow_book(user_id, isbn)
    print(f"Borrowed: {book.title}")


def return_book(library: Library) -> None:
    user_id = input("User ID: ")
    isbn = input("ISBN: ")
    book = library.return_book(user_id, isbn)
    print(f"Returned: {book.title}")


def print_books(books: list[Book]) -> None:
    if not books:
        print("No books found.")
    for book in books:
        print(book)


def show_available(library: Library) -> None:
    print_books(library.list_available_books())


def search_books(library: Library) -> None:
    keyword = input("Title or author: ")
    print_books(library.search_books(keyword))


def export_to_csv(library: Library) -> None:
    export_csv(library.data, BOOKS_CSV, USERS_CSV)
    print(f"Exported {len(library.data.books)} books to {BOOKS_CSV}")
    print(f"Exported {len(library.data.users)} users to {USERS_CSV}")


ACTIONS = {
    "1": add_book,
    "2": add_user,
    "3": borrow_book,
    "4": return_book,
    "5": show_available,
    "6": search_books,
    "8": export_to_csv,
}


def main() -> None:
    try:
        data = load_data(DATA_FILE)
    except ValidationError as error:
        # Exit WITHOUT saving, so the broken file is not overwritten.
        print(f"Could not load {DATA_FILE}. The file is broken:")
        print(error)
        return

    library = Library(data)
    try:
        run_menu(library)
    except (EOFError, KeyboardInterrupt):
        # Ctrl+D / Ctrl+C: leave quietly, without saving half-done work.
        print("\nExiting without saving.")


def run_menu(library: Library) -> None:
    while True:
        print(MENU)
        choice = input("Enter choice: ").strip()

        if choice == "7":
            save_data(library.data, DATA_FILE)
            print("Data saved. Goodbye!")
            return

        action = ACTIONS.get(choice)
        if action is None:
            print("Invalid choice, please enter a number from 1 to 8.")
            print()
            continue

        try:
            action(library)
        except ValidationError as error:
            print("Invalid input:")
            print(error)
        except LibraryError as error:
            print(f"Error: {error}")
        print()

if __name__ == "__main__":
    main()
