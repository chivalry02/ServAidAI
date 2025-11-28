class AppError(Exception):
    """应用基础异常"""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR", details: dict = None):
        self.message = message
        self.code = code
        self.details = details or {}
        super().__init__(self.message)

class ConfigurationError(AppError):
    """配置错误"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="CONFIGURATION_ERROR", details=details)

class DatabaseError(AppError):
    """数据库错误"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="DATABASE_ERROR", details=details)

class ValidationError(AppError):
    """验证错误"""
    def __init__(self, message: str, details: dict = None):
        super().__init__(message, code="VALIDATION_ERROR", details=details)
