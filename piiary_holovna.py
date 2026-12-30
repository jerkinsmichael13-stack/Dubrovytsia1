"""Головна розділу «Піари»: перший екран зі світлом і стіна з усіх розділів. Стилі piiary-holovna.css, скрипт piiary-holovna.js."""
import re
import piiary_storinka as S
import piiary_uchni as U

esc = lambda s: S.esc(s)


def hero(lede, nav):
    return '''<header class="p-h h-h" id="hH"><div class="p-h-i"><img src="https://i.imgur.com/dHKnHPp.jpeg" width="2547" height="1536" alt="Костел усередині: білі стіни з ліпниною, золочені вівтарі, над бічним вівтарем золотий знак ордену" fetchpriority="high" decoding="async"></div><canvas class="h-d" id="hD" aria-hidden="true"></canvas><canvas class="h-c" id="hC" aria-hidden="true"></canvas><div class="p-h-i h-zn"><a class="p-zn" href="#znak"><span>Знак піарів над вівтарем</span></a></div>
<div class="p-h-t"><nav class="p-cr" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span><span aria-current="page">Піари</span></nav><h1>Піари <br>в&nbsp;Дубровиці</h1><div class="h-n"><div class="h-l"><p>%s</p><a class="h-is" href="piiary-istoriia.html">Прочитати всю історію</a></div><a class="h-z" id="hZ" href="piiary-den.html"><b>5:00</b><span>О п’ятій ранку 1805 року в костелі дзвонили на молитву.</span></a></div></div></header>%s''' % (esc(lede), nav)


def imena():
    """Усі учні стіною: прізвище веде на список."""
    out = ''
    for pr, im, pl, zz in U.zapysy(S.uchni_dani()):
        q = re.sub(r'\s*\[.*?\]', '', pr)
        out += '<a tabindex="-1" href="piiary-uchni.html?q=%s">%s%s</a> ' % (esc(q), esc(im.split()[0] + ' ' if im and '[' not in im and '.' not in im else ''), esc(q))
    return out


def polytsi():
    """Дві полиці з посудом із монастирського реєстру, для картки «Побут»."""
    import piiary_pobut as P
    tak, out = set(), ''

    def riad(baza, L, x=932):
        o = ''
        for k, h, gap in reversed(L):
            tak.add(k)
            vb = [float(v) for v in P.SYM[k][0].split()]
            w = h * vb[2] / vb[3]
            x -= w
            o += '<use href="#pbh-%s" x="%.0f" y="%.0f" width="%.0f" height="%.0f"/>' % (k, x, baza - h, w, h)
            x -= gap
        return o
    out += riad(196, [('tg', 104, 0), ('tm', 104, 10), ('tg', 104, 10), ('cn', 82, 24), ('tu', 122, 20), ('ml', 86, 18), ('fi', 46, 14), ('fi', 46, 8)])
    out += riad(396, [('kh', 104, 0), ('kh', 104, 12), ('ku', 72, 20), ('ku', 72, 8), ('ch', 76, 18), ('ch', 76, 6), ('ro', 62, 16), ('bo', 112, 18), ('bo', 112, 6)])
    tak.add('kz')
    out += '<use href="#pbh-kz" x="2" y="206" width="163" height="189"/>'
    defs = ''.join('<symbol id="pbh-%s" viewBox="%s">%s</symbol>' % ((k,) + P.SYM[k]) for k in P.SYM if k in tak)
    plashky = ''.join('<rect x="0" y="%d" width="940" height="14" fill="#7a5433"/><rect x="0" y="%d" width="940" height="5" fill="#1a100a" opacity=".45"/>' % (y, y + 14) for y in (196, 396))
    return '<svg class="k" viewBox="0 0 940 440" preserveAspectRatio="xMaxYMax meet" aria-hidden="true"><defs>%s</defs>%s%s</svg>' % (defs, plashky, out)


def stina(nu_txt):
    k = lambda i, u, h, t, vn, cls='': '<li class="h-%s%s" id="%s"><div class="t"><h3><a href="%s">%s</a></h3><div class="s">%s</div></div>%s</li>' % (i, cls, i, u, h, t, vn)
    im = lambda src, cls='', alt='': S.R.img(src, alt).replace('<img ', '<img class="%s" ' % cls, 1)
    kam = re.search(r'<svg.*?</svg>', S.kameni(), re.S).group(0); kam = re.sub(r'<g class="t">.*?</g>', '', kam, flags=re.S).replace(' role="img"', ' aria-hidden="true"')
    kam = re.sub(r' aria-label="[^"]*"', '', kam)
    return '''<section class="h-st" aria-labelledby="h-stina"><h2 class="h-vh" id="h-stina">Розділи</h2><ul>%s</ul></section>''' % ''.join([
        k('monastyr', 'piiary-monastyr.html', 'Монастир і&nbsp;костел', 'Дерев’яний монастир згорів 1706 року разом із книгами. Мурований костел 1740 року стоїть і досі.', im('kostel-3d-poster.webp', 'k').replace('.webp', '.webp?v=2')),
        k('shkola', 'piiary-shkola.html', 'Школа', 'Латина, Горацій, алгебра, фізика. 1798 року тут вчилися хлопці від 6 до 20 років.', im('vlasnyky-scans/pokhvala-1830-1.webp', 'k')),
        k('biblioteka', 'piiary-biblioteka.html', 'Бібліотека', '740 назв. Серед них «Енциклопедія», яку заборонив Рим.', im('vlasnyky-scans/piiary-stina-biblioteka.webp', 'k')),
        k('kabinet', 'piiary-kabinet.html', 'Фізичний кабінет', 'Півкулі, яких не розірвуть коні, і ще дев’ять дослідів. Усі можна повторити на екрані.', '<div class="k" aria-hidden="true">%s%s</div>' % (im('vlasnyky-scans/fk-pivkuli-l.webp'), im('vlasnyky-scans/fk-pivkuli-p.webp'))),
        k('den', 'piiary-den.html', 'День і рік', 'Один день від п’ятої ранку до восьмої вечора й один шкільний рік від вересня до канікул.', '<svg class="k" id="hA" viewBox="0 0 400 220" preserveAspectRatio="xMidYMax slice" aria-hidden="true"><path d="M20 200A180 180 0 0 1 380 200" fill="none" stroke="currentColor" stroke-width="1.5" stroke-dasharray="2 8" stroke-linecap="round" opacity=".6"/><circle r="17" cx="200" cy="20" fill="#ffd66b"/></svg>'),
        k('klas', 'piiary-klas.html', 'Якби ти тут&nbsp;учився', 'Обери свій вік і подивися, хто сидів би поруч, які мав оцінки й де жив.', im('piiary-stina-klas.webp', 'k')),
        k('pobut', 'piiary-pobut.html', 'Побут', 'Що стояло на кухні, чим топили келії, за що сідали в карцер і що батько купував синові-піарові.', polytsi()),
        k('uchni', 'piiary-uchni.html', 'Учні', '%s за абеткою, від 1699 до 1830 року. Може, тут є й твоє прізвище.' % nu_txt, '<form class="p-os" action="piiary-uchni.html"><label for="pOq">Знайти прізвище</label><div><input id="pOq" name="q" type="search" autocomplete="off" placeholder="Мошинський або Moszyński"><button>Знайти</button></div></form><div class="k">%s</div>' % imena()),
        k('liudy', 'piiary-liudy.html', 'Люди', 'Ректори, ченці, кухарі, садівники, праля й цирульник. Поіменно, з віком і платнею.', '<img class="k" src="https://i.imgur.com/DRaB4CW.jpeg" width="636" height="997" alt="Мацей Купсць, ректор школи: портрет із дубровицького костелу" loading="lazy" decoding="async">'),
        k('sad', 'piiary-sad.html', 'Сад', 'Три тераси над Горинню й триста фруктових дерев, а згодом і оранжерея з агавами та лимонами.', im('vlasnyky-scans/hr-sad.webp', 'k')),
        k('zemli', 'piiary-zemli.html', 'Землі й&nbsp;села', 'Сім каменів позначали землю монастиря в місті. За містом були чотири села.', '<div class="k p-ka-s">%s</div>' % kam),
        k('kinets', 'piiary-kinets.html', 'Закриття', '1831 року в монастирі знайшли рушниці й піки. Далі були суд, вигнання, а для одного ченця Нью-Йорк.', im('vlasnyky-scans/sud1832-1.webp', 'k')),
    ])
