"""Offline preparation and aggregation of human ratings. No generation or AI detection."""
import argparse
import csv
import hashlib
import json
import random
import shutil
from collections import Counter, defaultdict
from pathlib import Path


def load_cases(path):
    rows = json.loads(Path(path).read_text(encoding='utf-8'))
    ids = [row['id'] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('duplicate case id')
    return {row['id']: row for row in rows}


def prepare(inputs, out, key, seed, cases=None):
    """Without cases: utility smoke mode; with cases: validated benchmark inputs."""
    inputs, out, key = map(Path, (inputs, out, key))
    if out.resolve() == key.resolve():
        raise ValueError('blind output and private key must differ')
    records = [json.loads(line) for line in inputs.read_text(encoding='utf-8').splitlines() if line.strip()]
    if not records:
        raise ValueError('no records')
    casebook = load_cases(cases) if cases else None
    rng = random.Random(seed)
    mapping, blinded, seen, coverage = {}, [], set(), Counter()
    prepared_artifacts = []
    for rec in records:
        ident = str(rec['id'])
        if not ident or ident in seen:
            raise ValueError('empty or duplicate run id: ' + ident)
        seen.add(ident)
        case_id = str(rec.get('case_id', ident))
        case = casebook.get(case_id) if casebook else None
        if casebook is not None:
            if case is None:
                raise ValueError('unknown case: ' + case_id)
            meta = rec.get('metadata', {})
            for field in ('baseline_version', 'plugin_version', 'model', 'date', 'tool'):
                if not isinstance(meta.get(field), str) or not meta[field].strip():
                    raise ValueError('missing metadata: ' + field)
        coverage[case_id] += 1
        pair_id = 'P' + format(len(blinded) + 1, '04d')
        flip = rng.choice([True, False])
        sides = {'left': 'plugin' if flip else 'baseline', 'right': 'baseline' if flip else 'plugin'}
        values = {}
        for side, source in sides.items():
            value = rec.get(source, '')
            artifact = rec.get(source + '_artifact')
            if not isinstance(value, str) or (not value.strip() and not artifact):
                raise ValueError('nonempty text or artifact required for ' + source)
            if artifact:
                src = (inputs.parent / artifact).resolve()
                if not src.is_file() or src.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp', '.pdf', '.html', '.txt', '.md'}:
                    raise ValueError('missing or unsupported artifact')
                # Opaque filenames hide baseline/plugin labels from original paths.
                rel = 'artifacts/' + pair_id + '-' + side + src.suffix.lower()
                prepared_artifacts.append((src, out.parent / rel))
                value += ('\n' if value else '') + rel
            values[side] = value
        task = case['prompt'] + ('\n' + case['brief'] if case.get('brief') else '') if case else ''
        fixture_names = []
        for rel in case.get('fixture_paths', []) if case else []:
            source_root = Path(cases).resolve().parent.parent
            src = (source_root / rel).resolve()
            if not src.is_relative_to(source_root) or not src.is_file():
                raise ValueError('missing or unsafe fixture: ' + rel)
            public_rel = 'fixtures/' + src.name
            fixture_names.append(public_rel)
            prepared_artifacts.append((src, out.parent / public_rel))
        fixtures = ';'.join(fixture_names)
        blinded.append(dict(id=pair_id, task=task, fixtures=fixtures, **values, rater='', winner='', reason=''))
        mapping[pair_id] = dict(sides, case_id=case_id, run_id=ident, metadata=rec.get('metadata', {}))
    if casebook is not None:
        for case_id, count in coverage.items():
            if count != casebook[case_id]['repeats']:
                raise ValueError('wrong repeat count for ' + case_id)
    if out.exists() or key.exists():
        raise ValueError('output already exists; use a new evaluation directory')
    out.parent.mkdir(parents=True, exist_ok=True)
    key.parent.mkdir(parents=True, exist_ok=True)
    for src, dest in prepared_artifacts:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
    with out.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(blinded[0]))
        writer.writeheader()
        writer.writerows(blinded)
    payload = dict(schema_version=2, seed=seed, mode='benchmark' if casebook else 'utility-smoke', pairs=mapping,
                   casebook_sha256=hashlib.sha256(Path(cases).read_bytes()).hexdigest() if cases else None,
                   included_cases=sorted(coverage), omitted_cases=sorted(set(casebook or {}) - set(coverage)))
    key.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Prepared {len(blinded)} blinded pairs. Keep key and source records private.')
    return payload


def summarize(rated, key):
    payload = json.loads(Path(key).read_text(encoding='utf-8'))
    mapping = payload.get('pairs', payload)  # Read legacy keys too.
    counts = Counter(plugin=0, baseline=0, tie=0, invalid=0, unrated=0)
    seen = set()
    votes = defaultdict(list)
    with Path(rated).open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            ident = row['id']
            if ident not in mapping:
                raise ValueError('unknown id: ' + ident)
            rater = row.get('rater', '').strip() or 'anonymous'
            if (ident, rater) in seen:
                raise ValueError('duplicate rating from same rater: ' + ident)
            seen.add((ident, rater))
            winner = row['winner'].strip().lower()
            if winner not in {'left', 'right', 'tie', 'invalid', ''}:
                raise ValueError('unsupported winner: ' + winner)
            if winner and not row.get('reason', '').strip():
                raise ValueError('rated rows need a reason')
            resolved = mapping[ident][winner] if winner in {'left', 'right'} else winner or 'unrated'
            counts[resolved] += 1
            votes[ident].append(resolved)
    if {ident for ident, _ in seen} != set(mapping):
        raise ValueError('missing rating rows')
    cases = defaultdict(list)
    disagreements = []
    for ident, ratings in votes.items():
        valid = [v for v in ratings if v in {'plugin', 'baseline', 'tie'}]
        if len(set(valid)) > 1:
            disagreements.append(ident)
        # Multiple raters are one run, not independent generation samples.
        share = sum(1 if v == 'plugin' else .5 if v == 'tie' else 0 for v in valid) / len(valid) if valid else None
        case_id = mapping[ident].get('case_id', ident)
        if share is not None:
            cases[case_id].append(share)
    case_shares = {case_id: round(sum(shares) / len(shares), 4) for case_id, shares in sorted(cases.items())}
    report = dict(rating_counts=dict(counts), independent_runs=len(mapping), cases_with_valid_ratings=len(cases),
                  valid_runs=sum(len(v) for v in cases.values()), rater_disagreements=disagreements,
                  case_plugin_shares=case_shares,
                  macro_plugin_share=round(sum(sum(v) / len(v) for v in cases.values()) / len(cases), 4) if cases else None,
                  mode=payload.get('mode', 'legacy'), omitted_cases=payload.get('omitted_cases', []),
                  warning='Human preference in this sample only. Ties count as half; invalid/unrated excluded and reported. Not statistical significance or CTR.')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    a = sub.add_parser('prepare')
    for name in ('inputs', 'out', 'key', 'cases'):
        a.add_argument('--' + name, required=True)
    a.add_argument('--seed', type=int, default=42)
    a = sub.add_parser('summarize')
    a.add_argument('--rated', required=True)
    a.add_argument('--key', required=True)
    args = p.parse_args()
    if args.command == 'prepare':
        prepare(args.inputs, args.out, args.key, args.seed, args.cases)
    else:
        summarize(args.rated, args.key)


if __name__ == '__main__':
    main()
