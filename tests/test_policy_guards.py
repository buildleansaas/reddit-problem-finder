from scripts.lib.collectors import collect_live_stub, load_fixture


def test_sensitive_subreddit_blocked_by_default():
    threads, warnings = load_fixture('tests/fixtures/reddit/freelance-operations.json')
    names = {t.subreddit for t in threads}
    assert 'depression' not in names
    assert any('blocked sensitive subreddit' in w for w in warnings)


def test_live_stub_warns_when_not_enabled():
    threads, warnings = collect_live_stub(False)
    assert threads == []
    assert warnings
