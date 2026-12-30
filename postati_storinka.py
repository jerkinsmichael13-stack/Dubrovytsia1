# -*- coding: utf-8 -*-
"""Сторінка «Постаті» (postati.html). Запуск: python3 postati_storinka.py, потім build_index.py."""
import build_vlasnyky as B, meta_tags

from postati_dani import GRUPY

CSS = '''.po{background:var(--color-bg);color:var(--color-text);font-family:var(--font-body);line-height:1.6;padding:1.5rem 1.25rem 4rem}
.po-w{max-width:1100px;margin:0 auto}
.po h1{font:400 clamp(2.4rem,8vw,4rem)/1.02 var(--font-display);margin:.5rem 0 .75rem;color:inherit}
.po-lede{max-width:38em;margin:0 0 1.25rem;font-size:1.02rem}
.po-nav{display:flex;flex-wrap:wrap;gap:.5rem;margin:0 0 .5rem;padding:0;list-style:none}
.po-nav a{display:flex;align-items:center;min-height:44px;padding:0 1rem;border:1px solid var(--color-border);border-radius:999px;color:inherit;text-decoration:none;font-size:.92rem}
.po-nav a:hover,.po-nav a:focus-visible{border-color:var(--color-primary);color:var(--color-primary)}
.po h2{font:400 clamp(1.8rem,5vw,2.6rem)/1.1 var(--font-display);margin:3rem 0 .25rem;color:inherit}
.po h2+p{margin:0 0 1.25rem;opacity:.8;max-width:40em}
.po h2,.po-c{scroll-margin-top:calc(var(--hdr-h) + 14px)}
.po-g{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,460px),1fr));gap:0 2.5rem}
.po-c{display:grid;grid-template-columns:76px 1fr;gap:1rem;padding:1.35rem 0;border-top:1px solid var(--color-border);align-content:start}
.po-i{width:76px;height:76px;border-radius:50%;overflow:hidden;background:color-mix(in srgb,var(--color-primary) 10%,transparent);display:flex;align-items:center;justify-content:center;font:500 2rem/1 var(--font-display);color:var(--color-primary)}
.po-i img{width:100%;height:100%;object-fit:cover}
.po-c h3{font:500 1.42rem/1.15 var(--font-display);margin:0 0 .15rem;color:inherit}
.po-r{margin:0 0 .5rem;font-size:.86rem;opacity:.75}
.po-t{grid-column:2;margin:0 0 .6rem;font-size:.96rem}
.po-l{grid-column:2;margin:0;padding:0;list-style:none;display:flex;flex-wrap:wrap;column-gap:1.25rem}
.po-t p{margin:0}
.po-l a{display:inline-block;padding:.45rem 0;color:var(--color-primary);font-size:.92rem;text-underline-offset:.2em}
.po-c:target h3{color:var(--color-primary)}
.po-end{margin:2.5rem 0 0;border-top:1px solid var(--color-border);padding-top:1.25rem}
.po-end a{color:var(--color-primary)}
@media(max-width:560px){.po-c{grid-template-columns:56px 1fr;gap:.85rem}.po-i{width:56px;height:56px;font-size:1.5rem}.po-t,.po-l{grid-column:1/-1}.po-h{align-self:center}.po-r{margin:0}}
'''


def osoby():
    return [p for g in GRUPY for p in g[3]]


def kartka(p):
    k, imia, roky, khto, img, kadr, text, links, _ = p
    if img:
        st = ''
        if kadr:
            st = ' style="object-position:%s;transform:scale(%s);transform-origin:%s"' % (kadr[0], kadr[1], kadr[0])
        pic = '<div class="po-i" aria-hidden="true"><img src="%s" alt="" loading="lazy" decoding="async"%s></div>' % (img, st)
    else:
        sh = imia.replace('Князь ', '').replace('Граф ', '').replace('Отець ', '')
        pic = '<div class="po-i" aria-hidden="true">%s</div>' % sh[0]
    ln = ''.join('<li><a href="%s">%s</a></li>' % (u, B.esc(t)) for t, u in links)
    return ('<article class="po-c" id="%s">%s<div class="po-h"><h3>%s</h3><p class="po-r">%s, %s</p></div>'
            '<div class="po-t"><p>%s</p></div><ul class="po-l">%s</ul></article>') % (k, pic, B.esc(imia), B.esc(khto), B.esc(roky), B.esc(text), ln)


def main():
    n = len(osoby())
    body = ['<main class="po"><div class="po-w"><h1>Постаті</h1><p class="po-lede">Люди, пов’язані з Дубровицею: князі, власники маєтку, піари та учні їхньої школи. Біля кожного є посилання на документи.</p>',
            '<ul class="po-nav">%s</ul>' % ''.join('<li><a href="#%s">%s</a></li>' % (g[0], g[1].split(':')[0]) for g in GRUPY)]
    for kid, nazva, vstup, L in GRUPY:
        body.append('<section aria-labelledby="%s"><h2 id="%s">%s</h2><p>%s</p><div class="po-g">%s</div></section>' % (kid, kid, nazva, vstup, ''.join(map(kartka, L))))
    body.append('<p class="po-end">Шукаєте свого предка? Є <a href="piiary-uchni.html">усі учні піарської школи за абеткою</a> та <a href="prizvyshcha.html">прізвища мешканців</a>.</p></div></main>')
    desc = 'Люди Дубровиці від 1184 року: князі, власники маєтку, піари та учні їхньої школи, з посиланнями на документи.'
    out = '''<!DOCTYPE html>
<html lang="uk" data-theme="light">
<head>
%s<meta charset="UTF-8">
    <link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
    <link rel="icon" type="image/x-icon" href="favicon.ico">
    <link rel="manifest" href="site.webmanifest">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
    <meta name="description" content="%s">
    <title>Постаті — Дубровиця · Цифровий архів</title>
    <script>!function(){var t=localStorage.getItem('theme')||'light';document.documentElement.setAttribute('data-theme',t)}()</script>
    <link rel="preconnect" href="https://fonts.googleapis.com">
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
    <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300;1,400;1,500&family=Manrope:wght@300;400;500;600;700&display=swap" rel="stylesheet">
    <link rel="stylesheet" href="app.css?v=17">
    <link rel="stylesheet" href="ds.css?v=3">
    <style>
%s</style>
</head>
<body>
%s
%s
%s
<script src="app.js?v=23"></script>
</body>
</html>
''' % (B.GTAG, desc, CSS, B.HEADER.replace(' is-current" aria-current="page"', '"'), '\n'.join(body), B.FOOTER)
    open('postati.html', 'w', encoding='utf-8').write(meta_tags.fix(out, 'postati.html'))
    print('postati.html:', n, 'людей')


if __name__ == '__main__':
    main()
