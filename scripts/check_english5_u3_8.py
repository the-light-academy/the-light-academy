#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сверява шестте листа за юнити 3–8 по английски, 5. клас.

Пак същото правило: нищо наготово.

 1. ФОРМИТЕ НАНОВО. scripts/english5/gramatika.py ги пресмята по
    правила (срички, удвояване, -y след съгласна). Тук те стоят
    ИЗПИСАНИ една по една — така, както ги знае учителят. Двете трябва
    да съвпаднат. Сбърка ли правилото, таблицата го хваща; сбъркам ли
    таблицата, правилото ме хваща.

 2. ОТ САМОТО ИЗРЕЧЕНИЕ. Там, където изречението го казва — бройно ли е
    съществителното след празното място, отрицателно ли е, има ли
    „now“ или „every day“ — отговорът се изкарва трети път, от текста,
    без да се гледа записаното правило.

 3. РЕЧНИКЪТ. Всяка дума се познава по своя си белег, различен от
    описанието в урока. Описание, което пасва на две думи от същото
    упражнение, е негодна задача.

 4. ЕКРАНЪТ. Шестте готови страници се четат обратно и се сверяват.

Какво НЕ хваща: дали едно съчинено изречение звучи естествено на
английски. За формите гарант е правилото; за изреченията — че са от
речника и граматиката на юнита.

    /usr/bin/python3.13 scripts/check_english5_u3_8.py
"""
import json
import pathlib
import re
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from english5.u3_u8 import UNITI                           # noqa: E402
from english5 import gramatika as G                        # noqa: E402
import build_english5_u3_8 as B                            # noqa: E402
from check_laplandia import lcs_razlika, norm              # noqa: E402

BROI = 0
GRESHKI = []


def tvurdi(uslovie, kakvo):
    global BROI
    BROI += 1
    if not uslovie:
        GRESHKI.append(kakvo)


# =====================================================================
#  1. Формите, изписани на ръка. Правилото не ги е пипало.
# =====================================================================
PREVAZHODNI = {
    'big': 'the biggest', 'ugly': 'the ugliest',
    'dangerous': 'the most dangerous', 'good': 'the best',
    'bad': 'the worst', 'heavy': 'the heaviest', 'small': 'the smallest',
    'beautiful': 'the most beautiful', 'long': 'the longest',
    'hot': 'the hottest', 'slow': 'the slowest', 'rare': 'the rarest',
    'dull': 'the dullest', 'common': 'the most common',
    'tall': 'the tallest', 'expensive': 'the most expensive',
}
ING = {
    'write': 'writing', 'study': 'studying', 'listen': 'listening',
    'practise': 'practising', 'do': 'doing', 'run': 'running',
    'sit': 'sitting', 'eat': 'eating', 'cook': 'cooking',
    'make': 'making', 'swim': 'swimming', 'get': 'getting',
    'play': 'playing', 'watch': 'watching', 'have': 'having',
    'sing': 'singing', 'travel': 'travelling', 'read': 'reading',
    'go': 'going', 'lie': 'lying', 'see': 'seeing', 'visit': 'visiting',
}
MINALO = {
    'play': 'played', 'stop': 'stopped', 'carry': 'carried',
    'like': 'liked', 'travel': 'travelled', 'finish': 'finished',
    'watch': 'watched', 'win': 'won', 'become': 'became', 'go': 'went',
    'see': 'saw', 'run': 'ran', 'swim': 'swam', 'take': 'took',
    'have': 'had', 'get': 'got', 'move': 'moved', 'study': 'studied',
    'visit': 'visited', 'listen': 'listened', 'open': 'opened',
    'grow': 'grew', 'leave': 'left', 'come': 'came', 'fly': 'flew',
    'write': 'wrote', 'sit': 'sat', 'eat': 'ate', 'make': 'made',
}
TRETO = {
    'study': 'studies', 'play': 'plays', 'have': 'has', 'watch': 'watches',
    'do': 'does', 'sing': 'sings', 'go': 'goes', 'finish': 'finishes',
}
#  Коя форма на be иска всеки подлог, срещан в листовете.
BIT = {
    'i': 'am', 'you': 'are', 'he': 'is', 'she': 'is', 'it': 'is',
    'we': 'are', 'they': 'are',
    'the teacher': 'is', 'my friends': 'are', 'anna': 'is',
    'the children': 'are', 'sara': 'is', 'the dog': 'is',
    'my parents': 'are', 'someone': 'is', 'tom': 'is',
}
OBEKTNI = {'i': 'me', 'you': 'you', 'he': 'him', 'she': 'her', 'it': 'it',
           'we': 'us', 'they': 'them'}
OTRICANIE_NA_BIT = {'am': 'am not', 'is': 'isn’t', 'are': 'aren’t'}


def moq_otgovor(red):
    """Отговорът, изписан от таблиците горе — без правилото."""
    p = red['pravilo']
    vid = p[0]
    if vid == 'prev':
        return PREVAZHODNI.get(p[1])
    if vid == 'ing':
        return ING.get(p[1])
    if vid == 'min':
        return MINALO.get(p[1])
    if vid == '3l':
        return TRETO.get(p[1])
    if vid == 'moga':
        osnova = p[1]
        return ('can ' if len(p) < 3 or p[2] == 'tv' else 'can’t ') + osnova
    if vid == 'obekt':
        return OBEKTNI.get(p[1].lower())
    if vid == 'minizr':
        if len(p) > 2 and p[2] == 'otr':
            return 'didn’t ' + p[1]
        return MINALO.get(p[1])
    if vid == 'shte':
        return ('will ' if len(p) < 3 or p[2] == 'tv' else 'won’t ') + p[1]
    if vid == 'prod':
        bit = BIT.get(p[1].lower())
        ing = ING.get(p[2])
        if not bit or not ing:
            return None
        if len(p) > 3 and p[3] == 'otr':
            return OTRICANIE_NA_BIT[bit] + ' ' + ing
        return bit + ' ' + ing
    if vid == 'going':
        bit = BIT.get(p[1].lower())
        if not bit:
            return None
        if len(p) > 3 and p[3] == 'otr':
            return OTRICANIE_NA_BIT[bit] + ' going to ' + p[2]
        return bit + ' going to ' + p[2]
    if vid == 'bese':
        mn = (p[1] == 'mn')
        v = p[2] if len(p) > 2 else 'tv'
        if v == 'tv':
            return 'There were' if mn else 'There was'
        if v == 'otr':
            return 'There weren’t' if mn else 'There wasn’t'
        return 'Were there' if mn else 'Was there'
    if vid == 'duma':
        return p[1]
    return None


# =====================================================================
#  2. От самото изречение — трети път, без да се гледа правилото.
# =====================================================================
BELEZI_SEGA = ('now', 'at the moment', 'look!', 'listen!', 'right now')
BELEZI_NAVIK = ('every day', 'every week', 'usually', 'always', 'never',
                'often', 'sometimes', 'on sundays', 'at the weekend')
NEBROINI_MOI = {'rice', 'water', 'cheese', 'bread', 'milk', 'sugar', 'meat',
                'fruit', 'juice', 'money', 'time', 'tea', 'coffee'}


def vid_ot_teksta(izrechenie):
    """Утвърдително, отрицателно или въпрос — по самото изречение."""
    t = norm(izrechenie).lower()
    if t.rstrip().endswith('?'):
        return 'vup'
    if 'n’t' in t or ' not ' in t:
        return 'otr'
    return 'tv'


def dumata_sled_dupkata(izrechenie):
    """Коя е думата веднага след „__“."""
    chasti = norm(izrechenie).split('__')
    if len(chasti) < 2:
        return None
    sled = chasti[1].strip().strip(',.?!').split()
    return sled[0].strip(',.?!').lower() if sled else None


def kogato_ot_teksta(izrechenie):
    t = ' ' + norm(izrechenie).lower() + ' '
    sega = any(b in t for b in BELEZI_SEGA)
    navik = any(b in t for b in BELEZI_NAVIK)
    if sega == navik:
        return None
    return 'sega' if sega else 'navik'


def ot_teksta(red):
    """Отговорът, изкаран от текста на изречението. None, ако не стига."""
    p = red['pravilo']
    vid = p[0]
    izr = red.get('predi', '') + ' ' + red.get('sled', '')
    if vid == 'edno':
        duma = dumata_sled_dupkata(red['predi'])
        if not duma:
            return None
        if duma.endswith('s') and duma not in NEBROINI_MOI:
            return 'some'
        if duma in NEBROINI_MOI:
            return 'some'
        return 'an' if duma[0] in 'aeiou' else 'a'
    if vid == 'kol':
        duma = dumata_sled_dupkata(red['predi'])
        if not duma:
            return None
        if norm(red['predi']).lower().strip().startswith('how'):
            return 'much' if duma in NEBROINI_MOI else 'many'
        return 'some' if vid_ot_teksta(izr) == 'tv' else 'any'
    if vid == 'vreme':
        kak = kogato_ot_teksta(izr)
        if not kak:
            return None
        bit = BIT.get(p[1].lower())
        if kak == 'sega':
            return (bit + ' ' + ING[p[2]]) if bit and p[2] in ING else None
        if bit == 'is':
            return TRETO.get(p[2])
        return p[2]
    if vid == 'bese':
        duma = dumata_sled_dupkata(red['predi'])
        return None                     # числото се сверява отделно
    return None


# =====================================================================
#  3. Речникът: всяка дума със свой белег, различен от описанието.
# =====================================================================
BELEZI = {
    'camel': ['desert'], 'butterfly': ['wings'], 'snake': ['no legs'],
    'whale': ['biggest animal in the sea'], 'eagle': ['hunts'],
    'shark': ['sharp teeth'], 'spider': ['eight legs'],
    'beautiful': ['opposite of ugly'], 'common': ['opposite of rare'],
    'dull': ['not bright'], 'ugly': ['not nice to look at'],
    'dangerous': ['hurt you'], 'rare': ['very few'],
    'maths': ['numbers'], 'history': ['the past'],
    'geography': ['countries, rivers'], 'science': ['experiments'],
    'art': ['draw and paint'], 'music': ['sing and play'],
    'ICT': ['computers'],
    'listen': ['ears'], 'repeat': ['same word again'],
    'check': ['correct'], 'translate': ['another language'],
    'practise': ['many times'],
    'burger': ['round bread'], 'salad': ['green vegetables'],
    'meat': ['comes from animals'], 'cheese': ['from milk'],
    'rice': ['grains'], 'bread': ['sandwiches'],
    'fruit': ['apples, bananas'],
    'fit': ['body is strong'], 'hungry': ['want to eat'],
    'thirsty': ['want to drink'], 'tired': ['want to sleep'],
    'ill': ['not well'],
    'athletics': ['throwing'], 'cycling': ['bicycle'],
    'swimming': ['in a pool'], 'basketball': ['five players'],
    'gymnastics': ['on a mat'], 'skiing': ['on snow'],
    'tall': ['opposite of short'], 'short': ['stops above'],
    'round': ['like a circle'], 'curly': ['not straight'],
    'moustache': ['under his nose'], 'beard': ['chin'],
    'grow up': ['become an adult'], 'leave school': ['not go back'],
    'get a job': ['working somewhere for money'],
    'get married': ['husband and wife'],
    'move house': ['change the place where you live'],
    'rucksack': ['on your back'], 'tent': ['camp'],
    'water bottle': ['carry your drink'], 'sun cream': ['burn'],
    'map': ['shows you where'], 'torch': ['light that you hold'],
    'windy': ['a lot of wind'], 'stormy': ['thunder'],
    'foggy': ['cannot see far'], 'sunny': ['sun is shining'],
    'cloudy': ['cannot see the sun'], 'snowy': ['flakes'],
}
ZABRANI = {'short': ['opposite'], 'tall': ['stops above']}


#  С какво се заменя сгрешената дума — пак от изписаните таблици.
BROINI_MOI = {'apples': True, 'eggs': True, 'tomatoes': True,
              'sugar': False, 'money': False, 'rice': False,
              'water': False, 'cheese': False, 'bread': False,
              'milk': False, 'juice': False}


def poprava(pravilo):
    """Коя дума трябва да застане на мястото на сгрешената.

    Връща (вярната дума, какво се допуска да е било сгрешено). Второто
    е списък: ако сгрешената дума не е нито една от тях, значи задачата
    не показва това, което обяснението ѝ твърди.
    """
    vid = pravilo[0]
    if vid == 'gola_prev':
        p = PREVAZHODNI.get(pravilo[1])
        return (p.replace('the ', '') if p else None), None
    if vid == 'osnovna':
        g = pravilo[1]
        bilo = [x for x in (TRETO.get(g), MINALO.get(g), ING.get(g),
                            g + 's', g + 'ed') if x]
        return g, bilo
    if vid == 'ing':
        g = pravilo[1]
        #  g + 'ing' без удвояване е най-честата правописна грешка:
        #  runing вместо running.
        bilo = [x for x in (g, TRETO.get(g), MINALO.get(g), g + 's',
                            g + 'ing') if x and x != ING.get(g)]
        return ING.get(g), bilo
    if vid == 'min':
        return MINALO.get(pravilo[1]), None
    if vid == 'bit':
        verni = BIT.get(pravilo[1].lower())
        return verni, [x for x in ('is', 'are', 'am') if x != verni]
    if vid == 'obekt':
        p = pravilo[1].lower()
        return OBEKTNI.get(p), [p]
    if vid == 'edno':
        return 'some', ['a', 'an']
    if vid == 'mnogo':
        broi = BROINI_MOI.get(pravilo[1])
        if broi is None:
            return None, None
        return ('many' if broi else 'much'), ['much' if broi else 'many']
    if vid == 'kol':
        return 'any', ['some']
    if vid == 'bese_gol':
        return ('were' if pravilo[1] == 'mn' else 'was'), \
               ['was' if pravilo[1] == 'mn' else 'were']
    if vid == 'duma':
        return pravilo[1], None
    if vid == 'izlishna':
        return '', None
    return None, None


def pasva(opisanie, duma):
    t = norm(opisanie).lower()
    for z in ZABRANI.get(duma, []):
        if z in t:
            return False
    return any(b.lower() in t for b in BELEZI.get(duma, []))


# =====================================================================
#  Самите проверки
# =====================================================================
def sveri_zadachite():
    ot_tablica = ot_izrechenie = 0
    for u in UNITI:
        vidqni = set()
        for e in u['upr']:
            dumi_v_upr = [r['pravilo'][1] for r in e['redove']
                          if r['vid'] == 'duma']
            for r in e['redove']:
                belejka = '{} · {}'.format(u['kod'], r.get('predi')
                                           or r.get('opisanie')
                                           or r.get('otgovor')
                                           or r.get('izr'))
                tvurdi(bool(r.get('zashto')), 'без обяснение: ' + belejka)
                tvurdi(belejka not in vidqni, 'повторена задача: ' + belejka)
                vidqni.add(belejka)

                if r['vid'] in ('duma', 'forma', 'izbor'):
                    otg = G.izvedi(r)
                    tvurdi(bool(otg), 'правилото не дава отговор: ' + belejka)

                    #  (1) същият отговор от изписаната таблица
                    moi = moq_otgovor(r)
                    if moi is not None:
                        ot_tablica += 1
                        tvurdi(moi == otg,
                               'таблицата дава „{}“, правилото „{}“: {}'
                               .format(moi, otg, belejka))

                    #  (2) и от самото изречение, където текстът стига
                    ot_t = ot_teksta(r)
                    if ot_t is not None:
                        ot_izrechenie += 1
                        tvurdi(ot_t == otg,
                               'изречението иска „{}“, правилото дава „{}“: {}'
                               .format(ot_t, otg, belejka))

                    #  Обяснението трябва да назове отговора. При форма
                    #  от няколко думи стига всяка от тях да я има —
                    #  „Teacher е един → is. Write губи -e: writing.“
                    #  казва и двете части, макар и поотделно.
                    gol = norm(re.sub(r'<[^>]+>', '', r['zashto'])).lower()
                    lipsva = [d for d in norm(otg).lower().split()
                              if not re.search(r'(?<!\w)' + re.escape(d)
                                               + r'(?!\w)', gol)]
                    tvurdi(not lipsva,
                           'обяснението не казва „{}“ от отговора „{}“: {}'
                           .format(' '.join(lipsva), otg, belejka))

                if r['vid'] == 'izbor':
                    tvurdi(G.izvedi(r) in r['izbori'],
                           'верният отговор го няма сред изборите: ' + belejka)
                    tvurdi(len(set(r['izbori'])) == len(r['izbori']),
                           'повторен избор: ' + belejka)
                    tvurdi(len(r['izbori']) >= 2,
                           'по-малко от два избора: ' + belejka)

                if r['vid'] == 'duma':
                    duma = r['pravilo'][1]
                    tvurdi(duma in BELEZI,
                           'думата я няма в речника на проверката: ' + duma)
                    pasvat = [d for d in dumi_v_upr
                              if pasva(r['opisanie'], d)]
                    tvurdi(pasvat == [duma],
                           'описанието пасва на {} вместо само на „{}“: {}'
                           .format(pasvat or 'нищо', duma, belejka))

                if r['vid'] == 'greshka':
                    ot_gradeja = B.red_greshka(r['izr'], r['vqrno'], '')
                    razlika = lcs_razlika(r['izr'], r['vqrno'])
                    ot_lcs = [i for i, _ in razlika]
                    tvurdi(ot_gradeja['greshni'] == ot_lcs,
                           'двата начина сочат различна сгрешена дума: '
                           + r['izr'])
                    tvurdi(len(ot_lcs) == 1,
                           'сгрешената дума трябва да е една: ' + r['izr'])
                    tvurdi(norm(r['izr']) != norm(r['vqrno']),
                           'изречението няма грешка: ' + r['izr'])
                    #  и КАКВО трябва да стане сгрешената дума
                    tvurdi(bool(r.get('popravka')),
                           'задачата няма правило за поправката: ' + r['izr'])
                    if r.get('popravka') and len(razlika) == 1:
                        trqbva, bilo = poprava(r['popravka'])
                        dadena = razlika[0][1]
                        sgreshena = ot_gradeja['dumi'][ot_lcs[0]]
                        tvurdi(trqbva is not None,
                               'правилото за поправката не дава дума: '
                               + r['izr'])
                        if trqbva is not None:
                            tvurdi(norm(trqbva).lower()
                                   == norm(dadena).lower(),
                                   'поправката трябва да е „{}“, а е „{}“: {}'
                                   .format(trqbva, dadena, r['izr']))
                            ot_tablica += 1
                        if bilo:
                            tvurdi(norm(sgreshena).lower()
                                   in [norm(b).lower() for b in bilo],
                                   'сгрешената дума „{}“ не е от очакваните '
                                   '{}: {}'.format(sgreshena, bilo, r['izr']))
                    ot_izrechenie += 1

                if r['vid'] == 'red':
                    dumi = r['otgovor'].rstrip('.?!').split()
                    tvurdi(sorted(dumi) == sorted(r['razburkano']),
                           'парчетата не са думите на изречението: '
                           + r['otgovor'])
                    tvurdi(dumi != r['razburkano'],
                           'задачата идва вече подредена: ' + r['otgovor'])
                    tvurdi(r['otgovor'].rstrip()[-1] in '.?!',
                           'изречението не завършва със знак: ' + r['otgovor'])
                    tvurdi(dumi[0][:1].isupper(),
                           'не започва с главна буква: ' + r['otgovor'])
                    #  след did / can глаголът е в основна форма
                    nisko = [d.lower().strip(',.?!') for d in dumi]
                    for pom in ('did', 'can', 'will', "won’t", "didn’t"):
                        if pom in nisko:
                            k = nisko.index(pom)
                            sledv = nisko[k + 1:]
                            for d in sledv:
                                if d in MINALO.values() and d not in ('read',):
                                    tvurdi(False,
                                           'след „{}“ стои минала форма „{}“: {}'
                                           .format(pom, d, r['otgovor']))
                                    break
                    ot_izrechenie += 1
    return ot_tablica, ot_izrechenie


def sveri_ekrana():
    svereni = 0
    for danni, pat in B.vsichki():
        tvurdi(pat.exists(), 'липсва страница: ' + pat.name)
        if not pat.exists():
            continue
        h = pat.read_text(encoding='utf-8')
        tvurdi('LightSpace' in h, 'липсва лентата: ' + pat.name)
        tvurdi('class="gate"' in h, 'липсва екранът при липсваща връзка: '
               + pat.name)
        nach = h.index('const DANNI = ') + len('const DANNI = ')
        parche = h[nach:]
        D = json.loads(parche[:parche.index('\n};') + 2])
        tvurdi(D['slug'] == danni['slug'],
               'слъгът на екрана е друг: ' + D['slug'])
        tvurdi(len(D['upr']) == 6, 'упражненията не са шест: ' + pat.name)
        #  Двигателят екранира HTML: етикет в текста би се видял дословно.
        tekst = json.dumps(D, ensure_ascii=False)
        tvurdi('<b>' not in tekst and '</b>' not in tekst,
               'изтекъл HTML етикет в ' + pat.name)
        for ue, ui in zip(D['upr'], danni['upr']):
            tvurdi(ue['vid'] == ui['vid'], 'видът се смени: ' + ue['ime'])
            tvurdi(len(ue['redove']) == len(ui['redove']),
                   'броят редове се смени: ' + ue['ime'])
            for re_, ri in zip(ue['redove'], ui['redove']):
                if ue['vid'] == 'type':
                    tvurdi(re_['otgovor'] == ri['otgovor'],
                           'екранът пази друг отговор: ' + str(re_.get('predi')))
                    if re_.get('podskazka'):
                        otg = re_['otgovor']
                        chasti = otg.split(' ')
                        ochak = '   '.join(
                            c[0].upper() + ''.join(' _' for _ in c[1:])
                            for c in chasti)
                        tvurdi(re_['podskazka'] == ochak,
                               'подсказката не пасва на „{}“'.format(otg))
                elif ue['vid'] == 'tap':
                    tvurdi(re_['otgovor'] in re_['izbori'],
                           'отговорът го няма сред показаните избори')
                    tvurdi(re_['otgovor'] == ri['otgovor'],
                           'екранът пази друг отговор')
                elif ue['vid'] == 'greshka':
                    tvurdi(len(re_['greshni']) == 1,
                           'на екрана сгрешените думи не са една')
                    tvurdi(' '.join(re_['dumi']) + re_['krai']
                           == norm(re_['izr']),
                           'думите не съставят изречението: ' + re_['izr'])
                elif ue['vid'] == 'red':
                    dumi = re_['otgovor'].rstrip('.?!').split()
                    tvurdi(sorted(re_['razburkano']) == sorted(dumi),
                           'екранът дава други парчета: ' + re_['otgovor'])
                svereni += 1
    return svereni


def main():
    ot_tablica, ot_izrechenie = sveri_zadachite()
    ot_ekrana = sveri_ekrana()
    obshto = sum(len(e['redove']) for u in UNITI for e in u['upr'])
    print('Английски 5. клас, юнити 3–8 — сверка')
    print('  проверки:              {}'.format(BROI))
    print('  задачи:                {} в {} листа'.format(obshto, len(UNITI)))
    print('  форми от таблица:      {}'.format(ot_tablica))
    print('  изведени от текста:    {}'.format(ot_izrechenie))
    print('  прочетени от екрана:   {}'.format(ot_ekrana))
    if GRESHKI:
        print('\n  {} ГРЕШКИ:'.format(len(GRESHKI)))
        for g in GRESHKI[:30]:
            print('   · ' + g)
        return 1
    print('  всичко се схожда.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
