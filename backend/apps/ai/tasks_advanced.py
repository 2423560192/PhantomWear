"""
进阶版AI提取任务 - 使用Gemini原生格式
"""
import logging
from celery import shared_task
from django.utils import timezone
from django.conf import settings
from apps.ai.models import AITask
from apps.ai import services
from apps.scores.models import ScoreManager
from .concurrency import dispatch_queued_tasks
from .logging_utils import log_info, log_error, log_warning

logger = logging.getLogger(__name__)


def refund_task_score(ai_task):
    """
    退回任务积分（如果已扣除）
    """
    if ai_task.score_deducted and ai_task.cost > 0:
        try:
            success, after_score = ScoreManager.add_score(
                username=ai_task.user.username,
                amount=ai_task.cost,
                feature='REFUND',
                extra={
                    'task_id': ai_task.id,
                    'task_type': ai_task.task_type,
                    'reason': '任务失败退回积分'
                }
            )
            if success:
                ai_task.score_deducted = False  # 标记积分已退回
                log_info(
                    logger,
                    '进阶版Pro任务',
                    '完成',
                    '积分已退回',
                    task_id=ai_task.id,
                    cost=ai_task.cost,
                    balance=after_score
                )
            else:
                log_error(logger, '进阶版Pro任务', '失败', '积分退回失败', task_id=ai_task.id)
        except Exception as e:
            log_error(logger, '进阶版Pro任务', '异常', f'积分退回异常: {str(e)}', task_id=ai_task.id)


@shared_task(bind=True, max_retries=0)
def process_extract_advanced_task(self, task_id):
    """
    处理进阶版AI提取任务 - 使用Gemini原生格式
    """
    feature_name = '进阶版Pro AI提取'

    try:
        ai_task = AITask.objects.get(id=task_id)
        log_info(
            logger,
            feature_name,
            '开始',
            '任务开始',
            task_id=task_id,
            user=ai_task.user.username
        )
        # 更新状态为处理中
        ai_task.status = AITask.STATUS_PROCESSING
        ai_task.started_at = timezone.now()
        ai_task.celery_task_id = self.request.id
        ai_task.save(update_fields=['status', 'started_at', 'celery_task_id'])
        
        # 从任务中获取额外参数
        extra_params = ai_task.extra_params or {}
        aspect_ratio = extra_params.get('aspect_ratio', '1:1')
        resolution = extra_params.get('resolution', '2K')
        prompts = extra_params.get('prompts') if ai_task.count == 4 else None
        
        if prompts:
            preview_prompts = [p[:50] + '...' if len(p) > 50 else p for p in prompts]
            log_info(
                logger,
                feature_name,
                '参数',
                '使用自定义4提示词',
                task_id=task_id,
                prompts=preview_prompts
            )
        
        # 调用服务
        success, result = services.call_extract_advanced_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            prompt=ai_task.prompt,
            count=ai_task.count,
            aspect_ratio=aspect_ratio,
            resolution=resolution,
            task_no=ai_task.task_no,
            prompts=prompts  # 传递4个提示词
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            ai_task.output_path = result.get('output_path', '')
            if result.get('output_paths'):
                ai_task.output_paths = result.get('output_paths', [])
            # 确保 backup_path 不为 None（数据库字段不允许 null）
            backup_path = result.get('backup_path', '')
            ai_task.backup_path = backup_path if backup_path is not None else ''
            ai_task.logs = result.get('logs', [])
            ai_task.status = AITask.STATUS_COMPLETED
            ai_task.completed_at = timezone.now()
            ai_task.save()
            log_info(
                logger,
                feature_name,
                '完成',
                '任务完成',
                task_id=task_id,
                output_paths=len(ai_task.output_paths or []),
                resolution=resolution,
                aspect_ratio=aspect_ratio
            )
        else:
            # 任务失败，退回积分
            ai_task.status = AITask.STATUS_FAILED
            ai_task.error_message = result.get('message', '处理失败')
            ai_task.logs = result.get('logs', [])
            ai_task.completed_at = timezone.now()
            refund_task_score(ai_task)  # 退回积分
            ai_task.save()
            log_error(
                logger,
                feature_name,
                '失败',
                ai_task.error_message or '处理失败',
                task_id=task_id
            )
            
    except AITask.DoesNotExist:
        log_error(logger, feature_name, '异常', '任务不存在', task_id=task_id)
    except Exception as e:
        log_error(
            logger,
            feature_name,
            '异常',
            f'处理异常: {str(e)}',
            task_id=task_id
        )
        try:
            ai_task = AITask.objects.get(id=task_id)
            ai_task.status = AITask.STATUS_FAILED
            ai_task.error_message = str(e)
            ai_task.completed_at = timezone.now()
            refund_task_score(ai_task)  # 退回积分
            ai_task.save()
        except AITask.DoesNotExist:
            pass
    finally:
        try:
            dispatch_queued_tasks()
        except Exception as queue_err:
            log_warning(logger, feature_name, '调度', '调度排队任务失败', error=str(queue_err))
