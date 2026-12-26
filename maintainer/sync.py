#!/usr/bin/env python3
"""Mirror one immutable upstream Git tree without executing upstream code."""
import datetime
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys
import tempfile

URL = 'https://github.com/Ikaleio/dubias.git'
ROOT = Path(__file__).resolve().parent.parent
LFS = b'version https://git-lfs.github.com/spec/v1\n'
REQUIRED = ('data/shared_detector.bin', 'data/unified_bank.json',
            'data/unified_reference.jsonl', 'shared/detector-codec.ts',
            'shared/shared-detector.ts', 'data/enrollment-suite.json',
            'data/tokenizer_bank.json', 'shared/rerank-kernel.rs', 'LICENSE')


def git(directory, *args, data=None):
    return subprocess.run(['git', '-C', str(directory), *args], input=data,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True).stdout


def safe_path(raw):
    name = raw.decode('utf-8', 'strict')
    parts = name.split('/')
    forbidden = re.compile(r'[<>:"\\|?*\x00-\x1f]')
    reserved = re.compile(r'^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\..*)?$', re.I)
    if (not name or any(p.casefold() in ('', '.', '..', '.git') or p.endswith((' ', '.')) or
                        forbidden.search(p) or reserved.match(p) for p in parts)):
        raise ValueError(f'Unsafe or non-portable path: {name!r}')
    return name


def validate(files):
    missing = [name for name in REQUIRED if name not in files]
    if missing:
        raise ValueError(f'Missing required upstream files: {missing}')
    detector = files['data/shared_detector.bin']
    if len(detector) < 4:
        raise ValueError('Detector is too short')
    length = int.from_bytes(detector[:4], 'little')
    start = (4 + length + 3) // 4 * 4
    if not length or start > len(detector) or (len(detector) - start) % 4:
        raise ValueError('Invalid detector layout')
    header = json.loads(detector[4:4 + length].decode('utf-8'))
    bank = json.loads(files['data/unified_bank.json'].decode('utf-8'))
    reference_sha = hashlib.sha256(files['data/unified_reference.jsonl']).hexdigest()
    ids = [model['id'] for model in bank['models']]
    if (header.get('schema') != 'shared-detector-v2' or
        bank.get('schema') != 'robust-number-fingerprint-bank' or
        header.get('source_reference_sha256') != reference_sha or
        bank.get('reference_sha256') != reference_sha or
        header.get('model_ids') != ids or len(ids) < 2 or len(ids) != len(set(ids))):
        raise ValueError('Detector, bank and reference binding mismatch')
    return {'reference_sha256': reference_sha, 'model_ids': ids,
            'scope': 'Reference bytes and model ordering; detector parameter integrity is not independently verified.'}


def no_links(path):
    if path.is_symlink():
        raise ValueError(f'Symlink in managed path: {path}')
    if path.exists() and path.is_dir():
        for root, dirs, names in os.walk(path, followlinks=False):
            for name in dirs + names:
                if (Path(root) / name).is_symlink():
                    raise ValueError(f'Symlink in managed path: {Path(root) / name}')


def main():
    target = ROOT / 'upstream'
    manifest = ROOT / 'SNAPSHOT.json'
    no_links(target)
    no_links(manifest)
    if manifest.is_file() and target.is_dir():
        remote = git(ROOT, 'ls-remote', '--exit-code', URL, 'refs/heads/main').split()[0].decode()
        existing = json.loads(manifest.read_text(encoding='utf-8'))
        if existing.get('commit') == remote and existing.get('tree') == git(ROOT, 'rev-parse', 'HEAD:upstream').decode().strip():
            print(f'Already mirrored: {remote}')
            return
    with tempfile.TemporaryDirectory(prefix='dubias-git-') as tmp:
        git(tmp, 'init', '--bare', '--quiet')
        git(tmp, '-c', 'protocol.file.allow=never', 'fetch', '--quiet', '--depth=1', URL, 'refs/heads/main')
        commit = git(tmp, 'rev-parse', '--verify', 'FETCH_HEAD^{commit}').decode().strip()
        tree = git(tmp, 'rev-parse', f'{commit}^{{tree}}').decode().strip()
        entries = git(tmp, 'ls-tree', '-rz', '--full-tree', commit).split(b'\0')
        objects = []
        executable = set()
        seen = set()
        for entry in entries:
            if not entry:
                continue
            meta, raw = entry.split(b'\t', 1)
            mode, kind, oid = meta.split(b' ')
            name = safe_path(raw)
            if mode not in (b'100644', b'100755') or kind != b'blob':
                raise ValueError(f'Unsupported Git object or mode: {name}')
            key = name.casefold()
            if key in seen:
                raise ValueError(f'Case-insensitive path collision: {name}')
            seen.add(key)
            if mode == b'100755':
                executable.add(name)
            objects.append((name, oid))
        process = subprocess.Popen(['git', '-C', tmp, 'cat-file', '--batch'],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE)
        # communicate drains stdout and stderr while feeding all object IDs.
        output, errors = process.communicate(b''.join(oid + b'\n' for _, oid in objects))
        if process.returncode:
            raise RuntimeError(errors.decode('utf-8', 'replace'))
        files = {}
        pos = 0
        for name, oid in objects:
            end = output.index(b'\n', pos)
            fields = output[pos:end].split(b' ')
            if len(fields) != 3 or fields[0] != oid or fields[1] != b'blob':
                raise ValueError(f'Invalid Git object response: {name}')
            size = int(fields[2])
            content = output[end + 1:end + 1 + size]
            if len(content) != size or output[end + 1 + size:end + 2 + size] != b'\n':
                raise ValueError(f'Truncated Git object: {name}')
            if content.startswith(LFS) or content.startswith(LFS.replace(b'\n', b'\r\n')):
                raise ValueError(f'Git LFS pointer cannot be mirrored as content: {name}')
            files[name] = content
            pos = end + size + 2
        if pos != len(output):
            raise ValueError('Unexpected extra Git object data')
        binding = validate(files)
        records = {name: {'sha256': hashlib.sha256(data).hexdigest(), 'size': len(data)}
                   for name, data in sorted(files.items())}
        current = None
        if manifest.is_file():
            current = json.loads(manifest.read_text(encoding='utf-8'))
        same = (current and current.get('commit') == commit and current.get('tree') == tree
                and current.get('files') == records and current.get('binding') == binding)
        if same and target.is_dir():
            existing = {p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file()}
            same = existing == set(files) and all((target / name).read_bytes() == data for name, data in files.items())
        if same:
            print(f'No changes: {commit}')
            return
        snapshot = {'source': URL, 'branch': 'main', 'commit': commit, 'tree': tree,
                    'synced_at': datetime.datetime.now(datetime.timezone.utc).isoformat(),
                    'binding': binding, 'files': records}
        with tempfile.TemporaryDirectory(prefix='.sync-', dir=ROOT) as staging:
            stage = Path(staging)
            new_tree = stage / 'upstream'
            new_tree.mkdir()
            for name, data in files.items():
                dest = new_tree.joinpath(*PurePosixPath(name).parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(data)
                if name in executable:
                    dest.chmod(0o755)
            new_manifest = stage / 'SNAPSHOT.json'
            new_manifest.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
            backup_tree = stage / 'old-upstream'
            backup_manifest = stage / 'old-SNAPSHOT.json'
            moved_tree = moved_manifest = False
            installed_tree = installed_manifest = False
            try:
                if target.exists():
                    os.replace(target, backup_tree)
                    moved_tree = True
                if manifest.exists():
                    os.replace(manifest, backup_manifest)
                    moved_manifest = True
                os.replace(new_tree, target)
                installed_tree = True
                os.replace(new_manifest, manifest)
                installed_manifest = True
            except Exception:
                if installed_tree:
                    shutil.rmtree(target)
                if installed_manifest:
                    manifest.unlink()
                if moved_tree:
                    os.replace(backup_tree, target)
                if moved_manifest:
                    os.replace(backup_manifest, manifest)
                raise
        print(f'Synchronized {len(files)} files at {commit}')


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Synchronization failed: {exc}', file=sys.stderr)
        sys.exit(1)
