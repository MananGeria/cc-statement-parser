import os
from parser.issuer_parsers import parse_file
from pathlib import Path


def test_parse_generated_samples(tmp_path):
    data_dir = Path('data/samples')
    if not data_dir.exists() or not any(data_dir.glob('*.pdf')):
        import subprocess
        subprocess.check_call(['python', 'scripts/generate_sample_statements.py', '--out', str(data_dir)])
    # run CLI to create outputs
    outputs_dir = Path('outputs')
    if outputs_dir.exists():
        for f in outputs_dir.glob('*.json'):
            f.unlink()
    import subprocess
    subprocess.check_call(['python', '-m', 'parser.cli', 'parse', '--input', str(data_dir), '--output', str(outputs_dir)])
    # assert outputs exist for each sample
    for p in data_dir.glob('*.pdf'):
        outp = outputs_dir / f"{p.stem}.json"
        assert outp.exists(), f"Missing output for {p.name}"
