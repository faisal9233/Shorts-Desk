from __future__ import annotations


class BinanceError(RuntimeError):
    """Base class for connector errors."""


class BinanceAPIError(BinanceError):
    def __init__(self, status: int, code: int | None, message: str, path: str = ""):
        self.status = status
        self.code = code
        self.message = message
        self.path = path
        super().__init__(f"Binance API error {status} code={code} on {path}: {message}")

    @property
    def is_auth_error(self) -> bool:
        # -2014 API-key format invalid, -2015 invalid key/IP/permissions, -1022 bad signature
        return self.code in (-2014, -2015, -1022) or self.status == 401

    @property
    def is_timestamp_error(self) -> bool:
        return self.code == -1021

    @property
    def is_unknown_order(self) -> bool:
        return self.code in (-2013, -2011)

    @property
    def is_algo_required(self) -> bool:
        # Conditional orders were migrated to the Algo Order service (-4120 STOP_ORDER_SWITCH_ALGO).
        return self.code == -4120

    @property
    def is_endpoint_missing(self) -> bool:
        return self.status == 404


class BinanceRateLimitError(BinanceAPIError):
    def __init__(self, status: int, code: int | None, message: str, path: str, retry_after: float | None):
        super().__init__(status, code, message, path)
        self.retry_after = retry_after


class BinanceNetworkError(BinanceError):
    """Transport failure: the request may or may not have reached the exchange."""


class BinanceUnknownExecutionStatus(BinanceError):
    """Order submission outcome is unknown and could not be reconciled."""
