from typing import Annotated, ClassVar, Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


def clean_text(value: str) -> str:
    """Strip spaces at both ends; raise ValueError if nothing is left."""
    value = value.strip()
    if not value:
        raise ValueError("must not be empty")
    return value


class Book(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    isbn: str
    title: str
    author: str
    pages: Annotated[int, Field(gt=0)]  # positive integer
    category: Literal["fiction", "science", "history"]
    is_available: bool = True

    @field_validator("title", "author")
    @classmethod
    def check_text(cls, value: str) -> str:
        return clean_text(value)

    @field_validator("isbn")
    @classmethod
    def check_isbn(cls, value: str) -> str:
        value = clean_text(value)
        if len(value) != 13 or not (value.isascii() and value.isdigit()):
            raise ValueError("ISBN must be exactly 13 digits")
        return value

    def __str__(self) -> str:
        status = "available" if self.is_available else "borrowed"
        return f"{self.title} by {self.author} ({self.category}, {self.pages} pages) - {status}"


class User(BaseModel):
    model_config = ConfigDict(validate_assignment=True)

    MAX_BOOKS: ClassVar[int] = 3

    user_id: str
    name: str
    borrowed_isbns: list[str] = []  # safe in Pydantic: each User gets its own copy

    @field_validator("user_id", "name")
    @classmethod
    def check_text(cls, value: str) -> str:
        return clean_text(value)

    def __str__(self) -> str:
        return f"{self.name} ({self.user_id}) - {len(self.borrowed_isbns)}/{self.MAX_BOOKS} books borrowed"


class LibraryData(BaseModel):
    books: list[Book]
    users: list[User]
