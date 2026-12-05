import os
import re
from pypdf import PdfReader
from docx import Document


def process_pdf(file_path):
    """Extract text from PDF files."""

    reader = PdfReader(file_path)
    text = ""

    for page in reader.pages:
        content = page.extract_text()

        if content:
            text += content + "\n"

    return text


def process_docx(file_path):
    """Extract text from DOCX files."""

    document = Document(file_path)

    text = ""

    for paragraph in document.paragraphs:
        text += paragraph.text + "\n"

    return text


def process_txt(file_path):
    """Extract text from TXT files."""

    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()


def process_document(file_path):
    """Automatically identify and process documents."""

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return process_pdf(file_path)

    elif extension == ".docx":
        return process_docx(file_path)

    elif extension == ".txt":
        return process_txt(file_path)

    else:
        raise ValueError("Unsupported document format")


def split_text(text, chunk_size=1200, overlap=300):
    """
    Split text while preserving course headings
    and important document context.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid overlap")

    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    chunks = []
    current_lines = []
    current_length = 0
    course_header = ""

    course_pattern = re.compile(r"\b[A-Z]{2,}\d{4,}\b")

    for line in lines:

        # Detect course code and preserve its heading
        if course_pattern.search(line):

            if current_lines:
                chunks.append("\n".join(current_lines))

            course_header = line
            current_lines = [line]
            current_length = len(line)

            continue

        # Add lines until chunk size is reached
        if current_length + len(line) + 1 > chunk_size:

            if current_lines:
                chunks.append("\n".join(current_lines))

            # Repeat course heading in the next chunk
            current_lines = [course_header] if course_header else []
            current_length = len(course_header)

        current_lines.append(line)
        current_length += len(line) + 1

    if current_lines:
        chunks.append("\n".join(current_lines))

    return chunks