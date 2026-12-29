class AppError(Exception):
    code = 400
    def __init__(self, message): super().__init__(message); self.message = message
class Unauthorized(AppError): code = 401
class Forbidden(AppError): code = 403
class NotFound(AppError): code = 404
class Conflict(AppError): code = 409
class TooMany(AppError): code = 429
