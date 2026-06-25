"""Streamlit Python 3.14 호환 패치 (format_func=None 버그 수정)."""

from __future__ import annotations


def apply_streamlit_patch() -> None:
    from streamlit.elements.lib import options_selector_utils

    if getattr(options_selector_utils.create_mappings, "_crm_patched", False):
        return

    original = options_selector_utils.create_mappings

    def patched_create_mappings(options, format_func=str):
        if format_func is None:
            format_func = str
        return original(options, format_func)

    patched_create_mappings._crm_patched = True  # type: ignore[attr-defined]
    options_selector_utils.create_mappings = patched_create_mappings
