"""Validate package structure and test inputs, not output quality."""
import hashlib
import json
from pathlib import Path
import re
import sys
import yaml


def validate(root):
    root = Path(root).resolve()
    def require(condition, message):
        if not condition:
            raise ValueError(message)
    def contained(path):
        return path.resolve().is_relative_to(root)
    manifest = json.loads((root / 'plugin.json').read_text(encoding='utf-8'))
    require(manifest['$schema'] == 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json', 'manifest schema')
    require(manifest['name'] == 'creative-director-anti-slop', 'plugin identity')
    require(bool(re.fullmatch(r'\d+\.\d+\.\d+', manifest['version'])), 'semantic version')
    interface = manifest['extensions']['com.openai']['interface']
    require(0 < len(interface['shortDescription']) <= 30, 'shortDescription length')
    require(interface['displayName'] == 'Hungry BOT slop', 'display name')
    legacy = json.loads((root / '.codex-plugin/plugin.json').read_text(encoding='utf-8'))
    for field in ('name', 'version', 'description', 'keywords', 'author'):
        require(legacy[field] == manifest[field], 'compatibility mismatch: ' + field)
    for field, value in interface.items():
        require(legacy['interface'][field] == value, 'interface mismatch: ' + field)
    require(legacy['skills'] == './skills', 'compatibility skill discovery')
    for field in ('logo', 'composerIcon'):
        p = root / interface[field]
        require(contained(p) and p.is_file(), 'missing asset: ' + field)
    expected = {'russian-writing', 'visual-images', 'design-layout', 'motion-studio-pro'}
    core = (root / 'workflows/core.md').read_text(encoding='utf-8')
    for name in expected:
        require(f'../skills/{name}/SKILL.md' in core, 'missing route: ' + name)
    require('../references/style-direction.md' in core, 'missing style route')
    # Empty materialization directories are not discovered skills.
    skills = list((root / 'skills').glob('*/SKILL.md'))
    require({p.parent.name for p in skills} == expected, 'routing skills')
    playbooks = list((root / 'playbooks').glob('*/SKILL.md'))
    require(len(playbooks) == 10, 'playbook count')
    names = set()
    for path in skills + playbooks:
        content = path.read_text(encoding='utf-8')
        require(content.startswith('---\n'), 'frontmatter: ' + str(path))
        data = yaml.safe_load(content.split('---', 2)[1])
        require(data['name'] == path.parent.name and data['name'] not in names, 'skill name')
        require(isinstance(data['description'], str) and bool(data['description'].strip()), 'skill description')
        names.add(data['name'])
        require('../../workflows/core.md' in content, 'missing common core: ' + str(path))
    # Validate Markdown link destinations and explicit relative-path code references.
    links = 0
    for path in root.rglob('*.md'):
        if '.git' in path.parts:
            continue
        content = path.read_text(encoding='utf-8')
        destinations = re.findall(r'!?\[[^\]\n]*\]\(([^)\n]+)\)', content)
        destinations += re.findall(r'`((?:\.\.?/)[^`\n*]+\.md)`', content)
        for target in destinations:
            if re.match(r'^[a-zA-Z][a-zA-Z0-9+.-]*:', target) or target.startswith('#'):
                continue
            target = target.split('#', 1)[0]
            p = path.parent / target
            require(contained(p) and p.exists(), f'broken local link: {path.relative_to(root)} -> {target}')
            links += 1
    rows = json.loads((root / 'tests/benchmarks.json').read_text(encoding='utf-8'))
    require(len(rows) == 36 and len({v['id'] for v in rows}) == 36, 'benchmark count/ids')
    originals = json.loads((root / 'tests/fixtures/baseline-prompts.json').read_text(encoding='utf-8'))
    by_id = {row['id']: row for row in rows}
    for old in originals:
        require(all(by_id[old['id']][key] == value for key, value in old.items()), 'changed frozen case: ' + old['id'])
    hashes = json.loads((root / 'tests/fixtures/manifest.json').read_text(encoding='utf-8'))
    for name, expected_hash in hashes.items():
        p = root / 'tests/fixtures' / name
        require(contained(p) and p.is_file(), 'missing fixture: ' + name)
        require(hashlib.sha256(p.read_bytes()).hexdigest() == expected_hash, 'fixture hash mismatch: ' + name)
    for row in rows:
        require(row['prompt'].strip() and row['expectation'].strip() and row['checks'], 'empty benchmark')
        require(row['repeats'] in (1, 3), 'repeat specification')
        for rel in row['fixture_paths']:
            p = root / rel
            require(contained(p) and p.is_file() and p.name in hashes, 'invalid fixture: ' + rel)
    visual = (root / 'playbooks/anti-slop-audit/references/pattern-catalog.md').read_text(encoding='utf-8')
    require('B27.' in visual and 'B28.' in visual, 'B27/B28 lost')
    for n in range(1, 31):
        require(f'T{n:02}' in (root / 'playbooks/text-slop-audit/references/pattern-catalog.md').read_text(encoding='utf-8'), 'text catalog')
    for n in range(31, 51):
        require(f'T{n:02}' in (root / 'playbooks/text-slop-audit/references/russian-style-atlas.md').read_text(encoding='utf-8'), 'Russian atlas')
    studio = json.loads((root / 'tests/visual-studio-benchmarks.json').read_text(encoding='utf-8'))
    require(len(studio) == 12 and len({row['id'] for row in studio}) == 12, 'studio benchmark count/ids')
    require(not ({row['id'] for row in studio} & set(by_id)), 'overlapping benchmark ids')
    for row in studio:
        require(row['prompt'].strip() and row['checks'] and row['expectation'].strip(), 'empty studio benchmark')
        require(row['repeats'] in (1, 3), 'studio repeat specification')
        for rel in row['fixture_paths']:
            p = root / rel
            require(contained(p) and p.is_file() and p.name in hashes, 'invalid studio fixture: ' + rel)
    required = ['workflows/visual-studio.md', 'references/visual/brief-and-defaults.md',
                'references/visual/reference-research.md', 'references/visual/art-direction.md',
                'references/visual/photography.md', 'references/visual/photo-editing.md',
                'references/visual/illustration.md', 'references/visual/advertising.md',
                'references/visual/editorial.md', 'references/visual/series.md',
                'references/visual/quality.md', 'references/visual/casebook.md',
                'references/visual/worked-briefs.md']
    for rel in required:
        require((root / rel).is_file(), 'missing visual module: ' + rel)
    return dict(version=manifest['version'], skills=len(skills), playbooks=len(playbooks), benchmarks=len(rows),
                studio_benchmarks=len(studio), fixtures=len(hashes), local_links=links)


if __name__ == '__main__':
    try:
        print(json.dumps(validate(Path(__file__).resolve().parents[1]), ensure_ascii=False, indent=2))
    except (ValueError, KeyError, OSError, yaml.YAMLError) as e:
        print('FAIL: ' + str(e), file=sys.stderr)
        sys.exit(1)
