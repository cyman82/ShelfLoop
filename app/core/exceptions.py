from fastapi import HTTPException, status


class AppException(HTTPException):
    def __init__(self, status_code: int, detail: str) -> None:
        super().__init__(status_code=status_code, detail=detail)


def bad_request(detail: str) -> AppException:
    return AppException(status.HTTP_400_BAD_REQUEST, detail)


def forbidden(detail: str) -> AppException:
    return AppException(status.HTTP_403_FORBIDDEN, detail)


def not_found(detail: str) -> AppException:
    return AppException(status.HTTP_404_NOT_FOUND, detail)


def conflict(detail: str) -> AppException:
    return AppException(status.HTTP_409_CONFLICT, detail)
