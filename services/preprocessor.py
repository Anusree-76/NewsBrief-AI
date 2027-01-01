
import re
import nltk
from nltk.tokenize import sent_tokenize


def download_nltk_data():
    """Download required NLTK sentence tokenizer data."""

    resources = ["punkt", "punkt_tab"]

    for resource in resources:
        try:
            nltk.data.find(f"tokenizers/{resource}")
        except LookupError:
            nltk.download(resource, quiet=True)


def clean_text(text):
    """Clean unnecessary spaces and unwanted characters."""

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = re.sub(r"\s+", " ", text)

    text = re.sub(
        r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text
    )

    return text.strip()


def tokenize_sentences(text):
    """Split English and Indian language text into sentences."""

    text = clean_text(text)

    if not text:
        return []

    # Split using common sentence-ending punctuation
    sentences = re.split(
        r"(?<=[.!?।॥])\s+",
        text
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]

    return sentences


def preprocess_article(text):
    """Complete preprocessing pipeline."""

    cleaned_text = clean_text(text)
    sentences = tokenize_sentences(cleaned_text)

    return sentences
