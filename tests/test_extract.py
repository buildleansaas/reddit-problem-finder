from scripts.lib.collectors import load_fixture
from scripts.lib.extract import extract_units


def test_extract_tags_present():
    threads, warnings = load_fixture('tests/fixtures/reddit/freelance-operations.json')
    units = extract_units(threads)
    assert warnings
    assert len(units) > 4
    all_tags = set().union(*(u.tags for u in units))
    assert 'pain' in all_tags
    assert 'workaround' in all_tags
    assert 'money_talk' in all_tags
