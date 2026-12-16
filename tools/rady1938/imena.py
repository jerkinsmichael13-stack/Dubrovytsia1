# -*- coding: utf-8 -*-
"""Імена й прізвища зі списків 1938 року українською.

Прізвища: правила польсько-української транслітерації (pl2ua) і ручні винятки (SURNAME).
Імена: для всіх — транслітерація польського запису (Bazyli → Базилій, Jan → Ян, Icko → Іцко). GIVEN_ORTH більше не використовується.
Польський g передаємо через «г»."""
import re

V = 'aąeęioóuy'
LAB = 'bpwmf'          # губні: перед я, ю, є (зі звуком й) — апостроф

def _soft(v):
    return {'a': 'я', 'ą': 'ен', 'e': 'е', 'ę': 'ен', 'o': 'ьо', 'ó': 'ю', 'u': 'ю'}[v]

def pl2ua(s, orth=False):
    """Польське написання одного слова (прізвища) → українське. orth: суфікси -ik, -iczuk як в українських прізвищах (Рудник, Мельничук)."""
    w = s.lower(); out = []; i = 0; n = len(w)
    def at(k): return w[k] if 0 <= k < n else ''
    while i < n:
        rest = w[i:]; ch = w[i]; prev = at(i - 1)
        done = False
        for end, ua in (('dzki', 'дзький'), ('dzka', 'дзька'), ('ski', 'ський'), ('cki', 'цький'), ('zki', 'зький'), ('ska', 'ська'), ('cka', 'цька'), ('ńska', 'нська'), ('ński', 'нський')):
            if rest == end:
                out.append(ua); i = n; done = True; break
        if done: break
        if rest.startswith('icz') and i + 3 == n: out.append('ич'); i += 3; continue
        if rest == 'iec' and i > 0: out.append('ець'); i = n; break
        if rest == 'ec' and i > 0: out.append('ець'); i = n; break
        if rest.startswith('szcz'): out.append('щ'); i += 4; continue
        if rest.startswith('sz'): out.append('ш'); i += 2; continue
        if rest.startswith('cz'): out.append('ч'); i += 2; continue
        if rest.startswith('rz'): out.append('ш' if prev in 'ptk' or (prev == 'h' and at(i - 2) == 'c') else 'ж'); i += 2; continue
        if rest.startswith('ch'): out.append('х'); i += 2; continue
        if rest.startswith('dż'): out.append('дж'); i += 2; continue
        if rest.startswith('dź'): out.append('дзь'); i += 2; continue
        if rest.startswith('dzi') and at(i + 3) in 'aąeęoóu' and at(i + 3): out.append('дз' + _soft(at(i + 3))); i += 4; continue
        if rest.startswith('dz'): out.append('дз'); i += 2; continue
        if ch in 'ćśźń':
            nx = at(i + 1)
            out.append({'ć': 'ть', 'ś': 'сь', 'ź': 'зь', 'ń': 'нь'}[ch] if not (ch == 'ń' and nx and nx not in V) else 'н'); i += 1; continue
        if ch == 'i':
            nx = at(i + 1)
            if i == 0: out.append('і'); i += 1; continue
            if prev in V: out.append('ї'); i += 1; continue
            if nx and nx in 'aąoóu':
                if prev in LAB and nx != 'o' and (i < 2 or at(i - 2) in V or at(i - 2) == 'r'):
                    out.append("'" + {'a': 'я', 'ą': 'йон', 'ó': 'ю', 'u': 'ю'}[nx])
                elif prev in LAB: out.append({'a': 'я', 'ą': 'ен', 'o': 'йо', 'ó': 'ю', 'u': 'ю'}[nx])
                else: out.append(_soft(nx))
                i += 2; continue
            if nx and nx in 'eę':                     # ie → е (Mickiewicz → Міцкевич)
                out.append('е' if nx == 'e' else ('єм' if at(i + 2) in 'bp' else 'єн')); i += 2; continue
            out.append('і'); i += 1; continue
        if ch == 'j':
            nx = at(i + 1)
            if nx and nx in 'aąeęoóu':
                out.append({'a': 'я', 'ą': 'йон', 'e': 'є', 'ę': 'єн', 'o': 'йо', 'ó': 'ю', 'u': 'ю'}[nx]); i += 2; continue
            if nx == 'i': out.append('ї'); i += 2; continue
            out.append('й'); i += 1; continue
        if ch == 'l':
            nx = at(i + 1)
            if nx == 'a': out.append('ля'); i += 2; continue
            if nx == 'o': out.append('льо'); i += 2; continue
            if nx in ('u', 'ó') and nx: out.append('лю'); i += 2; continue
            if nx and nx in 'eiyęą': out.append('л'); i += 1; continue
            out.append('ль'); i += 1; continue
        if ch in 'ąę':
            nx = at(i + 1)
            out.append(('о' if ch == 'ą' else 'е') + ('м' if nx in ('b', 'p') and nx else 'н')); i += 1; continue
        M = {'a': 'а', 'b': 'б', 'c': 'ц', 'd': 'д', 'e': 'е', 'f': 'ф', 'g': 'г', 'h': 'г', 'k': 'к', 'ł': 'л', 'm': 'м', 'n': 'н', 'o': 'о',
             'ó': 'у', 'p': 'п', 'r': 'р', 's': 'с', 't': 'т', 'u': 'у', 'w': 'в', 'y': 'и', 'z': 'з', 'ż': 'ж', 'x': 'кс', 'v': 'в', 'q': 'к'}
        out.append(M.get(ch, ch)); i += 1
    r = ''.join(out)
    r = r.replace('нічук', 'ничук')
    if orth: r = re.sub(r'ік$', 'ик', r)
    return r[:1].upper() + r[1:]

# ── прізвища, які правила передають погано (ключ — польське написання в нормальному регістрі) ──
SURNAME = {
    'Pourbaix': 'Пурбе',                 # бельгійське прізвище
    'Zięba': 'Зємба',
    'Jastrzębski': 'Ястшембський',
    'Fiodorow': 'Федоров',
    'Szćzur': 'Щур',                      # так у машинописі: Szćzur
    'Kamerowna': 'Камерувна',
    'Lao': 'Лао',
    'Bieżniuk': 'Бежнюк',
    'Kruglej': 'Круглей',
    'Kirkow': 'Кірков',
    'Leonow': 'Леонов',
    'Tyszkow': 'Тишков',
    'Prymakow': 'Примаков',
    'Bogolubow': 'Боголюбов',
    'Ostapow': 'Остапов',
    'Breszkow': 'Брешков',
    'Daniłow': 'Данилов',
    'Towliszew': 'Товлішев',
    '[…]usłow': '[…]услов',
    'Sejfer': 'Сейфер',
    'Gis': 'Гіс',
    'Jewpat': 'Євпат',
    'Jewtuszek': 'Євтушек',
    'Jewczuk': 'Євчук',
    'Ejsmont': 'Ейсмонт',
    'Jungsztejn': 'Юнгштейн',
    'Milsztejn': 'Мільштейн',
    'Fiszbejn': 'Фішбейн',
    'Flancrajch': 'Фланцрайх',
    'Szwarctuch': 'Шварцтух',
    'Kechczer': 'Кехчер',
    'Cylkie': 'Цилкє',
    'Wilhelm': 'Вільгельм',
    'Matias': 'Матіас',
    'Mergler': 'Мерглер',
    'Majer': 'Маєр',
    'Kraus': 'Краус',
    'Kaufman': 'Кауфман',
    'Rozenberg': 'Розенберг',
    'Szulman': 'Шульман',
    'Gitelman': 'Гітельман',
    'Grynszpon': 'Гриншпон',
    'Nachman': 'Нахман',
    'Szapiro': 'Шапіро',
    'Gurando': 'Гурандо',
    'Bartold': 'Бартольд',
    'Ponto': 'Понто',
    '[S]ztanke': '[Ш]танке',
    'Skopal': 'Скопаль',
    'Andrzan': 'Андржан',
    'Glegołła': 'Глеголла',
    'Wędzich': 'Вендзіх',
    'Łabędzki': 'Лабендзький',
    'Bocheński': 'Бохенський',
    'Bendkowski': 'Бендковський',
    'Zielonko': 'Зелонко',
    'Daniel': 'Даніель',
    'Mielniczuk': 'Мельничук',
    'Diaczek': 'Дячек',
    'Sielezień': 'Селезень',
    'Siaśki': 'Сяський',
    'Kotiasz': 'Котяш',
    'Kostiuczek': 'Костючек',
    'Oszetiak': 'Ошетяк',
    'Szmatiuk': 'Шматюк',
    'Sirotiuk': 'Сиротюк',
    'Matiuk': 'Матюк',
    'Witiuk': 'Вітюк',
    'Prydiuk': 'Придюк',
    'Chwediuk': 'Хведюк',
    '[…]tiskun': '[…]тіскун',
    'Zaporożec': 'Запорожець',
    'Szkodicz': 'Шкодич',
    'Hryszkowiec': 'Гришковець',
    'Michnowiec': 'Міхновець',
    'Oniskowiec': 'Онисковець',
    'Tyszkowiec': 'Тишковець',
    'Trockowiec': 'Троцковець',
    'Jakowiec': 'Яковець',
    'Masowiec': 'Масовець',
    'Rubaniec': 'Рубанець',
    'Stepaniec': 'Степанець',
    'Supruniec': 'Супрунець',
    'Miziniec': 'Мизинець',
    'Jowiec': 'Йовець',
    'Kowal': 'Коваль',
    'Palij': 'Палій',
    'Stojan': 'Стоян',
    'Stojanowki': 'Стояновкі',            # так у машинописі (Stojanowki)
    'Czabaraj': 'Чабарай',
    'Dżuhaj': 'Джугай',
    '[D]żuhaj': '[Д]жугай',
    'Wakulicz': 'Вакулич',
    'Kizim': 'Кізім',
    'Awramiszyn': 'Аврамішин',
    'Sergiejczuk': 'Сергейчук',
    'Wegera': 'Вегера',
    'Łohosz': 'Логош',
    'Otroda': 'Отрода',
    'Fedinczyk': 'Фединчик',
    'Pałuszko': 'Палушко',
    'Laszko': 'Лашко',
    'Paszko': 'Пашко',
    'Rybczynczuk': 'Рибчинчук',
    'Głuszczenko': 'Глущенко',
    'Kowalenko': 'Коваленко',
    'Szekalenko': 'Шекаленко',
    'Biruta': 'Бірута',
    'Rzepko': 'Жепко',
    'Pupko': 'Пупко',
    'Sawonik': 'Савонік',
    'Petruk': 'Петрук',
    'Teteruk': 'Тетерук',
    'Sereda': 'Середа',
    'Duka': 'Дука',
    'Lech': 'Лех',
    'Rak': 'Рак',
    'Tus': 'Тус',
    'Szol': 'Шоль',
    'Zak': 'Зак',
    'Bryk': 'Брик',
    'Birg': 'Бірг',
    'Burda': 'Бурда',
    'Muzyka': 'Музика',
    'Nowak': 'Новак',
    'Mizera': 'Мізера',
    'Jonca': 'Йонца',
    'Wywrot': 'Виврот',
    'Purtak': 'Пуртак',
    'Lichacki': 'Ліхацький',
    'Dolid': 'Долід',
    'Kołoda': 'Колода',
    'Zakun': 'Закун',
    'Bedyk': 'Бедик',
    'Batejko': 'Батейко',
    'Zatirka': 'Затірка',
    'Herliczko': 'Герлічко',
    'Stygar': 'Стигар',
    'Starega': 'Старега',
    'Stypka': 'Стипка',
    'Sikon': 'Сікон',
    'Bułan': 'Булан',
    'Łosik': 'Лосик',
    'Łuń': 'Лунь',
    '[L]uń': '[Л]унь',
    'Rabeszko': 'Рабешко',               # так пишуть прізвище на сторінках про 1918 рік
}
# начальна літера в дужках: [B]usz → [Б]уш
def surname_ua(sur, orth=False):
    if sur in SURNAME: return SURNAME[sur]
    m = re.match(r'^\[([^\]]*)\](.*)$', sur)
    if m:
        head, tail = m.group(1), m.group(2)
        if head == '…':
            t = pl2ua(tail, orth) if tail else ''
            return '[…]' + t[:1].lower() + t[1:]
        if head + tail in SURNAME: full = SURNAME[head + tail]
        else: full = pl2ua(head + tail, orth)
        # перша літера (чи кілька літер для «Dż», «Ch», «Sz») — у дужках
        first = pl2ua(head)
        if full.lower().startswith(first.lower()):
            return '[' + full[:len(first)] + ']' + full[len(first):]
        return '[' + full[:1] + ']' + full[1:]
    if '-' in sur:
        return '-'.join(surname_ua(p, orth) for p in sur.split('-'))
    return pl2ua(sur, orth)

# ── імена ──
GIVEN_ORTH = {   # православні: українська форма
    'Aleksander': 'Олександр', 'Aleksy': 'Олексій', 'Anatol': 'Анатолій', 'Andrzej': 'Андрій', 'Antoni': 'Антон', 'Archip': 'Архип',
    'Arseniusz': 'Арсеній', 'Artem': 'Артем', 'Bazyli': 'Василь', 'Charyton': 'Харитон', 'Cyryl': 'Кирило', 'Daniło': 'Данило',
    'Demid': 'Демид', 'Dymitr': 'Дмитро', 'Dyonizy': 'Діонісій', 'Emilian': 'Омелян', 'Eugeniusz': 'Євген', 'Filip': 'Пилип',
    'Grzegorz': 'Григорій', 'Helena': 'Олена', 'Herasim': 'Герасим', 'Hordiej': 'Гордій', 'Ilia': 'Ілля', 'Ignacy': 'Ігнатій',
    'Izydor': 'Ісидор', 'Jan': 'Іван', 'Jefim': 'Юхим', 'Jow': 'Йов', 'Józef': 'Йосип', 'Julian': 'Юліан', 'Klemens': 'Климент',
    'Konstanty': 'Костянтин', 'Kuźma': 'Кузьма', 'Leon': 'Леон', 'Leonid': 'Леонід', 'Makar': 'Макар', 'Maksym': 'Максим',
    'Marek': 'Марко', 'Matwiej': 'Матвій', 'Michał': 'Михайло', 'Mikołaj': 'Микола', 'Mikoałj': 'Микола', 'Mina': 'Мина', 'Miron': 'Мирон',
    'Mojsiej': 'Мойсей', 'Mojżesz': 'Мойсей', 'Nikifor': 'Никифор', 'Nił': 'Ніл', 'Onisym': 'Онисим', 'Onufry': 'Онуфрій',
    'Pachom': 'Пахом', 'Parfenty': 'Парфентій', 'Paweł': 'Павло', 'Piotr': 'Петро', 'Prokop': 'Прокіп', 'Roman': 'Роман',
    'Samoił': 'Самійло', 'Sawa': 'Сава', 'Semen': 'Семен', 'Spirydon': 'Спиридон', 'Stefan': 'Степан', 'Szymon': 'Семен',
    'Teodor': 'Федір', 'Teodot': 'Феодот', 'Teodozy': 'Феодосій', 'Terentiusz': 'Терентій', 'Trofim': 'Трохим', 'Tymoteusz': 'Тимофій',
    'Wawrzyniec': 'Лаврентій', 'Włas': 'Влас', 'Włodzimierz': 'Володимир', 'Wojciech': 'Войцех', 'Zachariusz': 'Захарій',
    'Zinko': 'Зінько', 'Łukasz': 'Лука', 'Arsen': 'Арсен', 'Wiktor': 'Віктор', 'Bolesław': 'Болеслав',
}
GIVEN_PL = {     # транслітерація польського запису для всіх
    'Anatol': 'Анатоль', 'Archip': 'Архіп', 'Arseniusz': 'Арсеніуш', 'Artem': 'Артем', 'Bazyli': 'Базилій', 'Charyton': 'Харитон', 'Cyryl': 'Цириль', 'Daniło': 'Даніло', 'Demid': 'Демід', 'Dyonizy': 'Дионізій', 'Emilian': 'Емілян', 'Filip': 'Філіп', 'Grzegorz': 'Гжегож', 'Helena': 'Гелена', 'Herasim': 'Герасім', 'Hordiej': 'Гордей', 'Izydor': 'Ізидор', 'Jefim': 'Єфім', 'Jow': 'Йов', 'Konstanty': 'Константій', 'Kuźma': 'Кузьма', 'Leonid': 'Леонід', 'Makar': 'Макар', 'Maksym': 'Максим', 'Marek': 'Марек', 'Matwiej': 'Матвей', 'Mikoałj': 'Миколай', 'Mina': 'Міна', 'Miron': 'Мірон', 'Mojsiej': 'Мойсей', 'Mojżesz': 'Мойжеш', 'Nikifor': 'Нікіфор', 'Nił': 'Ніл', 'Onisym': 'Онісим', 'Pachom': 'Пахом', 'Parfenty': 'Парфентій', 'Prokop': 'Прокоп', 'Samoił': 'Самоїл', 'Sawa': 'Сава', 'Semen': 'Семен', 'Spirydon': 'Спіридон', 'Szymon': 'Шимон', 'Teodot': 'Теодот', 'Teodozy': 'Теодозій', 'Terentiusz': 'Терентіуш', 'Trofim': 'Трофім', 'Tymoteusz': 'Тимотеуш', 'Wawrzyniec': 'Вавжинець', 'Włas': 'Влас', 'Zachariusz': 'Захаріуш', 'Zinko': 'Зінко', 'Łukasz': 'Лукаш',
    'Abram': 'Абрам', 'Adam': 'Адам', 'Adolf': 'Адольф', 'Albert': 'Альберт', 'Albin': 'Альбін', 'Aleksander': 'Александер',
    'Aleksy': 'Алексій', 'Andrzej': 'Анджей', 'Anna': 'Анна', 'Antoni': 'Антоній', 'Artur': 'Артур', 'Awrum': 'Аврум',
    'Benedykt': 'Бенедикт', 'Beniamin': 'Беньямін', 'Ber': 'Бер', 'Bolesław': 'Болеслав', 'Bronisław': 'Броніслав', 'Czesław': 'Чеслав',
    'Dawid': 'Давид', 'Dymitr': 'Димитр', 'Edmund': 'Едмунд', 'Edward': 'Едвард', 'Emil': 'Еміль', 'Eugeniusz': 'Євгеніуш',
    'Feliks': 'Фелікс', 'Franciszek': 'Францішек', 'Genowefa': 'Геновефа', 'Gracjan': 'Грацьян', 'Henryk': 'Генрик', 'Heronim': 'Геронім',
    'Hersz': 'Герш', 'Hilary': 'Гіларій', 'Hipolit': 'Іполіт', 'Icchok': 'Іцхок', 'Icko': 'Іцко', 'Ignacy': 'Ігнацій', 'Irena': 'Ірена',
    'Jakub': 'Якуб', 'Jan': 'Ян', 'Jankiel': 'Янкель', 'Jerzy': 'Єжи', 'Joś': 'Йось', 'Józef': 'Юзеф', 'Julian': 'Юліан', 'Kamil': 'Каміль',
    'Karol': 'Кароль', 'Kazimierz': 'Казимир', 'Klemens': 'Клеменс', 'Ksawery': 'Ксаверій', 'Lejb': 'Лейб', 'Lejwi': 'Лейві', 'Leon': 'Леон',
    'Leonard': 'Леонард', 'Ludwik': 'Людвік', 'Maciej': 'Мацей', 'Marian': "Мар'ян", 'Mendel': 'Мендель', 'Metodiusz': 'Методій',
    'Michał': 'Міхал', 'Mieczysław': 'Мечислав', 'Mikołaj': 'Миколай', 'Mowsza': 'Мовша', 'Nachman': 'Нахман', 'Nikodem': 'Никодим',
    'Onufry': 'Онуфрій', 'Paweł': 'Павел', 'Piotr': 'Пйотр', 'Rafał': 'Рафал', 'Romuald': 'Ромуальд', 'Ryszard': 'Ришард', 'Sania': 'Саня',
    'Stanisław': 'Станіслав', 'Stanisława': 'Станіслава', 'Stefan': 'Стефан', 'Szczepan': 'Щепан', 'Szyja': 'Шия', 'Tadeusz': 'Тадеуш',
    'Tanchem': 'Танхем', 'Teodor': 'Теодор', 'Tomasz': 'Томаш', 'Uszer': 'Ушер', 'Wacław': 'Вацлав', 'Walefy': 'Валерій', 'Wiktor': 'Віктор',
    'Wincenty': 'Вінцентій', 'Witold': 'Вітольд', 'Władysław': 'Владислав', 'Włodzimierz': 'Влодзімеж', 'Wojciech': 'Войцех', 'Zelik': 'Зелік',
    'Zenon': 'Зенон', 'Zofia': 'Зофія', 'Zygmunt': 'Зигмунт', 'Gracjan': 'Грацьян', 'Feliks': 'Фелікс', 'Roman': 'Роман', 'Ilia': 'Ілля',
}
FEMALE = {'Anna', 'Irena', 'Stanisława', 'Genowefa', 'Helena', 'Zofia'}

def given_ua(given, orth=False):
    """Ім'я — транслітерація польського запису для всіх, незалежно від віросповідання (orth не враховується)."""
    if not given: return ''
    out = []
    for p in given.split('-'):
        if p in GIVEN_PL: out.append(GIVEN_PL[p])
        else: raise KeyError('немає імені в словнику: ' + p)
    return '-'.join(out)

def tidy_case(s):
    """BIRUTA → Biruta; [B]usz лишається; Adamczuk-Kononczuk."""
    def one(w):
        m = re.match(r'^(\[[^\]]*\])?(.*)$', w)
        br, rest = m.group(1) or '', m.group(2)
        if not rest: return w
        if br: return br + rest.lower()
        if rest.isupper() or (len(rest) > 1 and rest[1:2].isupper()):
            return rest[:1].upper() + rest[1:].lower()
        return rest[:1].upper() + rest[1:]
    return '-'.join(one(x) for x in s.split('-'))
