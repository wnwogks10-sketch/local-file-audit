"""Read-only duplicate reporting for explicitly selected local folders."""
import argparse
from collections import defaultdict
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

SKIP_ATTRS = 0x400 | 0x1000 | 0x40000 | 0x400000

def audit(root):
    root = Path(root)
    initial = root.lstat()
    if root.is_symlink() or getattr(initial, 'st_file_attributes', 0) & SKIP_ATTRS:
        raise ValueError('root must be an ordinary local directory')
    root = root.resolve()
    if not root.is_dir():
        raise ValueError('root must be a directory')
    files, skipped, errors = [], [], []
    def onerror(exc):
        errors.append({'reason': type(exc).__name__})
    for folder, dirs, names in os.walk(root, followlinks=False, onerror=onerror):
        kept = []
        for name in sorted(dirs):
            p = Path(folder) / name
            try:
                s = p.lstat()
                if p.is_symlink() or getattr(s, 'st_file_attributes', 0) & SKIP_ATTRS:
                    skipped.append(p.relative_to(root).as_posix())
                else:
                    kept.append(name)
            except OSError as exc:
                errors.append({'reason': type(exc).__name__})
        dirs[:] = kept
        for name in sorted(names):
            p = Path(folder) / name
            rel = p.relative_to(root).as_posix()
            try:
                before = p.lstat()
                if not stat.S_ISREG(before.st_mode) or getattr(before, 'st_file_attributes', 0) & SKIP_ATTRS:
                    skipped.append(rel)
                    continue
                h = hashlib.sha256()
                with p.open('rb') as f:
                    for chunk in iter(lambda: f.read(1024 * 1024), b''):
                        h.update(chunk)
                after = p.lstat()
                if (before.st_size, before.st_mtime_ns, before.st_ino) != (after.st_size, after.st_mtime_ns, after.st_ino):
                    errors.append({'path': rel, 'reason': 'changed_during_read'})
                    continue
                files.append({'path': rel, 'bytes': after.st_size, 'sha256': h.hexdigest()})
            except OSError as exc:
                errors.append({'path': rel, 'reason': type(exc).__name__})
    groups = defaultdict(list)
    for f in files:
        groups[(f['bytes'], f['sha256'])].append(f['path'])
    duplicates = [{'bytes_each': size, 'sha256': digest, 'paths': sorted(paths)}
                  for (size, digest), paths in groups.items() if len(paths) > 1]
    return {'files': sorted(files, key=lambda f: f['path']),
            'duplicates': sorted(duplicates, key=lambda g: g['paths']),
            'skipped': sorted(skipped), 'errors': errors}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder')
    args = parser.parse_args()
    try:
        result = audit(args.folder)
        print(json.dumps(result, ensure_ascii=True, indent=2))
        return 1 if result['errors'] else 0
    except (OSError, ValueError) as exc:
        print('Unable to scan folder: ' + type(exc).__name__, file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
