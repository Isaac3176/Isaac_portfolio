from app.ratelimit import RateLimiter


def test_window_slides():
    now = [0.0]
    rl = RateLimiter(limit=2, window_s=10, clock=lambda: now[0])
    assert rl.allow("a") and rl.allow("a")
    assert not rl.allow("a")
    now[0] = 10.01
    assert rl.allow("a")


def test_keys_are_salted_hashes_not_ips():
    rl = RateLimiter(limit=1, window_s=10)
    rl.allow("198.51.100.4")
    [key] = rl._hits
    assert "198.51.100.4" not in key
    assert RateLimiter(limit=1, window_s=10)._key("198.51.100.4") != key
