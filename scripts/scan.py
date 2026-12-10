#!/usr/bin/env python3
"""Read-only storage inventory with exact-content duplicate detection."""
import argparse
import hashlib
import html
import json
import os
from collections import defaultdict
from pathlib import Path


def scan(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError('扫描路径必须是目录')
    by_size, errors, empty, largest = defaultdict(list), [], [], []
    extensions = defaultdict(lambda: {'count': 0, 'size_bytes': 0})
    count = total = 0
    def fail(error):
        errors.append(str(error))
    for current, dirs, files in os.walk(root, followlinks=False, onerror=fail):
        dirs[:] = [d for d in dirs if not (Path(current) / d).is_symlink()]
        for name in files:
            path = Path(current) / name
            try:
                if path.is_symlink() or not path.is_file():
                    continue
                stat = path.stat()
                rel = str(path.relative_to(root))
                count += 1
                total += stat.st_size
                ext = path.suffix.lower() or '(无扩展名)'
                extensions[ext]['count'] += 1
                extensions[ext]['size_bytes'] += stat.st_size
                largest.append((stat.st_size, rel))
                if stat.st_size:
                    by_size[stat.st_size].append((path, rel, stat.st_mtime_ns))
                else:
                    empty.append(rel)
            except OSError as exc:
                errors.append(f'{path}: {exc}')
    groups, wasted = [], 0
    for size, entries in by_size.items():
        if len(entries) < 2:
            continue
        hashes = defaultdict(list)
        for path, rel, mtime in entries:
            try:
                digest = hashlib.sha256()
                with path.open('rb') as file:
                    for block in iter(lambda: file.read(1024 * 1024), b''):
                        digest.update(block)
                after = path.stat()
                if after.st_size != size or after.st_mtime_ns != mtime:
                    errors.append(f'{rel}: 扫描期间文件发生变化，已跳过')
                    continue
                hashes[digest.hexdigest()].append(rel)
            except OSError as exc:
                errors.append(f'{rel}: {exc}')
        for digest, paths in hashes.items():
            if len(paths) > 1:
                groups.append({'size_bytes': size, 'sha256': digest, 'paths': sorted(paths)})
                wasted += size * (len(paths) - 1)
    groups.sort(key=lambda g: (-g['size_bytes'] * (len(g['paths']) - 1), g['paths']))
    return {'root': str(root), 'file_count': count, 'total_bytes': total,
            'duplicate_bytes': wasted, 'duplicate_groups': groups,
            'empty_files': sorted(empty), 'largest_files': [{'path': p, 'size_bytes': s} for s, p in sorted(largest, reverse=True)[:20]],
            'extensions': dict(sorted(extensions.items())), 'errors': errors}


def report(data):
    e = lambda x: html.escape(str(x))
    def mib(n): return f'{n / 1048576:.2f} MiB ({n:,} 字节)'
    groups = ''.join('<li><b>' + e(mib(g['size_bytes'])) + ' / 份</b><ul>' + ''.join('<li><code>' + e(p) + '</code></li>' for p in g['paths']) + '</ul></li>' for g in data['duplicate_groups']) or '<li>未发现重复组</li>'
    biggest = ''.join('<li>' + e(mib(x['size_bytes'])) + ' · <code>' + e(x['path']) + '</code></li>' for x in data['largest_files']) or '<li>无</li>'
    empty = ''.join('<li><code>' + e(p) + '</code></li>' for p in data['empty_files']) or '<li>无</li>'
    errors = ''.join('<li>' + e(x) + '</li>' for x in data['errors']) or '<li>无</li>'
    types = ''.join('<li><code>' + e(k) + '</code>：' + str(v['count']) + ' 个 · ' + e(mib(v['size_bytes'])) + '</li>' for k,v in sorted(data['extensions'].items(), key=lambda pair: (-pair[1]['size_bytes'], pair[0]))) or '<li>无</li>'
    return f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>NAS 空间体检报告</title><style>body{{font:16px/1.7 system-ui;max-width:1000px;margin:36px auto;padding:0 20px;color:#1c2d28}}h1,h2{{color:#12684c}}section{{background:#f1f8f4;padding:20px;border-radius:12px;margin:18px 0}}code{{overflow-wrap:anywhere}}.warn{{color:#92400e}}</style><h1>NAS 空间体检报告</h1><p>扫描目录：<code>{e(data['root'])}</code></p><section><b>{data['file_count']} 个文件</b> · 总大小 {e(mib(data['total_bytes']))} · 重复内容理论可节约 {e(mib(data['duplicate_bytes']))}</section><p class="warn">仅供人工核对：相同内容可能服务于不同项目、备份或版本。报告不执行删除或移动。跳过符号链接；扫描错误会使统计不完整。</p><section><h2>重复内容</h2><ol>{groups}</ol></section><section><h2>文件类型统计</h2><ul>{types}</ul></section><section><h2>最大文件（前 20）</h2><ol>{biggest}</ol></section><section><h2>空文件</h2><ul>{empty}</ul></section><section><h2>扫描异常</h2><ul>{errors}</ul></section></html>'''


def main():
    parser = argparse.ArgumentParser(description='只读扫描目录并生成空间体检报告')
    parser.add_argument('root', help='本地或已挂载 NAS 的目录')
    parser.add_argument('--output', required=True, help='报告输出目录，必须在扫描目录之外')
    args = parser.parse_args()
    root = Path(args.root).resolve(strict=True)
    out = Path(args.output).resolve()
    if out == root or root in out.parents:
        parser.error('报告输出目录必须在扫描目录之外')
    result = scan(root)
    out.mkdir(parents=True, exist_ok=True)
    (out / 'report.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
    (out / 'report.html').write_text(report(result), encoding='utf-8')
    print(f"报告已生成：{out / 'report.html'}；扫描异常 {len(result['errors'])} 项")

if __name__ == '__main__':
    main()
