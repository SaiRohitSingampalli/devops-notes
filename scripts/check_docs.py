"""Offline repository checks; no remote requests or third-party dependencies."""
import ast
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


def headings_and_text(path):
    body = path.read_text(encoding='utf-8')
    clean = []
    headings = []
    fence = None
    for number, line in enumerate(body.splitlines(), 1):
        match = re.match(r'^\s*(`{3,}|~{3,})', line)
        if match:
            mark = match.group(1)
            if fence is None:
                fence = mark
            elif mark[0] == fence[0] and len(mark) >= len(fence):
                fence = None
            continue
        if fence is None:
            clean.append((number, line))
            if re.match(r'^#{1,6}\s', line):
                headings.append(line)
    return clean, headings, fence


def main():
    errors = []
    markdown = sorted(ROOT.rglob('*.md'))
    link_count = 0
    for path in markdown:
        clean, headings, fence = headings_and_text(path)
        relative = path.relative_to(ROOT)
        if fence:
            errors.append(f'{relative}: unclosed code fence')
        if sum(h.startswith('# ') for h in headings) != 1:
            errors.append(f'{relative}: expected exactly one H1')
        for line_no, line in clean:
            for match in re.finditer(r'!?\[[^\]]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)', line):
                target = match.group(1).strip('<>')
                parts = urlsplit(target)
                if parts.scheme or parts.netloc:
                    continue
                link_count += 1
                destination = (path.parent / unquote(parts.path)).resolve() if parts.path else path
                if not destination.is_relative_to(ROOT):
                    errors.append(f'{relative}:{line_no}: link leaves repository: {target}')
                elif not destination.exists():
                    errors.append(f'{relative}:{line_no}: missing local target: {target}')
                # Fragment spelling and remote availability are intentionally not certified.
    manifest = json.loads((ROOT / 'reference/topics.json').read_text())
    actual = {str(p.relative_to(ROOT)) for p in (ROOT / 'topics').glob('*/README.md')}
    declared = {item['path'] for item in manifest}
    if actual != declared:
        errors.append('topic manifest and topic README paths differ')
    if len(actual) != 50:
        errors.append(f'expected 50 topic READMEs; found {len(actual)}')
    questions = 0
    for p in (ROOT / 'interview').glob('*/README.md'):
        questions += len(re.findall(r'^### \d{3}\. ', p.read_text(), flags=re.M))
    if questions != 100:
        errors.append(f'expected 100 interview questions; found {questions}')
    python_files = [p for p in ROOT.rglob('*.py') if '__pycache__' not in p.parts]
    for p in python_files:
        try:
            ast.parse(p.read_text(), filename=str(p))
        except SyntaxError as error:
            errors.append(str(error))
    for p in ROOT.rglob('*.json'):
        try:
            json.loads(p.read_text())
        except json.JSONDecodeError as error:
            errors.append(f'{p.relative_to(ROOT)}: {error}')
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        return 1
    print(json.dumps({'status': 'passed', 'markdown_files': len(markdown),
                      'local_link_targets_checked': link_count, 'topic_readmes': len(actual),
                      'interview_questions': questions, 'python_files_parsed': len(python_files)}, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
