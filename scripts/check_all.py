# -*- coding: utf-8 -*-
"""离线检查双语文章、索引、流程图、参考资料和本地图片。"""
import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent.parent
POSTS = ROOT / 'posts'

issues = {
    'no_frontmatter': [],      # 缺 front-matter
    'no_intro': [],            # 缺 内容介绍 头
    'unclosed_fence': [],      # 未闭合代码块
    'broken_img': [],          # 引用不存在的本地图片
    'dead_img_link': [],       # 图片外层包着 51cto 死链
    'filename_alt': [],        # alt 是无意义文件名哈希
    'empty_alt': [],           # alt 为空
    'html_junk': [],           # 残留脏 HTML (&nbsp; <br> 等)
    'raw_url_junk': [],        # 成对的裸 URL 残留
    'no_title': [],            # front-matter 缺 title
    'no_source': [],           # 缺原文链接
    'trailing_ws': [],         # 行尾空白
    'missing_file': [],
    'index_mismatch': [],
    'toc_mismatch': [],
    'missing_diagram': [],
    'bad_references': [],
    'translation_mismatch': [],
    'invisible_space': [],
}

IMG_RE = re.compile(r'(!\[(.*?)\]\(([^)]+)\))')
LINK_IMG_RE = re.compile(r'\[!\[(.*?)\]\([^)]+\)\]\((https?://[^)]*51cto[^)]*)\)')


def strip_fences(text):
    """去掉代码围栏内容: 围栏内的 &nbsp;/&#12288; 等是教学示例, 不算脏 HTML"""
    out, in_fence = [], False
    for ln in text.split('\n'):
        if ln.startswith('```'):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(ln)
    return '\n'.join(out)

def inspect_article(path, en, post, title):
    f = path.relative_to(ROOT).as_posix()
    if not path.is_file():
        issues['missing_file'].append(f)
        return
    raw = path.read_text(encoding='utf-8')
    m = re.match(r'^---\r?\n([\s\S]*?)\r?\n---\r?\n', raw)
    if not m:
        issues['no_frontmatter'].append(f)
        return
    fm, body = m.group(1), raw[m.end():]

    fields = dict(re.findall(r'^(\w+): "(.*)"$', fm, re.M))
    if not fields.get('title'):
        issues['no_title'].append(f)
    if not fields.get('source'):
        issues['no_source'].append(f)
    if (fields.get('title') != title or fields.get('source') != post['u']
            or fields.get('date', '')[:10] != post['d'] or fields.get('category') != post['c']
            or (en and fields.get('lang') != 'en')):
        issues['index_mismatch'].append(f)
    labels = ('About this post', 'Technical notes') if en else ('内容介绍', '技术备注')
    if not all(f'**{label}**' in body for label in labels):
        issues['no_intro'].append(f)

    # 代码块闭合
    fences = re.findall(r'^```(.*)$', body, re.M)
    if len(fences) % 2 or any(fences[1::2]):
        issues['unclosed_fence'].append(f)

    # 同一篇文章的两种语言应保留相同的图结构和参考网址。
    diagrams = re.findall(r'^```mermaid\n(.*?)^```$', body, re.M | re.S)
    edges = [re.findall(r'^\s*(\w+) --> (\w+)$', d, re.M) for d in diagrams]
    if not diagrams or not all(edges):
        issues['missing_diagram'].append(f)
    heading = '## References' if en else '## 参考资料'
    section = body.rpartition('\n' + heading + '\n')[2].strip().splitlines()
    urls = [m[1] for line in section
            if (m := re.fullmatch(r'- \[.+?\]\((https?://\S+)\)', line))]
    if (len(urls) != len(section) or len(urls) < 2 or len(set(urls)) != len(urls)
            or post['u'] not in urls):
        issues['bad_references'].append(f)

    # 图片
    body_nofence = strip_fences(body)
    images = []
    for mm in IMG_RE.finditer(body_nofence):
        alt, src = mm.group(2), mm.group(3)
        if not src.startswith(('https://', 'http://')):
            image = (path.parent / src).resolve()
            images.append(image)
            if not image.is_file():
                issues['broken_img'].append(f'{f} -> {src}')
        if alt == '':
            issues['empty_alt'].append(f'{f} -> {src}')
        elif re.match(r'^wKio', alt) or re.match(r'^[0-9A-F]{32}', alt):
            issues['filename_alt'].append(f'{f} -> {src}')

    if LINK_IMG_RE.search(body):
        issues['dead_img_link'].append(f)

    # 脏 HTML (仅查围栏外正文)
    if re.search(r'&nbsp;|<br\s*/?>\s*$|&#\d+;', body_nofence):
        issues['html_junk'].append(f)
    # 裸 URL 成对残留 (51cto 抓取常见)
    if re.search(r'\[https?://s\d\.51cto[^\]]*\]\(https?://', body_nofence):
        issues['raw_url_junk'].append(f)

    if re.search(r'[ \t]+$', body, re.M):
        issues['trailing_ws'].append(f)
    if re.search('[\u00a0\u200b]', body):
        issues['invisible_space'].append(f)
    return fields.get('date'), fences, edges, urls, images


def inspect_toc(posts):
    """分类目录和年份总表应各包含每篇文章一次，标题和路径与索引一致。"""
    toc = ROOT / 'INDEX.md'
    if not toc.is_file():
        issues['missing_file'].append(toc.name)
        return
    categories, _, years = toc.read_text(encoding='utf-8').partition('\n## 按年份总表\n')
    expected = Counter((p['t'], p['f']) for p in posts)
    # 带空格或括号的路径用尖括号包裹，或进行 URL 编码，防止链接被截断。
    link = re.compile(r'\[(.*?)\]\((?:<(posts/[^>\n]+)>|(posts/[^()\s]+))\)')
    for label, section in [('分类目录', categories), ('年份总表', years)]:
        actual = Counter((title, unquote(wrapped or plain))
                         for title, wrapped, plain in link.findall(section))
        for _, path in (expected - actual) + (actual - expected):
            issues['toc_mismatch'].append(f'{label} {path}')


posts = json.loads((ROOT / 'posts-index.json').read_text(encoding='utf-8'))
english = json.loads((ROOT / 'posts-en-index.json').read_text(encoding='utf-8'))
inspect_toc(posts)
names = {Path(post['f']).name for post in posts}
if not names or len(names) != len(posts):
    issues['index_mismatch'].append('posts-index.json')
for directory in (POSTS, POSTS / 'en'):
    for filename in {f.name for f in directory.glob('*.md')} - names:
        issues['index_mismatch'].append(str(directory / filename))
issues['index_mismatch'].extend(sorted(names ^ english.keys()))
for post in posts:
    path = ROOT / post['f']
    zh = inspect_article(path, False, post, post['t'])
    en = inspect_article(POSTS / 'en' / path.name, True, post, english.get(path.name))
    if zh != en:
        issues['translation_mismatch'].append(path.name)

print(f'共检查 {len(posts)} 组中英文文章')
for k, v in issues.items():
    print(f'== {k}: {len(v)}')
    for x in v[:8]:
        print(f'   {x}')
    if len(v) > 8:
        print(f'   ... 共 {len(v)}')
sys.exit(int(any(issues.values())))
