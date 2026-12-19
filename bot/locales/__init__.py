from . import fa, en

LOCALES = {
    "fa": fa.TEXTS,
    "en": en.TEXTS,
}


def get_text(lang: str, key: str, **kwargs) -> str:
    texts = LOCALES.get(lang) or LOCALES["fa"]
    text = texts.get(key, key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, ValueError):
            return text
    return text
