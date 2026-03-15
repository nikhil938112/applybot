"""
utils/resume_parser.py — Extract text and metadata from PDF/DOCX resumes
"""
from pathlib import Path
from loguru import logger


def parse_resume(resume_path: str) -> dict:
    """
    Parse a PDF or DOCX resume and return extracted text and metadata.
    Returns dict with 'text', 'skills_found', 'pages'.
    """
    path = Path(resume_path)
    if not path.exists():
        logger.warning(f"Resume not found at {resume_path}")
        return {"text": "", "skills_found": [], "pages": 0}

    suffix = path.suffix.lower()
    try:
        if suffix == ".pdf":
            return _parse_pdf(path)
        elif suffix in (".docx", ".doc"):
            return _parse_docx(path)
        else:
            logger.warning(f"Unsupported resume format: {suffix}")
            return {"text": "", "skills_found": [], "pages": 0}
    except Exception as e:
        logger.error(f"Resume parse error: {e}")
        return {"text": "", "skills_found": [], "pages": 0}


def _parse_pdf(path: Path) -> dict:
    import PyPDF2
    text = ""
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        pages = len(reader.pages)
        for page in reader.pages:
            text += page.extract_text() or ""
    skills = _extract_skills(text)
    logger.info(f"📄 Parsed PDF: {path.name} ({pages} pages, {len(skills)} skills found)")
    return {"text": text, "skills_found": skills, "pages": pages}


def _parse_docx(path: Path) -> dict:
    from docx import Document
    doc = Document(path)
    text = "\n".join([para.text for para in doc.paragraphs])
    skills = _extract_skills(text)
    logger.info(f"📄 Parsed DOCX: {path.name} ({len(skills)} skills found)")
    return {"text": text, "skills_found": skills, "pages": 1}


KNOWN_SKILLS = [
    "python", "javascript", "typescript", "java", "c++", "c#", "go", "rust",
    "react", "vue", "angular", "node.js", "django", "fastapi", "flask", "spring",
    "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
    "aws", "gcp", "azure", "docker", "kubernetes", "terraform",
    "git", "linux", "rest api", "graphql", "kafka", "rabbitmq",
    "machine learning", "deep learning", "tensorflow", "pytorch",
    "sql", "pandas", "numpy", "scikit-learn"
]


def _extract_skills(text: str) -> list:
    text_lower = text.lower()
    return [skill for skill in KNOWN_SKILLS if skill in text_lower]
