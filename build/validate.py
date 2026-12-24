#!/usr/bin/env python3
import sys, re, os
from html.parser import HTMLParser

BUILD = os.path.dirname(os.path.abspath(__file__))

class Checker(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.errors = []
        self.counts = {}
        self.text = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        cls = attrs.get('class', '')
        if tag == 'ruby':
            self.counts['ruby'] = self.counts.get('ruby', 0) + 1
        if tag == 'rt':
            self.counts['rt'] = self.counts.get('rt', 0) + 1
        if 'vocab-row' in cls:
            self.counts['vocab'] = self.counts.get('vocab', 0) + 1
        if 'grammar-item' in cls:
            self.counts['grammar'] = self.counts.get('grammar', 0) + 1
        if 'exp-item' in cls:
            self.counts['exp'] = self.counts.get('exp', 0) + 1
        if 'ouyou-line' in cls:
            self.counts['ouyou'] = self.counts.get('ouyou', 0) + 1
        if 'page' in cls.split() and attrs.get('data-book-page'):
            self.counts['pages'] = self.counts.get('pages', 0) + 1
        if 'anno-note' in cls:
            self.counts['anno_note'] = self.counts.get('anno_note', 0) + 1
        if 'anno-hl' in cls:
            self.counts['anno_hl'] = self.counts.get('anno_hl', 0) + 1
        if 'anno-ink' in cls:
            self.counts['anno_ink'] = self.counts.get('anno_ink', 0) + 1
        if tag not in ('br','img','meta','link','input','hr'):
            self.stack.append(tag)
    def handle_startendtag(self, tag, attrs):
        pass
    def handle_endtag(self, tag):
        if tag in ('br','img','meta','link','input','hr'):
            return
        if not self.stack:
            self.errors.append(f'unexpected </{tag}>')
            return
        if self.stack[-1] != tag:
            self.errors.append(f'mismatched </{tag}>, expected </{self.stack[-1]}>')
            # try to recover
            if tag in self.stack:
                while self.stack and self.stack[-1] != tag:
                    self.stack.pop()
                if self.stack:
                    self.stack.pop()
        else:
            self.stack.pop()
    def handle_data(self, data):
        self.text.append(data)

def main():
    if len(sys.argv) < 2:
        print('usage: validate.py NN'); sys.exit(1)
    nn = sys.argv[1].zfill(2)
    path = os.path.join(BUILD, 'lessons', f'lesson{nn}.html')
    if not os.path.exists(path):
        print('MISSING', path); sys.exit(2)
    html = open(path, encoding='utf-8').read()
    c = Checker(); c.feed(html)
    text = ''.join(c.text)
    print('file:', path)
    print('bytes:', len(html))
    print('counts:', c.counts)
    if c.errors:
        print('HTML errors:')
        for e in c.errors[:20]: print(' -', e)
    else:
        print('HTML errors: none')
    if c.stack:
        print('unclosed:', c.stack[:20])
    # content checks
    for bad in ['see more please visit', 'homeofpdf', 'Jyo gin gu']:
        if bad in html:
            print('WARNING watermark/garbage found:', bad)
    for bad in ['練習', '练习 I', '练习 II']:
        if bad in text:
            print('WARNING exercise content found:', bad)
    if '专栏' in text:
        print('WARNING 专栏 content found')
    if c.counts.get('ruby',0) != c.counts.get('rt',0):
        print('WARNING ruby/rt count mismatch')
    if re.search(r'<rt>\s*</rt>', html):
        print('WARNING empty rt')
    if c.counts.get('vocab',0) < 20:
        print('WARNING vocab rows < 20')
    if c.counts.get('grammar',0) < 1:
        print('WARNING no grammar items')
    if c.counts.get('exp',0) < 1:
        print('WARNING no expression items')
    if c.counts.get('ouyou',0) < 5:
        print('WARNING ouyou lines < 5')
    if c.counts.get('pages',0) < 6:
        print('WARNING page sections < 6')

if __name__ == '__main__':
    main()
