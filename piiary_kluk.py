"""Календар садових робіт із книжки Кшиштофа Клюка (Варшава, друкарня піарів, 1777, т. 1, с. 330–342).
Увесь текст: переклад (U) і оригінал (P), звірений зі сторінками примірника з Вікісховища."""

# сторінка файла = сторінка книжки + 12
_B = 'https://thumb.wikimedia.org/wikipedia/commons/thumb/f/fa/Roslin_Potrzebnych%2C_Pozytecznych%2C_Wygodnych%2C_Osobliwie_Kraiowych%2C_Albo_Ktore_W_Kraiu_Uzyteczne_Byc_Mog%C4%85%2C_Utrzymanie%2C_Ro_%28IA_bc.wbp.lodz_pl.O_Roslinach_Ich_Utrzymaniu_Rozmnozeniu_i_Zazyciu_tom1_a_89688%29.pdf'
FAIL = 'https://commons.wikimedia.org/wiki/File:Roslin_Potrzebnych,_Pozytecznych,_Wygodnych,_Osobliwie_Kraiowych,_Albo_Ktore_W_Kraiu_Uzyteczne_Byc_Mog%C4%85,_Utrzymanie,_Ro_(IA_bc.wbp.lodz_pl.O_Roslinach_Ich_Utrzymaniu_Rozmnozeniu_i_Zazyciu_tom1_a_89688).pdf'


def storinka(n, w):
    return '%s/page%d-%dpx-thumbnail.pdf.jpg' % (_B, n, w)


def _a(t):
    return [x.strip() for x in t.strip().split('\n') if x.strip()]


# (місяць, латиною, сторінки файла, переклад, оригінал)
ROK = [
('Січень', 'Januarius', (342,), _a('''
У цьому місяці, коли зима в самому розпалі, в садах небагато знайдеться роботи. Проте гнізда гусениць можна обрізати й палити. Якщо вкриті в саду рослини опинилися в небезпеці через брак снігу, вкрий їх краще. Пильнуй дерева, щоб вони не зазнали шкоди від вітрів.
А вдома буде що робити коло збереженої городини: заглядай до льохів і городніх ям, чи не шкодять їй морози або гниль. Переглядай збережені груші та яблука, відділяй гнилі й достиглі. Збережені зілля та квіти, якщо почали пліснявіти, почисть і дай їм хоча б крізь вікно побути на сонці. Якщо починають в’янути, обережно полий.
Оглянь садове знаряддя, щоб одне не іржавіло, а друге не трухлявіло, і приготуй усе, що вважаєш потрібним для майбутньої роботи, щоб, коли настане потреба, тоді вже не шукати й не робити.'''), _a('''
W Tym miesiącu, ktorego nayżywsza iest zima, nie wiele się co znaydzie w ogrodach do czynienia; przecież gniazda liszek obcinać się i palić mogą. Jeżeli okryte w ogrodzie rzeczy, przez małość śniegow niebespieczeństwu podlegaią, opatrz lepszym nakryciem. Na Drzewa day baczność, aby od wiatrow nie ponosiły szkody.
W domu zaś koło przechowanych ogrodowin znaydzie się co czynić: zagląday do sklepow lub dołow warzywnych, czyli od mrozow lub zgnilizny nie szkoduią. Przechowane gruszki, iabłka przegląday, gniiące i doyrzałe oddzielaiąc. Przechowane zioła i kwiaty, ieżeliby pleśnieć poczynały, ochędoż, i day przynaymniey przez okno słońcu ie oświecać: ieżeli więdnieć poczynaią, podley ostrożnie.
Naczynia ogrodowe obacz, aby iedne nie rdzewiały, drugie nie butwiały, i przygotuy wszystko, cokolwiek do przyszłey roboty widzisz potrzebnego; aby gdy iuż będzie potrzeba nie szukać wtedy ani robić.''')),

('Лютий', 'Februarius', (342, 343), _a('''
Крім усього того, про що згадано в минулому місяці і що в цьому треба повторити, а коли занедбано, то зробити, можеш мати такі роботи.
Для ранніх, як їх називають, новалій заклади гнойовий парник, добре опоряджений. Якщо маєш парник із піччю, сій і пересаджуй цвітну капусту, щоб потім мати з неї насіння. Можеш сіяти в посудинах різні рослини, щоб потім рано їх пересадити.
Рослинам, які стоять у схованку, дай свіжого повітря: відчиняй, наприклад, вікна опівдні й у погожий день. Так само тоді дай подихати і вкритим у саду, але на ніч добре їх укутай.
Якщо заповідається на ранню весну, під кінець цього місяця наламай живців кісточкових, як-от слив, вишень тощо.
Туберози, що проросли в кімнаті, постав рівно, щоб не росли криво.'''), _a('''
PRocz tego wszystkiego, o czym się w przeszłym miesiącu namieniło, i co w tym miesiącu ma być ponowione, albo ieźli zaniedbane, było uczynione: te mieć możesz roboty.
Dla rannych, iako zowią, nowalii, założ inspekt gnoiowy, dobrze opatrzony. Jeżeli masz inspekt piecowy, siey i przesadzay kalafiory, abyś z nich potym miał nasienie. Możesz rożne rzeczy siać w naczyniach, dla rannego potym przesadzania.
Roślinom w zachowaniu będącym day zażyć świeżego powietrza, przez otwarzanie, naprzykład, okna w południe i w dzień lekki: rownież w ten czas i okrytym w ogrodzie day odetchnienie, na noc iednak dobrze otulay.
Jeżeli się na wczesną wiosnę zanosi, ku końcowi tego miesiąca nałam zrazow pestkowych, iako śliw, wiśni &c.
Tuberozy w pokoiu wypuszczaiące popostawiay prosto, aby krzywo nie wyrastały.''')),

('Березень', 'Martius', (343, 344), _a('''
Хоч і не завжди, та зазвичай у цьому місяці вже більше роботи. Насамперед на початку треба наламати живців кісточкових, а з середини й зерняткових, і щепити кісточкові деревця.
Сади насіння плодових дерев, якщо не зробив цього перед зимою, так само й на живоплоти. Якщо погода сприяє, сади вербові кілки, пересаджуй дички та вічнозелені деревця, як-от ялину тощо. Обрізай на деревах сухі й зайві гілки, підрізай гілочки, щоб краще родили, давніші щепи підчищай. Шпалери, малі шпалери, піраміди тощо очисть від сухих гілок, натягни на те місце здорові й підв’яжи.
Укутаним рослинам дай більше волі, і все, що вкрите гноєм, звільни від нього: гній прибери з коріння дерев, з винограду, зі спаржі. Солому з витриваліших деревець відв’яжи, а з середини місяця до кінця можеш щепити зерняткові деревця.
Сій у парниках усе, що має пересаджуватися в травні. А маки, нагідки й сокирки (Calendula, Consolida regalis), посіяні тепер просто в саду, вдаються краще. Сій також різну розсаду. Попіл, який узимку складали в купи, та інше, чим угноюють, розкидай, щоб волога в землі йому допомогла.
Очисть дерева від моху й шорсткої кори.
Сади анемони та жовтці, які цвістимуть у травні. Левкої, фіалки, гвоздики виноси опівдні на сонце, за це вони рано дадуть цвіт. Іншим, що ще в схованку, часто впускай крізь вікна свіже повітря. Ірис (Iris svetica), якщо випускає квіткову бруньку, посади в землю в посудину, щоб зацвів.
Можеш садити троянди, аґрус, порічки та інші кущі, а також руту, шавлію, лаванду, стокротки тощо.
Насамкінець оглянь мертві огорожі, щоб, де треба їх полагодити, вони потім не додавали клопоту.'''), _a('''
LUbo nie zawsze przecież, pospolicie więcey się iuż w tym miesiącu znayduie roboty, a nadewszystko w początku pestkowe, od śrzodka zaś ziarnowe zrazy łamane być powinny, a pestkowe drzewka szczepione.
Sadź ziarna owocowe, ieźliś tego przed zimą nie uczynił; podobnież i na samorodne płoty. Jeżeli czas iest sposobny, sadź koły wierzbowe, przesadzay płonki, i drzewka te, ktore się zawsze zielenieią, iako choina &c. Obcinay na drzewach suche i zbytnie gałęzie: obrzynay gałązki dla urodzayności, dawnieysze szczepy podkrzesuy: szpalery, szpalerki, pyramidy, &c: z suchych rozg ochędoż, zdrowe na to mieysce naciągay, i przywięzuy.
Otulonym roślinom day większą wolność, i cokolwiek gnoiem nakryte iest, gnoy zbierz, iako to z nad korzeni drzew, z wina, z szparagow. Słomę z trwalszych drzewek odwiąż, i od śrzodka miesiąca ku końcowi możesz szczepić drzewka ziarnowe.
Siey na inspektach to wszystko, co się w Maiu ma przesadzać: w ogrodzie zaś teraz posiane lepiey się udaią Maki, Calendula, Consolida regalis. Siey także na rosadę rożną. Popioły przez zimę na kupy składane, lub inne do uprawy służące rozrzuć, aby im wilgoć w ziemię pomogła.
Drzewa z mchu i chropowatości ochędoż.
Sadź Anemone, Renunkuły, ktore w Maiu kwitnąć będą. Lewkonie, Fiałki, Goździki wynoś w południe na słońce, za co wcześnie kwiat dadzą: innym zaś w przechowaniu będącym puszczay oknami często świeże powietrze. Iris svetica ieżeli pąk na kwiat puszcza, posadź w ziemię w naczynie aby wykwitła.
Możesz sadzić Roże, Agrest, Porzeczki, i inne krzewiny, oraz Rutę, Szałwiię, Lawendę Stokroć &c.
W reszcie opatrz martwe ogrodzenia, aby ieżeli gdzie potrzebuią poprawy, potym nie czyniły zatrudnienia.''')),

('Квітень', 'Aprilis', (345,), _a('''
Якщо в минулому місяці затяжна зима не дала чогось зробити, зробиш тепер. І все, що було вкрите, відкрий зовсім, як-от абрикоси, персики тощо, та виноград, який почистиш і розв’яжеш на ґратах.
Тепер берися щепити зерняткові деревця, копулювати, робити відсадки й надрізи, щепити зближенням. Пересаджуй шовковиці. Сади ще вербові кілки. Сади ламані прути італійської тополі. Ламай живці зерняткових для щеплення під кору, яке можеш почати в кінці цього місяця.
Висаджуй на насіння ті насінники, яких не можна було посадити на зиму. Тепер час розмножувати рослини поділом коренів і паростків. Сій городину, яка не зимує.
Сади туберози, пересаджуй гвоздики.
Землю над спаржею та всім іншим, що лишалося в саду, обережно порубай сапкою, щоб розпушити.
Рослинам у схованку відчиняй вікна на цілий день, а витриваліші з них під кінець місяця можеш пересадити в добру землю в саду, як-от левкої та розмарин. Нарешті, якщо буде гарна погода, можеш наперед зробити багато робіт наступного місяця.'''), _a('''
JEżeli w przeszłym miesiącu przedłużona zima uczynić czego nie pozwoliła, uczynisz teraz, i iuż cokolwiek było nakrytego, zupełnie odkryiesz, iako Morelle, Brzoskwinie &c: i wino, ktore ochędożysz, i rozwiążesz na kracie.
Teraz ziarnowych drzewek przedsiębierz szczepienie, łączenie, odkładanie, karbowanie, ablaktowanie. Morwy przesadzay. Sadź ieszcze wierzbowe koły. Sadź łamane rozgi Włoskiey topoli. Łam zrazy ziarnowe do kożuchowania, ktore na końcu tego miesiąca zacząć możesz.
Sadź wysadki na nasienie, ktore na zimę sadzone być nie mogły. Przez rozdzieranie korzeni i wypustkow, teraz czas iest rozmnożenia. Siey ogrodowiny na zimę nie trwałe.
Sadź Tuberozy, przesadzay Goździki.
Ziemię nad szparagami i innemi rzeczami, ktore w ogrodzie stały, nasiekay siekaczką ostrożnie: dla spulchnienia.
Dla przechowanych roślin przez cały dzień otworzysz okna, a trwalsze z nich możesz ku końcowi przesadzić w ziemię dobrą w ogrod, iako Lewkonie, Rozmaryn. W reszcie możesz z wielą robotami przyszłego miesiąca poprzedzić, ieżeli czas piękny po temu będzie.''')),

('Травень', 'Majus', (346, 347), _a('''
Тепер дерева вже повні соку, тож пересаджувати їх більше не слід. Тепер якраз час щепити деревця під кору й дудкою. Траву над коренями плодових дерев, а також у розсаднику, зніми зверху разом із землею, глибший шар розпуш, не ушкоджуючи коренів, і досип свіжої. Почисть дерева. Щепи не забувай поливати щоранку й щовечора. Винищуй шкідників. Якщо деревам шкодять іржаві вітри, обкури сад, підпаливши мокру солому. Обрізай дички й вовчки. Якщо побачиш, що кора на дереві тріскає від надміру соку, надріж її згори вниз, щоб випустити надмір. Коли дерева відцвітуть, кілька разів увечері добре полий землю над коренями.
Цей місяць є справжнім часом пересаджування всього, що посіяно раніше. Полоти й поливати, само собою зрозуміло. Садять дині, гарбузи, огірки, німецький горох і ранню розсаду, а під кінець зимову редьку.
Вистежуй ходи кротів, щоб знайти їхні гнізда й вигубити.
Збирай лікарські рослини, бо тепер вони мають найбільшу силу.
Рослини зі схованку зовсім винеси в сад і тепер розмножуй їх відсадками тощо. Деякі пересади в сад із непорушеною грудкою землі, а в інших, не зачіпаючи коренів, відбери з посудини частину землі й насип на те місце іншої, доброї. Розмарин і жовті фіалки розмножуй живцями. Тепер розмножують і опунцію, садячи листки. На початку місяця ще можна пересаджувати гвоздики й садити анемони та жовтці для пізнішого цвіту. На трав’яних шпалерах гарно натягуй рослинки. Деревця, винесені в сад зі схованку, очисть від сухих гілочок.
Спаржу для столу зрізай. У посуху не забувай поливати. Якщо йшли дощі, не занедбуй прополки, а бур’ян складай у купи, з нього потім матимеш добриво. Перекопай або переори землю під цибулини шафрану, які маєш садити наступного місяця.'''), _a('''
KIedy iuż teraz zupełne w drzewach znayduią się soki, więc iuż przesadzane być nie maią. Teraz właściwy czas kożuchowania, i piszczałkowania drzewek. Trawę nad korzeniami tak rodzących drzew, iako i w szkołce, z wierzchu z ziemią zebrawszy, głębszą zpulchniy bez naruszenia korzeni, i świeżey dosyp. Ochędoż drzewa. Szczepy co rano i wieczor podlewać nie zapominay. Robactwo wytracay. Jeżeli rdzawe wiatry drzewom szkodzą, zakurz w ogrodzie mokrą zapaloną słomą. Dziki i wilki obcinay. Jeżeli dla zbytku sokow obaczysz pękaiącą korę na drzewie, dla wypuszczenia zbytku, narzynay z gory na doł. Po okwitnieniu kilka razy w wieczor, nad korzeniami ziemię dobrze poley.
Ten miesiąc iest prawdziwym czasem przesadzania wszystkich rzeczy dawniey posianych. Plewidło, polewanie, samo się pokazuie. Melony, Dynie, Ogorki, Grochy Niemieckie i ranne rozsady sadzą się, a ku końcowi rzodkiew zimowa.
Upatruy drogi kretow, abyś gniazda dośledził i wygubił.
Zbieray rzeczy do lekarstw służące, teraz bowiem w nayzupełnieyszey są mocy.
Przechowane rośliny zupełnie wystaw do ogroda, i teraz przez odkładanie &c: czyń ich rozmnożenie. Przesadzay niektore z nieruszaną ziemią w ogrod, innym, nadebrawszy w naczynie ziemi bez poruszenia korzeni, nasyp na to mieysce inney dobrey. Rozmaryn, Fiałki żołte rozmnażay przez flancowanie. Teraz się też rozmnaża i Opuntia przez sadzenie liści. Goździki ieszcze przesadzać się w początku mogą, i dla poźnieyszego kwiatu Anemone, Renunculi sadzić. Na szpalerach zielnych roślinki kształtnie naciągay. Drzewka z przechowania w Ogrod wystawione z suchych gałązkow ochędoż.
Szparagi do zażywania urzynay. W suszę polewania nie zapominay. Jeżeli deszcze służyły, plewidła nie zaniedbay, ziele składaiąc na kupy, z ktorego potym mieć możesz uprawę. Przekop, albo przeorz ziemię na cebulki szafranowe, ktore w przyszłym miesiącu masz sadzić.''')),

('Червень', 'Junius', (347, 348), _a('''
Зазвичай у цьому місяці сильна дошкульна спека забороняє будь-яке обрізування дерев і змушує рятувати їх частим поливанням. Якщо щепи бодай тепер не пустилися, з них уже нічого не буде: дай рости диким гілкам, щоб пеньки й далі трималися. І все, що цього місяця не ожило, померло. Кора в цю пору часто тріскає на дереві, пильнуй, щоб вчасно зарадити.
Тепер час окулірувати кісточкові дерева живим вічком, особливо біля Івана. Деякі вишні й черешні достигають, тож збирай їх на варення та для інших потреб, так само троянди, суниці, полуниці, порічки тощо.
Після Івана вдруге обріж абрикосові та персикові деревця, щоб краще родили.
У розсаднику виривай траву з корінням, розпушуй землю над коренями й пильнуй, щоб молоді корінці не зазнали якоїсь шкоди.
Розмножуй чужоземні рослини в посудинах. У розмарину обривай квіти. Помаранчам і лимонам не давай надто цвісти. Розсаду розмарину та іншу поли й, порубуючи, розпушуй коло неї землю. Те, що потребує великого тепла, щодня поливай і накривай парниковими вікнами. Посаджені рано й уже відцвілі анемони та жовтці викопай, просуши й сховай. Винищуй шкідників, а особливо щипавок, які тепер шкодять.
Пересаджуй ранню розсаду. Збирай деяке достигле насіння. У того, що має рости в корінь, як-от ріпа, картопля тощо, притопчи гичку. Удруге перекинь землю під шафран і посади його. І при всьому цьому не полишай прополки й поливання в саду.'''), _a('''
POspolicie w tym miesiącu dopiekaiące znaczne upały, zabraniaią wszelkiego na drzewach obrzynania, a przymuszaią do ratunku przez częste podlewanie. Ktore szczepki przynaymniey teraz nie puszczaią, iuż z nich nic nie będzie, pozwolisz rość dzikim gałązkom, aby się pieńki na daley utrzymały: i cokolwiek w tym miesiącu nie ożyie, umarłe iest. Kora w tym czasie częstokroć pęka się na drzewie, dopilnuy, abyś w czasie poratował.
Teraz czas oczkować w żywe oko drzewa pestkowe, osobliwie koło S. Jana. Niektore wiśnie, trześnie doyrzewaią; więc zbieray do smażenia, i na inne potrzeby; podobnież Roże, poziomki, Truskawki, Porzeczki &c.
Po S. Janie drzewka Morellowe, Brzoskwiniowe powtornie obrzynay dla urodzayności.
W szkołce trawę wykorzeniay, nad korzeniami ziemię zpulchniay, i aby młode roszczki nie ponosiły iakiey szkody, day baczność.
Cudzoziemskie w naczyniach rośliny rozmnażay. Rozmarynowi kwiat obieray. Pomarańczom, Cytrynom zbytnie kwitnąć nie pozwalay. Flance rozmarynowe i inne opielay, i siekaiąc koło nich ziemię spulchniay. Rzeczy wielkiego ciepła potrzebuiące codziennie podlewaiąc, oknami inspektowemi okryway. Rano sadzone, i iuż okwitłe Anemone, Ranunculi wybierz, przesusz i schoway. Robactwo, a osobliwie teraz szkodzące szczypawki wygubiay.
Rozsady ranne przesadzay. Niektore doyrzewaiące nasiona zbieray. Co ma rość w korzenie, iako Rzepa, Kartofle &c: na tym ziele podepc. Przerzuć ziemię drugi raz na Szafran i sadź go. A przy tym wszystkim pielidła i polewania w Ogrodzie nie opuszczay.''')),

('Липень', 'Julius', (349,), _a('''
Обрізувати тепер так само не час, тільки ще окулірують живим вічком. Збирай вишні на різні потреби, а кісточки з них ховай, щоб потім посіяти. Червиві плоди й падалицю збереш і виженеш із них горілку. Не забудь підперти дерева, обтяжені плодами. І добре зробиш, коли покропиш дерева водою, пущеною вгору з насоса, наче дощем.
Уже достигає багато насіння, тож збирай. Якщо озиме невдовзі посієш, дещо цвістиме вже наступного року.
Квіткові цибулини викопай біля Якова: ті, що в лушпинні, просуши, а голі присип землею десь у затінку. Гвоздики розмножуй відсадками.
Біля Маргарити найкорисніше сіяти ріпу, особливо торунську, бранденбурзьку та інші городні сорти.
Біля Якова викопай дозрілу цибулю, а в тій, що лишається в землі, притопчи перо.
Збирай різне насіння з насінників і ховай на майбутні потреби.'''), _a('''
OBrzynanie teraz podobnież nie ma mieysca, tylko się ieszcze czyni oczkowanie w żywe oko. Zbieray Wiśnie na rożne potrzeby, a pestki z nich choway do przyszłego posiania. Owoce robaczywe, i odpadaiące zbierzesz, i wypędzisz z nich wodkę. Drzewom owocem obciążonym dać podpory nie zaniedbay, i dobrze uczynisz, gdy w gorę z sikawki wypuszczoną wodą drzewa skropisz, nakształt deszczu.
Nasion iuż teraz wiele doyrzewa, więc zbieray: z ktorych zimowe wkrotce posiawszy, mieć będziesz niektore iuż w roku przyszłym kwitnące.
Cebulki kwiatowe około S. Jakuba wykopawszy, okryte przesusz, nagie w cienistym gdzie mieyscu ziemią zasyp. Goździki rozmnażay przez odkładanie.
Około S. Małgorzaty naypożyteczniey sieią się rzepy, osobliwie Toruńska, Brandeburska, i inne ich rodzaie ogrodowe.
Około S. Jakuba Cebulę dorosłą wykop, a na drugiey zostawioney ziele podepc.
Nasienia wysadkowe rożne zbieray, i na przyszłe potrzeby choway.''')),

('Серпень', 'Augustus', (349, 350), _a('''
Тепер час окулірувати зерняткові деревця сплячим вічком. Обрізай на деревах водяні пагони. Збирай літні плоди, а те, чого маєш більше, ніж можеш з’їсти свіжим або продати, насуши чи зроби з нього грушевий напій. Плодове насіння ховай, щоб потім посадити. Під кінець місяця стрижи деревні шпалери, альтанки, піраміди тощо. Копай ями, щоб восени були готові садити дерева. Траву над коренями дерев обкопай.
Якщо збираєш насіння цибулинних, посій його. І взагалі в цьому місяці більшість різного насіння вже треба зібрати. Сади квіткові цибулини. Підстригай самшит, лаванду та все, чим обсаджені клумби. Пересаджуй аврикули, вирощені з насіння. Ще розмножуй гвоздики відсадками.
Сій капусту, кольрабі, листову капусту тощо на розсаду, яку ще перед зимою розсадиш.
Сій озимий салат і шпинат. Збирай насіннєві огірки. Майоран можеш зрізати вперше, лишаючи цілим той, що має дати насіння.'''), _a('''
TEraz iest czas oczkowania w martwe oko drzewek ziarnowych. Wodoroszczki na drzewach obcinay. Owoce letnie zbieray, a co masz nad potrzebę zażycia świeżo, albo nad sposobność przedania, ususz, lub zrob z nich gruszecznik. Ziarna owocowe choway do przyszłego sadzenia. Ku końcowi miesiąca obcinay drzewne szpalery, altany, pyramidy &c. Kop doły, aby gotowe były do posadzenia drzew w iesieni. Trawę nad korzeniami drzew odkop.
Jeżeli cebulkowe zbierasz nasienie, posiey go; i w tym miesiącu iuż po większey części nasiona rożne zbierane być muszą. Sadź cebulki kwiatowe. Obrzynay Bukszpan, Lawendę, i czym tylko Rabbaty obsadzone są. Przesadzay z nasienia urosłe Auriculi. Rozmnażay ieszcze Goździki przez odkładanie.
Siey Kapustę, Kalarapę, Jarmuż &c: na rozsadę, ktorą ieszcze przed zimą rozsadzisz.
Siey Sałatę zimową, i Szpinak. Ogurki nasienne zbieray. Maieran pierwszy raz zerznąć możesz, zostawuiąc cały, ktory ma być na nasienie.''')),

('Вересень', 'September', (350, 351), _a('''
Розпуш землю над коренями дерев, а ще краще зробиш, коли змішаєш її з попелом. Тепер знову можеш братися за будь-яке потрібне обрізування й підрізування дерев. Відсаджені деревця та інші рослини відріж від дерева. Збирай сливи, суши й вари повидло. Після Матвія збирай осінні плоди, а якщо маєш їх понад інші потреби, роби яблучний напій. Збирай листя з дерев: одне, перегнивши, піде на добриво, друге на те, щоб на зиму вкрити ніжні рослини. Для цього ж завчасу треба запастися й мохом.
Тепер обробляй землю, яку навесні засієш. Роби грядки під спаржу й артишоки. Висаджуй на насіння різні насінники, як-от моркву, пастернак, листову капусту, савойську капусту, брукву, кольрабі.
Пересаджуй розсаду, посіяну в серпні. Шафран збирай щоранку й щовечора. Сади квіткові цибулини. Якщо якесь насіння минулого місяця не достигло, тепер пильно його допильнуй. Якщо маєш щось викладати дерном, нарізаними пластами, то в цьому місяці найкращий час. Тепер знову найзручніший час розмножувати багаторічні рослини поділом або роздиранням коренів.
У схованку приготуй усе, щоб потім заносити рослини, які там зимуватимуть. Якщо деякі з них ростуть у садовій землі, завчасу посади їх у посудини, щоб у них укорінилися. Ніжніші постав тільки десь під дах, ще не заносячи до схованку. Туберози, що в саду, викопай, просуши й сховай.
Після Михайла починай викопувати городину, зрізати капусту тощо.'''), _a('''
NAd korzeniami drzew spulchniy ziemię, i ieszcze lepiey dogodzisz, gdy zmieszasz z popiołem. Już teraz znowu możesz przedsięwziąść wszelakie potrzebne drzew obcinania, i obrzynania. Odkładane drzewka, i inne rośliny od drzewa oderzniy. Sliwy zbieray, susz, i powidła smaż. Po S. Mateuszu zbieray owoc iesienny, i ieźli go masz nad inne potrzeby, rob iabłecznik. Liścia z drzew zbieray, z tych iedne zgnoione zdadzą się do uprawy ziemi, drugie do nakrycia na zimę zioł pieszczonych, do czego i w mech wcześnie opatrzyć się trzeba.
Uprawuy teraz ziemię, ktora na wiosnę ma być zasiana. Rob zagony szparagowe, karczochowe. Sadź wysadki rożne na nasienie, iako Marchew, Pasternak, Jarmuż, Włoską Kapustę, Brukiew, Kalarapę.
Przesadzay rozsady w Auguście siane. Szafran zbieray co rano i wieczor. Sadź cebulki kwiatowe. Jeżeli w przeszłym miesiącu nasiona ktore nie doyrzały, dopilnuy mocno teraz. Jeżeli co masz wykładać darniną, kopanych taflow ziemnych, masz w tym miesiącu czas naylepszy. Teraz znowu czas naysposobnieyszy rośliny zimotrwałe rozmnażać, przez rozdzielanie lub rozdzieranie korzeni.
W przechowaniu uczyń przygotowanie do wstawiania potym zimochowkow; i ieżeli ktore są w ogrodowey ziemi, powsadzay wcześnie w naczynia, aby się w nich umocowały. Delikatnieysze Zimochowki postawisz tylko gdzie pod dach, nie wnosząc ieszcze do schowania. Tuberozy, ktore są w ogrodzie wykopiesz, przesuszysz i schowasz.
Po S. Michale zaczniy wykopywać Ogrodowiny, ścinać kapusty &c:''')),

('Жовтень', 'October', (352, 353), _a('''
Відкопавши землю над коренями дерев і не зачепивши їх, залиш так аж до морозів. У дерев, яким зима небезпечна, як-от абрикосів, персиків тощо, потроху дедалі більше обривай листя. Біля Терези збирай зимові груші та яблука. Роби яблучні напої, якщо маєш багато плодів.
Під кінець місяця пересаджуй щепи, дички та різні дерева, які скидають на зиму листя. Сади дерева для шпалер. Ліщину розмножуй відсадками. Пересаджуй барбарис, аґрус, порічки, малину тощо. Сій насіння на живоплоти, а також насіння дерев, і плодових, і диких.
Де лише помітиш купки яєць майбутніх гусениць, винищуй: цим значною мірою запобіжиш лихові надалі.
Збирай листя дерев, частину на перегній, частину про запас, щоб укривати ніжні рослини взимку.
В городі на початку цього місяця прибери слабку городину, а з витривалішої ту, яку маєш спожити за зиму. Те, що зберігатимеш в ямах, льохах тощо, дивись, щоб лежало сухо. Цвітну капусту, броколі тощо викопай і віднеси в безпечне місце. Артишоки в саду обгорни землею, але ще не засипай зовсім. Квась капусту й буряки, збирай лісові яблука. Розпушуй і обробляй землю під весняну сівбу.
Сій різну городину й рослини, насіння яких не боїться зими. Очисть ями з гнойових парників і приготуй доброї землі, щоб свого часу взяти її в парник.
Стережися пересаджувати в саду трав’янисті рослини, бо тепер мало що вкорінюється. Проте, якщо ще маєш квіткові цибулини, можеш посадити.
Лимони, помаранчі та інші ніжні рослини тримай уже в схованку і в погожі дні відчиняй їм вікна. Гвоздикам, левкоям, жовтим фіалкам, розмарину спершу дай витримати кілька приморозків, перш ніж занести до схованку. Виноград пересаджуй, а обкопавши, обсипай землею. Квітники очисть від стебел, бур’яну й сухих прутів.'''), _a('''
ODkopawszy ziemię nad korzeniami drzew, bez ich naruszenia, zostaw tak aż ku mrozom. Drzewom na zimę niebespiecznym, Morellom, Brzoskwiniom &c: po trosze coraz liście obieray. Około S. Teressy zbieray gruszki i iabłka zimowe. Rob iabłeczniki, ieźli wiele masz owocow.
Ku końcowi miesiąca, przesadzay szczepy, płonki, i rożne drzewa liście na zimę utracaiące. Sadź drzewa na szpalery. Orzechy laskowe przez odczochy rozmnoż. Przesadzay Berberys, Agrest, Porzeczki, Maliny &c. Siey ziarna na żywe płoty, oraz drzew tak owocowych iako i dzikich.
Gdziekolwiek postrzeżesz kupki iaiec przyszłych liszek, wytracay, zapobieżysz przez to znacznie złemu na potym.
Zbieray liście drzewne, częścią na zgnoienie, częścią dla zasobu nakrycia rzeczy pieszczonych przez zimę.
W Ogrodzie kuchennym w początku tego miesiąca, wybierz słabe ogrodowiny, iako i z trwalszych te, ktore przez zimę masz wypotrzebować; ktore przechowasz w dołach, sklepach &c: patrzay aby się sucho stało. Kalafiory, Brokoli &c: wykopawszy, zanieś na bespieczne mieysce. Karczochy obsyp w Ogrodzie ziemią, iednak nie ze wszystkim ieszcze zasypuiąc. Kwaś Kapustę, Buraki, leśne iabłka zbieray. Ziemię spulchniay i uprawiay, do zasiania na wiosnę.
Siey rożne ogrodowiny i rośliny, ktorych nasienie zimy się nie boi. Z Inspektow gnoiowych doły uprzątniy: i przygotuy dobrey ziemi, abyś iey w czasie mogł zażyć do inspektu.
Roślin zielnych przesadzania wystrzegay się w ogrodzie, teraz się bowiem rzadko co wkorzeni: ieźli iednak ieszcze masz cebulki kwiatowe, możesz posadzić.
Cytryny, Pomarańcze, i inne pieszczone rzeczy, trzymay iuż w przechowaniu, i w piękne dni okna dla nich otwieray. Goździkom, Lewkoniom, Fiałkom żołtym, Rozmarynowi pozwol pierwey zkilka wytrzymać przymrozkow, nim do schowania wstawisz. Wino przesadzay, okopawszy ziemią obsypuy. Pola kwiatowe oczyść z łodyg, chwastu i suchych prętow.''')),

('Листопад', 'November', (353, 354), _a('''
Поки не перешкодить сувора зима, можеш пересаджувати різні дерева й кінчати коло них торішньомісячні роботи. Відгорнуту над коренями землю застели гноєм, а самі деревця обмотай соломою. Якщо ще вдасться, копай ями під дерева, які будеш садити.
Якщо морозна зима починається без снігу, вкрий свої рослини в саду мохом, листям або гороховинням. Не забудь укрити спаржу й артишоки.
Заглядай до городніх ям, щоб не мати шкоди. У великі холоди постарайся, щоб збережене мало дуже легке тепло, а якщо рослинам треба поливання, поливай, але дуже обережно.'''), _a('''
DOpoki twarda zima nie przeszkodzi, drzewa rożne przesadzać możesz, i kończyć roboty przeszłomiesięczne około drzew. Ogrzebaną nad korzeniami ziemię zaściel gnoiem, a same drzewka uwiń w słomę. Jeżeli się ieszcze da, kop doły na drzewa sadzone być maiące.
Jeżeli mroźna zima bez śniegow poczyna, okryi swoie rośliny w ogrodzie mchem, liściami lub grochowinami. Nie zapomniy okryć szparagi i karczochy.
Do dołow warzywnych zagląday, abyś nie ponosił szkody. W duże zimna staray się przechowanym rzeczom o bardzo wolne ciepło, i ieżeli podlewania potrzebuią, czyń go, lecz bardzo ostrożnie.''')),

('Грудень', 'December', (354,), _a('''
У цьому місяці в саду нема чого робити, треба тільки пильнувати, щоб дерева не зазнали шкоди від вітрів, кіз і зайців. Переглядай збережені плоди. Пильно стеж за рослинами в схованку. Вози гній на купи, якщо треба. Якщо зима загрожує бути лютішою за звичайну, укутай рослини в саду тепліше.
Оце коротко й усі загальні нагадування. Про самі роботи дізнаєшся, читаючи цю книжку. Не можна гадати, що тут усе докладно описано, бо багато чого, крім того, покажуть час і старанність. А проте й ці нагадування, гадаю, можуть стати в пригоді.'''), _a('''
W Tym miesiącu niema co czynić w ogrodzie, przypilnować tylko trzeba, aby drzewa od wiatrow, koz, i zaięcy nie miały szkody. Owoce w przechowaniu przegląday. Na przechowane rośliny miey czułe oko. Gnoie woź na kupy, ieźli potrzeba. Jeżeli zima nad zwyczaynie grozi, przyday rzeczom w ogrodzie większego otulenia.
I te to są w krotkości powszechne przypomnienia; roboty okażą się z czytania tey Książki. Nie można mniemać, że tu wszystko ściśle opisane iest; wiele bowiem, procz tego czas i pilność pokaże. Z tym wszystkim, i te przypomnienia mogą, mniemam, być wygodne.''')),
]

VSTUP = (
    'Мені здалося, що я зробив би річ дуже зручну, якби коротко зібрав ці роботи й, розклавши нагадування про них на відповідні пори, уклав щось на зразок календаря, заглянувши в який кожен міг би легко зрозуміти, за яку роботу братися в ту чи іншу пору. З цим наміром я й поділив їх на місяці.',
    'ZDawało mi się, iżbym uczynił rzecz bardzo wygadzaiącą, gdybym te roboty zebrawszy krotko, i ich przypomnienie podzieliwszy na przyzwoite czasy, ułożył nakształt Kalendarza, w ktorymby się rozpatruiąc, każdy mógł łatwo pomiarkować, ktorą w tym a w tym czasie ma przedsięwziąść robotę. Tym więc umysłem podzieliłem to na miesiące.')


def _arkush(e, n, pidpys, dribne, alt, kl=''):
    return ('<figure class="s-calp%s"><a href="%s?page=%d" data-hr="%s?page=%d"><img src="%s" width="330" height="573" alt="%s" loading="lazy" decoding="async"></a>'
            '<figcaption><b>%s</b><small>%s</small></figcaption></figure>') % (kl, storinka(n, 960), n, FAIL, n, storinka(n, 330), e(alt), e(pidpys), e(dribne))


def kalendar(e):
    knopky = ''.join('<button type="button" data-m="%d" aria-pressed="false" aria-controls="kl%d">%s</button>' % (i, i, m) for i, (m, _, _, _, _) in enumerate(ROK))
    pan = ''
    for i, (m, lat, st, u, p) in enumerate(ROK):
        ark = ''.join(_arkush(e, n, '%s, с. %d' % (m, n - 12), 'Клюк, том І, Варшава, 1777', 'Сторінка %d книжки Клюка, старий польський друк' % (n - 12)) for n in st)
        pan += ('<article class="s-calm" id="kl%d" data-m="%d" aria-labelledby="h-kl%d"><div class="s-calt"><h3 id="h-kl%d">%s <i lang="la">%s</i></h3>%s'
                '<details><summary>Оригінал польською</summary><div lang="pl">%s</div></details></div><div class="s-cals">%s</div></article>') % (
            i, i, i, i, m, lat, ''.join('<p>%s</p>' % e(x) for x in u), ''.join('<p>%s</p>' % e(x) for x in p), ark)
    return ('<div class="s-calh"><div class="p-tx"><p>Кшиштоф Клюк, священник і природознавець із Цехановця, 1777 року видав у Варшаві книжку про дерева, городні рослини й сади. Надрукувала її друкарня піарів. У кінці першого тому є календар садових робіт на всі дванадцять місяців.</p>'
            '<p>В описі бібліотеки монастиря 1805 року записано Клюка 1777 року в трьох томах. Чи працював дубровицький садівник саме за цим календарем, із документів не видно. Нижче весь календар українською, з оригіналом під кожним місяцем.</p>'
            '<blockquote><p>%s</p><footer>Клюк перед календарем, с. 329</footer></blockquote><details><summary>Оригінал польською</summary><p lang="pl">%s</p></details></div>%s</div>'
            '<div class="s-calb" role="group" aria-label="Місяць">%s<button type="button" data-m="all" aria-pressed="false">Увесь рік</button></div><div class="s-calw">%s</div>'
            '<p class="s-cald">Дні святих, за якими Клюк рахує строки: Маргарита в середині липня, Яків 25 липня, Іван 24 червня, Матвій 21 вересня, Михайло 29 вересня, Тереза 15 жовтня.</p>') % (
        e(VSTUP[0]), e(VSTUP[1]), _arkush(e, 5, 'Титульний аркуш', 'Варшава, друкарня піарів, 1777', 'Титульний аркуш книжки Клюка про рослини з гравюрою троянд', ' s-calp-t'), knopky, pan)
