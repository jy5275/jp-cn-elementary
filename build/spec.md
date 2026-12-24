# 单课 OCR 转写规范（新标日初级上）

## 目标
把扫描版教材的一课转写成一个 HTML 片段，做到「文字版原书」：内容、顺序、假名注音、加粗、斜体、下划线、高亮、页脚小字、生词表词性等都要忠实于原书。禁止改写、总结、补写、编造。

## 输出文件
写到：

```
/home/yan.jiang@canonical.com/repos/jp/build/lessons/lessonNN.html
```

其中 NN 是两位课号，例如 `lesson07.html`。

文件内容**只能**是一个片段：

```html
<section class="lesson" id="lesson07" data-lesson="7">
  ...
</section>
```

不要包含 `<html>`、`<head>`、`<body>`、`<style>`、`<script>`。样式由 `build/style.css` 统一提供。

## 本课页面
每课原书 10 页，固定结构如下（book page = 原书页码，PDF page = PDF 页码）：

| 原书页 | 内容 | 是否转写 |
|---|---|---|
| start+0 | 基本课文 | 是 |
| start+1 | 语法解释 | 是 |
| start+2 | 语法解释续 或 关联词语 | 只有「语法解释续」要转写；关联词语跳过 |
| start+3 | 表达及词语讲解（上） | 是 |
| start+4 | 表达及词语讲解（下） | 是 |
| start+5 | 应用课文 | 是 |
| start+6 | 练习 | 跳过 |
| start+7 | 练习 | 跳过 |
| start+8 | 练习 | 跳过 |
| start+9 | 生词表 | 是（只转生词表，跳过页面底部的「专栏」框） |

第 1 课和第 7 课的 start+2 是关联词语，跳过。其他课 start+2 是语法解释续，要转写。

源图：
- 干净页图：`build/pages/pg-XXX.png`
- 带批注框的页图：`build/pages_anno/lessonNN/pXXX.png`（框和编号只用于定位，不要把框画进 HTML）
- 批注清单：`build/annotations/lessonNN.md`

## 忠实度规则

1. **逐字逐句**照抄日文和中文，包括标点、空格、括号、省略号、破折号、序号、`*` 号、`☞`、`▶` 等。
2. **假名注音**：原书汉字上方有假名的，必须用 ruby：
   ```html
   <ruby>李<rt>り</rt></ruby>さんは <ruby>毎日<rt>まいにち</rt></ruby> ...
   ```
   - 原书把一个词的假名整体标在词上方时，整体用一个 ruby（如 `図書館` → `としょかん`）。
   - 原书把假名分别标在每个汉字上方时，按汉字分别 ruby（如 `毎日` → `まい` + `にち`）。
   - 送假名不放进 ruby。只给汉字部分注音。
   - 原书没有注音的汉字不要自己加。
   - 生词表里的 `おちゃ（お茶）` 这种格式不要加 ruby，因为读音已经写在括号外。
3. **加粗**：原书明显加粗的标题、基本课文 I 的关键部分、语法条目、表达条目标题等，用 `<strong>`。
4. **斜体**：原书用斜体的拉丁字母/外来语/强调，用 `<em>`；没有斜体就不要加。
5. **下划线**：原书印刷的下划线用 `<u>`；批注的红色圈画用 `.anno-ink`，两者不要混。
6. **印刷灰底**：语法解释里原书自带的灰色底纹（如助词 `を`、`で`）用 `<span class="hl">を</span>`。
7. **批注高亮**：绿色/青色/粉色荧光笔高亮用：
   ```html
   <mark class="anno-hl" data-color="green">ジョギング</mark>
   <mark class="anno-hl" data-color="cyan">いらっしゃいませ</mark>
   <mark class="anno-hl" data-color="pink">動作進行</mark>
   ```
   颜色从 `build/annotations/lessonNN.md` 的 Highlight 记录读取（green / cyan / #eb5dc1→pink / yellow）。
8. **蓝色手写批注**：用 `<span class="anno-note">批注文字</span>`，放在它指向的文字附近。多行批注用 `<br>`。不要把批注文字当正文。
9. **红色圈画/手写线**：用 `<span class="anno-ink">被圈的文字</span>` 包住被圈画/划线的文字。无法确定对应文字时，放进页面末尾的 `.anno-list`，写成「红色圈画：…」。
10. **页脚小字**：每页底部的生词注释（如 `コーヒー（咖啡） パン（面包）`）放在 `.page-footer .footnotes`。不要漏。
11. **水印**：不要转写 `see more please visit: https://homeofpdf.com`。
12. **专栏**：生词表页底部的「专栏」框（竖排标题，如「工薪族的午餐」）整块跳过，不要转写。
13. **练习/关联词语**：整页跳过。
14. **图片/插图**：不转写插图本身；如果插图旁有文字（如菜单、招牌），只转写能看清的文字，并在注释里说明。

## HTML 结构

### 课首
```html
<header class="lesson-banner">
  <div class="lesson-num">第 7 課</div>
  <div class="lesson-title">
    <ruby>李<rt>り</rt></ruby>さんは <ruby>毎日<rt>まいにち</rt></ruby> コーヒーを <ruby>飲<rt>の</rt></ruby>みます
  </div>
</header>
```
课首上方如有单元名（如「第2单元 小李的公司生活——①」），放在 `lesson-banner` 前：
```html
<div class="running-header"><span>第2单元 小李的公司生活——①</span><span>第7課</span></div>
```

### 每页容器
每个原书页用一个 `<section class="page" data-book-page="88" id="p88">`。页首放：
```html
<div class="running-header">
  <span>第2单元 小李的公司生活——①</span>
  <span>原书 p. 88 / PDF p. 107</span>
</div>
```
页尾放：
```html
<div class="page-footer">
  <div class="footnotes">コーヒー（咖啡） パン（面包） ...</div>
  <div class="page-num">88</div>
</div>
```
没有页脚小字就只放页码。

### 基本课文
```html
<div class="section-badge">基本课文</div>
<div class="sub-badge">基本课文 I</div>
<ol class="kihon-list">
  <li><span class="idx">1.</span><span><ruby>李<rt>り</rt></ruby>さんは <strong>...</strong></span></li>
</ol>
<div class="sub-badge">基本课文 II</div>
<div class="dialogue-group">
  <div class="dialogue-tag">A</div>
  <div class="dialogue-lines">
    <div class="dialogue-line"><span class="speaker">甲：</span>...</div>
    <div class="dialogue-line"><span class="speaker">乙：</span>...</div>
  </div>
</div>
```
基本课文 I 的灰色圆角框由 `.kihon-list` 的 CSS 提供，不要自己加背景。

### 语法解释
```html
<div class="section-badge">语法解释</div>
<div class="grammar-item">
  <div class="grammar-head">1. <span class="gbox">名</span> を <span class="gbox">动</span></div>
  <div class="grammar-note">动作的对象用助词“を”表示……</div>
  <table class="ex-table">
    <tr>
      <td class="marker">▶</td>
      <td>...</td>
      <td class="pt"><span class="hl">を</span></td>
      <td>...</td>
      <td class="zh">（小李每天喝咖啡。）</td>
    </tr>
  </table>
</div>
```
- 语法条目编号用 `1.`、`2.`，放在 `.grammar-head` 开头。
- 语法模式中的占位词用 `<span class="gbox">名</span>`，这是黑框。
- 原书灰色底纹的助词用 `.hl`。
- 例句对齐用 `.ex-table`；列数按原书视觉分栏，空单元格留空。中文译文放在 `.zh`。
- 没有表格的补充例句用：
  ```html
  <div class="ex-plain">▶ ... <span class="zh">（...）</span></div>
  ```
- 原书的「参考」「注意」等小标签，用 `<span class="exp-tag">参考</span>` 或 `<strong>参考</strong>`，保持原样。

### 表达及词语讲解
```html
<div class="section-badge">表达及词语讲解</div>
<div class="exp-item">
  <div class="exp-head">1. “何”的读法——“なん”和“なに”</div>
  <div class="exp-body">……</div>
  <table class="nan-table">...</table>
  <div class="ex-plain">▶ ... <span class="zh">（...）</span></div>
</div>
```
- 条目标题里的「应用课文」小框用 `<span class="exp-tag">应用课文</span>`。
- 表格用 `.nan-table`（两列/多列均可），保留原书表格线。
- 子条目如「(1) 失礼します」用 `.sub-exp` / `.sub-exp-head` / `.sub-exp-body`。

### 应用课文
```html
<div class="section-badge">应用课文</div>
<div class="ouyou-title"><ruby>昼<rt>ひる</rt></ruby>ご<ruby>飯<rt>はん</rt></ruby></div>
<div class="scene-intro">一天中午，小李和小野一起到外面去吃午饭。</div>
<div class="stage-note">（路上，她们遇见手提便利店袋子的吉田科长）</div>
<div class="ouyou-line"><span class="ouyou-speaker"><ruby>吉田<rt>よしだ</rt></ruby>：</span><span>...</span></div>
```
- 场景说明用 `.stage-note`，中文场景介绍用 `.scene-intro`。
- 说话人放左侧 `.ouyou-speaker`，台词放右侧。
- 台词里的高亮/批注按上面的规则处理。
- 页脚生词注释放在 `.page-footer .footnotes`。

### 生词表
```html
<div class="section-badge">生词表</div>
<div class="vocab-grid">
  <div class="vocab-col">
    <div class="vocab-row">
      <span class="vocab-word">コーヒー</span>
      <span class="vocab-pos">[名]</span>
      <span class="vocab-zh">咖啡</span>
    </div>
    ...
  </div>
  <div class="vocab-col">
    ...
  </div>
</div>
```
- 按原书左列、右列分别放在两个 `.vocab-col` 里，顺序从上到下。
- 词性保留方括号：`[名]`、`[动1]`、`[动2]`、`[动3]`、`[副]`、`[连]`、`[叹]`、`[形1]`、`[形2]` 等。
- 假名后面的汉字用全角括号：`おちゃ（お茶）`。
- 多义词的序号用 `<span class="vocab-sense">①</span>`。
- 原书小字给出的辞书形用 `<span class="vocab-dict">飲む</span>`。
- 原书小字注释（如「比下面那种更正式一些」）用 `<span class="vocab-note-inline">...</span>`。
- 生词表中间的点线分隔用 `<div class="vocab-sep"></div>`。
- 页面底部的「专栏」整块不要转写。
- 原书生词表上方的声调折线**暂不还原**，不要用数字或符号编造声调。

## 批注层规则（重要）
- 默认隐藏，靠 `body.show-anno` 显示；所以批注必须放在 `.anno-note`、`.anno-hl`、`.anno-ink`、`.anno-list` 里。
- `build/annotations/lessonNN.md` 给出每条 FreeText 的文字和 bbox，`build/pages_anno/lessonNN/pXXX.png` 用 N1/N2…、H1/H2…、I1/I2… 标出了位置。
- 蓝色批注优先内联放在对应文字后面；如果位置太挤，放在该页末尾：
  ```html
  <div class="anno-list">
    <div class="anno-list-title">批注</div>
    <div class="anno-note block">...</div>
  </div>
  ```
- 高亮必须包住被高亮的原文，不要包住整句。
- 红色圈画只包被圈的关键词/短语；不要试图画圆圈。
- 批注文字里的换行保留为 `<br>`。
- 忽略明显是水印/乱码的批注（如 `Jyo gin gu`）。

## 不要做的事
- 不要翻译、改写、润色、补全、总结。
- 不要添加原书没有的例句、语法说明、中文解释。
- 不要添加「说明」「校验」「本页共…条」之类的元信息。
- 不要把练习、专栏、关联词语、单元末内容混进来。
- 不要用 Markdown 表格代替 HTML 表格。
- 不要用图片代替文字。

## 自检
写完后运行：

```bash
python3 /home/yan.jiang@canonical.com/repos/jp/build/validate.py NN
```

并自己检查：
- [ ] 五个板块齐全（基本课文、语法解释、表达及词语讲解、应用课文、生词表）。
- [ ] 没有「練習」「练习」「专栏」「关联词语」正文。
- [ ] 每个 ruby 都有 `<rt>`，没有空 rt。
- [ ] 页脚小字没有漏。
- [ ] 生词表左右列条数与原书一致。
- [ ] 批注没有混进正文，正文没有混进批注。
- [ ] 没有水印。

最后返回：文件路径、五个板块是否齐全、生词条数、语法条目数、表达条目数、应用课文行数、你不确定的地方（如有）。
