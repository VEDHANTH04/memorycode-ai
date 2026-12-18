class ServiceError(Exception):
    def __init__(self, message: str, code: str = "service_error", status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


class HindsightError(ServiceError):
    def __init__(self, message: str, code: str = "hindsight_error", status_code: int = 503):
        super().__init__(message, code, status_code)


class AIServiceError(ServiceError):
    def __init__(self, message: str, code: str = "ai_error", status_code: int = 503):
        super().__init__(message, code, status_code)


class NotFoundError(ServiceError):
    def __init__(self, message: str):
        super().__init__(message, "not_found", 404)
