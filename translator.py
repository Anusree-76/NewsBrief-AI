from deep_translator import MyMemoryTranslator

LANGUAGE_MAP = {
    "en": "english",
    "te": "telugu",
    "ta": "tamil india",
    "kn": "kannada",
    "hi": "hindi"
}


def translate_text(text, source_lang, target_lang):

    if source_lang == target_lang:
        return text

    source = LANGUAGE_MAP.get(source_lang)
    target = LANGUAGE_MAP.get(target_lang)

    if not source or not target:
        raise ValueError("Unsupported language")

    translator = MyMemoryTranslator(
        source=source,
        target=target
    )

    return translator.translate(text)