"""Argument checks for the public functions, run before any model is loaded or file is read.

A wrong kind of argument raises ``TypeError``, a right kind with a wrong value ``ValueError``
(2026-12-03, Efe). Every message names the argument and, where it helps, shows the right form.
"""

from __future__ import annotations

from collections.abc import Iterable
from numbers import Integral, Real
from typing import Any

from .alphabet import _harfleri_birlestir
from .params import FeatureParams


def _check_text(text: object, name: str = "text") -> None:
    """``text`` must be a ``str``; a file is read first, a ``None`` is not a text."""
    if not isinstance(text, str):
        raise TypeError(
            f"{name} must be a str, not {type(text).__name__}. "
            "To analyze a file, read it first: Path('file.txt').read_text(encoding='utf-8')"
        )


def _is_list_like(value: object) -> bool:
    """A list, tuple, NumPy array or pandas Series; a ``str`` is not (it would split into letters)."""
    return not isinstance(value, (str, bytes, dict)) and isinstance(value, Iterable)


def _check_groups(groups: object) -> list[str] | None:
    """``groups`` as a plain list: ``None`` or list-like group names; ``"lexical"`` is not split."""
    if groups is None:
        return None
    if not _is_list_like(groups):
        raise TypeError(f"groups must be a list of group names, e.g. ['lexical'], not {groups!r}")
    adlar = list(groups)  # type: ignore[call-overload]
    if not all(isinstance(g, str) for g in adlar):
        raise TypeError(f"groups must be a list of group names, e.g. ['lexical'], not {groups!r}")
    return adlar


def _as_phrase(phrase: Any) -> Any:
    """A list-like phrase as a plain list (a NumPy array would break ``if not phrase``), its
    letters composed like the text's."""
    if not _is_list_like(phrase):
        return phrase
    return [_harfleri_birlestir(o) if isinstance(o, str) else o for o in phrase]


def _as_phrases(custom_ngrams: Any) -> Any:
    """Each list-like phrase of ``custom_ngrams`` as a plain list; anything else is left for
    ``_obekleri_denetle`` to refuse with its own message."""
    if not _is_list_like(custom_ngrams):
        return custom_ngrams
    return [_as_phrase(o) for o in custom_ngrams]


def _check_params(params: object) -> None:
    """``params`` must be ``None`` or a ``FeatureParams``."""
    if params is not None and not isinstance(params, FeatureParams):
        raise TypeError(
            f"params must be a FeatureParams, e.g. FeatureParams(mattr_window=100), "
            f"not {type(params).__name__}"
        )


def _check_positive_int(value: object, name: str) -> None:
    """A whole number of at least 1. ``True``/``False`` and ``2.0`` are refused."""
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TypeError(f"{name} must be a whole number such as 2, not {value!r}")
    if value < 1:
        raise ValueError(f"{name} must be at least 1, not {value}")


def _check_min_fill(min_fill: object) -> None:
    """A share between 0 and 1: ``0.5`` keeps a last piece that is at least half full."""
    if isinstance(min_fill, bool) or not isinstance(min_fill, Real):
        raise TypeError(f"min_fill must be a number between 0 and 1, e.g. 0.5, not {min_fill!r}")
    if not 0 <= float(min_fill) <= 1:
        raise ValueError(
            f"min_fill must be between 0 and 1 (0.5 keeps a last piece at least half full), "
            f"not {min_fill}"
        )


def _check_segmenting(segment_size: object, min_fill: object, unit: object) -> None:
    """The three segmenting arguments of ``segment_text`` and ``analyze_corpus``."""
    if unit not in ("word", "char"):
        raise ValueError(f"unit must be 'word' or 'char', not {unit!r}")
    _check_positive_int(segment_size, "segment_size")
    _check_min_fill(min_fill)
