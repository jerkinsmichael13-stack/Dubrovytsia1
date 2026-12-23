"""Який скан показує який аркуш (сторінки akt-*.html).

Прив'язку перевірено за самими сканами: номери сторінок і аркушів угорі знімків, початкові рядки тексту,
пояснення в «Про документ». Для знімків із сайтів архівів — за номерами файлів, що йдуть разом зі сторінками.
Де певності немає, стоїть None: клік по аркушу тоді нічого не перемикає.

M[id] = (для кожного екрана оригіналу — номер скана від 0 або None, підписи сканів)
Документи, яких тут немає: один екран — один скан, підпис бере номер екрана.
"""
import re

N = None


def rozv(a, n, pre='с. '):
    """n розворотів, що починаються зі сторінки a."""
    return ['%s%d–%d' % (pre, a + 2 * i, a + 2 * i + 1) for i in range(n)]


M = {
    '1005-turivska-hramota': ([0, 1], ['арк. 73', 'арк. 73 зв.', 'арк. 73 зв., рядки з назвою Дубровиці']),
    '1184-knyaz-hlib-u-litopysi': ([0, 3, 2], ['Іпатіївський список, арк. 221', 'арк. 221, рядки про князя Гліба', 'арк. 239, про смерть Гліба', 'Хлєбниковський список, арк. 270 зв.', 'арк. 270 зв., останні рядки']),
    '1184-bytva-z-polovtsiamy-u-maliunkakh': ([2, 4, 5], ['Радзивілівський літопис, арк. 231 зв., малюнок', 'Лаврентіївський літопис, арк. 133 зв., рядки про похід', 'Лаврентіївський літопис, арк. 133 зв.', 'Радзивілівський літопис, арк. 231', 'Радзивілівський літопис, арк. 231 зв.', 'Радзивілівський літопис, арк. 232']),
    '1223-oleksandr-dubrovytskyi-na-kaltsi': ([0, 0], ['арк. 98 зв., кінець, і арк. 99, початок', 'арк. 98 зв., рядки з ім’ям Олександра', 'арк. 98 зв.–99']),
    '1458-dvir-kniazia-yuriia': ([0, 1], ['с. 50', 'с. 61']),
    '1459-hramota-yuriia-semenovycha': ([0], ['с. 92, текст грамоти', 'примітка видавців']),
    '1473-mezha-pinska-i-dubrovytska': ([0, 1], ['с. 50–51', 'с. 52–53']),
    '1498-moldavski-posly': ([0, 0], ['с. 280–281']),
    '1507-vyrok-yurii-z-oleksandrom': ([0, 0, 1, 1], rozv(642, 2)),
    '1508-kamiane-i-borove': ([0, 0], ['с. 392–393']),
    '1511-stepanskyi-boiaryn-kostiushko': ([0, 1, 1], ['с. 105', 'с. 106–107']),
    '1512-boiary-kniazia-dubrovytskoho': ([0, 1], ['с. 40–41', 'с. 42–43', 'с. 42, рядки про бояр']),
    '1518-vtikachi-ohryzkovychi': ([0, 1, 1], ['с. 360–361', 'с. 362–363']),
    '1524-obmin-selamy-z-gashtoldom': ([0, 0, N], ['с. 322–323']),
    '1526-vkradeni-tabunni-koni': ([0, 0], ['с. 431–432']),
    '1527-bytva-pid-olshanytseiu': ([3, 2], ['титульна сторінка', 'с. 5, перелік князів', 'с. 5', 'с. 4']),
    '1529-vyrok-pro-mezhu': ([0, 0, 1, 1], rozv(674, 2)),
    '1533-mishchany-z-komiahamy': ([0, 1, 1], rozv(274, 2)),
    '1535-oborona-kyivskoho-zamku': ([0, 0], ['с. 994–995']),
    '1537-zapovit-kniazia-yuriia': ([i // 2 for i in range(15)], rozv(490, 8)),
    '1537-lysty-pasynkam-mariyi': ([N, 0, 0, 1, 1], rozv(394, 2)),
    '1537-zaruka-3000-kip': ([0, 0, 1], rozv(48, 2)),
    '1537-pidtverdzhennia-zapovitu': ([0, 1, 1, 2, 2, 3], rozv(66, 4)),
    '1537-skarhy-mariyi-i-podil': ([0, 0, 1, 1, 2, 2, 3], rozv(72, 4)),
    '1537-vidpovid-panam-radi': ([0, 1, 1, 2, 2, 3], rozv(610, 4)),
    '1538-vyrok-mariia-dubrovytska': ([(i + 1) // 2 for i in range(20)], rozv(292, 11)),
    '1539-zbir-volynskoi-zemli': ([1, 1, N, 0], ['с. 154', 'с. 156–157']),
    '1540-lyst-volodymyra-dubrovytskoho': ([0, 2], ['скан 3, текст листа', 'скан 4, адреса зблизька', 'скан 4, зворот з адресою']),
    '1542-kyivske-voievodstvo': ([0, 1, 2, 3], ['«Акты», с. 116', '«Акты», с. 117', '«Архив», с. 37', '«Архив», с. 38', '«Архив», с. 462', '«Архив», с. 463']),
    '1550-dim-dubrovytskoho-u-vilni': ([0, 1, N], ['с. 34–35', 'с. 40–41']),
    '1556-zapovit-kniazia-semena': ([N, N, N, N], ['скан 16, кінець кириличного примірника й печатки']),
    '1565-kozynskyi-tomakhiv': ([0, 0], ['арк. 24 зв.–25', 'арк. 25 зв.–26']),
    '1568-kyrdeieva-zabrala-vozy': ([0, 0], ['арк. 286 зв.–287']),
    '1569-borh-kniazia-kurtsevycha': ([0, 1, 1, 2, 2], ['арк. 74 зв.–75', 'арк. 75 зв.–76', 'арк. 76 зв.–77']),
    '1578-kurbskyi-bere-dubrovytsiu-v-zastavu': ([0, 0, 1, 1, 2, 2, 3, 4, 5, 6, 7], ['арк. 138 зв.–139', 'арк. 139 зв.–140', 'арк. 140 зв.–141'] + ['видання, с. %d' % p for p in range(111, 116)]),
    '1578-kurbskyi-vidmovliaietsia-vid-dubrovytsi': ([1, 2], ['арк. 147 зв.–148', 'видання, с. 123', 'видання, с. 124']),
    '1578-reiestr-maina-mariyi-holshanskoi': ([8 + i for i in range(18)], ['арк. %d зв.–%d' % (230 + i, 231 + i) for i in range(8)] + ['видання, с. %d' % p for p in range(146, 164)]),
    '1578-mariia-zvilniaie-kurbskoho': ([0, 1, 2, 3, 4, 5], ['арк. 29 зв.–30', 'арк. 30 зв.–31'] + ['видання, с. %d' % p for p in range(163, 167)]),
    '1582-stryikovskyi-pro-dubrovytskykh': ([0, 2, 4], ['с. 756', 'с. 756, рядки про 1530 рік', 'с. 760', 'с. 760, рядки про 1544 рік', 'с. 762', 'с. 762, рядки про 1549 рік']),
    '1585-firlei-proty-kozynskykh': ([2, 0, 0, 1, 1], ['арк. 1118 зв.–1119', 'арк. 1119 зв.–1120', 'внутрішній опис книги']),
    '1606-dozhyvottia-kyrdei-myl-skoi': ([0, 1, 2, 3], ['с. 1', 'с. 2', 'с. 3', 'с. 4, зворот']),
    '1644-pobyti-bobry-na-horyni': ([0, 1, 2, 3], ['скарга, арк. 1', 'скарга, арк. 1 зв.', 'свідчення возного, арк. 1', 'свідчення возного, арк. 1 зв.']),
    '1669-koialovych-pro-dubrovytskykh': ([0, 1, 2], ['с. 297', 'с. 391', 'с. 422', 'титульна сторінка']),
    '1676-shliakh-morshevskoho': ([0, 0, 1, 1], ['с. 829–830', 'с. 831–832']),
    '1695-dovichne-pravo-dolski-vyshnevetski': ([0, 1, 2, 3, 5], ['скан %d' % p for p in range(160, 166)]),
    '1698-dolska-sukhodoly': ([N, 0, 0, N, 1, 2, 2], ['арк. 48 зв.–49', 'арк. 50 зв.–51', 'арк. 51 зв.–52']),
    '1701-lyst-z-pechatkoiu': ([0, 2], ['с. 56, текст листа', 'с. 57, конверт із печаткою', 'с. 58, адреса на конверті']),
    '1702-shyfrovanyi-lyst': ([0, 1, 1], ['с. 40', 'с. 41–42']),
    '1702-lyst-z-pinska': ([0, 1, 1], ['с. 149', 'с. 150–151']),
    '1704-dolska-potochnyi': ([0, 1, N, N, N, 2, N, 3], ['скан 82', 'скан 83', 'скан 95', 'скан 97']),
    '1707-stolin-posah': ([N, N, 0, 0, N, N, 1, 1, 2, 2, N], ['арк. 22 зв.–23', 'арк. 881 зв.–882', 'арк. 882 зв.–883']),
    '1707-zapovit-anny-dolskoi': ([0, 1, 4, 4, 5, 6, 7], ['с. 5', 'с. 6–7', 'с. 8–9', 'с. 10–11', 'с. 12–13', 'с. 14–15', 'с. 16–17', 'с. 18, підпис і печатка']),
    '1710-borhy-anny-dolskoi': ([0, N, N, 2], ['скан 36, список боргів', 'бланк із підписом і чорною печаткою', 'скан 26, розписка 1704 року']),
    '1710-lysty-z-hlukhova': ([0, 1, 2, 3, 4, 5, 6, 7], ['с. 96', 'с. 98', 'с. 99', 'с. 101', 'с. 103', 'с. 104–105', 'с. 107', 'с. 108']),
    '1713-stolin-u-zastavi': ([0, 0, 1, 2], ['арк. 845 зв.–846', 'арк. 847 зв.–848', 'арк. 848 зв.–849']),
    '1731-shchodennyk-vyshnevetskoho': ([N] * 12 + [1, 2, 3, 4, 5, 6], ['скан %d' % p for p in (373, 375, 379, 380, 384, 385, 388)]),
    '1737-radzyvil-cherez-dubrovytsiu': ([0, 1, 1, 2, 3], ['с. 119', 'с. 120–121', 'с. 122', 'с. 123']),
    '1738-kolo-dubrovytsi': ([0, 1, 1], ['с. 97', 'с. 98–99']),
    '1773-pershyi-pryizd-platera': ([0], ['останній аркуш']),
    '1780-istoriia-odnoho-dvoryka': ([0, 1, 2, 3, 4, 5, 7, 8, 9, 10, 11], ['од. зб. %s' % x for x in ('10570', '10560', '10559', '10562', '10561', '10567', '10569', '10568', '10564', '10565', '10563', '10566')] + ['конверт']),
    '1862-heometrychnyi-inventar': ([0, 1, 2, 3, 4, 5], ['обкладинка', '№ 1, початок', '№ 1, кінець', '№ 5', '№ 6', '№ 7']),
}

plain = lambda s: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s or ''))


def odynytsia(d):
    """Що означають цифри на полях: сторінка, аркуш, скан, знімок… Про це сказано в самому документі."""
    L = plain(d.get('label'))
    m = re.search(r'(?:Цифр|Номери|На пол)[^.]*', L)
    s = m.group(0) if m else ''
    ns = [str(x.get('n') or '') for x in d['screens']]
    if re.search(r'скан', s) and 'ск.' not in s: return 'скан '
    if 'знімк' in s: return 'знімок '
    if 'одиниць зберігання' in s: return 'од. зб. '
    if 'рік запису' in s: return 'рік'
    if any(re.search(r'\d ?зв', x) for x in ns) or 'аркуш' in s or d['id'] in ('1591-doruchennia-zofii-holshanskoi', '1866-instrumenty-vorobynskoi-muzyky', '1775-liustratsiia-dymiv'): return 'арк. '
    return 'с. '


def pidpys(d, k):
    """Підпис екрана оригіналу: «с. 40», «арк. 24 зв.», «скан 135»; '' — без підпису."""
    n = d['screens'][k].get('n')
    n = '' if n is None else str(n).strip()
    if n in ('', '#'): return ''
    n = re.sub(r'(\d) ?зв\b', r'\1 зв', n)
    if not re.match(r'(\d+([–-]\d+)?( зв\.?)?|[CXVILM]+)$', n): return n.replace('ск. ', 'скан ')
    u = odynytsia(d)
    if d['id'] == '1578-kurbskyi-bere-dubrovytsiu-v-zastavu' and k > 5 or d['id'] == '1578-mariia-zvilniaie-kurbskoho' and k > 1: return 'видання, с. ' + n
    if u == 'рік': return n + ' рік'
    if u == 'скан ' and re.search(r'[–-]', n): return 'скани ' + n
    return u + n


def skany(d):
    """(екран → скан, підписи сканів)"""
    sc = d.get('scans') or []
    if not sc: return [None] * len(d['screens']), []
    if d['id'] in M:
        m, cap = M[d['id']]
    else:
        assert len(sc) == len(d['screens']), 'додайте прив’язку сканів для ' + d['id']
        m, cap = list(range(len(sc))), [pidpys(d, k) or 'скан %d' % (k + 1) for k in range(len(sc))]
    assert len(m) == len(d['screens']) and len(cap) == len(sc) and all(x is None or x < len(sc) for x in m), d['id']
    return m, cap


if __name__ == '__main__':
    import json
    D = json.load(open('vlasnyky-akty.json', encoding='utf-8')); D.sort(key=lambda d: d['sort'])
    a = b = 0
    for d in D:
        m, c = skany(d); a += sum(x is not None for x in m); b += len(m)
        print(d['id'][:34], [pidpys(d, k) for k in range(len(m))][:7], m[:12], c[:4])
    print('екранів зі сканом', a, 'з', b)
