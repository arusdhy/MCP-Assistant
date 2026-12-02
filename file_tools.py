#Building functions, list_files: Shows files inside your approved folders, search_files: Searches for files by their names, read_file: Reads TXT, Markdown, CSV, JSON and PDF files, search_file_contents:Searches inside documents for particular words
from pathlib import Path
import pymupdf
# Folder the assistant is allowed to access
APPROVED_ROOT = (
    Path.home() / "Documents" / "AssistantFiles"
).resolve()

# Supported document formats
SUPPORTED_EXTENSIONS = {
    ".txt",
    ".md",
    ".csv",
    ".json",
    ".pdf"
}

# File size limit
MAX_FILE_SIZE = 1_000_000

# Maximum PDF pages to read
MAX_PDF_PAGES = 50

# Maximum text returned to Claude
MAX_TEXT_LENGTH = 30_000


#Create a security function
#potentially allow access outside your approved folder if you don't validate the path.
#so creating a function that checks every requested file.

def get_safe_path(relative_path: str) -> Path:
    """Return a path only if it stays inside the approved folder."""

    if relative_path is None:
        relative_path = ""

    if not APPROVED_ROOT.is_dir():
        raise FileNotFoundError(
            f"Approved folder does not exist: {APPROVED_ROOT}"
        )

    requested_path = (
        APPROVED_ROOT / relative_path
    ).resolve()

    try:
        requested_path.relative_to(APPROVED_ROOT)
    except ValueError:
        raise PermissionError(
            "Access denied: path is outside the approved folder."
        )

    return requested_path


#Build the list_files function
#function allows Claude to see what documents are available.
def list_files(subfolder: str = "") -> str:
    """List files inside the approved folder or a subfolder."""

    folder = get_safe_path(subfolder)

    if not folder.is_dir():
        raise ValueError("The requested path is not a folder.")

    results = []

    for file_path in folder.rglob("*"):

        if not file_path.is_file():
            continue

        if any(part.startswith(".") for part in file_path.relative_to(APPROVED_ROOT).parts):
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        relative_path = file_path.relative_to(
            APPROVED_ROOT
        )

        results.append(str(relative_path))

        if len(results) >= 100:
            break

    if not results:
        return "No supported files were found."

    return "\n".join(results)


#Build the search_files function
#function searches for documents using their filenames.
def search_files(
    query: str,
    subfolder: str = ""
) -> str:
    """Search for files by filename."""

    if not query.strip():
        raise ValueError("Please provide a search term.")

    folder = get_safe_path(subfolder)

    if not folder.is_dir():
        raise ValueError("The requested path is not a folder.")

    matches = []

    for file_path in folder.rglob("*"):

        if not file_path.is_file():
            continue

        if any(part.startswith(".") for part in file_path.relative_to(APPROVED_ROOT).parts):
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        if query.lower() in file_path.name.lower():

            matches.append(
                str(file_path.relative_to(APPROVED_ROOT))
            )

        if len(matches) >= 100:
            break

    if not matches:
        return f"No files found matching '{query}'."

    return "\n".join(matches)

#Build the PDF and text reading function
# For Claude to actually read the documents.

def read_file(relative_path: str) -> str:
    """Read an approved text or PDF document."""

    file_path = get_safe_path(relative_path)

    if not file_path.is_file():
        raise FileNotFoundError("File not found.")

    if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ValueError("This file type is not supported.")

    if file_path.stat().st_size > MAX_FILE_SIZE:
        raise ValueError("File is too large to read.")

    extension = file_path.suffix.lower()

    # Read PDF documents
    if extension == ".pdf":

        with pymupdf.open(file_path) as document:

            if document.is_encrypted:
                raise ValueError("Encrypted PDFs are not supported.")

            if len(document) > MAX_PDF_PAGES:
                raise ValueError("PDF exceeds the page limit.")

            text = "\n".join(
                page.get_text(sort=True)
                for page in document
            )

    # Read text-based documents
    else:

        text = file_path.read_text(
            encoding="utf-8",
            errors="replace"
        )

    if not text.strip():
        return (
            "No readable text was found. "
            "This may be a scanned PDF or an empty document."
        )

    if len(text) > MAX_TEXT_LENGTH:
        text = text[:MAX_TEXT_LENGTH]
        text += "\n\n[Document truncated due to size limit.]"

    return text


#Building the content search function
# to be able to search inside the documents rather than just their names.

def search_file_contents(
    query: str,
    subfolder: str = ""
) -> str:
    """Search for a word or phrase inside approved documents."""

    if not query.strip():
        raise ValueError("Please provide a search term.")

    folder = get_safe_path(subfolder)

    if not folder.is_dir():
        raise ValueError("The requested path is not a folder.")

    results = []
    checked_files = 0

    for file_path in folder.rglob("*"):

        if not file_path.is_file():
            continue

        if any(part.startswith(".") for part in file_path.relative_to(APPROVED_ROOT).parts):
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        if file_path.stat().st_size > MAX_FILE_SIZE:
            continue

        checked_files += 1

        try:
            content = read_file(
                str(file_path.relative_to(APPROVED_ROOT))
            )

            if query.lower() in content.lower():

                results.append(
                    str(file_path.relative_to(APPROVED_ROOT))
                )

        except Exception:
            continue

        if len(results) >= 20 or checked_files >= 100:
            break

    if not results:
        return f"No documents found containing '{query}'."

    return "\n".join(results)


