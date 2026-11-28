from app.workers.retry import retry_manager as rm
def test_should_retry_under_limit():
    assert rm.should_retry(0) is True
    assert rm.should_retry(2) is True

def test_should_retry_at_limit():
    assert rm.should_retry(3) is False
    assert rm.should_retry(4) is False

