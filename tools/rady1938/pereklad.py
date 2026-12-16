# -*- coding: utf-8 -*-
"""Переклад значень зі списків 1938 року українською.

Категорії (національність, віросповідання, осадництво, партія, сімейний стан) — словниками;
освіта, майно, курси, заняття, посади — правилами і ручними винятками. Оригінал завжди зберігається поруч."""
import re

def key(s):
    return re.sub(r'\s+', ' ', (s or '').strip().rstrip('.').strip()).lower()

EMPTY = {'', '-', '--', '---', '----', '-----', '------'}

# ── національність за документом ──
NAT = [  # (шаблон, код, назва)
    (r'^pol|^posl', 'pl', 'польська'),
    (r'^ukr|^ikr', 'ua', 'українська'),
    (r'^rusin$', 'rus', 'русин'),
    (r'^rusi', 'rus', 'русинська'),
    (r'^rusk', 'rus', 'руська'),
    (r'^[żz]yd', 'zyd', 'єврейська'),
    (r'^ros', 'ros', 'російська'),
    (r'^białorus', 'by', 'білоруська'),
    (r'^bułg', 'bg', 'болгарська'),
    (r'^niem', 'de', 'німецька'),
]
NAT_LABEL = {'pl': 'польська', 'ua': 'українська', 'rus': 'руська (русин)', 'zyd': 'єврейська', 'ros': 'російська',
             'by': 'білоруська', 'bg': 'болгарська', 'de': 'німецька'}
def nat(s):
    k = key(s)
    if k in EMPTY: return '', ''
    for pat, code, ua in NAT:
        if re.search(pat, k): return code, ua
    raise KeyError('національність: ' + s)

# ── віросповідання ──
REL_LABEL = {'rk': 'римо-католицьке', 'pr': 'православне', 'jud': 'юдейське', 'ev': 'євангельсько-аугсбурзьке'}
def rel(s, fem=False):
    k = key(s)
    if k in EMPTY: return '', ''
    if re.match(r'^(rz|rzym)', k): return 'rk', 'римо-католичка' if fem else 'римо-католик'
    if re.match(r'^pra', k): return 'pr', 'православна' if fem else 'православний'
    if re.match(r'^moj', k): return 'jud', 'юдейка' if fem else 'юдей'
    if re.match(r'^ewang', k): return 'ev', 'лютеранка' if fem else 'лютеранин (євангельсько-аугсбурзьке)'
    raise KeyError('віросповідання: ' + s)

# ── осадник ──
def settler(s):
    k = key(s)
    if k in EMPTY: return '', ''
    if k == 'nie': return 'nie', 'ні'
    if re.search(r'wojsk|woj$|^os\.?woj', k): return 'wojsk', 'військовий осадник'
    raise KeyError('осадник: ' + s)

# ── партія ──
PARTY = {
    'nie należy': ('none', 'не належить'), 'bezpartyjny': ('none', 'безпартійний'), 'bezpartyjna': ('none', 'безпартійна'),
    'o.z.n': ('ozn', 'ОЗН'), 'sjonista': ('sjon', 'сіоніст'), 'sjonistycznej': ('sjon', 'сіоністська'),
    'ortodoks': ('ort', 'ортодокс'), 'ortodoksów': ('ort', 'ортодоксів'), 'prorządowej': ('prorz', 'проурядова'),
}
PARTY_LABEL = {'none': 'не належить / безпартійні', 'ozn': 'ОЗН', 'sjon': 'сіоністи', 'ort': 'ортодокси', 'prorz': 'проурядова'}
def party(s):
    k = key(s)
    if k in EMPTY: return '', ''
    if k in PARTY: return PARTY[k]
    raise KeyError('партія: ' + s)

# ── сімейний стан ──
def family(s, fem=False):
    k = key(s)
    if k in EMPTY: return ''
    m = re.match(r'^(żonaty|zonaty)\.?\s*(\d+)?\s*(dzieci|dziecko|dz)?', k)
    if m:
        n = m.group(2)
        if not n: return 'одружений'
        n = int(n); return 'одружений, %d %s' % (n, 'дитина' if n == 1 else 'дитини' if n < 5 else 'дітей')
    m = re.match(r'^wdowiec\s*(\d+)?', k)
    if m: return 'вдівець' + (', %s дитина' % m.group(1) if m.group(1) else '')
    return {'kawaler': 'неодружений', 'panna': 'неодружена', 'wdowa': 'вдова', 'wolny': 'неодружена' if fem else 'неодружений'}[k]

def citizen(s):
    k = key(s)
    if k in EMPTY: return ''
    return {'polskie': 'польське', 'posiada': 'має'}[k]

# ── заняття ──
OCC = {
    'rolnik': 'хлібороб', 'adm.maj': 'адміністратор маєтку', 'agronom': 'агроном', 'aplikant sądowy': 'судовий аплікант',
    'biuralista': 'канцелярський службовець', 'biural': 'канцелярський службовець', 'emeryt.starszy przod.p.p': 'пенсіонер, старший пшодовник Державної поліції',
    'handel': 'торгівля', 'handl': 'торгівля', 'handlow': 'торговець', 'handlowiec': 'торговець', 'kierow tartaku': 'керівник тартака',
    'kupiec': 'купець', 'leśniczy': 'лісничий', 'maszynista p.k.p': 'машиніст Польських державних залізниць', 'naucz': 'учитель', 'nauczyc': 'учитель',
    'nauczyciel': 'учитель', 'nauczyciel.emerytowana': 'учителька на пенсії', 'obrońca sądowy': 'судовий оборонець', 'przedsiębiorca': 'підприємець',
    'przemysł': 'промисловець', 'szewc': 'швець', 'technik p.k.p': 'технік Польських державних залізниць', 'adm.maj. bereżki': 'адміністратор маєтку Бережки',
    'administrator maj': 'адміністратор маєтку', 'bez zajęcia': 'без заняття', 'buchalter': 'бухгалтер', 'buchalter biuralista': 'бухгалтер, канцелярський службовець',
    'duchown': 'духовна особа', 'fryzjer': 'перукар', 'gajowy': 'гайовий', 'hutnik szkl': 'робітник склозаводу', 'hutnik szklan': 'робітник склозаводу', 'kowal': 'коваль',
    'krawiec': 'кравець', 'masarz': 'ковбасник', 'murarz': 'муляр', 'ogrodnik': 'садівник', 'robotnik': 'робітник', 'rządca majątku': 'управитель маєтку',
    'stolarz': 'столяр', 'urzednik': 'урядовець', 'urzędnik': 'урядовець', 'urzędn.ub.społ': 'службовець Соціального страхування',
    'urzędn.pocztow': 'поштовий службовець', 'urzędn.prywat': 'приватний службовець', 'urzędnik prywat': 'приватний службовець',
    'urzędnik komun': 'службовець самоврядування', 'urzędnik komunaln': 'службовець самоврядування', 'ziemianin': 'землевласник',
}
def occ(s):
    k = key(s)
    if k in EMPTY: return ''
    return OCC[k]

# ── посади ──
POS = {
    'wójt': 'війт', 'wójt gminy': 'війт гміни', 'podwójci': 'підвійт', 'ławnik': 'лавник', 'ławnik gm': 'лавник',
    'burmistrz': 'бургомістр', 'wiceburmistrz': 'віцебургомістр', 'viceburmistrz': 'віцебургомістр',
    'sekretarz': 'секретар', 'sekretarz gminny': 'секретар гміни', 'sekret.gm': 'секретар гміни', 'sekretarz etatowy': 'штатний секретар',
    'p.o.sekretarza gminnego': 'в. о. секретаря гміни', 'p.o.sekretarz gmin': 'в. о. секретаря гміни', 'p.o.sekretarz': 'в. о. секретаря',
    'pom.sekret': 'помічник секретаря', 'pom.sekretarza': 'помічник секретаря', 'pom.sekretarza gm': 'помічник секретаря гміни',
    'z-ca sekretarza gmin': 'заступник секретаря гміни', 'zastępca sekret': 'заступник секретаря',
    'rachmistrz': 'рахівник', 'rachmistrz gm': 'рахівник гміни', 'rachmistrz etatowy': 'штатний рахівник',
    'kancelista': 'канцелярист', 'kancelista kontr': 'канцелярист за контрактом', 'p.o.kancelista': 'в. о. канцеляриста',
    'kancel.dietariusz': 'канцелярист-поденник', 'maszynistka-kontr': 'друкарка за контрактом', 'praktyk': 'практикант', 'praktykantka': 'практикантка',
    'drogomistrz': 'дорожній майстер', 'poborca': 'збирач податків', 'woźny': 'возний', 'woźny biurowy': 'канцелярський возний',
    'woźny kontr': 'возний за контрактом', 'woźny zarządu miejskiego': 'возний міської управи', 'woźnica': 'візник', 'furman': 'візник',
    'stróż': 'сторож', 'stróż gm': 'сторож гміни', 'stróż rzeźni': 'сторож бойні', 'stróż rzeźni kontr': 'сторож бойні за контрактом',
    'stróż rzeźni miejskiej': 'сторож міської бойні', 'stróż szkolny': 'шкільний сторож', 'stróż szkolny kontr': 'шкільний сторож за контрактом',
    'lekarz weter': 'ветеринарний лікар', 'lek.wet': 'ветеринарний лікар', 'lek.wet.kontr': 'ветеринарний лікар за контрактом',
    'miejski lek.wet': 'міський ветеринарний лікар',
    'dozorca rynku i placów miejskich kontr': 'доглядач ринку й міських площ за контрактом',
    'dozorca sanitarny i poborca kontr,': 'санітарний наглядач і збирач податків за контрактом',
    'dozorca skweru miejskiego kontr': 'доглядач міського скверу за контрактом',
    'miejski rzeczozn.techn.bud': 'міський технічний експерт з будівництва',
    'rzeczoznawca techn do spraw budowl.kontrakt': 'технічний експерт з будівельних справ за контрактом',
    'p.o.kier.działu poruczonego': 'в. о. керівника дорученого відділу', 'zamiatacz ulic miejskich': 'підмітальник міських вулиць',
}
FEM_POS = {'kancelista': 'канцеляристка', 'kancel.dietariusz': 'канцеляристка-поденниця', 'stróż szkolny kontr': 'шкільна сторожиха за контрактом'}
def pos(s, fem=False):
    k = key(s)
    if k in EMPTY: return ''
    if fem and k in FEM_POS: return FEM_POS[k]
    return POS[k]

# ── службовий ступінь або платня ──
def rank(s):
    k = (s or '').strip()
    if k in EMPTY: return ''
    m = re.match(r'^([IVX]+)(?:-ta)?[\s.\-]*([a-eA-E])?\.?$', k)
    if m: return 'ступінь ' + m.group(1) + (' ' + m.group(2).lower() if m.group(2) else '')
    k2 = k.replace(',00', '').replace('.00', '')
    m = re.match(r'^(\d+(?:-\d+)?)\s*-?\s*(?:zł)?\.?$', k2)
    if m: return m.group(1).replace('-', '–') + ' зл.'
    m = re.match(r'^(?:rycz\.?|ryczałt)\s*(\d+(?:-\d+)?)\s*zł\.?$', k2, re.I)
    if m: return m.group(1).replace('-', '–') + ' зл., фіксована оплата'
    m = re.match(r'^w/g umowy\s*(\d+)\s*zł\.\s*m-cznie$', k2)
    if m: return 'за договором, ' + m.group(1) + ' зл. на місяць'
    return {'w/g umowy': 'за договором', 'ryczałt w/g nominacji': 'фіксована оплата за призначенням', 'koszt. egz.': 'з коштів стягнення',
            '100% kosztów egzekucyjnych': '100% коштів стягнення'}[k]

# ── тривалість служби ──
def dur(s):
    k = (s or '').strip()
    if k in EMPTY: return ''
    pre = ''
    m = re.match(r'^(państw|prywatn)\.\s*(.*)$', k)
    if m: pre = {'państw': 'державна служба: ', 'prywatn': 'приватна служба: '}[m.group(1)]; k = m.group(2)
    m = re.match(r'^od (.*)$', k)
    if m: return 'з ' + dates(m.group(1))
    if re.match(r'^\d+ i \d+ m', k): return re.sub(r'^(\d+) i (\d+).*$', r'\1 і \2 міс. (так у документі)', k)
    t = ' ' + k + ' '
    t = re.sub(r'(\d)\s*-\s*(?=l\b|lat|m)', r'\1 ', t)
    t = re.sub(r'([\d½¼¾][\d,.½¼¾]*)\s*(?:lata|lat|l\.|l\b|roku|rok|r\.)', r'\1 р. ', t)
    t = re.sub(r'([\d½¼¾][\d,.½¼¾]*)\s*(?:-?m-cy|-?m-ce|-?m-c|-?mies\.?|-?mcy|-?mce|m\.|m\b)', r'\1 міс. ', t)
    t = re.sub(r'(\d+)\s*dn\b', r'\1 дн.', t)
    t = re.sub(r'\bi\b', '', t)
    t = re.sub(r'(\d),(\d)', r'\1,\2', t).replace('6.5 міс', '6,5 міс')
    t = re.sub(r'\s+', ' ', t).strip().rstrip('.').strip()
    t = re.sub(r'(р|міс|дн)$', r'\1.', t)
    if re.fullmatch(r'[\d½¼¾]+', t): t = t + ' (одиниці не вказано)'
    return pre + t

# ── дати ──
MON = {'I': 'січня', 'II': 'лютого', 'III': 'березня', 'IV': 'квітня', 'V': 'травня', 'VI': 'червня', 'VII': 'липня', 'VIII': 'серпня',
       'IX': 'вересня', 'X': 'жовтня', 'XI': 'листопада', 'XII': 'грудня'}
def _d(m):
    d, mo, y = m.group(1), m.group(2), m.group(3)
    if len(y) == 2: y = '19' + y
    return '%d %s %s' % (int(d), MON[mo], y) if d else '%s %s' % (MON[mo], y)
def dates(s):
    k = (s or '').strip()
    if k in EMPTY: return ''
    k = k.replace('27 maja 1934', '27.V.1934')
    t = re.sub(r'(?<![\dA-Z])(\d{1,2})?[.\-]?\s*([IVX]{1,4})\s*[.\-\s]\s*(19\d\d|\d\d)(?=\D|$)\s*(?:r\.|r\b|roku)?\.?', lambda m: _d(m) + ' ', k)
    for a, b in (('nominacja', 'призначення'), ('wyboru', 'вибори'), ('mianowany', 'призначений'), ('wybrany', 'обраний'),
                 ('L.Org.18 z dn.', '(L. Org. 18) '), ('Nr.Org.19', '(№ Org. 19)'), ('Org.18', '(Org. 18)'), ('roku', '')):
        t = t.replace(a, b)
    t = re.sub(r'\s+', ' ', t).strip().rstrip('.').strip()
    t = re.sub(r'(\d{4}) (?=[^\s(])', r'\1; ', t)              # кілька дат поспіль
    return t

# ── освіта ──
EDU_X = {   # цілі вирази
    '-': '', 'domowe': 'домашня', 'elementarne': 'початкова', 'elementar': 'початкова', 'element': 'початкова', 'samouk': 'самоук', 'samouczek': 'самоук',
    'analfabeta': 'неписьменний', 'niepiśmienna': 'неписьменна', 'piśmienny': 'письменний', 'wyższe': 'вища', 'średnie': 'середня', 'niższe': 'нижча',
    'szkoła powszechna': 'загальна школа', 'szk.powszechna': 'загальна школа', 'szkoła powsz': 'загальна школа', 'szk.powsz': 'загальна школа',
    'szk.powszech': 'загальна школа', 'szkoał powszechna': 'загальна школа', 'szk.powszechn[…]': 'загальна школа', 'szkoła miejska': 'міська школа',
    'szkoła średnia': 'середня школа', 'szkoła rolnicza': 'сільськогосподарська школа', 'gimnazjum': 'гімназія', 'seminarium nauczyc': 'учительська семінарія',
    'seminarium nauczycielskie': 'учительська семінарія', 'semin.naucz': 'учительська семінарія', 'semin.nauczyc': 'учительська семінарія',
    'państw.semin.naucz': 'державна учительська семінарія', 'matura gimn': 'гімназійний атестат зрілості', 'matura gimnaz': 'гімназійний атестат зрілості',
    'matura gimnazialna': 'гімназійний атестат зрілості', 'matura gimnazjalna w kraśniku': 'гімназійний атестат зрілості в Краснику',
    'domowe czyta i pisze po polsku': 'домашня, читає й пише польською', 'domowe-czyta i pisze po polsku': 'домашня, читає й пише польською',
    'domowe w zakresie szkoły powszechnej': 'домашня в обсязі загальної школи', 'domowe w zakresie 2 kl.szkoły powsz': 'домашня в обсязі 2 кл. загальної школи',
    'domowe w zakr.2oddz. szk.powszech': 'домашня в обсязі 2 відд. загальної школи', 'domowe w zakresie 1 oddz. szkoły powszech': 'домашня в обсязі 1 відд. загальної школи',
    'domowe w zakr.5 kl gimnazjum': 'домашня в обсязі 5 кл. гімназії', 'domowe w zakresie 4-ch klas gimnazium': 'домашня в обсязі 4 кл. гімназії',
    'domowe w zakr.4 kl.gimnazium i egzamin kwalifik.na stan.sekrt.gm.przy urz.woj.w łucku': 'домашня в обсязі 4 кл. гімназії та кваліфікаційний іспит на посаду секретаря гміни при воєводському управлінні в Луцьку',
    'średnie i kwalifikacje na nauczyciela': 'середня та вчительська кваліфікація', 'średnie leśne': 'середня лісова', 'średnie oraz leśne': 'середня та лісова',
    'wyższe kursy pedagogiczne': 'вищі педагогічні курси', 'wyższe studia leśne': 'вищі лісові студії', 'wyższe studia wszechnicy jagiellonskiej': 'вищі студії в Ягеллонському університеті',
    'wyższa szkoła handlowa w warszawie': 'Вища торговельна школа у Варшаві', 'wyższa szkoła początkowa': 'вища початкова школа',
    'absolwent wydz.humanist.uniwers. we lwowie': 'випускник гуманітарного факультету університету у Львові',
    'akademia medycyny weter.we lwowie': 'Академія ветеринарної медицини у Львові',
    'wydz.inżyn.politechniki kijowskiej': 'інженерний факультет Київської політехніки', 'wydział inżynier.politechniki kijowskiej': 'інженерний факультет Київської політехніки',
    'wydz.prawn.uniwersytetu': 'правничий факультет університету', 'wydział weterynaryjny uniwersytet warszawski': 'ветеринарний факультет Варшавського університету',
    'instyt.weterynaryjny w nowoczerkasku w 1918r': 'Ветеринарний інститут у Новочеркаську, 1918',
    'instytut mierniczy /gory-gorkach /rosja/': 'Межовий інститут у Горах-Горках (Росія)',
    'gimnazjum w zytomierzu': 'гімназія в Житомирі', 'progimnazjum w kijowie': 'прогімназія в Києві',
    'seminarium duchowne w łucku': 'духовна семінарія в Луцьку', 'techniczna szkoła w odesie w 1906 r': 'технічна школа в Одесі, 1906',
    'państwowa szkoła średnia techniczna kolejowa w warszawie': 'Державна середня технічна залізнична школа у Варшаві',
    'sred.szk.miern.drog': 'середня землемірно-дорожня школа', 'średnia szk.techn.wydz.drog.i bud': 'середня технічна школа, дорожньо-будівельний відділ',
    'średnia szkoła rolnicza w czernichowie w 1924r': 'середня сільськогосподарська школа в Черніхові, 1924',
    'szkoła średnia i akad. rolnicza w dublanach': 'середня школа і Сільськогосподарська академія в Дублянах',
    '7 lat teologii i 3 lata filozofii w rzymie': '7 років теології і 3 роки філософії в Римі',
    'rosyjska wyż.początkowa szk. 4 kl.gimnazjalna': 'російська вища початкова школа, 4 кл. гімназії',
    'ukoń.4kl.szk.powsz.os.okocim,pow.brzesko w 1895r': 'закінчив 4 кл. загальної школи в Окоцимі, Бжеський повіт, 1895',
    'ukończył 3-ch letn.średnią szkołę koed.handl.p.m.s': 'закінчив трирічну середню торговельну школу зі спільним навчанням П.М.С.',
    'ukończył 3kl.gimn': 'закінчив 3 кл. гімназії', 'ukończył 4 klasy szkoły miejskiej': 'закінчив 4 кл. міської школи',
    'ukończył 7kl.szkołę powsz.i domowe w zakresie 5 kl': 'закінчив 7 кл. загальної школи, домашня освіта в обсязі 5 кл.',
    'wiecz.kurs dokształc. 3 oddz.szk.powsz': 'вечірні курси для дорослих, 3 відд. загальної школи',
    '2 kl.szk.miej.i egzam.externo za 4 gimn.klas': '2 кл. міської школи та екстерний іспит за 4 кл. гімназії',
    '4 kl.gimn.w sarnach w 1927r i 3-letni kurs szk.rzem.w sarnach w 1930': '4 кл. гімназії в Сарнах (1927) і трирічний курс ремісничої школи в Сарнах (1930)',
    '7 kl.szk.pow.i i kurs techniczny w kaliszu': '7 кл. загальної школи і 1 технічний курс у Каліші',
    '8 kl.gimn.externo w hajsynie': '8 кл. гімназії екстерном у Гайсині', '1 kl. szk pow w b-woli': '1 кл. загальної школи в Більській Волі',
    'szkoła pow. w bereżkach': 'загальна школа в Бережках', 'szkoła pow. w lubikowiczach': 'загальна школа в Любиковичах',
    '2kl.szk.realnej /rosja/': '2 кл. реальної школи (Росія)', '4 kl.szk.gorodskiej w uściu': '4 кл. міського училища в Усті',
    '3 kursa szk.handlowej-kielce': '3 курси торговельної школи, Кельце', '7 kl.2-go gimnaz.w warszawie': '7 кл. 2-ї гімназії у Варшаві',
    '2 kl.szk.p': '2 кл. загальної школи', '2 kl. szk. średn': '2 кл. середньої школи', '4 kl.szkoły śred': '4 кл. середньої школи',
    '4 kl.szk.real': '4 кл. реальної школи', '3 kl.szk.handl': '3 кл. торговельної школи', '3 kl.semin.naucz': '3 кл. учительської семінарії',
    '4 kl.szk.m': '4 кл. міської школи', '7kl.szk.real.ros': '7 кл. російської реальної школи', '6 kl.progimnazium': '6 кл. прогімназії',
    '4 oddz.szkoły.pow': '4 відд. загальної школи', '4 klasowa szkoła miejska': '4-класна міська школа',
    '2 klasowa szkoła powszechna': '2-класна загальна школа', '2 klas.szkoły powszech.miejsk': '2 кл. загальної міської школи',
    '3 kl.koeduk.szk.handlowa w równem': '3 кл. торговельної школи зі спільним навчанням у Рівному', '4 kl.szkoła kolejowa w zdołbunowie': '4 кл. залізничної школи в Здолбунові',
}
SCH = [  # тип школи в родовому відмінку
    (r'szk(?:oł[ayę]|\.|oł\.)?\s*(?:pow(?:sz(?:ech(?:n(?:ej|a|\.)?|\.)?|ec\.?|\.)?|\.|szechnej)?)', 'загальної школи'),
]
CITY = [(' w b-woli', ' в Більській Волі'), (' w dąbrowicy', ' в Дубровиці'), (' w równem', ' в Рівному'), (' w ludwipolu', ' в Людвиполі'), (' w woronierzu', ' у Воронежі'), (' w woronieżu', ' у Воронежі'),
        (' w pietraszewie na podolu', ' в Петрашеві на Поділлі'), (' w morawskiej ostrawie', ' в Моравській Остраві'), (' w przemyślu', ' в Перемишлі'),
        (' w rostowie', ' в Ростові'), (' w sosnowcu', ' в Сосновці'), (' w zduńskiej-woli', ' у Здунській Волі'), (' w kowlu', ' в Ковелі'),
        (' w cybulowie', ' в Цибулеві'), (' we lwowie', ' у Львові'), (' w zółkwi', ' в Жовкві'), (' w żółkwi', ' в Жовкві'), (' w bereznem', ' в Березному'), (' w sarnach', ' в Сарнах'),
        (' w warszawie', ' у Варшаві'), (' w łucku', ' в Луцьку')]
def edu(s):
    k = key(s)
    if k in EMPTY: return ''
    if k in EDU_X: return EDU_X[k]
    t = ' ' + k + ' '
    t = re.sub(r'\s+(?:w|we)\s+(19\d\d)\s*r?\.?\s*(?:r\.)?', r', \1 ', t)       # «w 1912r.» → «, 1912»
    t = re.sub(r'(\d)-ch\b', r'\1', t)
    t = re.sub(r'(\d)\s*k(?:l|las|lasy|la)?[.,\s]+', r'\1 кл. ', t)
    t = re.sub(r'(\d)\s*klasow[ay]\s+', r'\1-класна ', t)
    t = re.sub(r'(\d)\s*odd(?:z|ziały)?[.\s]+', r'\1 відд. ', t)
    for pat, ua in [(r'ros(?:yjs)?\.\s*szk(?:oły|\.)?\s*miejs(?:k)?\.?', 'російської міської школи'),
                    (r'szk(?:\.|oły)?\s*pow(?:\.|sz)?\.?\s*rosyjskiej', 'російської загальної школи'),
                    (r'szk(?:oły|\.)?\s*powszechnej rosyjskiej', 'російської загальної школи'),
                    (r'szk(?:\.|oły)?\s*pow(?:sz)?\.?\s*rosyjskiej', 'російської загальної школи'),
                    (r'szk(?:oły|ołę|oła|\.)?\s*pow(?:szechn(?:ej|a|\.)?|szech\.?|szec\.?|sz\.?|\.|\b)?', 'загальної школи'),
                    (r'szkoły\.pow\.', 'загальної школи'), (r'szk\.p\.', 'загальної школи'),
                    (r'szk(?:oły|\.|oła)?\s*(?:miej(?:sk(?:iej|\.|a)?|s\.|\.)?|m\.)', 'міської школи'),
                    (r'szk(?:\.|oły)?\s*real(?:nej|\.)', 'реальної школи'), (r'real\.ros\.', 'реальної російської школи'),
                    (r'szk(?:oły|\.)?\s*handl(?:owej|\.)', 'торговельної школи'),
                    (r'szk(?:oły|\.)?\s*śred(?:niej|n?\.)', 'середньої школи'), (r'szk(?:\.)?\s*średn\.', 'середньої школи'),
                    (r'szk(?:oły)?\s*ministerialnej', 'міністерської школи'),
                    (r'szk(?:oł\.|oły)\s*wydziałowej', 'виділової школи'), (r'szk\.ludowej', 'народної школи'),
                    (r'semin\.naucz\.', 'учительської семінарії'),
                    (r'gimn\.\s*klasycz\.', 'класичної гімназії'),
                    (r'gim(?:n(?:az(?:jum|ium|j)?)?)?\.?', 'гімназії'), (r'progimnazium', 'прогімназії'),
                    (r'szkoła powszechna', 'загальна школа'), (r'szkoła miejska', 'міська школа')]:
        t = re.sub(pat, ua, t)
    t = t.replace('гімназіїазії', 'гімназії').replace('гімназіїjum', 'гімназії').replace('гімназіїium', 'гімназії')
    t = re.sub(r'([а-яіїєґ])(we?) ', r'\1 \2 ', t)
    for a, b in CITY: t = t.replace(a, b)
    t = re.sub(r'\s+', ' ', t).replace(' ,', ',').strip().rstrip('.').strip()
    t = t.replace(' кл. загальна школа', '-класна загальна школа')
    return t

# ── майно ──
PROP_X = {
    'majątku nie posiada': 'майна не має', 'nie posiada': 'не має', 'nieposiada': 'не має', 'nie ma żadnego majątku': 'жодного майна не має',
    'nie posiada z': 'землі не має', 'os.wojsk': 'військова осада', 'osada wojsk. w dorotyczce': 'військова осада в Доротичці',
    'dom i sklep spożywczy': 'хата й продуктова крамниця', 'sklep spożywczy': 'продуктова крамниця', 'dom mieszkalny': 'житловий будинок',
    'dom mieszkaln[y]': 'житловий будинок', 'dom mieszkalny i sklep': 'житловий будинок і крамниця', '1 dom': '1 будинок',
    'dom.mieszkalny i sklep manufaktury': 'житловий будинок і крамниця мануфактури', 'dom mieszk. i masarnia': 'житловий будинок і ковбасня',
    'dom murowany w dąbrowicy': 'мурований будинок у Дубровиці', 'dom i osada w sarnach': 'будинок і осада в Сарнах',
    'część domu i ogrodu i kuźni': 'частина будинку, саду й кузні', 'właściciel domu': 'власник будинку', 'właściciel sklepu': 'власник крамниці',
    'właściciel działki kolejowej': 'власник залізничної ділянки', 'właściciel 2-ch domów i zakładu ogrodniczego': 'власник 2 будинків і садівничого господарства',
    'właściciel 3-ch domów i zakładu krawieckiego': 'власник 3 будинків і кравецької майстерні', 'posiada hale murowane': 'має муровані торгові ряди',
    'posiada dom drewniany wraz z placem': 'має дерев’яний будинок із ділянкою', 'posiada dom drewniany i 12 ha ziemi': 'має дерев’яний будинок і 12 га землі',
    'posiada 3 domy drewniane i 22 ha ziemi': 'має 3 дерев’яні будинки і 22 га землі',
    'posiada dwa domy mieszkalne:jeden w rokitnie, a drugi w sarnach': 'має два житлові будинки: один у Рокитному, другий у Сарнах',
    'dom wart. 6.000 zł': 'будинок вартістю 6 000 зл.', 'dom wart. 1000 zł.i 1½ ha ziemi': 'будинок вартістю 1 000 зл. і 1½ га землі',
    'dom wart. 2.000 zł.i 28 ha ziemi': 'будинок вартістю 2 000 зл. і 28 га землі',
    '27 ha,dom mieszk.zabud.gosp.inwen.żywy i martw': '27 га, житловий будинок, господарські будівлі, живий і мертвий реманент',
    '4½ ha ziemi zabudowania i inwentarz żywy i martwy': '4½ га землі, будівлі, живий і мертвий реманент',
    '1½ ha ziemi zabudowania i inwentarz': '1½ га землі, будівлі й реманент',
    '428 ha ziemi dom,budynki inwentarz': '428 га землі, будинок, будівлі, реманент',
}
def prop(s):
    k = key(s)
    if k in EMPTY: return ''
    if k in PROP_X: return PROP_X[k]
    t = ' ' + k + ' '
    t = re.sub(r'\.(?=[a-ząćęłńóśźż])', '. ', t)
    t = re.sub(r'^\s*posiada\s+', ' ', t)
    t = re.sub(r'gospod\. ?rolne obsz\.\s*([\d½¼¾,]+)\s*ha', r'господарство площею \1 га', t)
    t = re.sub(r'([\d½¼¾][\d,½¼¾]*)\s*-?\s*ha\.?\s*(?:ziemi|z\.?(?=[\s,]|$))?', r'\1 га землі', t)
    t = re.sub(r'([\d½¼¾][\d,½¼¾]*)\s*(?:dz\.|dzies\.)\s*(?:ziemi)?', r'\1 дес. землі', t)
    t = re.sub(r'dom\s*,?\s*mieszkalny', 'житловий будинок', t)
    t = re.sub(r'zabudowaniami gospodarczymi', 'господарськими будівлями', t)
    t = re.sub(r'zab(?:ud(?:ow(?:ania?|an)?)?)?\.?\s*(?:gos(?:p(?:od(?:arcze|ar)?)?)?|godpod)\.?', 'господарські будівлі', t)
    t = re.sub(r'\bzabud(?:owania)?\.?(?=[\s,.]|$)', 'будівлі', t)
    t = re.sub(r'\bdom\b', 'хата', t)
    t = re.sub(r'\binwentarz\b', 'реманент', t)
    t = re.sub(r'\bz\b', 'з', t)
    t = re.sub(r'\s+i\s+', lambda m: ' i ', t)
    t = re.sub(r'(?<=[аеєиіїоуюя]) i ', ' й ', t)
    t = t.replace(' i ', ' і ')
    t = t.replace('хата з господарські будівлі', 'хата з господарськими будівлями')
    t = re.sub(r'\s*(?<!\d),\s*|\s*,(?!\d)\s*', ', ', t)
    t = re.sub(r'землі\s+(хата|житловий|будівлі|господарські)', r'землі, \1', t)
    t = re.sub(r'\s+', ' ', t).strip().rstrip('.').strip()
    t = re.sub(r'^хата з господарськими будівлями [йі] (.*)$', r'\1, хата з господарськими будівлями', t)
    return t

# ── курси ──
COURSE = {
    'nie': 'ні',
    '6-cio tygod. kurs samorz. przy urz.woj. w łucku w r. 1931 i egzamin prakt.dla sekr.w r.37': 'шеститижневий курс самоврядування при воєводському управлінні в Луцьку (1931) і практичний іспит для секретарів (1937)',
    '6-cio tygod. kurs.samorz. przy urz.woj. w łucku w r. 1933': 'шеститижневий курс самоврядування при воєводському управлінні в Луцьку (1933)',
    '6-cio tygodn.kurs samorz.przy urzęd.wojew.wołyń.1935r': 'шеститижневий курс самоврядування при Волинському воєводському управлінні (1935)',
    '6-cio tygodn.kurs.samorz.przy urzęd.wojew.wołyń.1933r': 'шеститижневий курс самоврядування при Волинському воєводському управлінні (1933)',
    'ix kurs samorz.dla prac.gmin.przy woł.urz.w. w łucku 1935r. i 1 3-mies.kurs samorz.przy p.inst.komun. w warszawie w 1937 r': 'IX курс самоврядування для працівників гмін при Волинському воєводському управлінні в Луцьку (1935) і тримісячний курс самоврядування при Польському комунальному інституті у Варшаві (1937)',
    'ix kurs samorz. w łucku': 'IX курс самоврядування в Луцьку',
    'kurs samorządowy przy urz.wojew. w łucku w 1931 r': 'курс самоврядування при воєводському управлінні в Луцьку (1931)',
    'kurs samorządowy przy w.u.w.w łucku': 'курс самоврядування при Волинському воєводському управлінні в Луцьку',
    'kurs z odbyt.praktyki rzeźn.w nakle n/n w 1934': 'курс із практикою на бойні в Накло-над-Нотецем (1934)',
    'szkoła dla urzędników administracji gminnej w r.1925': 'школа для урядовців гмінної адміністрації (1925)',
    'ukończył 5-ty kurs samorząd w łucku w roku 1931': 'закінчив 5-й курс самоврядування в Луцьку (1931)',
    'ukończył 8-my kurs samorząd w łucku w roku 1934': 'закінчив 8-й курс самоврядування в Луцьку (1934)',
    'ukończył 9-ty kurs samorząd. w łucku w roku 1935': 'закінчив 9-й курс самоврядування в Луцьку (1935)',
    'v kurs samorz.dla pracow.gmin.przy woł.urz.wojew. w 1931 r': 'V курс самоврядування для працівників гмін при Волинському воєводському управлінні (1931)',
    'v kurs sam. w łucku': 'V курс самоврядування в Луцьку', 'vi kurs sam. w łucku': 'VI курс самоврядування в Луцьку',
    'vi.kurs stud.admin.kom. w warszawie w 1930r. dwutygodn.kurs admin-ekon. w kol.międz.wykł.akad.w gdyni w 1934 r': 'VI курс студій комунальної адміністрації у Варшаві (1930); двотижневий адміністративно-економічний курс у Колегії міжвузівських академічних лекцій у Гдині (1934)',
    'vii kurs stud.adm.kom.przy w.w.p.w warszawie,grupa "b" w 1931 r': 'VII курс студій комунальної адміністрації при Вільній вшехниці польській у Варшаві, група «B» (1931)',
    'vii kurs stud.adm.komun.przy w.w.p. w warszawie w 1930 roku': 'VII курс студій комунальної адміністрації при Вільній вшехниці польській у Варшаві (1930)',
    'viii kurs samorz.dla prac.gmin.przy woł.urz.woj.w łucku w 1934 r': 'VIII курс самоврядування для працівників гмін при Волинському воєводському управлінні в Луцьку (1934)',
    'viii.kurs samorządowy przy woł.urz.wojew.w 1934 roku': 'VIII курс самоврядування при Волинському воєводському управлінні (1934)',
    'xiv kurs st,adm.kom. przy w.w.p.w warszawie grupa b w 1934 r': 'XIV курс студій комунальної адміністрації при Вільній вшехниці польській у Варшаві, група B (1934)',
    'xv kurs b w 1934 r.st.adm.kom.warszawa': 'XV курс студій комунальної адміністрації, група B, Варшава (1934)',
    'xx kurs administracji komunalnej przy wolnej wszechnicy polskiej w warszawie w 1936/37r': 'XX курс комунальної адміністрації при Вільній вшехниці польській у Варшаві (1936/37)',
    'szkoła dla urzędn.adm.gm.w warszawie w 1924r.i xi kurs st.adm.kom.przy w.w.p. w warszawie grupa a w 1932 r': 'школа для урядовців гмінної адміністрації у Варшаві (1924) і XI курс студій комунальної адміністрації при Вільній вшехниці польській у Варшаві, група A (1932)',
    'ukończył xii kurs samorząd.przy wolnej wszechnicy polskiej': 'закінчив XII курс самоврядування при Вільній вшехниці польській',
    'ukończył xiii kurs samorządowy przy wolnej wszechnicy w warszawie': 'закінчив XIII курс самоврядування при Вільній вшехниці у Варшаві',
}
def course(s):
    k = key(s)
    if k in EMPTY: return ''
    return COURSE[k]

# ── місце проживання ──
RES = {
    'bereżki': 'Бережки', 'bielska wola': 'Більська Воля', 'kol.konińsk': 'колонія Конінськ', 'kołki': 'Колки', 'lubikowicze': 'Любиковичі',
    'os.trauguttówka': 'осада Траугуттівка', 'rafałówka': 'Рафалівка', 'futor terebunia': 'хутір Теребуня', 'm.dąbrowica': 'місто Дубровиця',
    'm.rokitno, ul.kościuszki 1': 'Рокитне, вул. Костюшка, 1', 'm.rokitno, ul.lwowska 15': 'Рокитне, вул. Львівська, 15',
    'm.rokitno, ul.parkowa 7': 'Рокитне, вул. Паркова, 7', 'm.rokitno, ul.poniatowskiego 14': 'Рокитне, вул. Понятовського, 14',
    'm.rokitno, ul.sobieskiego 8': 'Рокитне, вул. Собеського, 8', 'maj.kolec-konstantynówka': 'маєток Колець-Константинівка',
    'os. klesów': 'осада Клесів', 'os.antonin, gm.dąbrowica': 'осада Антонін, гміна Дубровиця', 'os.rafałówka': 'осада Рафалівка',
    'os.sarny - dorotycze': 'осада Сарни-Доротичі', 'os.sarny-dorotycze': 'осада Сарни-Доротичі', 'osada antonówka': 'осада Антонівка',
    'osada piłsudy': 'осада Пілсуди', 'st.dąbrowica': 'станція Дубровиця', 'w niweck,gmi dąbrowica': 'село Нивецьк, гміна Дубровиця',
    'w. łomsk': 'село Ломськ', 'w.b.snowidowickie': 'село Б. Сновидовицькі', 'w.dorotycze': 'село Доротичі', 'w.dołhań': 'село Долгань',
    'w.duży-zełuck': 'село Дужий Зелуцьк', 'w.połonne': 'село Полонне', 'w.rokitno': 'село Рокитне',
    'w.tomaszgród gm.klesów pow.sarny': 'село Томашгород, гміна Клесів, Сарненський повіт',
    'wieś cepcewicze-obołonie': 'село Цепцевичі-Оболоння', 'wieś horodziec-podłuże': 'село Городець-Підлужжя',
}
def residence(s):
    k = key(s)
    if k in EMPTY: return ''
    return RES[k]

def remark(s):
    k = (s or '').strip()
    if not k: return ''
    return {'wszedł do Rady 12.II 1935r.': 'увійшов до ради 12 лютого 1935', 'wszedł do Rady dnia 22.X.1936r': 'увійшов до ради 22 жовтня 1936'}[k]

def parents(s):
    k = (s or '').strip()
    if not k: return ''
    return {'Antoni i Salomea': 'Антоній і Саломея', 'Oszer i Chawa': 'Ошер і Хава', 'Teodor-Teodozja': 'Федір і Феодосія'}[k]
