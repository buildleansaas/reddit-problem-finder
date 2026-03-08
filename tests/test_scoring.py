from scripts.lib.cluster import cluster_units
from scripts.lib.collectors import load_fixture
from scripts.lib.extract import extract_units
from scripts.lib.score import score_clusters


def test_scoring_range_and_sort():
    threads, _ = load_fixture('tests/fixtures/reddit/freelance-operations.json')
    units = extract_units(threads)
    grouped = cluster_units(units, min_size=2)
    scored = score_clusters(grouped)
    assert scored
    top = scored[0]
    assert 0 <= top.scores['opportunity_score'] <= 100
    assert top.signals['unique_threads'] >= 1
