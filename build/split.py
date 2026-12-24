#!/usr/bin/env python3
# 干什么：把单文件成品按课拆分为 dist/（index.html + style.css + app.js + lessons/*.js），页面展示与交互不变
# 怎么跑：python3 build/split.py
# 需要什么：Python 3，依赖 build/merge.py 与 build/ 下的源文件
import json, os, re, shutil, sys

BUILD = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BUILD)
import merge

ROOT = os.path.dirname(BUILD)
OUT_DIR = os.path.join(ROOT, 'dist')


def extract_lessons(book_inner):
    starts = [m.start() for m in re.finditer(r'<section class="lesson"', book_inner)]
    if not starts:
        raise SystemExit('no lesson sections found in .book')
    lessons = []
    for i, st in enumerate(starts):
        seg_end = starts[i + 1] if i + 1 < len(starts) else len(book_inner)
        seg = book_inner[st:seg_end]
        depth = 0
        end = None
        for m in re.finditer(r'</?section\b[^>]*>', seg):
            if m.group(0).startswith('<section'):
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    end = m.end()
                    break
        if end is None:
            raise SystemExit(f'unclosed lesson section #{i + 1}')
        lessons.append(seg[:end])
    if '\n' + '\n'.join(lessons) + '\n    ' != book_inner:
        raise SystemExit('book content cannot be reconstructed exactly')
    return lessons


def main():
    html = merge.render()

    style_m = re.search(r'<style>(.*?)</style>', html, re.S)
    script_m = re.search(r'<script>\s*(.*?)\s*</script>', html, re.S)
    if not style_m or not script_m:
        raise SystemExit('style or script block not found')

    book_open = '<div class="book">'
    b0 = html.index(book_open) + len(book_open)
    b1 = html.index('</div>\n  </main>')
    lessons = extract_lessons(html[b0:b1])

    if os.path.isdir(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    lesson_dir = os.path.join(OUT_DIR, 'lessons')
    os.makedirs(lesson_dir)

    css = style_m.group(1).strip('\n')
    open(os.path.join(OUT_DIR, 'style.css'), 'w', encoding='utf-8').write(css + '\n')

    for i, lesson in enumerate(lessons, 1):
        js = json.dumps(lesson, ensure_ascii=False)
        js = js.replace('\u2028', '\\u2028').replace('\u2029', '\\u2029')
        js = js.replace('</script', '<\\/script')
        body = f'(window.__BOOK_PARTS__ = window.__BOOK_PARTS__ || []).push({js});\n'
        open(os.path.join(lesson_dir, f'lesson{i:02d}.js'), 'w', encoding='utf-8').write(body)

    inject = '''
(function () {
  var book = document.querySelector('.book');
  book.innerHTML = "\\n" + (window.__BOOK_PARTS__ || []).join("\\n") + "\\n    ";
  if (location.hash) {
    var target = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (target) target.scrollIntoView();
  }
})();
'''
    app_js = script_m.group(1).rstrip() + '\n' + inject
    open(os.path.join(OUT_DIR, 'app.js'), 'w', encoding='utf-8').write(app_js)

    out = html
    st0 = out.index('<style>')
    st1 = out.index('</style>') + len('</style>')
    out = out[:st0] + '<link rel="stylesheet" href="style.css">' + out[st1:]

    b0 = out.index(book_open) + len(book_open)
    b1 = out.index('</div>\n  </main>')
    out = out[:b0] + out[b1:]

    sc0 = out.index('<script>')
    sc1 = out.index('</script>') + len('</script>')
    tags = '\n'.join(
        f'<script src="lessons/lesson{i:02d}.js"></script>'
        for i in range(1, len(lessons) + 1)
    ) + '\n<script src="app.js"></script>'
    out = out[:sc0] + tags + out[sc1:]

    open(os.path.join(OUT_DIR, 'index.html'), 'w', encoding='utf-8').write(out)
    print('wrote', OUT_DIR, f'({len(lessons)} lessons, {len(out)} chars index)')


if __name__ == '__main__':
    main()
