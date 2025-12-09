"""
AI 工作流并发与排队控制工具。
"""
from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Dict

from django.conf import settings
from django.db import connection, transaction

from .models import AITask

logger = logging.getLogger(__name__)

DEFAULT_LIMITED_TASK_TYPES: tuple[str, ...] = (
    AITask.TASK_TYPE_EXTRACT_ENHANCED,
    AITask.TASK_TYPE_SEAMLESS,
    AITask.TASK_TYPE_REPAINT,  # AI重绘：一次只能一个用户并发
)


def _get_configured_task_types() -> tuple[str, ...]:
    cfg = getattr(settings, "AI_CONCURRENCY_LIMIT", {})
    task_types = cfg.get("task_types")
    if task_types:
        return tuple(task_types)
    return DEFAULT_LIMITED_TASK_TYPES


def _get_task_type_limits() -> Dict[str, int]:
    cfg = getattr(settings, "AI_CONCURRENCY_LIMIT", {})
    raw_limits = cfg.get("per_task_limits") or {}
    normalized: Dict[str, int] = {}
    # 默认设置：REPAINT 任务一次只能一个用户并发
    normalized[str(AITask.TASK_TYPE_REPAINT)] = 1
    for task_type, limit in raw_limits.items():
        if task_type is None:
            continue
        try:
            slots = max(int(limit), 1)
        except (TypeError, ValueError):
            continue
        normalized[str(task_type)] = slots
    return normalized


TASK_TYPE_LIMITS: Dict[str, int] = _get_task_type_limits()
CONFIGURED_TASK_TYPES: tuple[str, ...] = _get_configured_task_types()
LIMITED_TASK_TYPES: tuple[str, ...] = tuple(sorted(set(CONFIGURED_TASK_TYPES) | set(TASK_TYPE_LIMITS.keys())))
SHARED_LIMIT_TASK_TYPES: tuple[str, ...] = tuple(t for t in CONFIGURED_TASK_TYPES if t not in TASK_TYPE_LIMITS)
MAX_ACTIVE_SLOTS: int = max(
    int(getattr(settings, "AI_CONCURRENCY_LIMIT", {}).get("max_active", 2)),
    1,
)
ACTIVE_STATUSES: tuple[str, ...] = (
    AITask.STATUS_PENDING,
    AITask.STATUS_PROCESSING,
)


@dataclass
class QueueSnapshot:
    in_queue: bool
    queue_position: int
    queue_size: int
    active_slots: int
    max_slots: int

    def to_dict(self) -> Dict[str, int | bool]:
        return {
            "in_queue": self.in_queue,
            "queue_position": self.queue_position,
            "queue_size": self.queue_size,
            "active_slots": self.active_slots,
            "max_slots": self.max_slots,
        }


def _is_limited_task(task_type: str) -> bool:
    return task_type in LIMITED_TASK_TYPES


def _has_task_specific_limit(task_type: str | None) -> bool:
    return bool(task_type and task_type in TASK_TYPE_LIMITS)


def _max_slots_for_task(task_type: str | None) -> int:
    if _has_task_specific_limit(task_type):
        return TASK_TYPE_LIMITS[str(task_type)]
    return MAX_ACTIVE_SLOTS


def _active_task_count(task_type: str | None = None, user=None) -> int:
    """
    统计活跃任务数
    
    Args:
        task_type: 任务类型，如果为 None 则统计共享限制的任务类型
        user: 用户对象，如果提供则只统计该用户的任务
    """
    qs = AITask.objects.filter(status__in=ACTIVE_STATUSES)
    if user:
        qs = qs.filter(user=user)
    if task_type:
        return qs.filter(task_type=task_type).count()
    if not SHARED_LIMIT_TASK_TYPES:
        return 0
    return qs.filter(task_type__in=SHARED_LIMIT_TASK_TYPES).count()


def _queue_length(task_type: str | None = None) -> int:
    qs = AITask.objects.filter(status=AITask.STATUS_QUEUED)
    if task_type:
        return qs.filter(task_type=task_type).count()
    if not SHARED_LIMIT_TASK_TYPES:
        return 0
    return qs.filter(task_type__in=SHARED_LIMIT_TASK_TYPES).count()


def _queue_position(task: AITask) -> int:
    if task.status != AITask.STATUS_QUEUED:
        return 0
    if not _is_limited_task(task.task_type):
        return 0
    queue_queryset = AITask.objects.filter(
        status=AITask.STATUS_QUEUED,
        created_at__lt=task.created_at,
    )
    if _has_task_specific_limit(task.task_type):
        queue_queryset = queue_queryset.filter(task_type=task.task_type)
    else:
        queue_queryset = queue_queryset.filter(task_type__in=SHARED_LIMIT_TASK_TYPES)
    return queue_queryset.count() + 1


def _build_snapshot(task: AITask | None = None, *, in_queue: bool | None = None) -> QueueSnapshot:
    if task is None or not _is_limited_task(task.task_type):
        computed_in_queue = in_queue if in_queue is not None else False
        return QueueSnapshot(
            in_queue=computed_in_queue,
            queue_position=0,
            queue_size=0,
            active_slots=0,
            max_slots=_max_slots_for_task(None),
        )

    task_type = task.task_type
    if _has_task_specific_limit(task_type):
        queue_size = _queue_length(task_type)
        active = _active_task_count(task_type)
        max_slots = _max_slots_for_task(task_type)
    else:
        queue_size = _queue_length()
        active = _active_task_count()
        max_slots = MAX_ACTIVE_SLOTS

    position = _queue_position(task)
    computed_in_queue = in_queue if in_queue is not None else task.status == AITask.STATUS_QUEUED
    return QueueSnapshot(
        in_queue=computed_in_queue,
        queue_position=position,
        queue_size=queue_size,
        active_slots=active,
        max_slots=max_slots,
    )


def _dispatch_task(ai_task: AITask) -> None:
    """触发 Celery 任务执行"""
    if ai_task.task_type == AITask.TASK_TYPE_EXTRACT_ENHANCED:
        from .tasks import process_extract_enhanced_task

        process_extract_enhanced_task.delay(ai_task.id)
    elif ai_task.task_type == AITask.TASK_TYPE_SEAMLESS:
        from .tasks import process_seamless_task

        process_seamless_task.delay(ai_task.id)
    else:
        # 其它任务类型暂不做限流，仍执行
        from .tasks import (
            process_extract_basic_task,
            process_extract_premium_task,
            process_repaint_task,
            process_vectorize_task,
        )

        task_dispatch_map = {
            AITask.TASK_TYPE_EXTRACT_BASIC: process_extract_basic_task,
            AITask.TASK_TYPE_EXTRACT_PREMIUM: process_extract_premium_task,
            AITask.TASK_TYPE_REPAINT: process_repaint_task,
            AITask.TASK_TYPE_VECTORIZE: process_vectorize_task,
        }
        dispatcher = task_dispatch_map.get(ai_task.task_type)
        if dispatcher:
            dispatcher.delay(ai_task.id)


def _start_task(ai_task: AITask) -> QueueSnapshot:
    if ai_task.status != AITask.STATUS_PENDING:
        ai_task.status = AITask.STATUS_PENDING
        ai_task.save(update_fields=["status"])
    _dispatch_task(ai_task)
    return _build_snapshot(ai_task, in_queue=False)


def enqueue_or_start_task(ai_task: AITask) -> QueueSnapshot:
    """
    根据当前活跃槽位决定任务是立即执行还是排队。
    对于 REPAINT 任务，同时检查全局和用户级别的并发限制。
    """
    if not _is_limited_task(ai_task.task_type):
        return _start_task(ai_task)

    limit = _max_slots_for_task(ai_task.task_type)
    has_specific_limit = _has_task_specific_limit(ai_task.task_type)
    
    # 检查全局并发限制
    active_global = _active_task_count(ai_task.task_type if has_specific_limit else None)
    
    # 对于 REPAINT 任务，还需要检查用户级别的并发限制
    active_user = 0
    if ai_task.task_type == AITask.TASK_TYPE_REPAINT:
        active_user = _active_task_count(ai_task.task_type, user=ai_task.user)
        logger.info(
            f"任务 {ai_task.id} ({ai_task.task_type}) 并发检查: "
            f"全局活跃任务数={active_global}, 用户({ai_task.user.username})活跃任务数={active_user}, "
            f"限制={limit}, 有独立限制={has_specific_limit}"
        )
        
        # REPAINT 任务需要同时满足：全局 < 1 且 用户 < 1
        if active_global >= limit or active_user >= limit:
            if ai_task.status != AITask.STATUS_QUEUED:
                ai_task.status = AITask.STATUS_QUEUED
                ai_task.save(update_fields=["status"])
            reason = "全局" if active_global >= limit else "用户"
            logger.info(
                f"任务 {ai_task.id} ({ai_task.task_type}) 已加入队列 "
                f"（{reason}活跃任务数 {active_global if active_global >= limit else active_user} >= 限制 {limit}）"
            )
            return _build_snapshot(ai_task, in_queue=True)
    else:
        # 其他任务类型只检查全局限制
        logger.info(
            f"任务 {ai_task.id} ({ai_task.task_type}) 并发检查: "
            f"活跃任务数={active_global}, 限制={limit}, 有独立限制={has_specific_limit}"
        )
        
        if active_global >= limit:
            if ai_task.status != AITask.STATUS_QUEUED:
                ai_task.status = AITask.STATUS_QUEUED
                ai_task.save(update_fields=["status"])
                logger.info(f"任务 {ai_task.id} ({ai_task.task_type}) 已加入队列（活跃任务数 {active_global} >= 限制 {limit}）")
        return _build_snapshot(ai_task, in_queue=True)

    logger.info(f"任务 {ai_task.id} ({ai_task.task_type}) 立即执行（活跃任务数 {active_global} < 限制 {limit}）")
    return _start_task(ai_task)


def dispatch_queued_tasks() -> int:
    """
    在任务释放槽位后调用，按顺序唤醒队列中的任务。
    """
    dispatched = 0

    if not LIMITED_TASK_TYPES:
        return dispatched

    # 先处理有独立并发限制的任务类型
    for task_type, limit in TASK_TYPE_LIMITS.items():
        active_global = _active_task_count(task_type)
        logger.info(f"检查 {task_type} 任务队列: 全局活跃={active_global}, 限制={limit}")
        
        # 对于 REPAINT 任务，需要同时检查全局和用户级别的限制
        if task_type == AITask.TASK_TYPE_REPAINT:
            while active_global < limit:
                with transaction.atomic():
                    queued_tasks = list(
                        _build_queue_queryset()
                        .filter(task_type=task_type, status=AITask.STATUS_QUEUED)
                        .order_by("created_at")
                    )
                
                if not queued_tasks:
                    break
                
                # 找到第一个同时满足全局和用户限制的任务
                task_to_dispatch = None
                for task in queued_tasks:
                    active_user = _active_task_count(task_type, user=task.user)
                    if active_user < limit:
                        task_to_dispatch = task
                        break
                
                if not task_to_dispatch:
                    # 所有队列中的任务都不满足用户级别限制
                    logger.info(f"队列中的 {task_type} 任务都不满足用户级别限制，等待中...")
                    break
                
                task_to_dispatch.status = AITask.STATUS_PENDING
                task_to_dispatch.save(update_fields=["status"])
                logger.info(
                    f"从队列中唤醒任务 {task_to_dispatch.id} ({task_type}), "
                    f"用户: {task_to_dispatch.user.username}"
                )
                _dispatch_task(task_to_dispatch)
                dispatched += 1
                active_global = _active_task_count(task_type)  # 更新全局活跃任务数
        else:
            # 其他任务类型只检查全局限制
            while active_global < limit:
                with transaction.atomic():
                    queued_tasks = list(
                        _build_queue_queryset()
                        .filter(task_type=task_type, status=AITask.STATUS_QUEUED)
                        .order_by("created_at")[:1]
                    )

                if not queued_tasks:
                    break

                task = queued_tasks[0]
                task.status = AITask.STATUS_PENDING
                task.save(update_fields=["status"])
                logger.info(f"从队列中唤醒任务 {task.id} ({task_type})")
                _dispatch_task(task)
                dispatched += 1
                active_global = _active_task_count(task_type)  # 更新活跃任务数

    if not SHARED_LIMIT_TASK_TYPES:
        return dispatched

    # 再处理共享并发限制的任务
    while True:
        available_slots = MAX_ACTIVE_SLOTS - _active_task_count()
        if available_slots <= 0:
            break

        with transaction.atomic():
            queued_tasks = list(
                _build_queue_queryset()
                .filter(task_type__in=SHARED_LIMIT_TASK_TYPES, status=AITask.STATUS_QUEUED)
                .order_by("created_at")[:available_slots]
            )

        if not queued_tasks:
            break

        for task in queued_tasks:
            task.status = AITask.STATUS_PENDING
            task.save(update_fields=["status"])
            _dispatch_task(task)
            dispatched += 1

    return dispatched


def _build_queue_queryset():
    qs = AITask.objects.all()

    features = getattr(connection, "features", None)
    supports_select_for_update = bool(
        features and getattr(features, "supports_select_for_update", False)
    )
    if not supports_select_for_update:
        return qs

    select_kwargs = {}
    if getattr(features, "has_select_for_update_skip_locked", False):
        select_kwargs["skip_locked"] = True
    return qs.select_for_update(**select_kwargs)


def get_queue_snapshot_for_task(ai_task: AITask) -> Dict[str, int | bool]:
    """
    用于接口返回，提供当前排队/并发情况。
    """
    if not _is_limited_task(ai_task.task_type):
        return {
            "in_queue": False,
            "queue_position": 0,
            "queue_size": 0,
            "active_slots": 0,
            "max_slots": MAX_ACTIVE_SLOTS,
        }
    return _build_snapshot(ai_task).to_dict()
