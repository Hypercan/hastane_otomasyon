"""OpenAI ve Gemini anahtar desenlerini değerlerini yazdırmadan denetler."""
import argparse
import re
import subprocess
from pathlib import Path

KEY_PATTERN = re.compile(rb'\b(?:sk-(?:proj-|svcacct-)?[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{35})')


def scan(root, history=False):
    findings = set()
    paths = subprocess.check_output(['git', 'ls-files', '-z'], cwd=root).split(b'\0')
    for raw in filter(None, paths):
        path = raw.decode()
        local = Path(root) / path
        if local.is_file() and KEY_PATTERN.search(local.read_bytes()):
            findings.add(path)
    if history:
        objects = subprocess.check_output(['git', 'rev-list', '--objects', '--all'], cwd=root).splitlines()
        for entry in objects:
            oid, _, path = entry.partition(b' ')
            kind = subprocess.check_output(['git', 'cat-file', '-t', oid], cwd=root).strip()
            if kind == b'blob':
                content = subprocess.check_output(['git', 'cat-file', 'blob', oid], cwd=root)
                if KEY_PATTERN.search(content):
                    findings.add('history:' + path.decode(errors='replace'))
    return sorted(findings)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--history', action='store_true')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    findings = scan(root, args.history)
    if findings:
        print('ANAHTAR DESENİ BULUNDU. Değerler gizlendi. Dosyalar:')
        for path in findings:
            print(path)
        raise SystemExit(1)
    print('Taranan Git dosyalarında OpenAI/Gemini anahtar deseni bulunmadı.' + (' Git geçmişi de tarandı.' if args.history else ''))
