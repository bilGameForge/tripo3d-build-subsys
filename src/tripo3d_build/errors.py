"""Errors. Each carries the stable code and the CLI exit status (spec/02, R-21)."""


class Tripo3dError(Exception):
    code = "FAILED"
    exit_code = 1

    def __init__(self, message: str, **details: object) -> None:
        super().__init__(message)
        self.message = message
        self.details = details

    def as_dict(self) -> dict[str, object]:
        return {"code": self.code, "message": self.message, "details": self.details}


class BadInput(Tripo3dError):
    code, exit_code = "BAD_INPUT", 2


class NotFound(Tripo3dError):
    code, exit_code = "NOT_FOUND", 3


class Conflict(Tripo3dError):
    code, exit_code = "CONFLICT", 4


class AuthError(Tripo3dError):
    code, exit_code = "AUTH", 5


class BudgetExceeded(Tripo3dError):
    code, exit_code = "BUDGET", 7
