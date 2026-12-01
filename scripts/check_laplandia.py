#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сверява „Сиянието над Лапландия“ — artefakti/urok_5_laplandia.html.

Правилото е същото като при другите уроци: НИЩО не се вярва наготово.

Четири независими пътя:

 1. ПРАВИЛАТА НАНОВО. scripts/laplandia/otgovori.py изкарва отговорите
    от таблица по правилото. Тук те се изкарват ВТОРИ ПЪТ и по друг
    път — от самото изречение: кой е подлогът, в какво число е, с какво
    започва втората половина, завършва ли на въпросителна. Двата
    отговора трябва да съвпаднат. Сбърка ли единият, другият го хваща.

 2. ТАБЛОТО. Долу стоят изреченията от анализа такива, каквито са —
    и сгрешените, и верните. Проверява се:
      · никоя задача не поднася като вярно изречение, което таблото
        изрично отбелязва като сгрешено;
      · всяко изречение в „Снежната лупа“ е ИСТИНСКА нейна грешка и
        поправката му е точно тази от таблото;
      · разбърканият ред в „Натовари шейната“ е редът, който тя е дала.

 3. ЕКРАНЪТ. Задачите се четат ОБРАТНО от готовия HTML — от блока с
    данните и от самата рисунка на картата — и се сверяват наново. Така
    се лови разминаване между проверените задачи и показаните.

 4. ГРАДЕЖЪТ. Избори без верен отговор, еднакви отговори, подредено
    „разбъркано“, описание, което пасва на две сгради, обяснение, което
    казва друг отговор от отбелязания.

Какво НЕ хваща: дали едно НОВО изречение (което го няма в таблото) е
естествен английски. Съчинените от мен изречения са осем и са от същия
речник на юнита, но за тях гарантът е правилото, не таблото.

    /usr/bin/python3.13 scripts/check_laplandia.py
"""
import html as html_mod
import json
import pathlib
import re
import sys
import unicodedata

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from laplandia.zadachi import SPIRKI, SGRADI          # noqa: E402
from laplandia import otgovori                        # noqa: E402
import build_laplandia as B                           # noqa: E402

STRANICA = KOREN / 'artefakti/urok_5_laplandia.html'

BROI = 0
GRESHKI = []


def tvurdi(uslovie, kakvo):
    global BROI
    BROI += 1
    if not uslovie:
        GRESHKI.append(kakvo)


# =====================================================================
#  Таблото, дословно. Ляво — какво е дала, дясно — какво е вярно.
#  Преписано от анализа на 01.12.2026 г.
# =====================================================================
OT_TABLOTO = [
    ('there are good some restaurants', 'There are some good restaurants.'),
    ('how many are there restaurants', 'How many restaurants are there?'),
    ('I haven’t got a brother but I’ve got a sister',
     'I’ve got a brother, but I haven’t got a sister.'),
    ('there aren’t any cafés but are there some restaurants',
     'There aren’t any cafés, but there are some restaurants.'),
    ('how many swimming pools there are in the hotel',
     'How many swimming pools are there in the hotel?'),
    ('What your is favourite sport?', 'What is your favourite sport?'),
]
#  „хвани грешката“: показаното изречение → вярното
LUPATA_OT_TABLOTO = {
    'These is my new shoes.': 'These are my new shoes.',
    'How many swimming pool are there in the holiday park?':
        'How many swimming pools are there in the holiday park?',
    'I has got a new backpack.': 'I have got a new backpack.',
    'She have got two brothers.': 'She has got two brothers.',
    'They hasn’t got a pet.': 'They haven’t got a pet.',
    'Have Tom got a mobile phone?': 'Has Tom got a mobile phone?',
    'We has got a new teacher.': 'We have got a new teacher.',
    'This books are very interesting.': 'These books are very interesting.',
    'Those car is very expensive.': 'That car is very expensive.',
    'There are a nice park near my house.':
        'There is a nice park near my house.',
    'There is three cafés in my town.': 'There are three cafés in my town.',
    'There aren’t a train station here.':
        'There isn’t a train station here.',
    'There isn’t any restaurants near the school.':
        'There aren’t any restaurants near the school.',
    'There are any good shops in the city centre.':
        'There are some good shops in the city centre.',
    'Are there some cinemas in your town?':
        'Are there any cinemas in your town?',
    'Is there any parks near your house?':
        'Are there any parks near your house?',
    'How many restaurant are there in your town?':
        'How many restaurants are there in your town?',
    'Who is your best friend from?': 'Who is your best friend?',
    'I am from Brazil and I am Brazilian, but my friend is from Japan and '
    'he is Japan.':
        'I am from Brazil and I am Brazilian, but my friend is from Japan '
        'and he is Japanese.',
    'Cairo is the Egyptian capital and the pyramids is very famous.':
        'Cairo is the Egyptian capital and the pyramids are very famous.',
    'There are some shops in my town, but there isn’t any cafés.':
        'There are some shops in my town, but there aren’t any cafés.',
    'My town has got a library and a cinema but there aren’t a sports centre.':
        'My town has got a library and a cinema but there isn’t a sports centre.',
    'Have your sister got any interesting books?':
        'Has your sister got any interesting books?',
    'There is some beautiful parks near my school.':
        'There are some beautiful parks near my school.',
    'My friend hasn’t got a skateboard, but she have got a bicycle.':
        'My friend hasn’t got a skateboard, but she has got a bicycle.',
    'Those students has got some new books.':
        'Those students have got some new books.',
    'Are there a good restaurant near the train station?':
        'Is there a good restaurant near the train station?',
    'This shoes are cheap, but those shoes is very expensive.':
        'These shoes are cheap, but those shoes are very expensive.',
}
#  Верните изречения от таблото — и от „подреди“, и от поправките.
VQRNO = set(v for _, v in OT_TABLOTO) | set(LUPATA_OT_TABLOTO.values()) | {
    'Tom has got a skateboard.', 'Have you got a pet?',
    'We haven’t got a car.', 'Mia has got two sisters.',
    'Has your friend got a phone?', 'This book is interesting.',
    'Those are my shoes.', 'That phone is very expensive.',
    'These books are new.', 'There is a park in my town.',
    'There isn’t a train station.', 'There aren’t any shops here.',
    'Is there a cinema in your town?', 'Are there any cafés near here?',
    'Where are you from?', 'Who is your best friend?',
    'There are some interesting monuments in my town.',
    'She has got a really expensive new phone.',
}
#  Сгрешените изречения — нито едно не бива да се поднася като вярно.
GRESHNO = set(LUPATA_OT_TABLOTO.keys()) | set(l for l, _ in OT_TABLOTO)
#  Речникът от таблото: описание → вярна дума.
DUMI_OT_TABLOTO = {
    'You can borrow books from this place.': 'library',
    'You go here to watch films.': 'cinema',
    'You can take a train from this place.': 'train station',
    'You can buy many different things here.': 'shop',
    'This is a green area where people can walk, play, or relax.': 'park',
    'You can watch a play here.': 'theatre',
    'People can stay here when they are on holiday.': 'hotel',
    'You can eat lunch or dinner here.': 'restaurant',
    'This structure helps people or cars cross a river.': 'bridge',
    'You can use this to call someone, send messages, and take photos.':
        'mobile phone',
    'You use this to write. It usually has ink.': 'pen',
    'You carry books and other things in this.': 'bag',
    'You use this to take photographs.': 'camera',
    'You can read stories and information in this.': 'book',
    'A person from Spain is …': 'Spanish',
    'A person from Japan is …': 'Japanese',
    'A person from Brazil is …': 'Brazilian',
    'A person from the UK is …': 'British',
    'Cairo is the capital of this country.': 'Egypt',
    'The opposite of big.': 'small',
    'The opposite of expensive.': 'cheap',
    'Something that is not new.': 'old',
    'The opposite of fast.': 'slow',
    'Something that makes you want to know or learn more.': 'interesting',
    'The opposite of popular.': 'unpopular',
    'The opposite of good.': 'bad',
    'Something that costs a lot of money.': 'expensive',
    'There can be many of these in a city. People live in them, and each '
    'one is part of a larger building.': 'flats',
    'You can go here to play football, basketball, or other sports.':
        'sports centre',
    'People come here to buy fruit, vegetables, clothes, and other things '
    'from different sellers.': 'market',
    'It is usually built to remember an important person or event. You can '
    'often see one in a city square.': 'monument',
}


def norm(t):
    """Еднакъв запис: без двойни интервали, с еднакъв апостроф."""
    t = unicodedata.normalize('NFC', t)
    t = t.replace('’', '’').replace("'", '’').replace('`', '’')
    t = t.replace(' ', ' ')
    return re.sub(r'\s+', ' ', t).strip()


# =====================================================================
#  Правилата, изведени ВТОРИ ПЪТ — но от самото изречение, не от
#  таблицата в otgovori.py. Числото на подлога, с какво започва
#  втората половина, завършва ли на въпросителна.
# =====================================================================
MN_MESTOIMENIQ = {'i', 'you', 'we', 'they', 'these', 'those'}
ED_MESTOIMENIQ = {'he', 'she', 'it', 'this', 'that'}
ED_NA_S = {'glass', 'class', 'dress', 'bus', 'news'}
PREDLOZI = {'in', 'near', 'on', 'at', 'by', 'here', 'there', 'from', 'of',
            'with', 'to'}
POMOSHTNI = {'are', 'is', 'have', 'has', 'do', 'does', 'was', 'were', 'can'}
HORA = {'friend', 'singer', 'teacher', 'brother', 'sister', 'cousin',
        'student', 'actor', 'person', 'mother', 'father'}


def golo(d):
    return d.strip('.,?!…“”„"').lower()


def mnojestveno(duma):
    """Множествено число ли е думата — по вида ѝ, не по списък с отговори."""
    d = golo(duma)
    if d in MN_MESTOIMENIQ:
        return True
    if d in ED_MESTOIMENIQ:
        return False
    if d in ED_NA_S:
        return False
    return d.endswith('s')


def podlogut(z):
    """Подлогът на задача с have got — при въпрос е между Has и got."""
    vid = z['pravilo'][2]
    if vid == 'vup':
        dumi = norm(z['sled']).split()
        tvurdi('got' in dumi, 'въпрос с have got без „got“: ' + z['id'])
        return dumi[:dumi.index('got')]
    return norm(z['predi']).split()


def forma_imam(mn, vid):
    if vid == 'tv':
        return 'have got' if mn else 'has got'
    if vid == 'otr':
        return 'haven’t got' if mn else 'hasn’t got'
    return 'Have' if mn else 'Has'


def chislo_na_neshtoto(sled):
    """„three cafés in my town.“ → мн.ч.   „a nice park near…“ → ед.ч."""
    dumi = norm(sled).rstrip('.?!').split()
    if not dumi:
        return None
    if golo(dumi[0]) in ('a', 'an'):
        return False
    glava = []
    for d in dumi:
        if golo(d) in PREDLOZI:
            break
        glava.append(d)
    if not glava:
        return None
    return mnojestveno(glava[-1])


def chislo_na_tozi(sled):
    """„books are very interesting.“ → мн.ч.   „are my shoes.“ → мн.ч."""
    dumi = norm(sled).rstrip('.?!').split()
    if not dumi:
        return None
    p = golo(dumi[0])
    if p in ('is', 'was'):
        return False
    if p in ('are', 'were'):
        return True
    return mnojestveno(dumi[0])


def vid_na_nqkoi(predi):
    """Утвърдително, въпрос или отрицание — от първата половина."""
    p = norm(predi)
    dumi = p.split()
    if dumi and golo(dumi[0]) in POMOSHTNI:
        return 'vup'
    if '’t' in p:
        return 'otr'
    return 'tv'


def vupros_ot_teksta(sled):
    s = norm(sled)
    dumi = s.rstrip('?').split()
    if not dumi:
        return None
    if golo(dumi[-1]) == 'from':
        return 'Where'
    if 'are there' in s.lower() and mnojestveno(dumi[0]):
        return 'How many'
    if golo(dumi[0]) not in POMOSHTNI:
        return 'What'                 # „___ nationality are you?“
    for d in dumi:
        if golo(d) in HORA:
            return 'Who'
    return 'What'


def most_ot_teksta(predi, sled):
    """Връща and/or/but когато текстът го казва, иначе None."""
    cqlo = norm(predi + ' ' + sled)
    if cqlo.endswith('?'):
        return 'or'
    if ('’t' in norm(predi)) != ('’t' in norm(sled)):
        return 'but'
    return None                       # смислова връзка — текстът не стига


#  Думите от таблото на нивото на празното място. Покрива точно онова,
#  което правилото не може да изведе от текста (смисловото but).
MESTA_OT_TABLOTO = {
    'I like football ___ basketball.': 'and',
    'I’ve got a phone, ___ I haven’t got a tablet.': 'but',
    'I can speak English ___ Bulgarian.': 'and',
    'My phone is old, ___ it is very good.': 'but',
    'Have you got ___ cousins?': 'any',
    'We’ve got ___ interesting books.': 'some',
    'Are there ___ cafés near here?': 'any',
    '___ is your best friend?': 'Who',
    '___ is your favourite singer?': 'Who',
    '___ nationality are you?': 'What',
    '___ three cafés in the square.': 'There are',
    '___ some nice parks.': 'There are',
    '___ an old monument in the centre.': 'There is',
}

#  Разпознаване на описанията на картата: по една дума, която само това
#  място има, и думи, които го изключват. Списъкът е НЕЗАВИСИМ от
#  описанията в урока — затова може да ги опровергае.
KLYUCHOVE = {
    'library': (['borrow'], []),
    'cinema': (['films', 'film'], []),
    'café': (['coffee'], []),
    'restaurant': (['lunch', 'dinner'], []),
    'hotel': (['stay'], []),
    'shop': (['buy'], ['sellers', 'fruit']),
    'market': (['sellers'], []),
    'park': (['green'], []),
    'theatre': (['actors', 'stage'], []),
    'train station': (['train'], []),
    'bridge': (['cross'], []),
    'monument': (['remember'], []),
}


#  Речник за спирка 10: по какво се познава всяка дума. Пак НЕЗАВИСИМ
#  от описанията в урока, затова може да ги опровергае. Измислените
#  думи (Spainish, Japanish, Englandish) не пасват на нищо — така и
#  трябва.
RECHNIK = {
    'flats': (['live'], ['holiday']),
    'hotels': (['holiday', 'stay'], []),
    'houses': (['live'], ['building']),
    'sports centre': (['football', 'basketball'], []),
    'park': (['green', 'walk'], ['football']),
    'stadium': ([], []),
    'mobile phone': (['call', 'messages'], []),
    'camera': (['photographs'], ['call', 'messages']),
    'computer': ([], []),
    'television': ([], []),
    'bag': (['carry'], []),
    'book': (['read', 'stories'], []),
    'box': ([], []),
    'Spanish': (['from spain'], []),
    'Spain': (['capital of spain'], []),
    'Spainish': ([], []),
    'Japanese': (['from japan'], []),
    'Japan': (['capital of japan'], []),
    'Japanish': ([], []),
    'British': (['from the uk', 'from britain'], []),
    'Britain': (['capital of britain'], []),
    'Englandish': ([], []),
    'Egypt': (['capital'], []),
    'Egyptian': (['egyptian'], []),
    'cheap': (['opposite of expensive'], []),
    'small': (['opposite of big'], []),
    'old': (['not new'], []),
    'slow': (['opposite of fast'], []),
    'bad': (['opposite of good'], []),
    'unpopular': (['opposite of popular'], []),
    'interesting': (['know more', 'learn more'], []),
    'expensive': (['costs a lot'], []),
}


def pasva_duma(opisanie, duma):
    tvurdi(duma in RECHNIK, 'думата я няма в речника на проверката: ' + duma)
    iska, zabranqva = RECHNIK.get(duma, ([], []))
    t = norm(opisanie).lower()
    if any(zz in t for zz in zabranqva):
        return False
    return any(ii in t for ii in iska)


def pasva(opisanie, duma):
    iska, zabranqva = KLYUCHOVE[duma]
    t = ' ' + norm(opisanie).lower() + ' '
    if any((' ' + z) in t for z in zabranqva):
        return False
    return any((' ' + i) in t for i in iska)


def ot_teksta(z, izbori=None):
    """Отговорът, изведен от САМОТО изречение. None, когато текстът не стига.

    Това е вторият път до отговора: otgovori.izvedi() го взема от
    таблица по правилото, а тук се чете подлогът, числото на нещото и
    с какво започва всяка половина. Функцията нарочно НЕ поглежда
    полето с отговора.
    """
    p = z['pravilo']
    vid = p[0]
    if vid == 'imam':
        pod = podlogut(z)
        if not pod:
            return None
        return forma_imam(mnojestveno(pod[-1]), p[2])
    if vid == 'tozi':
        mn = chislo_na_tozi(z['sled'])
        if mn is None:
            return None
        return {(True, False): 'This', (True, True): 'These',
                (False, False): 'That', (False, True): 'Those'
                }[(bool(p[1]), bool(mn))]
    if vid == 'svurzka':
        dumi = norm(z['predi']).split()
        return 'are' if dumi and mnojestveno(dumi[-1]) else 'is'
    if vid == 'ima':
        mn = chislo_na_neshtoto(z['sled'])
        if mn is None:
            return None
        if p[2] == 'otr':
            return 'There aren’t' if mn else 'There isn’t'
        if p[2] == 'vup':
            return 'Are there' if mn else 'Is there'
        return 'There are' if mn else 'There is'
    if vid == 'nqkoi':
        return 'some' if vid_na_nqkoi(z['predi']) == 'tv' else 'any'
    if vid == 'vupros':
        return vupros_ot_teksta(z['sled'])
    if vid == 'most':
        return most_ot_teksta(z['predi'], z['sled'])
    if vid == 'duma':
        pasvat = [d for d in (izbori or []) if pasva_duma(z['opisanie'], d)]
        return pasvat[0] if len(pasvat) == 1 else None
    return None


def pulno(z, otg, vid_spirka):
    """Цялото изречение с вкаран отговор — за сверка с таблото."""
    if vid_spirka != 'izbor' or z.get('opisanie'):
        return None
    chasti = [p for p in (norm(z.get('predi', '')), otg,
                          norm(z.get('sled', ''))) if p]
    return norm(' '.join(chasti))


# =====================================================================
#  Разликата между две изречения — ИЗВЕДЕНА по друг начин от тази в
#  сглобяването. Там се сравнява дума по дума на място; тук се търси
#  най-дългата обща подредица. Два различни пътя до един отговор.
# =====================================================================
def lcs_razlika(izr, vqrno):
    a = norm(izr).rstrip('.?!').split()
    b = norm(vqrno).rstrip('.?!').split()
    n, m = len(a), len(b)
    t = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            t[i][j] = (t[i + 1][j + 1] + 1) if a[i] == b[j] else \
                max(t[i + 1][j], t[i][j + 1])
    i = j = 0
    raz = []
    while i < n and j < m:
        if a[i] == b[j]:
            i += 1
            j += 1
        elif t[i + 1][j] >= t[i][j + 1]:
            raz.append((i, b[j] if n == m else ''))
            i += 1
        else:
            j += 1
    while i < n:
        raz.append((i, ''))
        i += 1
    return raz


# =====================================================================
#  Проверките.
# =====================================================================
def sveri_zadachite():
    vidqni = set()
    v_tabloto = 0
    ot_pravilo = 0
    sgradi_sreshtnati = []

    for s in SPIRKI:
        for z in s['zadachi']:
            tvurdi(z['id'] not in vidqni, 'повторен номер: ' + z['id'])
            vidqni.add(z['id'])
            zashto = z.get('zashto', '')
            tvurdi(zashto.count('<b>') == zashto.count('</b>'),
                   'незатворено <b> в обяснението: ' + z['id'])

            # ── избор ────────────────────────────────────────────────
            if s['vid'] == 'izbor':
                otg, izbori = otgovori.izvedi(z)
                tvurdi(otg in izbori,
                       'верният отговор не е сред изборите: ' + z['id'])
                tvurdi(len(set(izbori)) == len(izbori),
                       'повторен избор: ' + z['id'])
                for d in izbori:
                    if d != otg:
                        tvurdi(norm(d) != norm(otg),
                               'разсейващият съвпада с отговора: ' + z['id'])
                tvurdi('<b>' + otg + '</b>' in zashto
                       or '<b>' + otg.lower() + '</b>' in zashto
                       or otg in zashto,
                       'обяснението не казва отговора: ' + z['id'])

                #  вторият път: отговорът, изведен от изречението
                moi = ot_teksta(z, izbori)
                p = z['pravilo']
                if p[0] == 'tozi':
                    tvurdi(chislo_na_tozi(z['sled']) == (p[2] == 'mn'),
                           'числото в правилото не пасва на изречението: '
                           + z['id'])
                    tvurdi(z['kartina'].startswith('blizo' if p[1]
                                                   else 'dalech'),
                           'картинката не пасва на правилото: ' + z['id'])
                elif p[0] == 'ima':
                    tvurdi(chislo_na_neshtoto(z['sled']) == (p[1] == 'mn'),
                           'числото на нещото не пасва: ' + z['id'])
                    tvurdi(norm(z['sled']).endswith('?') == (p[2] == 'vup'),
                           'въпросителната не пасва на вида: ' + z['id'])
                elif p[0] == 'nqkoi':
                    tvurdi(vid_na_nqkoi(z['predi']) == p[1],
                           'видът на изречението не пасва: ' + z['id'])
                elif p[0] == 'duma':
                    #  Описанието трябва да пасва на отговора и на НИКОЙ
                    #  от разсейващите — иначе задачата има два отговора.
                    pasvat = [d for d in izbori if pasva_duma(z['opisanie'], d)]
                    tvurdi(pasvat == [otg],
                           'описанието пасва на {} вместо само на „{}“: {}'
                           .format(pasvat or 'нищо', otg, z['id']))
                    moi = pasvat[0] if pasvat else None
                    if z['opisanie'] in DUMI_OT_TABLOTO:
                        tvurdi(DUMI_OT_TABLOTO[z['opisanie']] == otg,
                               'таблото дава друга дума за ' + z['id'])
                        v_tabloto += 1

                if moi is not None:
                    ot_pravilo += 1
                    tvurdi(moi == otg,
                           'двата пътя дават различно за {}: правилото „{}“, '
                           'изречението „{}“'.format(z['id'], otg, moi))

                #  таблото: нито едно известно сгрешено изречение не
                #  бива да се поднася като вярно
                cqlo = pulno(z, otg, s['vid'])
                if cqlo:
                    tvurdi(cqlo not in set(norm(g) for g in GRESHNO),
                           'задачата поднася сгрешено изречение като вярно: '
                           + z['id'])
                    if cqlo in set(norm(v) for v in VQRNO):
                        v_tabloto += 1
                    else:
                        s_dupka = norm((z.get('predi', '') + ' ___ '
                                        + z.get('sled', '')).strip())
                        if s_dupka in set(norm(k) for k in MESTA_OT_TABLOTO):
                            ochakvan = [v for k, v in MESTA_OT_TABLOTO.items()
                                        if norm(k) == s_dupka][0]
                            tvurdi(norm(ochakvan) == norm(otg),
                                   'таблото дава друг отговор за ' + z['id']
                                   + ': ' + ochakvan)
                            v_tabloto += 1
                #  задачите без правило от текста трябва да са в таблото
                if moi is None and not cqlo:
                    tvurdi(z.get('opisanie') in DUMI_OT_TABLOTO,
                           'задача без втори гарант: ' + z['id'])

            # ── хвани грешката ───────────────────────────────────────
            elif s['vid'] == 'lupa':
                tvurdi(norm(z['izr']) in set(norm(k) for k in
                                             LUPATA_OT_TABLOTO),
                       'изречението не е от таблото: ' + z['id'])
                ochakvano = [v for k, v in LUPATA_OT_TABLOTO.items()
                             if norm(k) == norm(z['izr'])]
                tvurdi(bool(ochakvano) and norm(ochakvano[0]) == norm(z['vqrno']),
                       'поправката не е тази от таблото: ' + z['id'])
                v_tabloto += 1
                ot_tuk = B.sgreshenite(z['izr'], z['vqrno'])
                ot_lcs = lcs_razlika(z['izr'], z['vqrno'])
                tvurdi([i for i, _ in ot_tuk] == [i for i, _ in ot_lcs],
                       'двата начина намират различна сгрешена дума: ' + z['id'])
                tvurdi(len(ot_tuk) == 1,
                       'сгрешената дума трябва да е една: ' + z['id'])
                i, nova = ot_tuk[0]
                dumi = B.razdeli(z['izr'])[0]
                tvurdi(nova != dumi[i],
                       'поправката съвпада със сгрешената дума: ' + z['id'])
                #  обяснението трябва да назове или поправката, или
                #  излишната дума — иначе не обяснява нищо
                trqbva = nova if nova else dumi[i]
                tvurdi(golo(trqbva) in
                       norm(re.sub(r'<[^>]+>', '', zashto)).lower(),
                       'обяснението не казва поправката „{}“: {}'.format(
                           trqbva, z['id']))
                ot_pravilo += 1

            # ── подреждане ───────────────────────────────────────────
            elif s['vid'] == 'red':
                dumi, krai = B.razdeli(z['otgovor'])
                tvurdi(sorted(dumi) == sorted(z['razburkano']),
                       'разбърканите думи не са същите: ' + z['id'])
                tvurdi(dumi != z['razburkano'],
                       'задачата идва вече подредена: ' + z['id'])
                tvurdi(krai in ('.', '?', '!'),
                       'изречението не завършва със знак: ' + z['id'])
                tvurdi(dumi[0][:1].isupper(),
                       'изречението не започва с главна буква: ' + z['id'])
                tvurdi(norm(z['otgovor']) in set(norm(v) for v in VQRNO),
                       'подреденото изречение не е от таблото: ' + z['id'])
                #  обяснението трябва да цитира поне две думи една след
                #  друга от подреденото изречение
                nisko = norm(re.sub(r'<[^>]+>', '', zashto)).lower()
                dvoiki = [' '.join(dumi[k:k + 2]).lower()
                          for k in range(len(dumi) - 1)]
                tvurdi(any(d in nisko for d in dvoiki),
                       'обяснението не цитира подреденото изречение: ' + z['id'])
                v_tabloto += 1
                ot_pravilo += 1

            # ── картата ──────────────────────────────────────────────
            elif s['vid'] == 'karta':
                tvurdi(z['duma'] in SGRADI,
                       'думата не е сграда на картата: ' + z['id'])
                sgradi_sreshtnati.append(z['duma'])
                pasvat = [d for d in SGRADI if pasva(z['opisanie'], d)]
                tvurdi(pasvat == [z['duma']],
                       'описанието пасва на {} вместо само на „{}“: {}'.format(
                           pasvat or 'нищо', z['duma'], z['id']))
                tvurdi(bool(z.get('prevod')), 'липсва превод: ' + z['id'])
                ot_pravilo += 1

    tvurdi(sorted(sgradi_sreshtnati) == sorted(SGRADI),
           'сградите на картата и задачите не си отговарят')
    return v_tabloto, ot_pravilo


def sveri_ekrana():
    """Чете задачите ОБРАТНО от готовата страница и ги сверява наново."""
    tvurdi(STRANICA.exists(), 'страницата не е сглобена')
    if not STRANICA.exists():
        return 0
    h = STRANICA.read_text(encoding='utf-8')

    # ── обвивката ────────────────────────────────────────────────────
    tvurdi('<title>Сиянието над Лапландия</title>' in h, 'липсва <title>')
    tvurdi('<meta name="claude:viewport-fit-sides" content="cover" />' in h,
           'липсва метаданното за полетата')
    tvurdi('padding-left:max(16px, env(safe-area-inset-left, 0px))' in h,
           'липсва лявото поле')
    tvurdi('padding-right:max(16px, env(safe-area-inset-right, 0px))' in h,
           'липсва дясното поле')
    tvurdi('@media (prefers-color-scheme: dark)' in h
           and ':root:not([data-theme="light"])' in h,
           'липсва тъмната тема по системна настройка')
    tvurdi(':root[data-theme="dark"]' in h, 'липсва тъмната тема по избор')
    tvurdi(re.search(r'body\{[^}]*background:', h, re.S) is not None,
           'body няма свой фон')
    tvurdi('<html' not in h and '<body' not in h,
           'страницата си има собствена обвивка — не бива')

    # ── всеки използван жетон е описан на голия :root ────────────────
    gol = h[h.index(':root{'):h.index('@media (prefers-color-scheme: dark)')]
    opisani = set(re.findall(r'(--[a-z0-9-]+)\s*:', gol))
    polzvani = set(ime for ime, zap
                   in re.findall(r'var\(\s*(--[a-z0-9-]+)\s*(,?)', h)
                   if not zap)
    lipsvat = polzvani - opisani
    tvurdi(not lipsvat,
           'жетони без описание на голия :root: ' + ', '.join(sorted(lipsvat)))

    # ── латиница в кода: кирилска буква в име е капан ────────────────
    skript = h[h.index('<script>'):]
    for m in re.finditer(r'\b(?:var|function)\s+([A-Za-z_$][^\s(=;]*)', skript):
        tvurdi(m.group(1).isascii(),
               'кирилска буква в име на променлива: ' + m.group(1))

    # ── данните, прочетени от страницата ─────────────────────────────
    nach = h.index('var D = ') + len('var D = ')
    krai = h.index(';\nvar KLYUCH', nach)
    D = json.loads(h[nach:krai])
    tvurdi(len(D['spirki']) == 10, 'на екрана няма десет спирки')
    broi = sum(1 for s in D['spirki'] for z in s['zadachi']
               if not z.get('primer'))
    tvurdi(broi == 72, 'на екрана няма 72 задачи, а ' + str(broi))

    svereni = 0
    for s, izvor in zip(D['spirki'], SPIRKI):
        tvurdi(s['kod'] == izvor['kod'], 'спирките се разминават: ' + s['kod'])
        tvurdi(len(s['zadachi']) == len(izvor['zadachi']),
               'различен брой задачи в ' + s['kod'])
        for z, zi in zip(s['zadachi'], izvor['zadachi']):
            tvurdi(z['id'] == zi['id'], 'номерата се разминават: ' + z['id'])
            tvurdi(bool(z.get('etiket')) or z.get('primer'),
                   'задачата няма етикет за домашното: ' + z['id'])
            if s['vid'] == 'izbor':
                otg, izbori = otgovori.izvedi(zi)
                #  изреченията на екрана да са тези от задачите
                tvurdi(norm(z.get('predi', '')) == norm(zi.get('predi', '')),
                       'екранът показва друга първа половина: ' + z['id'])
                tvurdi(norm(z.get('sled', '')) == norm(zi.get('sled', '')),
                       'екранът показва друга втора половина: ' + z['id'])
                tvurdi(norm(z.get('opisanie', ''))
                       == norm(zi.get('opisanie', '')),
                       'екранът показва друго описание: ' + z['id'])
                #  и отговорът, изведен от ТЕКСТА НА ЕКРАНА
                ekranno = dict(zi)
                ekranno['predi'] = z.get('predi', '')
                ekranno['sled'] = z.get('sled', '')
                ekranno['opisanie'] = z.get('opisanie', '')
                negov = ot_teksta(ekranno, z['izbori'])
                if negov is not None:
                    tvurdi(negov == z['otgovor'],
                           'екранното изречение иска друг отговор: ' + z['id']
                           + ' → ' + str(negov))
                tvurdi(z['otgovor'] == otg,
                       'екранът показва друг отговор: ' + z['id'])
                tvurdi(z['izbori'] == izbori,
                       'екранът показва други избори: ' + z['id'])
                tvurdi(otg in z['izbori'],
                       'верният отговор го няма сред показаните: ' + z['id'])
                svereni += 1
            elif s['vid'] == 'lupa':
                ot_lcs = [i for i, _ in lcs_razlika(z['dumi'] and
                                                    ' '.join(z['dumi']) or '',
                                                    zi['vqrno'])]
                tvurdi(z['greshni'] == ot_lcs,
                       'екранът сочи друга сгрешена дума: ' + z['id'])
                tvurdi(' '.join(z['dumi']) + z['krai'] == norm(zi['izr']),
                       'екранът показва друго изречение: ' + z['id'])
                svereni += 1
            elif s['vid'] == 'red':
                tvurdi(' '.join(z['dumi']) + z['krai'] == norm(zi['otgovor']),
                       'екранът пази друго подредено изречение: ' + z['id'])
                tvurdi(sorted(z['razburkano']) == sorted(z['dumi']),
                       'екранът дава други парчета: ' + z['id'])
                svereni += 1
            elif s['vid'] == 'karta':
                tvurdi(z['duma'] == zi['duma'],
                       'екранът сочи друга сграда: ' + z['id'])
                svereni += 1

    # ── картата, прочетена от самата рисунка ─────────────────────────
    karta = D['karta']
    dumi_v_risunkata = re.findall(r'data-duma="([^"]+)"', karta)
    tvurdi(sorted(dumi_v_risunkata) == sorted(SGRADI),
           'рисунката на картата има други сгради: '
           + ', '.join(sorted(dumi_v_risunkata)))
    for parche in karta.split('data-duma="')[1:]:
        duma = parche.split('"', 1)[0]
        pokazano = re.findall(r'class="etiket"[^>]*>([^<]*)</text>', parche)
        tvurdi(pokazano[:1] == [duma],
               'надписът на сградата не е думата ѝ: ' + duma + ' → '
               + str(pokazano[:1]))
    zadachi_karta = [z['duma'] for s in D['spirki'] if s['vid'] == 'karta'
                     for z in s['zadachi']]
    tvurdi(sorted(zadachi_karta) == sorted(dumi_v_risunkata),
           'сграда без задача или задача без сграда')

    # ── полетата, които скриптът пипа, ги има в данните ──────────────
    for pole, vid in [('otgovor', 'izbor'), ('izbori', 'izbor'),
                      ('greshni', 'lupa'), ('popravki', 'lupa'),
                      ('dumi', 'lupa'), ('razburkano', 'red'),
                      ('duma', 'karta'), ('opisanie', 'karta')]:
        tvurdi('z.' + pole in skript or "z['" + pole + "']" in skript,
               'скриптът не чете полето ' + pole)
        tvurdi(skript.count('z.' + pole) + skript.count("z['" + pole + "']")
               >= 1, 'скриптът не чете полето ' + pole)
        for s in D['spirki']:
            if s['vid'] != vid:
                continue
            for z in s['zadachi']:
                tvurdi(pole in z, 'липсва поле {} в {}'.format(pole, z['id']))

    #  и обратно: всяко z.нещо в скрипта да съществува в данните
    poznati = set()
    for s2 in D['spirki']:
        for z in s2['zadachi']:
            poznati |= set(z.keys())
    for ime in set(re.findall(r'\bz\.([a-z_][a-z_0-9]*)\b', skript)):
        tvurdi(ime in poznati,
               'скриптът чете поле, което го няма в данните: z.' + ime)
    return svereni


def main():
    v_tabloto, ot_pravilo = sveri_zadachite()
    ot_ekrana = sveri_ekrana()
    print('Сиянието над Лапландия — сверка')
    print('  проверки:            {}'.format(BROI))
    print('  отговора от правило: {}'.format(ot_pravilo))
    print('  потвърдени от табло: {}'.format(v_tabloto))
    print('  прочетени от екрана: {}'.format(ot_ekrana))
    if GRESHKI:
        print('\n  {} ГРЕШКИ:'.format(len(GRESHKI)))
        for g in GRESHKI:
            print('   · ' + g)
        return 1
    print('  всичко се схожда. ❄')
    return 0


if __name__ == '__main__':
    sys.exit(main())
