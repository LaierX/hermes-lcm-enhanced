"""Token counting utilities for LCM.

Uses tiktoken when available, falls back to a CJK-aware estimate.
"""

import logging
import math
import re
from typing import Any, Dict, List

logger = logging.getLogger(__name__)

_CHARS_PER_TOKEN = 4
_CJK_CHAR_RE = re.compile(
    r"[\u2E80-\u9FFF\u3400-\u4DBF\uF900-\uFAFF\uAC00-\uD7AF\u3040-\u309F\u30A0-\u30FF\uFF00-\uFFEF\u3000-\u303F]"
)
_CJK_TOKENS_PER_CHAR = 1.0
_SUPPLEMENTARY_TOKENS_PER_CHAR = 1.5
_ASCII_TOKENS_PER_CHAR = 1.0 / _CHARS_PER_TOKEN
_encoder = None
_encoder_checked = False


def _get_encoder():
    """Lazily load tiktoken cl100k_base encoder."""
    global _encoder, _encoder_checked
    if _encoder_checked:
        return _encoder
    _encoder_checked = True
    try:
        import tiktoken
        _encoder = tiktoken.get_encoding("cl100k_base")
    except Exception:
        logger.debug("tiktoken not available, using char-based estimates")
    return _encoder


def _content_to_text(content: Any) -> str:
    if content is None:
        return ""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        chunks: list[str] = []
        for block in content:
            if isinstance(block, str):
                if block.strip():
                    chunks.append(block)
                continue
            if isinstance(block, dict):
                block_text = block.get("text") or block.get("content")
                if isinstance(block_text, str):
                    if block_text.strip():
                        chunks.append(block_text)
                elif block_text not in (None, "", [], {}):
                    chunks.append(str(block_text))
                continue
            if block not in (None, "", [], {}):
                chunks.append(str(block))
        return "\n".join(chunks)
    if isinstance(content, dict):
        text = content.get("text") or content.get("content")
        if isinstance(text, str):
            return text
        if text in (None, ""):
            return ""
        return str(text)
    return str(content)


def count_tokens(text: Any) -> int:
    """Count tokens in text or structured content."""
    text = _content_to_text(text)
    if not text:
        return 0
    enc = _get_encoder()
    if enc is not None:
        try:
            return len(enc.encode(text))
        except Exception:
            pass
    supplementary_count = sum(1 for ch in text if ord(ch) > 0xFFFF)
    if not _CJK_CHAR_RE.search(text) and supplementary_count == 0:
        return len(text) // _CHARS_PER_TOKEN + 1

    cjk_count = len(_CJK_CHAR_RE.findall(text))
    non_special_count = len(text) - cjk_count - supplementary_count
    tokens = (
        cjk_count * _CJK_TOKENS_PER_CHAR
        + supplementary_count * _SUPPLEMENTARY_TOKENS_PER_CHAR
        + non_special_count * _ASCII_TOKENS_PER_CHAR
    )
    return max(1, math.ceil(tokens))


def count_message_tokens(msg: Dict[str, Any]) -> int:
    """Estimate tokens for a single OpenAI-format message."""
    total = 4  # role + overhead
    total += count_tokens(msg.get("content"))
    for tc in msg.get("tool_calls") or []:
        if isinstance(tc, dict):
            fn = tc.get("function", {})
            total += count_tokens(fn.get("name", ""))
            total += count_tokens(fn.get("arguments", ""))
        total += 3  # per-call overhead
    return total


def count_messages_tokens(messages: List[Dict[str, Any]]) -> int:
    """Estimate total tokens for a message list."""
    return sum(count_message_tokens(m) for m in messages)
