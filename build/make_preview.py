#!/usr/bin/env python3
import sys, os, re
BUILD = os.path.dirname(os.path.abspath(__file__))

def wrap(fragment, title='预览'):
    css = open(os.path.join(BUILD,'style.css'),encoding='utf-8').read()
    return f'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<style>{css}</style>
</head>
<body class="show-anno">
<div class="doc-toolbar">
  <span class="title">预览 · {title}</span>
  <div class="btns">
    <button onclick="document.body.classList.toggle('show-anno')">显示/隐藏批注</button>
    <button onclick="window.print()">打印 / 另存为 PDF</button>
  </div>
</div>
<div class="doc-layout">
  <div class="doc-main">
    <div class="book">
{fragment}
    </div>
  </div>
</div>
<script>
function toggleCopyKana(btn) {{
  const on = document.body.classList.toggle('copy-with-kana');
  btn.textContent = on ? '复制时含假名（点击切换）' : '复制时不含假名（点击切换）';
}}
</script>
</body>
</html>'''

if __name__ == '__main__':
    nn = sys.argv[1].zfill(2)
    path = os.path.join(BUILD,'lessons',f'lesson{nn}.html')
    frag = open(path,encoding='utf-8').read()
    print(wrap(frag, f'第{int(nn)}課'))
