"""Summarize any completed prefix of a parser_corpus.py run."""
import argparse
from collections import Counter
import json
from pathlib import Path


def report(path):
    manifest = json.loads(path.with_suffix(path.suffix + '.run.json').read_text())
    rows = [json.loads(line) for line in path.read_text().splitlines()]
    names = {r['module'] for r in rows}
    if len(names) != len(rows) or len(rows) > manifest['files']:
        raise ValueError('duplicate or excess module records')
    oracles = [r for r in rows if r.get('oracle_error') is None and 'commands' in r]
    exact = [r for r in oracles if r.get('contiguous')]
    timed = [r for r in exact if r.get('lean_ms') is not None and r.get('contiguous_ns') is not None]
    problems = Counter()
    for r in rows:
        if r.get('oracle_error'):
            problems['Lean reference unavailable'] += 1
        elif r.get('setup_error') or r.get('isolated_error'):
            problems['Löb runner failed'] += 1
        elif not r.get('contiguous'):
            problems[r.get('first', {}).get('cause', 'contiguous parse differs')] += 1
    return {
        'parser_sha256': manifest['parser_sha256'],
        'modules_selected': manifest['files'], 'modules_attempted': len(rows),
        'modules_pending': manifest['files'] - len(rows), 'usable_lean_oracles': len(oracles),
        'exact_whole_files': len(exact), 'exact_commands': sum(r['equal'] for r in oracles),
        'lean_commands': sum(r['commands'] for r in oracles),
        'unverified_files_at_eof': sum(bool(r.get('unverified_eof')) for r in rows),
        'unverified_commands_parsed': sum(r.get('unverified_parsed', 0) for r in rows),
        'paired_exact_files_timed': len(timed),
        'paired_loeb_seconds': round(sum(r['contiguous_ns'] for r in timed)/1e9, 6),
        'paired_lean_seconds': round(sum(r['lean_ms'] for r in timed)/1000, 6),
        'failures_by_first_symptom': dict(problems.most_common()),
    }


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('results', type=Path, nargs='+')
    for path in parser.parse_args().results:
        print(json.dumps({'results': str(path), **report(path)}, ensure_ascii=False, indent=2))
