import os
from collections import Counter
from PyPDF2 import PdfReader


def extract_text_from_pdf(pdf_path):
    text = []
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            text.append(page.extract_text() or '')
        return '\n'.join(text).strip()
    except Exception:
        return ''


def normalize_words(text):
    if not text:
        return []
    cleaned = ''.join(ch.lower() if ch.isalnum() else ' ' for ch in text)
    return [word for word in cleaned.split() if len(word) > 2]


def ai_match_score(resume_text, job_text):
    resume_words = set(normalize_words(resume_text))
    job_words = normalize_words(job_text)
    if not resume_words or not job_words:
        return 0
    unique_job_words = set(job_words)
    overlap = len(resume_words.intersection(unique_job_words))
    score = (overlap / max(len(unique_job_words), 1)) * 100
    return round(min(score, 100), 2)


def recommend_jobs_for_resume(resume_text, jobs):
    ranked = []
    for job in jobs:
        combined = f"{job.title} {job.description} {job.requirements or ''} {job.category} {job.location or ''}"
        ranked.append((job, ai_match_score(resume_text, combined)))
    ranked.sort(key=lambda x: x[1], reverse=True)
    return ranked[:5]


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() == 'pdf'
