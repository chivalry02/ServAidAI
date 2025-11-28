class NLUError(Exception):
    """NLU 服务基础异常"""
    pass

class NLUProcessingError(NLUError):
    """NLU 处理错误"""
    pass

class ModelServiceError(NLUError):
    """模型服务错误"""
    pass

class ModelTimeoutError(NLUError):
    """模型超时错误"""
    pass

class CacheError(NLUError):
    """缓存错误"""
    pass

class ValidationError(NLUError):
    """验证错误"""
    pass
