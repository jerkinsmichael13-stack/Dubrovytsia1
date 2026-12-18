"""v10b: cards for the numbered buildings round the market (memory-plan legend), the magistrat, café 19, park, plac św. Jana,
the two cemeteries, the cemetery gate and the funeral-photo spot; legend 1-25 in the market card.
usage: v10b_dod.py site dod_in.js dod_out.js"""
import sys, json, re
site, src, dst = sys.argv[1:4]
s = open(src).read(); i = s.index('{'); j = s.rindex('}'); head, X, tail = s[:i], json.loads(s[i:j + 1]), s[j + 1:]
PH = json.load(open(site + '/photos-data.json'))
def photo(imgid=None, title=None):
    for p in PH:
        if (imgid and imgid in p['imageUrl']) or (title and p['title'] == title):
            m = re.search(r'imgur\.com/([A-Za-z0-9]+)\.', p['imageUrl'])
            pid = m.group(1) if m else None
            if not pid:
                h = 0
                for ch in p['imageUrl']: h = (h * 31 + ord(ch)) & 0xffffffff
                s2, n, dg = '', h, '0123456789abcdefghijklmnopqrstuvwxyz'
                while True:
                    s2 = dg[n % 36] + s2; n //= 36
                    if not n: break
                pid = 'p' + s2
            im = re.sub(r'\.(jpe?g|png|gif|webp)$', r'm.\1', p['imageUrl'], flags=re.I) if 'i.imgur.com/' in p['imageUrl'] else p['imageUrl']
            return dict(t=p['title'], d=str(p.get('date') or ''), id=pid, im=im)
    raise SystemExit('photo not found: %s %s' % (imgid, title))
MEM = 'План-спогад ринку зі с. 38 польськомовної книги спогадів (надав власник сайту; назву книги уточнюємо). Номер на будинку — за позначками власника на аерофотознімку.'
VOT = 'vyborchi-1938.html?village=' + 'Дубровиця'
def num_card(num, pl, uk, b, extra=(), photos=()):
    facts = [dict(t='На плані-спогаді ринку № %s — «%s» (%s).' % (num, pl, uk))] + [dict(t=e) if isinstance(e, str) else e for e in extra] + [dict(t=MEM)]
    return dict(t='%s · %s' % (num, uk[0].upper() + uk[1:]), b=b, num=num, facts=facts, photos=list(photos), press=[], links=[])
LM = X['lm']
LM['b8a'] = num_card('8A', 'Dom Zandwajsa — a. Spółdzielnia „Horyń”', 'дім Зандвайса — кооператив «Горинь»', 'path501',
                     [dict(t='У списку виборців 1938 року Вольф Зандвайс — власник готелю, адреса Rynek 27.', s='Список виборців 1938', u=VOT + '&q=Zandwajs')])
LM['b8b'] = num_card('8B', 'Dom Zandwajsa — b. Hotel', 'дім Зандвайса — готель', 'path505',
                     [dict(t='У списку виборців 1938 року Вольф Зандвайс — власник готелю, адреса Rynek 27.', s='Список виборців 1938', u=VOT + '&q=Zandwajs')])
LM['b10'] = num_card('10', 'Gabinet stomatologiczny pani Borenboim', 'стоматологічний кабінет пані Боренбойм', 'path502',
                     [dict(t='У списку виборців 1938 року Сура-Лая Баренбойм — дантистка, адреса Rynek 25 (мешкає там з 1929 року).', s='Список виборців 1938', u=VOT + '&q=Barenbojm')])
LM['b11'] = num_card('11', 'Obiady domowe pani Kemplicz', 'домашні обіди пані Кемпліч', 'path500')
LM['b12'] = num_card('12', 'Dom „z przejazdem”', 'дім «з проїздом»', 'path56')
LM['b14'] = num_card('14', 'Dom Gerszona', 'дім Гершона', 'path64')
TSV = 'tools/mizhvoiennia/adresy-ustanov.tsv'
LM['magistrat'] = num_card('13', 'Magistrat', 'магістрат', 'path22', [
    dict(t='Телефонні довідники 1931/32, 1932/33 і 1934 років: «Magistrat Miasta, Rynek 28», телефон 12. За тією самою адресою в 1931–1933 роках записано постерунок державної поліції.', s='Spis abonentów 1931/32', u='https://mbc.cyfrowemazowsze.pl/dlibra/publication/edition/13367/content'),
    dict(t='Телефонні довідники 1936–1939 років: «Zarząd miejski, Rynek 22», телефон 2. Чи це той самий будинок під іншим номером, чи управа переїхала, з довідників не видно.', s='Spis abonentów 1937', u='https://bc.umcs.pl/dlibra/publication/2835/edition/2618/content'),
    dict(t='Тижневик «Wołyń» 26 травня 1935 року пише про жалобне зібрання на площі перед магістратом.', s='стаття в архіві преси', u='presa.html?id=1935-05-26-wolyn-pilsudski-zhaloby'),
    dict(t='Таблиця адрес установ: ' + TSV + '.')],
    photos=[photo('ol9vPuF'), photo(title='Григорій Чекаленко, секретар магістрату Дубровиці')])
LM['magistrat']['t'] = '13 · Магістрат'
LM['kaviarnia'] = num_card('19', 'Kawiarnia „okrąglak” Gerszona', 'кав\'ярня «округляк» Гершона', 'path57',
                           ['На плані-спогаді кав\'ярня стоїть у парку, позначена колом. На плані — восьмикутний павільйон на місці фігури з плану власника; розмір орієнтовний.'],
                           photos=[photo('ol9vPuF')])
LM['kaviarnia']['t'] = '19 · Кав\'ярня «Округляк»'
LM['park'] = dict(t='Парк', b=None, facts=[dict(t='Парк у східній частині ринкового кварталу, між торговою площею і Воробинською. На плані-спогаді ринку тут написано «PARK» і стоїть кав\'ярня 19. Межа парку — ділянка з плану власника сайту.')],
                  photos=[], press=[], links=[])
LM['plac'] = dict(t='Площа св. Яна', b=None, facts=[dict(t='Plac św. Jana — площа перед брамою костелу, з боку вулиці. На плані власника тут вільне місце між садибами й територією костелу.')],
                  photos=[photo('t48hyzG'), photo('DBD4YZW'), photo('3aWJiOy')], press=[], links=[])
NOTE = 'Межу між православною й католицькою частинами на знімку 1944 року не видно; на плані її проведено приблизно — прямою посередині між каплицями.'
LM['cem_orth'] = dict(t='Православне кладовище', b=None, facts=[dict(t='Північна частина міського кладовища, з православною каплицею. Межі кладовища — за позначками власника сайту.'), dict(t=NOTE)],
                      photos=[photo('LVWPxA0')], press=[], links=[])
LM['cem_cath'] = dict(t='Католицьке кладовище', b=None, facts=[dict(t='Південна частина міського кладовища, з католицькою каплицею.'), dict(t=NOTE)],
                      photos=[photo('wPPnPnm'), photo('LVWPxA0')], press=[], links=[])
LM['cem_gate'] = dict(t='Брама православного кладовища', b=None, facts=[dict(t='Місце брами позначив власник сайту — на західному боці, з Воробинської, ближче до північного краю.')], photos=[], press=[], links=[])
LM['cem_photo'] = dict(t='Місце зйомки фото похорону', b=None, facts=[dict(t='Звідси, за позначкою власника сайту, знято фото «Міське кладовище. Невідомий похорон».')], photos=[photo('LVWPxA0')], press=[], links=[])
# legend 1-25 for the market card: [number, Polish, Ukrainian, card key on the map or '']
LEG = [('1', 'Bank', 'банк'), ('2', 'Restauracja Wadasa', 'ресторан Вадаса'), ('3', 'Herbaciarnia Rajkowskiego', 'чайна Райковського'),
       ('4', 'Sklep „żelazny” Jungsztejn', 'залізна крамниця Юнгштейн'), ('5', 'Bar', 'бар'), ('6', 'Wytwórnia wód gazowanych', 'виробництво газованої води'),
       ('7', 'Piekarnia Feldmana', 'пекарня Фельдмана'), ('8', 'Dom Zandwajsa: a. Spółdzielnia „Horyń”, b. Hotel', 'дім Зандвайса: а — кооператив «Горинь», б — готель'),
       ('9', 'Fryzjer (Polak) oraz sklep Banacha', 'перукар (поляк) і крамниця Банаха'), ('10', 'Gabinet stomatologiczny pani Borenboim', 'стоматологічний кабінет пані Боренбойм'),
       ('11', 'Obiady domowe pani Kemplicz', 'домашні обіди пані Кемпліч'), ('12', 'Dom „z przejazdem”', 'дім «з проїздом»'), ('13', 'Magistrat', 'магістрат'),
       ('14', 'Dom Gerszona', 'дім Гершона'), ('15', 'Hotel Radwańskiego', 'готель Радванського'), ('16', 'Dom Żelazowskiego', 'дім Желязовського'),
       ('17', 'Dom Kreńko', 'дім Кренька'), ('18', 'Dom i piekarnia Banacha', 'дім і пекарня Банаха'), ('19', 'Kawiarnia „okrąglak” Gerszona', 'кав\'ярня «округляк» Гершона'),
       ('20', 'Drogeria Rottenberga', 'аптекарська крамниця Роттенберга'), ('21', 'Ładowarnia akumulatorów Rottenberga', 'зарядна акумуляторів Роттенберга'),
       ('22', 'Sklep Jana Łosika i Janiny Radwańskiej', 'крамниця Яна Лосика і Яніни Радванської'), ('23', 'Sklep Iwana Hawrylczuka', 'крамниця Івана Гаврильчука'),
       ('24', 'Fryzjer', 'перукар'), ('25', 'Apteka Kaca', 'аптека Каца')]
ON = {'8': 'b8a', '10': 'b10', '11': 'b11', '12': 'b12', '13': 'magistrat', '14': 'b14', '19': 'kaviarnia'}
LM['rynok']['legend'] = [[n, pl, uk, ON.get(n, '')] for n, pl, uk in LEG]
LM['rynok']['legend_note'] = MEM.split('.')[0] + '. На мапі показано лише ті номери, які власник позначив на аерофотознімку; № 9 стоїть між 8A і 10, але окремого будинку там на плані немає.'
open(dst, 'w').write(head + json.dumps(X, ensure_ascii=False, separators=(',', ':')) + tail)
print('cards', [k for k in LM])
