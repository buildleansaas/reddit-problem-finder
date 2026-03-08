from scripts.lib.cluster import cluster_units
from scripts.lib.collectors import load_fixture
from scripts.lib.extract import extract_units


def test_manual_cluster_detected():
    threads, _ = load_fixture('tests/fixtures/reddit/freelance-operations.json')
    units = extract_units(threads)
    grouped = cluster_units(units, min_size=2)
    labels = set(grouped)
    assert any('Manual data juggling' in label for label in labels)
