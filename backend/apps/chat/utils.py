"""
聊天工具方法
"""
from __future__ import annotations

from typing import List, Tuple

import re

from django.core.cache import cache

FORBIDDEN_WORDS_CACHE_KEY = 'chat:forbidden_words'
FORBIDDEN_WORDS_CACHE_TIMEOUT = 60 * 5  # 5分钟


def get_active_forbidden_words() -> List[str]:
    """
    获取启用状态的违禁词列表，使用缓存避免频繁查询
    """
    words = cache.get(FORBIDDEN_WORDS_CACHE_KEY)
    if words is None:
        from .models import ChatForbiddenWord  # 避免循环引用

        words = list(
            ChatForbiddenWord.objects.filter(is_active=True)
            .values_list('word', flat=True)
        )
        cache.set(FORBIDDEN_WORDS_CACHE_KEY, words, FORBIDDEN_WORDS_CACHE_TIMEOUT)
    return words


def invalidate_forbidden_words_cache() -> None:
    """
    主动失效违禁词缓存
    """
    cache.delete(FORBIDDEN_WORDS_CACHE_KEY)


def detect_forbidden_words(content: str) -> List[str]:
    """
    检测文本中是否包含违禁词
    :return: 命中的违禁词列表
    """
    if not content:
        return []

    lowered_content = content.lower()
    matched = []

    for word in get_active_forbidden_words():
        normalized = (word or '').strip()
        if not normalized:
            continue
        if normalized.lower() in lowered_content:
            matched.append(normalized)

    # 去重同时保持顺序
    seen = set()
    unique_matches = []
    for word in matched:
        if word not in seen:
            unique_matches.append(word)
            seen.add(word)

    return unique_matches


def mask_forbidden_words(content: str, violations: List[str] | None = None) -> Tuple[str, List[str]]:
    """
    将文本中的违禁词替换为等长的 *，返回替换后的文本和命中的违禁词
    """
    if not content:
        return content, []

    detected = violations if violations is not None else detect_forbidden_words(content)
    if not detected:
        return content, []

    masked_content = content
    for word in detected:
        normalized = (word or '').strip()
        if not normalized:
            continue
        pattern = re.compile(re.escape(normalized), re.IGNORECASE)
        masked_content = pattern.sub('*' * max(len(normalized), 1), masked_content)

    return masked_content, [w for w in detected if (w or '').strip()]


