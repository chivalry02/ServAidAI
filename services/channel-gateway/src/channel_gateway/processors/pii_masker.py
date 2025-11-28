import re
from typing import Dict, List, Tuple
from channel_gateway.config import settings
from channel_gateway.core.logging import logger

class PIIMasker:
    """PII 脱敏器"""
    
    def __init__(self):
        # 手机号正则（中国大陆）
        self.phone_pattern = re.compile(r'1[3-9]\d{9}')
        
        # 身份证号正则
        self.id_card_pattern = re.compile(r'\d{17}[\dXx]')
        
        # 银行卡号正则（16-19位数字）
        self.bank_card_pattern = re.compile(r'\b\d{16,19}\b')
        
        # 邮箱正则
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
    
    def detect_and_mask(self, text: str) -> Tuple[str, Dict[str, List[str]]]:
        """
        检测并脱敏敏感信息
        
        Args:
            text: 原始文本
            
        Returns:
            (脱敏后的文本, 检测到的PII信息)
        """
        pii_detected = {}
        masked_text = text
        
        # 检测手机号
        if settings.PII_DETECT_PHONES:
            phones = self.phone_pattern.findall(text)
            if phones:
                pii_detected['phones'] = phones
                for phone in phones:
                    masked_phone = phone[:3] + '****' + phone[7:]
                    masked_text = masked_text.replace(phone, masked_phone)
                logger.info("PII detected: phones", count=len(phones))
        
        # 检测身份证号
        if settings.PII_DETECT_ID_CARDS:
            id_cards = self.id_card_pattern.findall(text)
            if id_cards:
                pii_detected['id_cards'] = id_cards
                for id_card in id_cards:
                    masked_id = id_card[:6] + '********' + id_card[14:]
                    masked_text = masked_text.replace(id_card, masked_id)
                logger.info("PII detected: id_cards", count=len(id_cards))
        
        # 检测银行卡号
        if settings.PII_DETECT_BANK_CARDS:
            bank_cards = self.bank_card_pattern.findall(text)
            if bank_cards:
                pii_detected['bank_cards'] = bank_cards
                for card in bank_cards:
                    masked_card = card[:4] + '****' + card[-4:]
                    masked_text = masked_text.replace(card, masked_card)
                logger.info("PII detected: bank_cards", count=len(bank_cards))
        
        # 检测邮箱（可选，通常不需要脱敏）
        emails = self.email_pattern.findall(text)
        if emails:
            pii_detected['emails'] = emails
        
        return masked_text, pii_detected
    
    def mask_message(self, message_text: str) -> Tuple[str, Dict[str, List[str]]]:
        """
        脱敏消息文本
        
        Args:
            message_text: 消息文本
            
        Returns:
            (脱敏后的文本, 检测到的PII信息)
        """
        if not settings.PII_MASKING_ENABLED:
            return message_text, {}
        
        return self.detect_and_mask(message_text)
