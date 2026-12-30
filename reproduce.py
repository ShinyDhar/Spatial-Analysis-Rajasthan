"""Execute from the repository root and verify the notebook finishes cleanly."""
import nbformat
from nbclient import NotebookClient

if __name__ == "__main__":
    path = "CAN_V3.ipynb"
    book = nbformat.read(path, as_version=4)
    NotebookClient(book, timeout=180, kernel_name="python3").execute()
    for cell in book.cells:
        cell.metadata.pop("execution", None)
    nbformat.validate(book)
    nbformat.write(book, path)
