#!/usr/bin/env python3
import os, re, json
from bs4 import BeautifulSoup

BUILD = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BUILD, '..', 'jp-cn-elementary.html')

SECTION_KEYS = {
    '基本课文': 'kihon',
    '语法解释': 'grammar',
    '表达及词语讲解': 'exp',
    '应用课文': 'ouyou',
    '生词表': 'vocab',
}

def text_without_rt(node):
    raw = str(node)
    raw = re.sub(r'<rt[^>]*>.*?</rt>', '', raw, flags=re.S)
    raw = re.sub(r'<[^>]+>', '', raw)
    return re.sub(r'\s+', ' ', raw).strip()

def render():
    css = open(os.path.join(BUILD, 'style.css'), encoding='utf-8').read()
    lessons = []
    for n in range(1, 25):
        path = os.path.join(BUILD, 'lessons', f'lesson{n:02d}.html')
        html = open(path, encoding='utf-8').read()
        soup = BeautifulSoup(html, 'html.parser')
        sec = soup.find('section', class_='lesson')
        if sec is None:
            raise SystemExit(f'no lesson section in {path}')
        sec['id'] = f'lesson{n:02d}'
        sec['data-lesson'] = str(n)
        title_node = sec.find(class_='lesson-title')
        title = text_without_rt(title_node) if title_node else f'第{n}課'
        # add ids to section badges and collect
        subs = []
        seen = {}
        for badge in sec.find_all(class_='section-badge'):
            name = badge.get_text(' ', strip=True)
            key = None
            for k, v in SECTION_KEYS.items():
                if k in name:
                    key = v
                    break
            if key:
                seen[key] = seen.get(key, 0) + 1
                uid = f'l{n:02d}-{key}' + (f'-{seen[key]}' if seen[key] > 1 else '')
                badge['id'] = uid
                label = name + ('（续）' if seen[key] > 1 else '')
                subs.append((uid, label))
        # add a back-to-top link at end of lesson
        top = soup.new_tag('a')
        top['href'] = '#top'
        top['class'] = 'back-top'
        top.string = '↑ 返回目录'
        sec.append(top)
        lessons.append({'n': n, 'title': title, 'subs': subs, 'html': str(sec)})

    toc_items = []
    for L in lessons:
        subs_html = ''.join(
            f'<a class="toc-sub" href="#{k}">{name}</a>'
            for k, name in L['subs']
            if name != '基本课文'
        )
        toc_items.append(
            f'<div class="toc-lesson"><a href="#lesson{L["n"]:02d}">第{L["n"]}課 {L["title"]}</a>{subs_html}</div>'
        )

    body = '\n'.join(L['html'] for L in lessons)

    html = f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>新版中日交流标准日本语 初级（上）· 文字版</title>
<style>{css}</style>
</head>
<body>
<div id="top"></div>
<div class="doc-toolbar">
  <span class="title">新版中日交流标准日本语 初级（上）· 文字版</span>
  <div class="btns">
    <input id="searchBox" type="search" placeholder="全文搜索（回车）" onkeydown="if(event.key==='Enter')doSearch(this.value)">
    <button onclick="document.body.classList.toggle('show-anno')">显示/隐藏批注</button>
    <button onclick="document.body.classList.toggle('toc-hidden')">显示/隐藏目录</button>
    <button onclick="window.print()">打印 / 另存为 PDF</button>
  </div>
</div>
<div class="doc-layout">
  <aside class="doc-toc">
    <div style="font-weight:bold;margin-bottom:8px;">目录</div>
    {''.join(toc_items)}
  </aside>
  <main class="doc-main">
    <div class="book">
{body}
    </div>
  </main>
</div>
<script>
function doSearch(q) {{
  document.querySelectorAll('mark.search-hit').forEach(m => {{
    const t = document.createTextNode(m.textContent);
    m.replaceWith(t);
  }});
  if (!q || q.length < 1) return;
  const root = document.querySelector('.book');
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {{
    acceptNode(node) {{
      if (!node.nodeValue.trim()) return NodeFilter.FILTER_REJECT;
      if (node.parentElement.closest('rt, script, style')) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }}
  }});
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  let first = null;
  for (const node of nodes) {{
    const idx = node.nodeValue.indexOf(q);
    if (idx === -1) continue;
    const range = document.createRange();
    range.setStart(node, idx);
    range.setEnd(node, idx + q.length);
    const mark = document.createElement('mark');
    mark.className = 'search-hit';
    range.surroundContents(mark);
    if (!first) first = mark;
  }}
  if (first) first.scrollIntoView({{behavior:'smooth', block:'center'}});
}}
</script>
</body>
</html>'''
    return html

def main():
    html = render()
    open(OUT, 'w', encoding='utf-8').write(html)
    print('wrote', OUT, len(html), 'bytes')

if __name__ == '__main__':
    main()
