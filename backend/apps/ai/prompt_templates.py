"""
AI 功能提示词模板配置
所有提示词模板都存储在数据库中，前端只传递模板名称
"""

import re


def append_ratio_tag(prompt, ratio_option):
    """
    在提示词末尾添加比例标签
    
    Args:
        prompt: 提示词
        ratio_option: 比例选项（例如：'正方图【1:1】'）
    
    Returns:
        str: 添加了比例标签的提示词
    """
    if not ratio_option or ratio_option == '自动比例':
        return prompt

    # 从比例选项中提取标签（例如：从 '正方图【1:1】' 提取 '【1:1】'）
    match = re.search(r'【(.+?)】', ratio_option)
    if not match:
        return prompt

    ratio_tag = match.group(0)  # 例如：【1:1】

    # 移除提示词末尾可能已存在的比例标签
    clean_prompt = re.sub(r'\s*【.+?】\s*$', '', prompt).strip()

    # 如果提示词末尾没有该标签，则添加
    if not clean_prompt.endswith(ratio_tag):
        return f"{clean_prompt} {ratio_tag}"

    return clean_prompt


def get_prompt(template_type, template_name=None, custom_prompt=None, ratio_option=None):
    """
    获取提示词（从数据库读取）
    
    Args:
        template_type: 模板类型 ('extract_basic', 'extract_premium', 'extract_enhanced', 'extract_advanced', 'extract_comprehensive', 'seamless')
        template_name: 模板名称（可选）
        custom_prompt: 自定义提示词（可选，优先级最高）
        ratio_option: 比例选项（可选，例如：'正方图【1:1】'）
    
    Returns:
        str: 最终使用的提示词
    
    Raises:
        PromptTemplate.DoesNotExist: 如果数据库中没有找到对应的模板
    """
    # 如果提供了自定义提示词，优先使用
    if custom_prompt:
        prompt = custom_prompt.strip()
        # 对自定义提示词也应用比例标签
        if ratio_option:
            prompt = append_ratio_tag(prompt, ratio_option)
        return prompt

    # 从数据库读取
    from .models import PromptTemplate

    # 如果提供了模板名称，从数据库查找
    if template_name:
        template = PromptTemplate.objects.get(
            template_type=template_type,
            name=template_name,
            is_active=True
        )
        prompt = template.prompt
    else:
        # 没有提供模板名称，查找默认模板
        template = PromptTemplate.objects.get(
            template_type=template_type,
            is_default=True,
            is_active=True
        )
        prompt = template.prompt

    # 应用比例标签
    if ratio_option:
        prompt = append_ratio_tag(prompt, ratio_option)

    return prompt


def get_template_list(template_type):
    """
    获取指定类型的所有模板列表（从数据库读取）

    Args:
        template_type: 模板类型 ('extract_basic', 'extract_premium', 'extract_enhanced', 'extract_advanced', 'extract_comprehensive', 'seamless')

    Returns:
        dict: 模板名称到提示词的字典
    """
    from .models import PromptTemplate

    templates = PromptTemplate.objects.filter(
        template_type=template_type,
        is_active=True
    ).order_by('order', 'name')

    return {t.name: t.prompt for t in templates}