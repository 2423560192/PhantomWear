"""
AI任务 Celery 异步任务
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

# 导入进阶版任务
from .tasks_advanced import process_extract_advanced_task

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
                    '任务退款',
                    '完成',
                    '积分已退回',
                    task_id=ai_task.id,
                    cost=ai_task.cost,
                    balance=after_score
                )
            else:
                log_error(
                    logger,
                    '任务退款',
                    '失败',
                    '积分退回失败',
                    task_id=ai_task.id
                )
        except Exception as e:
            log_error(
                logger,
                '任务退款',
                '异常',
                f'积分退回异常: {str(e)}',
                task_id=ai_task.id
            )


@shared_task(bind=True, max_retries=0)
def process_extract_basic_task(self, task_id):
    """
    处理普通版AI提取任务
    """
    feature_name = '普通版AI提取'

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
        
        # 调用服务
        success, result = services.call_extract_basic_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            prompt=ai_task.prompt,
            count=ai_task.count,
            task_no=ai_task.task_no
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            output_path_key = 'output_paths' if ai_task.count > 1 else 'output_path'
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
                count=ai_task.count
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


@shared_task(bind=True, max_retries=0)
def process_extract_premium_task(self, task_id):
    """
    处理进阶版AI提取任务
    """
    feature_name = '进阶版AI提取'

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
        
        # 获取4个提示词（如果存在）
        prompts = None
        if ai_task.count == 4 and ai_task.extra_params and 'prompts' in ai_task.extra_params:
            prompts = ai_task.extra_params['prompts']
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
        success, result = services.call_extract_premium_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            prompt=ai_task.prompt,
            count=ai_task.count,
            task_no=ai_task.task_no,
            prompts=prompts  # 传递4个提示词
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            ai_task.output_paths = result.get('output_paths', [])
            ai_task.output_path = result.get('output_paths', [{}])[0] if result.get('output_paths') else ''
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
                count=ai_task.count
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


@shared_task(bind=True, max_retries=0)
def process_extract_enhanced_task(self, task_id):
    """
    处理增强版AI提取任务
    """
    feature_name = '增强版AI提取'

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
        
        # 调用服务
        success, result = services.call_extract_enhanced_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            prompt=ai_task.prompt,
            task_no=ai_task.task_no
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            ai_task.output_path = result.get('output_path', '')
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
                output_path=ai_task.output_path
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
        log_error(logger, feature_name, '异常', f'处理异常: {str(e)}', task_id=task_id)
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


@shared_task(bind=True, max_retries=0)
def process_seamless_task(self, task_id):
    """
    处理AI接回位任务
    """
    feature_name = 'AI接回位'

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
        
        # 调用服务
        success, result = services.call_seamless_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            prompt=ai_task.prompt,
            task_no=ai_task.task_no
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            ai_task.output_path = result.get('output_path', '')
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
                output_path=ai_task.output_path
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
        log_error(logger, feature_name, '异常', f'处理异常: {str(e)}', task_id=task_id)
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


@shared_task(bind=True, max_retries=0)
def process_vectorize_task(self, task_id):
    """
    处理AI矢量化任务
    """
    feature_name = 'AI矢量化'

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
        
        # 调用服务
        output_format = ai_task.prompt or 'eps'
        success, result = services.call_vectorize_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            fmt=output_format
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            ai_task.output_path = result.get('output_path', '')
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
                output_path=ai_task.output_path,
                format=output_format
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
        log_error(logger, feature_name, '异常', f'处理异常: {str(e)}', task_id=task_id)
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


@shared_task(bind=True, max_retries=0)
def process_repaint_task(self, task_id):
    """
    处理AI重绘任务
    """
    feature_name = 'AI重绘'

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
        
        # 解析 prompt 中的参数（JSON 格式）
        import json
        params = {}
        if ai_task.prompt:
            try:
                params = json.loads(ai_task.prompt)
            except (json.JSONDecodeError, TypeError):
                # 如果不是 JSON，当作普通 prompt 处理
                params = {'prompt': ai_task.prompt}
        
        # 调用服务
        success, result = services.call_repaint_service(
            image_path=ai_task.image_path,
            username=ai_task.user.username,
            params=params
        )
        
        if success and result.get('success'):
            # 更新任务结果（积分已在创建时扣除，这里不需要再扣除）
            ai_task.output_path = result.get('output_path', '')
            output_paths = result.get('output_paths', [])
            if output_paths:
                ai_task.output_paths = output_paths
            # 确保 backup_path 不为 None（数据库字段不允许 null）
            backup_path = result.get('backup_path', '')
            ai_task.backup_path = backup_path if backup_path is not None else ''
            ai_task.logs = result.get('logs', [])
            # 保存生成的提示词（如果存在）
            generated_prompt = result.get('generated_prompt')
            if generated_prompt:
                # 将生成的提示词添加到 logs 中，方便前端提取
                if not isinstance(ai_task.logs, list):
                    ai_task.logs = []
                # 在 logs 中添加一个特殊标记，方便前端识别
                ai_task.logs.append(f'[GENERATED_PROMPT]{generated_prompt}[/GENERATED_PROMPT]')
                log_info(
                    logger,
                    feature_name,
                    '生成',
                    '提示词已保存',
                    task_id=task_id,
                    prompt_preview=generated_prompt[:100]
                )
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
                has_generated_prompt=bool(generated_prompt)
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
        log_error(logger, feature_name, '异常', f'处理异常: {str(e)}', task_id=task_id)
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


@shared_task(bind=True, max_retries=0)
def process_extract_comprehensive_task(self, task_id):
    """
    处理多模态提取AI提取任务 - 同时使用四种方式处理
    """
    import time
    feature_name = '多模态提取AI提取'
    
    try:
        main_task = AITask.objects.get(id=task_id)
        log_info(
            logger,
            feature_name,
            '开始',
            '主任务开始',
            task_id=task_id,
            user=main_task.user.username
        )
        # 更新状态为处理中
        main_task.status = AITask.STATUS_PROCESSING
        main_task.started_at = timezone.now()
        main_task.celery_task_id = self.request.id
        main_task.save(update_fields=['status', 'started_at', 'celery_task_id'])
        
        # 获取提示词和参数
        extra_params = main_task.extra_params or {}
        prompts = extra_params.get('prompts', {})
        ratio_option = extra_params.get('ratio_option', '')
        
        prompt_basic = prompts.get('basic', '')
        prompt_premium = prompts.get('premium', '')
        prompt_enhanced = prompts.get('enhanced', '')
        prompt_advanced = prompts.get('advanced', '')
        
        # 创建4个子任务
        sub_tasks = []
        
        # 1. 普通版任务
        basic_task = AITask.objects.create(
            user=main_task.user,
            task_type=AITask.TASK_TYPE_EXTRACT_BASIC,
            status=AITask.STATUS_PENDING,
            image_path=main_task.image_path,
            prompt=prompt_basic,
            count=1,
            task_no=1,
            cost=0,  # 子任务不扣积分
            score_deducted=False,
            extra_params={'parent_task_id': task_id, 'version': 'basic'}
        )
        basic_result = process_extract_basic_task.delay(basic_task.id)
        sub_tasks.append({
            'task_id': basic_task.id,
            'celery_id': basic_result.id,
            'version': 'basic',
            'name': '普通版'
        })
        
        # 2. 进阶版任务
        premium_task = AITask.objects.create(
            user=main_task.user,
            task_type=AITask.TASK_TYPE_EXTRACT_PREMIUM,
            status=AITask.STATUS_PENDING,
            image_path=main_task.image_path,
            prompt=prompt_premium,
            count=1,
            task_no=1,
            cost=0,
            score_deducted=False,
            extra_params={'parent_task_id': task_id, 'version': 'premium'}
        )
        premium_result = process_extract_premium_task.delay(premium_task.id)
        sub_tasks.append({
            'task_id': premium_task.id,
            'celery_id': premium_result.id,
            'version': 'premium',
            'name': '进阶版'
        })
        
        # 3. 增强版任务
        enhanced_task = AITask.objects.create(
            user=main_task.user,
            task_type=AITask.TASK_TYPE_EXTRACT_ENHANCED,
            status=AITask.STATUS_QUEUED,
            image_path=main_task.image_path,
            prompt=prompt_enhanced,
            count=1,
            task_no=1,
            cost=0,
            score_deducted=False,
            extra_params={'parent_task_id': task_id, 'version': 'enhanced'}
        )
        from .concurrency import enqueue_or_start_task
        enqueue_or_start_task(enhanced_task)
        sub_tasks.append({
            'task_id': enhanced_task.id,
            'celery_id': None,  # 增强版使用队列系统
            'version': 'enhanced',
            'name': '增强版'
        })
        
        # 4. 进阶版Pro任务（固定4K分辨率）
        # 从ratio_option解析aspect_ratio（如果ratio_option包含【1:1】这样的格式，提取出1:1）
        aspect_ratio = '1:1'  # 默认比例
        if ratio_option:
            import re
            # 尝试从ratio_option中提取比例，例如"正方图【1:1】" -> "1:1"
            match = re.search(r'【(\d+:\d+)】', ratio_option)
            if match:
                aspect_ratio = match.group(1)
            elif ':' in ratio_option and len(ratio_option.split(':')) == 2:
                # 如果ratio_option本身就是"1:1"格式，直接使用
                aspect_ratio = ratio_option
        
        advanced_task = AITask.objects.create(
            user=main_task.user,
            task_type=AITask.TASK_TYPE_EXTRACT_ADVANCED,
            status=AITask.STATUS_PENDING,
            image_path=main_task.image_path,
            prompt=prompt_advanced,
            count=1,
            task_no=1,
            cost=0,
            score_deducted=False,
            extra_params={
                'parent_task_id': task_id,
                'version': 'advanced',
                'aspect_ratio': aspect_ratio,
                'resolution': '4K'  # 固定4K
            }
        )
        advanced_result = process_extract_advanced_task.delay(advanced_task.id)
        sub_tasks.append({
            'task_id': advanced_task.id,
            'celery_id': advanced_result.id,
            'version': 'advanced',
            'name': '进阶版Pro'
        })
        
        # 保存子任务ID到主任务
        main_task.extra_params['sub_task_ids'] = [st['task_id'] for st in sub_tasks]
        main_task.save(update_fields=['extra_params'])
        
        # 轮询等待所有子任务完成
        max_wait_time = 600  # 最多等待10分钟
        check_interval = 2  # 每2秒检查一次
        start_time = time.time()
        completed_versions = set()
        failed_versions = set()
        
        main_task.logs = [f'已创建4个子任务，开始处理...']
        main_task.save(update_fields=['logs'])
        
        while len(completed_versions) + len(failed_versions) < 4:
            if time.time() - start_time > max_wait_time:
                log_error(logger, feature_name, '超时', '多模态提取子任务等待超时', task_id=task_id)
                break
            
            for sub_task in sub_tasks:
                if sub_task['version'] in completed_versions or sub_task['version'] in failed_versions:
                    continue
                    
                try:
                    sub_ai_task = AITask.objects.get(id=sub_task['task_id'])
                    
                    if sub_ai_task.status == AITask.STATUS_COMPLETED:
                        completed_versions.add(sub_task['version'])
                    elif sub_ai_task.status == AITask.STATUS_FAILED:
                        failed_versions.add(sub_task['version'])
                except AITask.DoesNotExist:
                    pass
            
            # 更新进度日志
            progress_log = f'处理进度: {len(completed_versions) + len(failed_versions)}/4 完成'
            if not main_task.logs or main_task.logs[-1] != progress_log:
                main_task.logs.append(progress_log)
                main_task.save(update_fields=['logs'])
            
            if len(completed_versions) + len(failed_versions) < 4:
                time.sleep(check_interval)
        
        # 收集所有结果（按顺序：basic, premium, enhanced, advanced）
        final_output_paths = []
        final_versions = []
        version_order = ['basic', 'premium', 'enhanced', 'advanced']
        for version in version_order:
            for sub_task in sub_tasks:
                if sub_task['version'] == version:
                    try:
                        sub_ai_task = AITask.objects.get(id=sub_task['task_id'])
                        if sub_ai_task.status == AITask.STATUS_COMPLETED:
                            if sub_ai_task.output_path:
                                final_output_paths.append(sub_ai_task.output_path)
                                final_versions.append(version)
                            elif sub_ai_task.output_paths and len(sub_ai_task.output_paths) > 0:
                                final_output_paths.append(sub_ai_task.output_paths[0])
                                final_versions.append(version)
                    except AITask.DoesNotExist:
                        pass
                    break
        
        # 更新主任务结果
        if len(final_output_paths) >= 2:  # 至少2个成功才算成功
            main_task.output_paths = final_output_paths[:4]  # 最多4张
            main_task.output_path = final_output_paths[0] if final_output_paths else ''
            main_task.backup_path = main_task.image_path
            # 保存版本信息，供历史记录和前端精确识别（即使有部分失败也不会错位）
            extra = main_task.extra_params or {}
            extra['versions'] = final_versions[:4]
            main_task.extra_params = extra
            success_msg = f'多模态提取处理完成，成功生成 {len(final_output_paths)} 张图片'
            main_task.logs.append(success_msg)
            main_task.status = AITask.STATUS_COMPLETED
            main_task.completed_at = timezone.now()
            main_task.save()
            log_info(
                logger,
                feature_name,
                '完成',
                '主任务完成',
                task_id=task_id,
                success_count=len(final_output_paths)
            )
        else:
            # 失败太多，退回积分
            main_task.status = AITask.STATUS_FAILED
            main_task.error_message = f'多模态提取处理失败，仅成功 {len(final_output_paths)} 张图片'
            main_task.completed_at = timezone.now()
            refund_task_score(main_task)
            main_task.save()
            log_error(
                logger,
                feature_name,
                '失败',
                main_task.error_message,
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
            main_task = AITask.objects.get(id=task_id)
            main_task.status = AITask.STATUS_FAILED
            main_task.error_message = str(e)
            main_task.completed_at = timezone.now()
            refund_task_score(main_task)
            main_task.save()
        except AITask.DoesNotExist:
            pass

