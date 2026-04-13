import logging
import pytest
from pironman5.utils import log_error


class FakeService:
    """Minimal stand-in for Pironman5 with a logger, since log_error expects self.log."""

    def __init__(self):
        self.log = logging.getLogger("test_log_error")

    @log_error
    def succeed(self):
        return 42

    @log_error
    def fail(self):
        raise RuntimeError("something broke")

    @log_error
    def fail_with_value_error(self, msg):
        raise ValueError(msg)


class TestLogError:
    def test_successful_call_returns_value(self):
        svc = FakeService()
        assert svc.succeed() == 42

    def test_exception_is_reraised(self):
        svc = FakeService()
        with pytest.raises(RuntimeError, match="something broke"):
            svc.fail()

    def test_exception_is_logged(self, caplog):
        svc = FakeService()
        with caplog.at_level(logging.ERROR, logger="test_log_error"):
            with pytest.raises(RuntimeError):
                svc.fail()
        assert "something broke" in caplog.text

    def test_preserves_exception_type(self):
        svc = FakeService()
        with pytest.raises(ValueError, match="bad input"):
            svc.fail_with_value_error("bad input")

    def test_args_and_kwargs_forwarded(self):
        """Ensure the decorator correctly forwards arguments."""
        svc = FakeService()
        with pytest.raises(ValueError, match="custom msg"):
            svc.fail_with_value_error("custom msg")
