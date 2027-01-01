
import unicodedata
from rouge_score import rouge_scorer


class UnicodeTokenizer:
    """Tokenizer that supports English and Indian languages."""

    def tokenize(self, text):
        words = []
        current_word = []

        for char in text.lower():
            category = unicodedata.category(char)

            if category.startswith(("L", "M", "N")):
                current_word.append(char)
            else:
                if current_word:
                    words.append("".join(current_word))
                    current_word = []

        if current_word:
            words.append("".join(current_word))

        return words


def evaluate_summary(generated_summary, reference_summary):
    """Evaluate summaries using Unicode-aware ROUGE metrics."""

    if not generated_summary.strip():
        raise ValueError("Generated summary cannot be empty.")

    if not reference_summary.strip():
        raise ValueError("Reference summary cannot be empty.")

    scorer = rouge_scorer.RougeScorer(
        ["rouge1", "rouge2", "rougeL"],
        use_stemmer=False,
        tokenizer=UnicodeTokenizer()
    )

    scores = scorer.score(
        reference_summary,
        generated_summary
    )

    results = {}

    for metric, score in scores.items():
        results[metric.upper()] = {
            "precision": round(score.precision, 4),
            "recall": round(score.recall, 4),
            "f1_score": round(score.fmeasure, 4)
        }

    return results
