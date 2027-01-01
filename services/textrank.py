
import re
import numpy as np
import networkx as nx

from collections import Counter
from app.services.preprocessor import preprocess_article


def tokenize_sentence(sentence):
    """Extract Unicode words from sentences."""

    return re.findall(r"[^\W\d_]+", sentence.lower(), re.UNICODE)


def sentence_similarity(sentence1, sentence2):
    """Calculate similarity between two sentences."""

    words1 = tokenize_sentence(sentence1)
    words2 = tokenize_sentence(sentence2)

    if not words1 or not words2:
        return 0.0

    # Common English stop words
    stop_words = {
        "the", "is", "are", "was", "were", "a", "an",
        "and", "or", "but", "in", "on", "at", "to",
        "of", "for", "with", "by", "as", "it", "this",
        "that", "from", "has", "have", "had", "be"
    }

    words1 = [word for word in words1 if word not in stop_words]
    words2 = [word for word in words2 if word not in stop_words]

    if not words1 or not words2:
        return 0.0

    freq1 = Counter(words1)
    freq2 = Counter(words2)

    all_words = set(freq1) | set(freq2)

    numerator = sum(
        freq1[word] * freq2[word]
        for word in all_words
    )

    denominator = (
        sum(value ** 2 for value in freq1.values()) ** 0.5
        *
        sum(value ** 2 for value in freq2.values()) ** 0.5
    )

    if denominator == 0:
        return 0.0

    return numerator / denominator


def build_similarity_matrix(sentences):
    """Create a sentence similarity matrix."""

    size = len(sentences)
    similarity_matrix = np.zeros((size, size))

    for i in range(size):
        for j in range(i + 1, size):

            similarity = sentence_similarity(
                sentences[i], sentences[j]
            )

            similarity_matrix[i][j] = similarity
            similarity_matrix[j][i] = similarity

    return similarity_matrix


def generate_summary(text, summary_length="medium"):
    """Generate an extractive summary using TextRank."""

    sentences = preprocess_article(text)

    if not sentences:
        return ""

    if len(sentences) <= 2:
        return " ".join(sentences)

    similarity_matrix = build_similarity_matrix(sentences)

    graph = nx.from_numpy_array(similarity_matrix)

    scores = nx.pagerank(graph, weight="weight")

    ranked_sentences = sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    )

    length_options = {
        "short": 0.20,
        "medium": 0.30,
        "long": 0.40
    }

    percentage = length_options.get(
        summary_length.lower(), 0.30
    )

    number_of_sentences = max(
        1, int(len(sentences) * percentage)
    )

    number_of_sentences = min(
        number_of_sentences, len(sentences)
    )

    selected_indices = [
        index for index, score in
        ranked_sentences[:number_of_sentences]
    ]

    selected_indices.sort()

    summary = " ".join(
        sentences[index] for index in selected_indices
    )

    return summary
