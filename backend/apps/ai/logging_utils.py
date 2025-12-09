import json
from typing import Any, Dict


def _format_context(context: Dict[str, Any]) -> str:
    safe_context = {}
    for key, value in context.items():
        if value is None or value == '':
            continue
        safe_context[key] = value
    if not safe_context:
        return ''
    return json.dumps(safe_context, ensure_ascii=False, separators=(',', ':'))


def _compose_message(feature: str, stage: str, message: str) -> str:
    feature_str = feature or 'AI'
    stage_str = stage or 'INFO'
    return f'【{feature_str}】【{stage_str}】{message}'


def log_info(logger, feature: str, stage: str, message: str, **context):
    base = _compose_message(feature, stage, message)
    ctx = _format_context(context)
    logger.info(f'{base} | {ctx}' if ctx else base)


def log_warning(logger, feature: str, stage: str, message: str, **context):
    base = _compose_message(feature, stage, message)
    ctx = _format_context(context)
    logger.warning(f'{base} | {ctx}' if ctx else base)


def log_error(logger, feature: str, stage: str, message: str, **context):
    base = _compose_message(feature, stage, message)
    ctx = _format_context(context)
    logger.error(f'{base} | {ctx}' if ctx else base)


