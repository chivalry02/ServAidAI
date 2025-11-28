"""文本预处理工具"""
import re
from typing import Optional


def normalize_text(text: str) -> str:
    """标准化文本(用于缓存键生成)
    
    Args:
        text: 输入文本
        
    Returns:
        标准化后的文本
    """
    if not text:
        return ""
    # 去除首尾空格
    text = text.strip()
    # 统一空白字符(多个空格/换行符合并为一个空格)
    text = re.sub(r'\s+', ' ', text)
    return text


def clean_text(text: str) -> str:
    """清洗文本
    
    Args:
        text: 输入文本
        
    Returns:
        清洗后的文本
    """
    if not text:
        return ""
    # 去除特殊字符(保留中文、英文、数字、基本标点)
    text = re.sub(r'[^\w\s\u4e00-\u9fff.,!?;:()\[\]{}"\'-]', '', text)
    return text.strip()


def mask_sensitive_info(text: str) -> str:
    """脱敏处理(可选,如果需要在 NLU 前脱敏)
    
    Args:
        text: 输入文本
        
    Returns:
        脱敏后的文本
    """
    if not text:
        return ""
    # 手机号脱敏(11位数字,以1开头)
    text = re.sub(r'1[3-9]\d{9}', '***', text)
    # 邮箱脱敏
    text = re.sub(r'\b[\w.-]+@[\w.-]+\.\w+\b', '***@***.***', text)
    # 身份证号脱敏(18位)
    text = re.sub(r'\d{17}[\dXx]', '***', text)
    # 银行卡号脱敏(16-19位数字)
    text = re.sub(r'\d{16,19}', '****', text)
    return text


def truncate_text(text: str, max_length: int = 5000) -> str:
    """截断文本到指定长度
    
    Args:
        text: 输入文本
        max_length: 最大长度
        
    Returns:
        截断后的文本
    """
    if len(text) <= max_length:
        return text
    return text[:max_length] + "..."
