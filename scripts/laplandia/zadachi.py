#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Задачите за „Сиянието над Лапландия“ — преговор на Unit 1, 5. клас.

Всяка задача тук идва от ИСТИНСКА сгрешена задача в таблото: 173
сгрешени от 270 решени, в четири домашни по Unit 1. Нищо не е измислено
за красота — изреченията, а при подреждането и самият разбъркан ред, са
тези, които детето е дало.

Десет спирки в снежна Лапландия. Всяка има свой вид взаимодействие, за
да не е десет пъти едно и също:

  imam    Чувалите на елените      избор · have got / has got
  tozi    Близо и далече           избор · this / that / these / those
  ima     Какво има в селото       избор · there is / there are
  nqkoi   Следи в снега            избор · some / any
  sovata  Совата пита              избор · въпросителни думи
  most    Мостът от думи           избор · and / or / but
  lupa    Снежната лупа            щракни СГРЕШЕНАТА дума
  sheina  Натовари шейната         щракни думите по ред
  karta   Картата на градчето      щракни сградата на картата
  ranica  Раницата и гостите       избор · речникът на юнита

ПРАВИЛОТО е по-важно от отговора. Всяка задача носи поле `pravilo` —
кратко описание на граматичната обстановка (число, лице, утвърдително
или въпрос, близо или далече). scripts/check_laplandia.py НЕ чете
полето `otgovor`: той извежда отговора наново от `pravilo` и чак тогава
сверява. Така един сбъркан отговор тук не може да мине тихо.
"""

# ── спирка 1 · have got ──────────────────────────────────────────────
#  Калина сбърка и шестте: „I has got“, „She have got“, „They hasn't“,
#  „Have Tom got“, „We has got“, „Have your sister got“.
#  pravilo: ('imam', число на подлога, вид на изречението)
IMAM = [
    dict(id='imam-1', predi='I', sled='a new backpack.',
         pravilo=('imam', 'mn', 'tv'),
         zashto='I, you, we, they → <b>have got</b>. Само he, she, it и едно '
                'нещо вземат has got.'),
    dict(id='imam-2', predi='She', sled='two brothers.',
         pravilo=('imam', 'ed', 'tv'),
         zashto='She е един човек → <b>has got</b>. Броят на братята няма '
                'значение: глаголът слуша подлога.'),
    dict(id='imam-3', predi='They', sled='a pet.',
         pravilo=('imam', 'mn', 'otr'),
         zashto='They са повече от един → <b>haven’t got</b>. В отрицанието '
                'формата си остава същата, само се прибавя n’t.'),
    dict(id='imam-4', predi='', sled='Tom got a mobile phone?',
         pravilo=('imam', 'ed', 'vup'),
         zashto='Tom е един човек → <b>Has</b> Tom got…? При въпрос have/has '
                'излиза отпред, но пак слуша подлога.'),
    dict(id='imam-5', predi='Those students', sled='some new books.',
         pravilo=('imam', 'mn', 'tv'),
         zashto='Students са много → <b>have got</b>. Думата students завършва '
                'на -s: това е множествено число, не трето лице.'),
    dict(id='imam-6', predi='', sled='your sister got any interesting books?',
         pravilo=('imam', 'ed', 'vup'),
         zashto='Your sister е един човек → <b>Has</b> your sister got…? '
                'Your не променя нищо — важна е сестрата.'),
]

# ── спирка 2 · this / that / these / those ───────────────────────────
#  „This books are“, „Those car is“, „These is my shoes“,
#  „This shoes are cheap, but those shoes is“.
#  pravilo: ('tozi', близо?, число)   или   ('svurzka', число)
TOZI = [
    dict(id='tozi-1', predi='', sled='books are very interesting.',
         pravilo=('tozi', True, 'mn'), kartina='blizo-mn',
         zashto='Книгите са тук, в ръцете ми, и са повече от една → '
                '<b>These</b> books.'),
    dict(id='tozi-2', predi='', sled='car is very expensive.',
         pravilo=('tozi', False, 'ed'), kartina='dalech-ed',
         zashto='Колата е там, далече, и е една → <b>That</b> car.'),
    dict(id='tozi-3', predi='', sled='book is interesting.',
         pravilo=('tozi', True, 'ed'), kartina='blizo-ed',
         zashto='Една книга, тук при мен → <b>This</b> book.'),
    dict(id='tozi-4', predi='', sled='are my shoes.',
         pravilo=('tozi', False, 'mn'), kartina='dalech-mn',
         zashto='Обувките са там, далече, и са чифт → <b>Those</b> are my shoes.'),
    dict(id='tozi-5', predi='These', sled='my new shoes.',
         pravilo=('svurzka', 'mn'),
         zashto='These е множествено число → <b>are</b>. Shoes също са '
                'повече от едно; is никога не върви с these.'),
    dict(id='tozi-6', predi='That car', sled='very expensive.',
         pravilo=('svurzka', 'ed'),
         zashto='That car е едно нещо → <b>is</b>. Сравни: those cars are.'),
]

# ── спирка 3 · there is / there are ──────────────────────────────────
#  Осем от най-упоритите ѝ грешки: „There are a nice park“,
#  „There is three cafés“, „There aren't a train station“,
#  „There isn't any restaurants“, „Is there any parks“,
#  „Are there a good restaurant“, „There is some beautiful parks“,
#  „there aren't a sports centre“.
#  pravilo: ('ima', число на нещото, вид)
IMA = [
    dict(id='ima-1', predi='', sled='a nice park near my house.',
         pravilo=('ima', 'ed', 'tv'),
         zashto='A nice park — един парк → <b>There is</b>. Думата „a“ отпред '
                'винаги значи едно.'),
    dict(id='ima-2', predi='', sled='three cafés in my town.',
         pravilo=('ima', 'mn', 'tv'),
         zashto='Three cafés — три кафенета → <b>There are</b>. Числото казва '
                'всичко.'),
    dict(id='ima-3', predi='', sled='a train station here.',
         pravilo=('ima', 'ed', 'otr'),
         zashto='Една гара → <b>There isn’t</b>. Отрицанието не променя числото.'),
    dict(id='ima-4', predi='', sled='any restaurants near the school.',
         pravilo=('ima', 'mn', 'otr'),
         zashto='Restaurants са много → <b>There aren’t</b>. А след отрицание '
                'идва any, не some.'),
    dict(id='ima-5', predi='', sled='any parks near your house?',
         pravilo=('ima', 'mn', 'vup'),
         zashto='Parks са много → <b>Are there</b>…? При въпрос is/are скача '
                'пред there.'),
    dict(id='ima-6', predi='', sled='a good restaurant near the train station?',
         pravilo=('ima', 'ed', 'vup'),
         zashto='A good restaurant — един ресторант → <b>Is there</b>…?'),
    dict(id='ima-7', predi='', sled='some beautiful parks near my school.',
         pravilo=('ima', 'mn', 'tv'),
         zashto='Parks са много → <b>There are</b>. Думата some не е число, '
                'гледай съществителното.'),
]

# ── спирка 4 · some / any ────────────────────────────────────────────
#  „There are any good shops“, „Are there some cinemas“,
#  „Have you got some cousins“, „We've got any books“,
#  „Are there some cafés“, „There aren't some nice park“.
#  pravilo: ('nqkoi', вид)
NQKOI = [
    dict(id='nqkoi-1', predi='There are', sled='good shops in the city centre.',
         pravilo=('nqkoi', 'tv'),
         zashto='Изречението твърди нещо → <b>some</b>. Any тук е грешка.'),
    dict(id='nqkoi-2', predi='Are there', sled='cinemas in your town?',
         pravilo=('nqkoi', 'vup'),
         zashto='Това е въпрос → <b>any</b>.'),
    dict(id='nqkoi-3', predi='Have you got', sled='cousins?',
         pravilo=('nqkoi', 'vup'),
         zashto='Пак въпрос → <b>any</b>. Няма значение, че е с have got.'),
    dict(id='nqkoi-4', predi='We’ve got', sled='interesting books.',
         pravilo=('nqkoi', 'tv'),
         zashto='Твърдим, че имаме книги → <b>some</b>.'),
    dict(id='nqkoi-5', predi='There aren’t', sled='cafés near the station.',
         pravilo=('nqkoi', 'otr'),
         zashto='Отрицание → <b>any</b>. Запомни двойката: some в +, any в ? и −.'),
]

# ── спирка 5 · въпросителните думи ───────────────────────────────────
#  „What is your best friend?“, „What is your favourite singer?“,
#  „Who nationality are you?“ — и „Who is your best friend from?“.
#  pravilo: ('vupros', за какво пита)
SOVATA = [
    dict(id='sov-1', predi='', sled='is your best friend?',
         pravilo=('vupros', 'chovek'),
         zashto='Най-добрият приятел е <b>човек</b> → Who. What пита за нещо, '
                'не за човек.'),
    dict(id='sov-2', predi='', sled='is your favourite singer?',
         pravilo=('vupros', 'chovek'),
         zashto='Певецът също е човек → <b>Who</b>.'),
    dict(id='sov-3', predi='', sled='nationality are you?',
         pravilo=('vupros', 'neshto'),
         zashto='Националността е <b>нещо</b>, а не човек → What nationality. '
                'Сравни: Who are you? → името.'),
    dict(id='sov-4', predi='', sled='are you from?',
         pravilo=('vupros', 'mqsto'),
         zashto='From пита откъде, тоест за <b>място</b> → Where.'),
    dict(id='sov-5', predi='', sled='restaurants are there in your town?',
         pravilo=('vupros', 'broi'),
         zashto='Пита за <b>брой</b> → How many. И внимавай: след How many '
                'думата е в множествено число — restaurants, не restaurant.'),
]

# ── спирка 6 · and / or / but ────────────────────────────────────────
#  „I've got a phone, and I haven't got a tablet“ (вместо but),
#  „I can speak English or Bulgarian“ (вместо and), и двете без отговор.
#  pravilo: ('most', каква връзка)
MOST = [
    dict(id='most-1', predi='I like football', sled='basketball.',
         pravilo=('most', 'subira'),
         zashto='Харесвам и двете → <b>and</b> събира.'),
    dict(id='most-2', predi='I’ve got a phone,', sled='I haven’t got a tablet.',
         pravilo=('most', 'obratno'),
         zashto='Имам едно, но НЕ другото — двете половини се спорят → '
                '<b>but</b>.'),
    dict(id='most-3', predi='I can speak English', sled='Bulgarian.',
         pravilo=('most', 'subira'),
         zashto='Говоря и двата езика → <b>and</b>. Or би значило, че само '
                'един от двата.'),
    dict(id='most-4', predi='My phone is old,', sled='it is very good.',
         pravilo=('most', 'obratno'),
         zashto='Старо, а въпреки това добро → <b>but</b>.'),
    dict(id='most-5', predi='Is your bag red', sled='blue?',
         pravilo=('most', 'izbor'),
         zashto='Избери едното от двете → <b>or</b>.'),
]

# ── спирка 7 · хвани сгрешената дума ─────────────────────────────────
#  ТАЗИ спирка не е за граматиката, а за самата задача. В таблото се
#  вижда, че Калина е посочвала по ДВЕ случайни думи („They a“,
#  „She two“, „a backpack“) — тоест не е разбрала, че се щрака ЕДНА
#  сгрешена дума. Затова спирката започва с решен пример.
#
#  Коя дума е сгрешена НЕ е написано тук: scripts/check_laplandia.py го
#  извежда сам, като сравни двете изречения дума по дума.
LUPA = [
    dict(id='lupa-0', primer=True,
         izr='She have got two brothers.',
         vqrno='She has got two brothers.',
         zashto='She е един човек, затова трябва has got. Сгрешената дума е '
                'една — <b>have</b>. Щраква се само тя.'),
    dict(id='lupa-1',
         izr='These is my new shoes.',
         vqrno='These are my new shoes.',
         zashto='These е множествено число → are. Самото These е вярно, '
                'сбъркан е глаголът.'),
    dict(id='lupa-2',
         izr='How many swimming pool are there in the holiday park?',
         vqrno='How many swimming pools are there in the holiday park?',
         zashto='След How many съществителното е в множествено число → pools.'),
    dict(id='lupa-3',
         izr='There is three cafés in my town.',
         vqrno='There are three cafés in my town.',
         zashto='Three cafés са повече от едно → There are.'),
    dict(id='lupa-4',
         izr='Those car is very expensive.',
         vqrno='That car is very expensive.',
         zashto='Car е една кола → That. Тук глаголът is е верният, сбъркана '
                'е показателната дума.'),
    dict(id='lupa-5',
         izr='Who is your best friend from?',
         vqrno='Who is your best friend?',
         zashto='Who вече пита за човека. Думата from е излишна — тя се пита '
                'с Where are you from?'),
    dict(id='lupa-6',
         izr='I am from Brazil and I am Brazilian, but my friend is '
             'from Japan and he is Japan.',
         vqrno='I am from Brazil and I am Brazilian, but my friend is '
               'from Japan and he is Japanese.',
         zashto='Brazil → Brazilian, значи Japan → <b>Japanese</b>. Първото '
                'Japan е държавата и е вярно; сбъркано е второто, за човека.'),
    dict(id='lupa-7',
         izr='There are some shops in my town, but there isn’t any cafés.',
         vqrno='There are some shops in my town, but there aren’t any cafés.',
         zashto='Cafés са много → there aren’t. Първата половина е вярна.'),
]

# ── спирка 8 · натовари шейната ──────────────────────────────────────
#  Разбърканият ред НЕ е измислен: това е редът, в който Калина е
#  подредила думите. Тоест тя оправя точно своята грешка.
SHEINA = [
    dict(id='she-1', otgovor='There are some good restaurants.',
         razburkano=['There', 'are', 'good', 'some', 'restaurants'],
         zashto='Прилагателното стои плътно пред съществителното: some <b>good '
                'restaurants</b>. Some идва преди него.'),
    dict(id='she-2', otgovor='What is your favourite sport?',
         razburkano=['What', 'your', 'is', 'favourite', 'sport'],
         zashto='При въпрос глаголът е веднага след въпросителната дума: '
                'What <b>is</b> your…'),
    dict(id='she-3', otgovor='How many restaurants are there?',
         razburkano=['How', 'many', 'are', 'there', 'restaurants'],
         zashto='How many + съществително в множествено число, и чак после '
                'are there.'),
    dict(id='she-4', otgovor='How many swimming pools are there in the hotel?',
         razburkano=['How', 'many', 'swimming', 'pools', 'there', 'are',
                     'in', 'the', 'hotel'],
         zashto='Във въпрос е <b>are there</b>, не „there are“. В отговора '
                'се обръща: There are five.'),
    dict(id='she-5', otgovor='I’ve got a brother, but I haven’t got a sister.',
         razburkano=['I', 'haven’t', 'got', 'a', 'brother,', 'but', 'I’ve',
                     'got', 'a', 'sister'],
         zashto='Първо какво ИМАМ, после с but какво НЯМАМ: <b>I’ve got a '
                'brother, but I haven’t got a sister.</b> Разменят ли се '
                'двете половини, изречението казва точно обратното.'),
    dict(id='she-6', otgovor='There aren’t any cafés, but there are some restaurants.',
         razburkano=['aren’t', 'There', 'any', 'cafés,', 'but', 'are',
                     'there', 'some', 'restaurants'],
         zashto='Това е твърдение, не въпрос: <b>there are</b>. „Are there“ '
                'щеше да го направи въпрос в средата на изречението.'),
]

# ── спирка 9 · картата на снежното градче ────────────────────────────
#  Целият речник „места в града“ е останал БЕЗ отговор — и в двете
#  предавания. Тук не се пише, а се щрака сградата на картата.
#
#  Всяко описание трябва да пасва на точно ЕДНА от дванайсетте сгради:
#  това го проверява scripts/check_laplandia.py със своя си списък.
KARTA = [
    dict(id='kar-1', duma='library', prevod='библиотека',
         opisanie='You can borrow books from this place.'),
    dict(id='kar-2', duma='cinema', prevod='кино',
         opisanie='You go here to watch films.'),
    dict(id='kar-3', duma='café', prevod='кафене',
         opisanie='You can have coffee, tea or a snack here.'),
    dict(id='kar-4', duma='restaurant', prevod='ресторант',
         opisanie='You can eat lunch or dinner here.'),
    dict(id='kar-5', duma='hotel', prevod='хотел',
         opisanie='People can stay here when they are on holiday.'),
    dict(id='kar-6', duma='shop', prevod='магазин',
         opisanie='You can buy many different things here, in one building.'),
    dict(id='kar-7', duma='market', prevod='пазар',
         opisanie='People come here to buy fruit and vegetables from '
                  'different sellers.'),
    dict(id='kar-8', duma='park', prevod='парк',
         opisanie='This is a green area where people can walk, play or relax.'),
    dict(id='kar-9', duma='theatre', prevod='театър',
         opisanie='You can watch a play here, with real actors on a stage.'),
    dict(id='kar-10', duma='train station', prevod='жп гара',
         opisanie='You can take a train from this place.'),
    dict(id='kar-11', duma='bridge', prevod='мост',
         opisanie='This structure helps people or cars cross a river.'),
    dict(id='kar-12', duma='monument', prevod='паметник',
         opisanie='It is built to remember an important person or event.'),
]

# ── спирка 10 · раницата и гостите ───────────────────────────────────
#  Останалият речник: двете най-трудни места (без отговор и в двата
#  пъти), предметите, националностите и прилагателните.
#  pravilo: ('duma', групата) — за да се провери със свой списък.
RANICA = [
    dict(id='ran-1', opisanie='There can be many of these in one big building. '
                              'People live in them.',
         otgovor='flats', izbori=['flats', 'hotels', 'houses'],
         pravilo=('duma', 'mesta'),
         zashto='Жилища в една голяма сграда → <b>flats</b>. Hotel е за гости, '
                'house е самостоятелна къща.'),
    dict(id='ran-2', opisanie='You can go here to play football, basketball '
                              'or other sports.',
         otgovor='sports centre', izbori=['sports centre', 'park', 'stadium'],
         pravilo=('duma', 'mesta'),
         zashto='Сграда за много спортове → <b>sports centre</b>. В парка не '
                'се играе баскетбол на закрито.'),
    dict(id='ran-3', opisanie='You use this to call someone, send messages '
                              'and take photos.',
         otgovor='mobile phone', izbori=['mobile phone', 'camera', 'computer'],
         pravilo=('duma', 'predmeti'),
         zashto='И звъни, и праща съобщения, и снима → <b>mobile phone</b>.'),
    dict(id='ran-4', opisanie='You use this only to take photographs.',
         otgovor='camera', izbori=['camera', 'mobile phone', 'television'],
         pravilo=('duma', 'predmeti'),
         zashto='Само за снимане → <b>camera</b>.'),
    dict(id='ran-5', opisanie='You carry books and other things in this.',
         otgovor='bag', izbori=['bag', 'book', 'box'],
         pravilo=('duma', 'predmeti'),
         zashto='Носиш нещата в нея → <b>bag</b>. (Раницата е backpack.)'),
    dict(id='ran-6', opisanie='A person from Spain is …',
         otgovor='Spanish', izbori=['Spanish', 'Spain', 'Spainish'],
         pravilo=('duma', 'narodi'),
         zashto='Държавата е Spain, човекът е <b>Spanish</b>.'),
    dict(id='ran-7', opisanie='A person from Japan is …',
         otgovor='Japanese', izbori=['Japanese', 'Japan', 'Japanish'],
         pravilo=('duma', 'narodi'),
         zashto='Държавата е Japan, човекът е <b>Japanese</b>. Точно това '
                'изречение беше сгрешено.'),
    dict(id='ran-8', opisanie='A person from the UK is …',
         otgovor='British', izbori=['British', 'Britain', 'Englandish'],
         pravilo=('duma', 'narodi'),
         zashto='От Обединеното кралство → <b>British</b>.'),
    dict(id='ran-9', opisanie='Cairo is the capital of this country.',
         otgovor='Egypt', izbori=['Egypt', 'Egyptian', 'Spain'],
         pravilo=('duma', 'narodi'),
         zashto='Търси се ДЪРЖАВАТА → <b>Egypt</b>. Egyptian е човекът или '
                'прилагателното.'),
    dict(id='ran-10', opisanie='The opposite of expensive.',
         otgovor='cheap', izbori=['cheap', 'small', 'old'],
         pravilo=('duma', 'prilagatelni'),
         zashto='Скъпо ↔ <b>cheap</b>.'),
    dict(id='ran-11', opisanie='The opposite of fast.',
         otgovor='slow', izbori=['slow', 'bad', 'cheap'],
         pravilo=('duma', 'prilagatelni'),
         zashto='Бързо ↔ <b>slow</b>.'),
    dict(id='ran-12', opisanie='The opposite of popular.',
         otgovor='unpopular', izbori=['unpopular', 'bad', 'interesting'],
         pravilo=('duma', 'prilagatelni'),
         zashto='Popular с un- отпред → <b>unpopular</b>. Un- обръща думата.'),
    dict(id='ran-13', opisanie='Something that makes you want to know more.',
         otgovor='interesting', izbori=['interesting', 'expensive', 'slow'],
         pravilo=('duma', 'prilagatelni'),
         zashto='Кара те да искаш още → <b>interesting</b>.'),
]

#  Дванайсетте сгради на картата, подредени както стоят в рисунката.
#  Всяка има по една задача — проверката го сверява.
SGRADI = ['park', 'library', 'cinema', 'theatre', 'café', 'restaurant',
          'hotel', 'shop', 'market', 'train station', 'bridge', 'monument']

SPIRKI = [
    dict(kod='imam', ime='Чувалите на елените', kratko='have got',
         scena='elen', vid='izbor',
         vodach='Елените носят чували с подаръци, но на етикетите липсват '
                'думи. Кой какво има?',
         pravilo='I · you · we · they → <b>have got</b><br />'
                 'he · she · it · един човек → <b>has got</b>',
         zadachi=IMAM),
    dict(kod='tozi', ime='Близо и далече', kratko='this / these',
         scena='zaek', vid='izbor',
         vodach='Едно зайче е до теб в снега, други две са при далечните '
                'борове. За кое говориш?',
         pravilo='тук, едно → <b>this</b> · тук, повече → <b>these</b><br />'
                 'там, едно → <b>that</b> · там, повече → <b>those</b>',
         zadachi=TOZI),
    dict(kod='ima', ime='Какво има в селото', kratko='there is / are',
         scena='selo', vid='izbor',
         vodach='Селото е малко и в него има само няколко неща. Кажи какво '
                'има и какво няма.',
         pravilo='едно нещо → <b>there is</b> / <b>there isn’t</b> / '
                 '<b>Is there…?</b><br />'
                 'повече неща → <b>there are</b> / <b>there aren’t</b> / '
                 '<b>Are there…?</b>',
         zadachi=IMA),
    dict(kod='nqkoi', ime='Следи в снега', kratko='some / any',
         scena='sledi', vid='izbor',
         vodach='В снега има следи, но не се вижда чии. Кога се казва some и '
                'кога any?',
         pravilo='твърдя нещо (+) → <b>some</b><br />'
                 'питам (?) или отричам (−) → <b>any</b>',
         zadachi=NQKOI),
    dict(kod='sovata', ime='Совата пита', kratko='Who · What · Where',
         scena='sova', vid='izbor',
         vodach='Снежната сова знае всичко, но първо иска да я питаш с '
                'вярната дума.',
         pravilo='човек → <b>Who</b> · нещо → <b>What</b><br />'
                 'място → <b>Where</b> · брой → <b>How many</b> + мн. ч.',
         zadachi=SOVATA),
    dict(kod='most', ime='Мостът от думи', kratko='and / or / but',
         scena='most', vid='izbor',
         vodach='Мостът над замръзналата река е от три ледени дъски. Всяка '
                'свързва по различен начин.',
         pravilo='<b>and</b> събира · <b>or</b> дава избор · '
                 '<b>but</b> казва обратното',
         zadachi=MOST),
    dict(kod='lupa', ime='Снежната лупа', kratko='хвани грешката',
         scena='lupa', vid='lupa',
         vodach='Във всяко изречение е сбъркана ЕДНА дума. Щракни само нея — '
                'не две, не цялото изречение.',
         pravilo='Първо намери подлога. После виж дали глаголът му пасва. '
                 '<b>Подлогът командва глагола.</b>',
         zadachi=LUPA),
    dict(kod='sheina', ime='Натовари шейната', kratko='подреди думите',
         scena='sheina', vid='red',
         vodach='Думите са паднали в снега. Щракай ги по ред, докато '
                'изречението застане на мястото си.',
         pravilo='твърдение: подлог → глагол → останалото<br />'
                 'въпрос: глаголът изскача пред подлога',
         zadachi=SHEINA),
    dict(kod='karta', ime='Картата на градчето', kratko='места в града',
         scena='karta', vid='karta',
         vodach='Прочети описанието и щракни сградата на картата. Щом '
                'познаеш, прозорците ѝ светват.',
         pravilo='Дванайсет сгради, дванайсет описания — всяко пасва на '
                 'точно една.',
         zadachi=KARTA),
    dict(kod='ranica', ime='Раницата и гостите', kratko='речникът',
         scena='ranica', vid='izbor',
         vodach='В хижата пристигат гости от цял свят и разтварят раниците '
                'си. Познай думата по описанието.',
         pravilo='Държава ≠ народност: Spain → <b>Spanish</b>, '
                 'Japan → <b>Japanese</b>, the UK → <b>British</b>',
         zadachi=RANICA),
]
