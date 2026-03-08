import json
import subprocess
from pathlib import Path


def test_cli_generates_outputs(tmp_path: Path):
    run_id = 'test-run'
    cmd = [
        'python3', 'scripts/reddit_problem_finder.py', 'analyze',
        '--input', 'tests/fixtures/reddit/freelance-operations.json',
        '--query', 'freelance ops',
        '--run-id', run_id,
    ]
    subprocess.run(cmd, check=True)
    out = Path('runs') / run_id / 'opportunities.json'
    assert out.exists()
    data = json.loads(out.read_text())
    assert data['top_opportunities']
