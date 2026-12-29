#!/usr/bin/env python3
"""Сторінка «Лікарі, аптеки й телефони Дубровиці, 1923–1939» (medyky-1939.html).
Дані — друковані довідники; вирізки зі сканів у medyky-img/. Меню й підвал — з vyborchi-1938.html.
Запуск: python3 tools/medyky/build.py"""
import html, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'medyky-1939.html'); H = open(os.path.join(ROOT, 'vyborchi-1938.html'), encoding='utf-8').read()
from PIL import Image
e = lambda s: html.escape(s, quote=True)
B = 'https://zrodlacyfrowe.pl/edycje-drukowane/?zbior=%s&amp;ksiega=%s&amp;skan=%d'
def bib(k, s): return B % ('biblioteki', 'biblioteki-' + k, s)
def pol(k, s): return B % ('polona-alto', 'polona-alto-' + k, s)
SP = 'ptg-spis-lekarzy-1939'; U26 = 'sbc-urzedowy-spis-lekarzy-i-aptek-rp-1926'; R36 = 'wbc-rocznik-lekarski-rp-1936'; R38 = 'wbc-rocznik-lekarski-rp-1938'
TEL = 'umcs-spis-abonentow-telefonicznych-polska-1932'; W23 = '43f46604-9a48-4e39-8ad7-715257db38c3'; W31 = 'b2c19fe4-a13a-422d-b7f4-ee2ed7315a3e'
K28 = 'e140958f-2048-4f06-a43b-4bc7b81b747b'; K29 = '3334ef71-2cfb-4778-a841-d82556e86934'; K34 = '82eafa5e-5525-4878-9233-99088304d6ee'
S = {'24': 'Урядовий список лікарів і аптек, 1924/25', '26': 'Урядовий список лікарів і аптек, 1926/27', '29': 'Урядовий список лікарів і аптек, 1929',
     '31': 'Урядовий список медиків і аптек, 1931', '39': 'Урядовий список медиків і аптек, 1939', '36': 'Лікарський річник, 1936', '38': 'Лікарський річник, 1938',
     'T': 'Список телефонних абонентів, 1932/33', 'w23': 'Список ветеринарів, 1923', 'w31': 'Список ветеринарів, 1931',
     'k28': 'Фармацевтичний календар, 1928', 'k29': 'Фармацевтичний календар, 1929', 'k34': 'Фармацевтичний календар, 1934'}
# вирізка, джерело, сторінка, посилання, оригінал, переклад
R = [
 ('likari', [
  ('1924-malynovskyi', '24', 'с. 270', bib(SP, 140), 'Malinowski Michał, ur. 1893, dypl. 1917, wewn., Dąbrowica p. Sarny.', 'Міхал Малиновський, народжений 1893 року, диплом 1917 року, внутрішні хвороби, Дубровиця, повіт Сарни.'),
  ('1924-rozenshtein', '24', 'с. 306', bib(SP, 158), 'Rozensztein Małka Freida, ur. 1890, dypl. 1916, zakaźne wewn., Dąbrowica p. Sarny.', 'Малка Фрейда Розенштейн, народжена 1890 року, диплом 1916 року, заразні й внутрішні хвороби, Дубровиця, повіт Сарни.'),
  ('1926-vydra', '26', 'с. 210', bib(U26, 211), 'Wydra Józef, ur. 1891, dypl. 1918, kobiece, Dąbrowica, ul. 3 Maja 24, p. Sarny.', 'Юзеф Видра, народжений 1891 року, диплом 1918 року, жіночі хвороби, Дубровиця, вул. 3 Травня, 24, повіт Сарни.'),
  ('1926-malynovskyi', '26', 'с. 121', bib(U26, 122), 'Malinowski Michał, ur. 1893, dypl. 1917, wewn., Dąbrowica, p. Sarny.', 'Міхал Малиновський, народжений 1893 року, диплом 1917 року, внутрішні хвороби, Дубровиця, повіт Сарни.'),
  ('1928-likarnia', 'k28', 'с. 95', pol(K28, 227), 'Województwo Poleskie. […] Dąbrowica, (og.), 30.', 'Поліське воєводство. […] Дубровиця, лікарня загальна, 30 ліжок.'),
  ('1929-vydra', '29', 'с. 258', bib(SP, 356), 'Wydra Józef, 1891—1918, kob., Dąbrowica, ul. 3 Maja 24, pow. Sarny', 'Юзеф Видра, 1891—1918, жіночі хвороби, Дубровиця, вул. 3 Травня, 24, повіт Сарни.'),
  ('1931-barenboin', '31', 'с. LXIII, лікарі-дантисти', bib(SP, 558), 'Powiat Sarneński. Barenbojn Sura-Leja, Dąbrowica. Cwajman Szymon, Sarny. Serbin-Panicz-Berezowicz Helena, Sarny.', 'Сарненський повіт. Сура-Лея Баренбойн, Дубровиця. Шимон Цвайман, Сарни. Гелена Сербін-Паніч-Березович, Сарни.'),
  ('1936-dubrovytsia', '36', 'с. 169', bib(R36, 119), 'DĄBROWICA pow. Sarny.\nSzpital Sejmikowy, ul. Unji Lubelskiej, tel. 15. Zał. 1915 r., łóż. 25 (Oddz. chir., wewn., położ., zak.) Dyr.: dr. Malinowski Michał, ord.: dr. Chatian Leonid.\nUbezpieczalnia Społeczna w Równem, Lekarz domowy w Dąbrowicy: Przychodnia Rejonowa, Lek.: dr. Malinowski Michał.\nLekarze: Bryzman Samuel (1892, 1923). Chatian Leonid (1904, 1931) og. Malinowski Michał (1893, 1917) wewn., ul. Szpitalna (lek. rejon.).\nLekarze dentyści: Barenbojn Sura-Leja, Rynek.\nFarmaceuci dypl.: Felman Dawid (dypl. 1931) zarz. apt.\nApteka sukc. Kaca Załmana, zarz. Felman Dawid, Rynek 19.',
   'ДУБРОВИЦЯ, повіт Сарни.\nСеймикова лікарня, вул. Люблінської унії, тел. 15. Заснована 1915 року, 25 ліжок (відділи хірургічний, внутрішній, пологовий, заразний). Директор — д-р Міхал Малиновський, ординатор — д-р Леонід Хатіан.\nСтрахова каса в Рівному, домашній лікар у Дубровиці: районна амбулаторія, лікар — д-р Міхал Малиновський.\nЛікарі: Самуель Бризман (1892, 1923). Леонід Хатіан (1904, 1931), загальна практика. Міхал Малиновський (1893, 1917), внутрішні хвороби, вул. Шпитальна (районний лікар).\nЛікарі-дантисти: Сура-Лея Баренбойн, Ринок.\nДипломовані фармацевти: Давид Фельман (диплом 1931), завідує аптекою.\nАптека спадкоємців Залмана Каца, завідує Давид Фельман, Ринок, 19.'),
  ('1938-dubrovytsia', '38', 'с. 92', bib(R38, 59), 'DĄBROWICA pow. Sarny.\nSzpital Sejmikowy, ul. Unii Lubelskiej, tel. 15. Zał. 1915 r., łóż. 25.\nLekarze: Malinowski Michał (1893, 1917) wewn., ul. Szpitalna. Romanowicz Aron (1902, 1930) og. Stecki Leonard (1907, 1934) og.',
   'ДУБРОВИЦЯ, повіт Сарни.\nСеймикова лікарня, вул. Люблінської унії, тел. 15. Заснована 1915 року, 25 ліжок.\nЛікарі: Міхал Малиновський (1893, 1917), внутрішні хвороби, вул. Шпитальна. Арон Романович (1902, 1930), загальна практика. Леонард Стецький (1907, 1934), загальна практика.'),
  ('1939-malynovskyi', '39', 'с. 140, лікарі', bib(SP, 737), 'Malinowski Michał, 1893, 1917, wewn., Dąbrowica, pow. Sarny.', 'Міхал Малиновський, 1893, 1917, внутрішні хвороби, Дубровиця, повіт Сарни.'),
  ('1939-romanovych', '39', 'с. 190, лікарі', bib(SP, 762), 'Romanowicz Aron, 1902, 1930, og., Dąbrowica, pow. Sarny.', 'Арон Романович, 1902, 1930, загальна практика, Дубровиця, повіт Сарни.'),
  ('1939-stetskyi', '39', 'с. 216, лікарі', bib(SP, 775), 'Stecki Leonard, 1907, 1934, og., Dąbrowica, pow. Sarny.', 'Леонард Стецький, 1907, 1934, загальна практика, Дубровиця, повіт Сарни.'),
 ]),
 ('apteky', [
  ('1924-apteky', '24', 'с. 90', bib(SP, 48), 'Pow. SARNEŃSKI, Woj. Poleskie. Powierzchnia 6.030. Ogólna liczba ludności 145.739. Na 1 aptekę publ. 29.148. Liczba aptek 5, normalnych 1, wiejskich 4.\nSarny, publ. wiejska, Aleksandrowa Katarzyna, dzierżawi Barzam Józef.\nBereźnica, publ. wiejska, Ss. Gościewicza Kazimierza.\nDombrowica, publ. normalna, Matusow Mendel.\nRokitno, publ. wiejska, Solcman Noech.\nWłodzimierzec, publ. wiejska, Rogalski Karol.',
   'САРНЕНСЬКИЙ повіт, Поліське воєводство. Площа 6030. Усього населення 145 739. На одну публічну аптеку 29 148 осіб. Аптек 5: звичайних 1, сільських 4.\nСарни, публічна сільська, Катерина Александрова, орендує Юзеф Барзам.\nБережниця, публічна сільська, спадкоємці Казимира Госьцевича.\nДубровиця, публічна звичайна, Мендель Матусов.\nРокитне, публічна сільська, Ноех Сольцман.\nВолодимирець, публічна сільська, Кароль Рогальський.'),
  ('1926-apteky', '26', 'с. 243', bib(U26, 246), 'Bereźnica, pow. sarneński (w) — Strużykiewicz Józefa.\nDąbrowica, pow. sarneński (w) — Rubinsztejn Wulf.', 'Бережниця, Сарненський повіт, сільська — Юзефа Стружикевич.\nДубровиця, Сарненський повіт, сільська — Вульф Рубінштейн.'),
  ('1926-sklady', '26', 'с. 265', bib(U26, 270), 'p. Sarny, Dombrowica, L. Rottenberg.\np. Sarny, Dombrowica, N. Sandler.\np. Sarny, Bereżnica, J. Sztern.\np. Sarny, Dombrowica, H. Golduber.', 'Повіт Сарни, Дубровиця, Л. Роттенберг.\nПовіт Сарни, Дубровиця, Н. Сандлер.\nПовіт Сарни, Бережниця, Й. Штерн.\nПовіт Сарни, Дубровиця, Г. Гольдубер.'),
  ('1929-kalendar', 'k29', 'с. 155', pol(K29, 265), 'Sienkiewicz Bolesław, Dor. 1910, Dąbrowica zarz. a. Kaca.', 'Болеслав Сенкевич, диплом у Дерпті 1910 року, Дубровиця, завідує аптекою Каца.'),
  ('1929-apteky', '29', 'с. 299', bib(SP, 377), 'Bereżnica, pow. sarneński [w] — Strużykiewicz Józefa.\nDąbrowica, pow. sarneński (n) — Kac Z.', 'Бережниця, Сарненський повіт, сільська — Юзефа Стружикевич.\nДубровиця, Сарненський повіт, звичайна — З. Кац.'),
  ('1931-apteky', '31', 'с. 34, аптеки', bib(SP, 624), 'Bereźnica p. Sarneński, (w), Strużykiewicz J., zarz. Poliszuk Goroszyte Ruchla.\nDąbrowica p. Sarneński, (n), Kac Zelma Salomon, zarz. Samucewicz Feliks.', 'Бережниця, Сарненський повіт, сільська, Й. Стружикевич, завідує Рухля Поліщук-Горошите.\nДубровиця, Сарненський повіт, звичайна, Зельма Саломон Кац, завідує Фелікс Самуцевич.'),
  ('1934-felman', 'k34', 'с. 298', pol(K34, 438), 'Felman Dawid, Wl. 1931. Dąbrowica, zarz. a. s-ów Kaca.', 'Давид Фельман, диплом у Вільні 1931 року. Дубровиця, завідує аптекою спадкоємців Каца.'),
  ('1939-felman', '39', 'с. 18, фармацевти', bib(SP, 856), 'Felman Dawid, 1899, 1932, prow. Dąbrowica.', 'Давид Фельман, 1899, 1932, провізор. Дубровиця.'),
  ('1939-apteky', '39', 'с. 48, аптеки', bib(SP, 1130), 'Bereżnica, p. Sarny, (w.), sukc. Strużykowicza.\nDąbrowica, p. Sarny, (n.), sukc. Kaca Załmana.', 'Бережниця, повіт Сарни, сільська, спадкоємці Стружиковича.\nДубровиця, повіт Сарни, звичайна, спадкоємці Залмана Каца.'),
 ]),
 ('akusherky', [
  ('1939-karvatska', '39', 'с. 63, акушерки', bib(SP, 1016), 'Karwacka Bronisława, 1907, 1930, Dąbrowica.', 'Броніслава Карвацька, 1907, 1930, Дубровиця.'),
  ('1939-mikhna', '39', 'с. 102, акушерки', bib(SP, 1036), 'Michna Julianna, 1908, 1930, Dąbrowica.', 'Юліанна Міхна, 1908, 1930, Дубровиця.'),
  ('1939-ryfka', '39', 'с. 134, акушерки', bib(SP, 1052), 'Romanowicz Ryfka, 1911, 1928, Dąbrowica.', 'Рифка Романович, 1911, 1928, Дубровиця.'),
  ('1939-teodorovska', '39', 'с. 163, акушерки', bib(SP, 1066), 'Teodorowska Anastazja, 1888, 1911, Dąbrowica.', 'Анастасія Теодоровська, 1888, 1911, Дубровиця.'),
  ('1939-zharov', '39', 'с. 187, акушерки', bib(SP, 1078), 'Żarów Franciszka, 1879, 1899, Dąbrowica.', 'Францішка Жарув, 1879, 1899, Дубровиця.'),
  ('1939-osventsimska', '39', 'с. 82, медсестри', bib(SP, 957), 'Oświecimska Helena, 1911, 1936, egz. Dąbrowica, pow. Sarny.', 'Гелена Освєнцимська, 1911, 1936, склала іспит. Дубровиця, повіт Сарни.'),
 ]),
 ('veterynary', [
  ('1923-ohinskyi', 'w23', 'с. 60', pol(W23, 66), '640. Ogiński Michał, II powiat., Dąbrowica, Sarny.', '640. Міхал Огінський, другий повітовий ветеринар, Дубровиця, повіт Сарни.'),
  ('1931-ohinskyi', 'w31', 'с. 84–85', pol(W31, 60), '824. Ogiński Michał, wolnoprakt., Dąbrowica, sarneński, 1864, rz.-kat., polska, 1888, Warszawa.', '824. Міхал Огінський, вільна практика, Дубровиця, Сарненський повіт, народжений 1864 року, римо-католик, поляк, диплом 1888 року, Варшава.'),
  ('1931-aleksandrovych', 'w31', 'с. 32–33', pol(W31, 34), '10. Aleksandrowicz Jerzy, sejmikowy, Dąbrowica, sarneński, 1882, praw., rosyjska, 1918, Charków.', '10. Єжи Александрович, сеймиковий ветеринар, Дубровиця, Сарненський повіт, народжений 1882 року, православний, росіянин, диплом 1918 року, Харків.'),
 ]),
 ('susidy', [
  ('1936-berezhnytsia', '36', 'с. 20', bib(R36, 44), 'BEREŹNICA pow. Sarny. Poczta: Bereźnica k/Sarn. Apteka sukc. Strużykowicza, zarz. Poliszuk Ruchla.', 'БЕРЕЖНИЦЯ, повіт Сарни. Пошта: Бережниця біля Сарн. Аптека спадкоємців Стружиковича, завідує Рухля Поліщук.'),
  ('1939-omecinska', '39', 'с. 114, акушерки', bib(SP, 1042), 'Omecińska Elżbieta, 1893, 1919, Bereźnica.', 'Ельжбета Омецінська, 1893, 1919, Бережниця.'),
  ('1929-dluhovska', '29', 'с. 38', bib(SP, 236), 'Długowska Jadwiga, 1891—1924, wewn., Wysock pow. Stolin', 'Ядвіга Длуговська, 1891—1924, внутрішні хвороби, Висоцьк, повіт Столін.'),
  ('1931-vysotsk', '31', 'с. 35, аптеки', bib(SP, 624), 'Wysock p. Stoliński, (w), Freizberg Szloma.', 'Висоцьк, Столінський повіт, сільська, Шльома Фрейзберг.'),
  ('1936-vysotsk', '36', 'с. 1554', bib(R36, 807), 'WYSOCK pow. Stolin. Farmaceuci dypl.: Frejdberg Szołom (1894, 1925) wł. apt. Apteka: Frejdberg Szołom, ul. Karolińska.', 'ВИСОЦЬК, повіт Столін. Дипломовані фармацевти: Шолом Фрейдберг (1894, 1925), власник аптеки. Аптека: Шолом Фрейдберг, вул. Каролінська.'),
  ('1938-vysotsk', '38', 'с. 840', bib(R38, 445), 'WYSOCK pow. Stolin. Lekarze: Długowska-Czernicka Jadwiga (1891, 1919, nostr. 1924) wewn.', 'ВИСОЦЬК, повіт Столін. Лікарі: Ядвіга Длуговська-Черніцька (1891, 1919, нострифікація диплома 1924), внутрішні хвороби.'),
  ('1939-vysotsk', '39', 'с. 33, лікарі', bib(SP, 683), 'Czerwicka-Długowska Jadwiga, 1891, 1921, wewn., Wysock, pow. Stolin.', 'Ядвіга Червіцька-Длуговська, 1891, 1921, внутрішні хвороби, Висоцьк, повіт Столін.'),
  ('1939-kopchev', '39', 'с. 12, фельдшери', bib(SP, 904), 'Kopczew Michał, 1892, 1911. Wysock, pow. stoliński.', 'Міхал Копчев, 1892, 1911. Висоцьк, Столінський повіт.'),
  ('1939-borys', '39', 'с. 13, акушерки', bib(SP, 991), 'Borys Anastazja, 1892, 1924, Wysock.', 'Анастасія Борис, 1892, 1924, Висоцьк.'),
 ]),
 ('telefony', [
  ('1932-telefony', 'T', 'с. 109', bib(TEL, 111), 'DĄBROWICA\n6 Bank Spółdzielczy Kred., Zaułek Pocztowy 5.\n21 Barman Lejba, młyn parowy, Nowa 76.\n14 Heller i Szereszewski, kantor leśny, Rynek.\n— (dod.) Tartak parowy, st. kol. Dąbrowica.\n18 Kasa Chorych, ambulatorjum, Rynek 4.\n8 Las kresowy, tartak par., st. kol. Dąbrowica.\n— (dod.) Kantor.\n12 Magistrat Miasta, Rynek 28.\n7 Poczta, gabinet kierownika Urzędu Pocztowego.\n27 — mieszkanie.\n5 Policja Państwowa, posterunek, Rynek 28.\n19 —\n20 Posterunek Policji Państwowej w Jeziorach.\n4 Urząd Gminny, Szewczenki 16.\n16 Zarząd Główny Dóbr Dąbrowickich.\n— (dod.) folwark Worobin.\n— (dod.) Gorzelnia Worobin.\n15 Zarząd Szpitala Sejmikowego, Unji Lubelskiej.', None),
  ('1932-berezhnytsia', 'T', 'с. 35', bib(TEL, 37), 'BEREŹNICA k. Sarn\n4 Leśnictwo Państw., Bereżnickie.\n5 Posterunek Policji Państw., Bereżnica.', 'БЕРЕЖНИЦЯ біля Сарн\n4 — державне лісництво, Бережницьке.\n5 — відділок державної поліції, Бережниця.'),
  ('1932-vysotsk', 'T', 'с. 611', bib(TEL, 613), 'WYSOCK\n6 Maj. Państw. Banku Rolnego, Wysock, Kościelna 1.\n5 Posterunek Pol. Państw., Wysock, Podwysocka 100.\n— (dod.) Posterunek Pol. Państw., Złote.\n3 Urząd Gminy, Wysock, Gmina 1.', 'ВИСОЦЬК\n6 — державний маєток Рільничого банку, Висоцьк, вул. Костельна, 1.\n5 — відділок державної поліції, Висоцьк, вул. Підвисоцька, 100; другий апарат — відділок державної поліції, Золоте.\n3 — управа гміни, Висоцьк, Гмінна, 1.'),
 ]),
]
TELT = [('4', 'Управа гміни', 'Urząd Gminny', 'вул. Шевченка, 16'), ('5', 'Державна поліція, відділок', 'Policja Państwowa, posterunek', 'Ринок, 28'), ('6', 'Кооперативний кредитний банк', 'Bank Spółdzielczy Kred.', 'Поштовий завулок, 5'),
 ('7', 'Пошта, кабінет начальника', 'Poczta, gabinet kierownika Urzędu Pocztowego', ''), ('8', 'Паровий тартак «Las Kresowy»; другий апарат у конторі', 'Las kresowy, tartak par.; (dod.) Kantor', 'станція Дубровиця'),
 ('12', 'Магістрат міста', 'Magistrat Miasta', 'Ринок, 28'), ('14', 'Геллер і Шерешевський, лісова контора; другий апарат на паровому тартаку', 'Heller i Szereszewski, kantor leśny; (dod.) Tartak parowy', 'Ринок; станція Дубровиця'),
 ('15', 'Управа сеймикової лікарні', 'Zarząd Szpitala Sejmikowego', 'вул. Люблінської унії'), ('16', 'Головна управа Дубровицьких маєтностей; додаткові апарати у фільварку й на винокурні у Воробині', 'Zarząd Główny Dóbr Dąbrowickich; (dod.) folwark Worobin, Gorzelnia Worobin', ''),
 ('18', 'Лікарняна каса, амбулаторія', 'Kasa Chorych, ambulatorjum', 'Ринок, 4'), ('19', 'Державна поліція, другий номер', 'Policja Państwowa', ''), ('20', 'Відділок державної поліції в Озерах', 'Posterunek Policji Państwowej w Jeziorach', 'Озери'),
 ('21', 'Лейба Барман, паровий млин', 'Barman Lejba, młyn parowy', 'вул. Нова, 76'), ('27', 'Квартира начальника пошти', 'Poczta — mieszkanie', '')]
LIK = [('Міхал Малиновський', 'Malinowski Michał', 'внутрішні хвороби; 1936 року — директор лікарні й районний лікар', '1893', '1917', '1924–1939', 'вул. Шпитальна'),
 ('Малка Фрейда Розенштейн', 'Rozensztein Małka Freida', 'заразні й внутрішні хвороби', '1890', '1916', '1924/25', ''),
 ('Юзеф Видра', 'Wydra Józef', 'жіночі хвороби', '1891', '1918', '1924–1929', 'вул. 3 Травня, 24'),
 ('Самуель Бризман', 'Bryzman Samuel', 'лікар', '1892', '1923', '1936', ''),
 ('Леонід Хатіан', 'Chatian Leonid', 'загальна практика; ординатор лікарні', '1904', '1931', '1936', ''),
 ('Арон Романович', 'Romanowicz Aron', 'загальна практика', '1902', '1930', '1938, 1939', ''),
 ('Леонард Стецький', 'Stecki Leonard', 'загальна практика', '1907', '1934', '1938, 1939', ''),
 ('Сура-Лея Баренбойн', 'Barenbojn Sura-Leja', 'лікар-дантист', '', '', '1931, 1936', 'Ринок')]
APT = [('1924/25', 'Мендель Матусов', 'Matusow Mendel', 'власник'), ('1926/27', 'Вульф Рубінштейн', 'Rubinsztejn Wulf', 'власник'), ('1929', 'Залман Кац', 'Kac Z.', 'завідує Болеслав Сенкевич (диплом у Дерпті 1910 року)'),
 ('1931', 'Залман Кац', 'Kac Zelma Salomon', 'завідує Фелікс Самуцевич'), ('1934–1939', 'спадкоємці Залмана Каца', 's-ów Kaca Załmana', 'завідує Давид Фельман (1899 року народження, диплом у Вільні 1931 року); Ринок, 19')]
AKU = [('Францішка Жарув', 'Żarów Franciszka', 'акушерка', '1879', '1899'), ('Анастасія Теодоровська', 'Teodorowska Anastazja', 'акушерка', '1888', '1911'), ('Броніслава Карвацька', 'Karwacka Bronisława', 'акушерка', '1907', '1930'),
 ('Юліанна Міхна', 'Michna Julianna', 'акушерка', '1908', '1930'), ('Рифка Романович', 'Romanowicz Ryfka', 'акушерка', '1911', '1928'), ('Гелена Освєнцимська', 'Oświecimska Helena', 'медсестра', '1911', '1936')]
nm = lambda u, p: '<td class="bd-pn"><b>%s</b><i class="md-pl" lang="pl">%s</i></td>' % (e(u), e(p))
def table(cap, heads, rows): return '<div class="bd-tw"><table class="bd-t bd-lt"><caption class="bd-vh">%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>' % (cap, ''.join('<th scope="col">%s</th>' % h for h in heads), ''.join('<tr>%s</tr>' % r for r in rows))
td = lambda s: '<td class="bd-rl">%s</td>' % (e(s) or '—')
def cards(key):
    o = []
    for f, s, pg, u, pl, uk in dict(R)[key]:
        w, h = Image.open(os.path.join(ROOT, 'medyky-img', f + '.webp')).size
        t = lambda x, l: '<div class="md-t"%s>%s</div>' % (l, ''.join('<p>%s</p>' % e(q) for q in x.split('\n')))
        o.append('<article class="md-c" id="%s"><p class="md-s"><b>%s</b><a href="%s" target="_blank" rel="noopener">%s</a></p><a class="md-i" href="medyky-img/%s.webp" target="_blank" rel="noopener"><img src="medyky-img/%s.webp" width="%d" height="%d" loading="lazy" decoding="async" alt="Запис у довіднику: %s"></a>%s%s</article>'
                 % ('z-' + f, S[s], u, pg, f, f, w, h, e((uk or 'телефони Дубровиці').split('\n')[0][:90]), t(uk, '') if uk else '<div class="md-t"><p>Переклад — у таблиці вище.</p></div>', t(pl, ' lang="pl"')))
    return '<details class="bd-how md-d"><summary>Записи в довідниках: скан, переклад, оригінал <small>%d</small></summary><div class="md-g">%s</div></details>' % (len(o), ''.join(o))
def sec(n, i, t, a, b): return '<section class="ds-sec" id="%s">\n    <div class="ds-sh"><b>§ %d</b><h2>%s</h2><span>%s</span></div>\n%s\n</section>\n' % (i, n, t, a, b)
P = lambda *a: ''.join('<p class="bd-lead">%s</p>' % x for x in a)
PR = lambda i, t: '<a href="presa.html?id=%s">%s</a>' % (i, t)
BODY = ''.join([
 sec(1, 'likarnia', 'Лікарня й лікарі', '1924–1939', P(
  'Лікарня в Дубровиці належала Сарненському повітовому сеймикові. Лікарський річник пише, що її заснували 1915 року. Вона стояла на вулиці Люблінської унії і мала телефон 15. 1928 року в ній було 30 ліжок, 1936 і 1938 років — 25, у чотирьох відділах: хірургічному, внутрішньому, пологовому й заразному.',
  'У списках 1924–1939 років названо сімох лікарів і одну лікарку-дантистку. Найдовше, від середини 1920-х до 1939 року, у місті працював Міхал Малиновський. Леонід Хатіан 1935 року приймав у Сарнах, 1936-го був ординатором у Дубровиці, а 1938-го річник знову подає його в Сарнах.',
  'Про лікарню писали й газети: ' + PR('1930-05-19-robotnik-kasa-chorykh-sarny', 'скарги хворих 1930 року') + ', ' + PR('1934-05-05-wdw-taksa-szpitalna', 'плата за лікування 1934 року') + ', ' + PR('1937-09-05-wolyn-sarny-szpital', 'відкриття лікарні в Сарнах 1937 року') + '.') +
  table('Лікарі Дубровиці', ['Ім’я', 'Фах', 'Рік народження', 'Диплом', 'У списках', 'Адреса'], [nm(a, b) + ''.join(td(x) for x in r) for a, b, *r in LIK]) + cards('likari')),
 sec(2, 'apteky', 'Аптеки', '1924–1939', P(
  'Список 1924/25 року називає в Дубровиці одну аптеку. Вона була єдина «звичайна» на весь Сарненський повіт, решта чотири вважалися сільськими. Власниками по черзі названо Менделя Матусова, Вульфа Рубінштейна й Залмана Каца. Адресна книга 1929 року подає в місті дві аптеки: Каца й Рубінштейна.',
  'Залман Кац помер не пізніше листопада 1933 року, і аптека ' + PR('1934-02-10-obwieszczenia-apteka-kac', 'перейшла до його спадкоємців') + '. Нею завідував Давид Фельман.',
  'Крім аптеки, у місті були аптечні склади, тобто крамниці з ліками, які продавали без рецепта. Їх тримали Л. Роттенберг, Н. Сандлер і Г. Гольдубер: ці три прізвища є в списку 1926/27 року і в <a href="mapa-1929.html#dubrovytsia">адресній книзі 1929 року</a>.') +
  table('Власники й завідувачі аптеки', ['Рік', 'Чия аптека', 'Подробиці'], ['<td class="bd-c-k">%s</td>' % y + nm(a, b) + td(c) for y, a, b, c in APT]) + cards('apteky')),
 sec(3, 'akusherky', 'Акушерки й медсестра', '1939', P('Список 1939 року подає в Дубровиці п’ятьох акушерок і одну медсестру. Найстарша, Францішка Жарув, дістала право на практику ще 1899 року. Для кожної вказано рік народження й рік диплома або іспиту.') +
  table('Акушерки й медсестра', ['Ім’я', 'Фах', 'Рік народження', 'Диплом'], [nm(a, b) + ''.join(td(x) for x in r) for a, b, *r in AKU]) + cards('akusherky')),
 sec(4, 'veterynary', 'Ветеринари', '1923 і 1931', P('1923 року другим повітовим ветеринаром був Міхал Огінський, він жив у Дубровиці. 1931 року, у 67 років, він мав приватну практику, а на службі сеймика був Єжи Александрович, випускник Харкова.') + cards('veterynary')),
 sec(5, 'telefony', 'Телефони, 1932/33 рік', '14 номерів', P(
  'Телефонний довідник Польщі на 1932/33 рік подає в Дубровиці чотирнадцять номерів. Телефони мали установи, пошта, поліція, банк, тартаки й маєток Плятерів. З приватних осіб у списку один Лейба Барман, власник парового млина. Того самого 1932 року він мав почати ' + PR('1931-12-09-monitor-polski-elektrostantsiia', 'постачати місту електрику') + '.',
  'Номер 20 стояв у відділку поліції в Озерах. Два додаткові апарати маєтку були у Воробині: у фільварку й на винокурні.') +
  table('Телефони Дубровиці 1932/33 року', ['Номер', 'Абонент', 'Адреса'], ['<td class="bd-c-k">%s</td>' % n + nm(u, p) + td(a) for n, u, p, a in TELT]) + cards('telefony')),
 sec(6, 'susidy', 'Бережниця й Висоцьк', '1929–1939', P(
  'У Бережниці була одна сільська аптека. Спершу вона належала спадкоємцям Казимира Госьцевича, потім родині Стружикевичів, а завідувала нею Рухля Поліщук. Аптечний склад тримав Й. Штерн, акушеркою була Ельжбета Омецінська.',
  'У Висоцьку приймала лікарка Ядвіга Длуговська. Там-таки жили фельдшер Міхал Копчев і акушерка Анастасія Борис, а аптека належала Шоломові Фрейдбергу. Прізвище лікарки в різні роки надруковано по-різному: Długowska, Długowska-Czernicka, Czerwicka-Długowska.') + cards('susidy')),
 sec(7, 'dzherela', 'Джерела й скорочення', 'друковані довідники', '''<div class="bd-txt">
<p><b>Списки Міністерства внутрішніх справ:</b> Urzędowy spis lekarzy uprawnionych do wykonywania praktyki lekarskiej oraz aptek, видання 1924/25, 1926/27, 1929; Urzędowy spis lekarzy, lekarzy-dentystów, farmaceutów oraz aptek, 1931; Urzędowy spis lekarzy, lekarzy-dentystów, farmaceutów, felczerów, pielęgniarek, położnych…, 1939. <b>Інші довідники:</b> Rocznik Lekarski Rzeczypospolitej Polskiej, 1936 і 1938; Kalendarz Farmaceutyczny, 1928, 1929, 1934; Spis lekarzy weterynaryjnych, 1923 і 1931; Spis abonentów sieci telefonicznych państwowych i koncesjonowanych w Polsce, 1932/33.</p>
<p><b>Як читати записи.</b> Два роки після імені — народження й диплом. wewn. — внутрішні хвороби, kob. — жіночі, zakaźne — заразні, og. — загальна практика, położ. — пологи. (n) — звичайна аптека, (w) — сільська. zarz. — завідувач, sukc., s-ów — спадкоємці, prow. — провізор, egz. — складений іспит, (dod.) — додатковий апарат.</p>
<p>Сеймик — повітове самоврядування. До 1930 року Сарненський повіт входив до Поліського воєводства, потім до Волинського. Скани зберігають Biblioteka Narodowa (Polona), Śląska, Wielkopolska бібліотеки й UMCS у Любліні; відкрито їх на порталі <a href="https://zrodlacyfrowe.pl/" target="_blank" rel="noopener">Źródła Cyfrowe</a>.</p></div>'''),
])
g = lambda r: re.search(r, H, re.S).group(0)
GTAG = g(r'<script async src="https://www\.googletagmanager\.com/gtag/js[^"]*"></script>\s*<script>window\.dataLayer.*?</script>')
HEADER = re.sub(r'\s+is-current"\s+aria-current="page"', '"', g(r'<header class="header">.*?</header>'))
HEADER = HEADER.replace('<a href="medyky-1939.html" class="nav-doc">', '<a href="medyky-1939.html" class="nav-doc is-current" aria-current="page">')
CSS = re.search(r"CSS = r'''(.*?)'''", open(os.path.join(ROOT, 'tools/biudzhet1934/build.py'), encoding='utf-8').read(), re.S).group(1).split('.bd-wf{')[0]
CSS += '''
.md-pl{display:block;margin-top:.15rem;font:italic 400 .92rem/1.35 var(--ds-display);color:var(--color-text-light)}
.md-d summary small{margin-left:.4rem;font:400 .8rem var(--ds-body);color:var(--color-text-light)}
.md-g{columns:3 300px;column-gap:1rem;padding:0 1.1rem 1.2rem}
.md-c{break-inside:avoid;margin:0 0 1rem;padding:1rem;border:1px solid var(--color-border-light);border-radius:var(--ds-r);background:var(--color-bg)}
.md-s{display:flex;flex-wrap:wrap;justify-content:space-between;gap:.2rem .8rem;margin:0 0 .7rem;font:400 .8rem/1.4 var(--ds-body);color:var(--color-text-light)}
.md-s b{font-weight:600;color:var(--color-text)}.md-s a{color:var(--ds-gold)}
.md-i{display:block;margin:0 0 .8rem}.md-i img{display:block;width:100%;height:auto;max-height:520px;object-fit:contain;border-radius:6px;background:#fff}
.md-t p{margin:0 0 .35rem;font:400 .9rem/1.55 var(--ds-body);color:var(--color-text)}
.md-t[lang=pl]{margin-top:.6rem;padding-top:.6rem;border-top:1px dotted var(--color-border)}
.md-t[lang=pl] p{font:italic 400 1rem/1.45 var(--ds-display);color:var(--color-text-secondary)}
'''
T = 'Лікарі, аптеки й телефони Дубровиці, 1923–1939'
D = 'Лікарня, лікарі, аптекарі, акушерки й ветеринари міжвоєнної Дубровиці поіменно та телефони міста 1932/33 року. Записи з друкованих довідників зі сканами й перекладом.'
out = '''<!DOCTYPE html>
<html lang="uk">
<head>
%s
<meta charset="UTF-8">
<link rel="apple-touch-icon" sizes="180x180" href="apple-touch-icon.png">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32x32.png">
<link rel="icon" type="image/png" sizes="16x16" href="favicon-16x16.png">
<link rel="icon" type="image/x-icon" href="favicon.ico">
<link rel="manifest" href="site.webmanifest">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>%s — Дубровиця</title>
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:type" content="article">
<meta property="og:url" content="https://dubrovytsia.site/medyky-1939.html">
<meta property="og:image" content="https://dubrovytsia.site/medyky-1939-preview.jpg">
<meta property="og:site_name" content="Дубровиця · цифровий архів">
<meta property="og:locale" content="uk_UA">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://dubrovytsia.site/medyky-1939.html">
<meta name="description" content="%s">
<script>!function(){document.documentElement.setAttribute('data-theme',localStorage.getItem('theme')||'light')}()</script>
%s
%s
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
%s
<style>%s</style>
</head>
<body>
%s
<section class="cover cover--short" aria-label="%s">
    <img class="cover-img cover-img--paper" src="medyky-1939-preview.jpg" alt="" fetchpriority="high" decoding="async" style="--cover-pos:center 40%%">
    <div class="cover-shade"></div>
    <div class="cover-inner">
        <nav class="cover-crumbs" aria-label="Навігаційний ланцюжок"><a href="metrychni-knyhy.html">Архівні справи</a><span>/</span>Лікарі, аптеки, телефони</nav>
        <p class="cover-kicker">1923–1939 · друковані довідники</p>
        <h1 class="cover-title cover-title--long">Лікарі, аптеки й телефони Дубровиці</h1>
        <p class="cover-lede">Хто лікував у місті, хто тримав аптеку, хто приймав пологи і в кого 1932 року був телефон. Поіменно, зі сканами записів.</p>
        <dl class="cover-facts"><div><dt>лікарів</dt><dd>7</dd></div><div><dt>акушерок</dt><dd>5</dd></div><div><dt>ліжок у лікарні 1936 року</dt><dd>25</dd></div><div><dt>телефонних номерів 1932 року</dt><dd>14</dd></div></dl>
    </div>
</section>
<main class="bd" id="bd">
<div class="ds-wrap">
%s</div>
</main>
%s
%s
</body>
</html>
''' % (GTAG, T, T, D, D, g(r'<link rel="stylesheet" href="app\.css\?v=\d+">'), g(r'<link rel="stylesheet" href="ds\.css\?v=\d+">'), g(r'<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">'), CSS, HEADER, T, BODY, g(r'<footer class="footer">.*?</footer>'), g(r'<script src="app\.js\?v=\d+"></script>'))
open(OUT, 'w', encoding='utf-8').write(out); print('ok', len(out), sum(len(v) for _, v in R), 'записів')
