#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сглобява homework_5_en_u1_laplandia.html — домашното след урока.

Листът стъпва ВЪРХУ същите задачи, които scripts/check_laplandia.py
вече е проверил 1625 пъти: нито едно изречение, нито един отговор не се
въвежда наново тук. Затова и грешка не може да се промъкне само в
домашното.

Разликата с урока е в ИСКАНОТО. В урока речникът се познава — думите
стоят на картата и детето ги намира. Тук трябва да се НАПИШЕ, с
подсказана само първата буква. Урокът учи, домашното проверява.

Десет упражнения, 72 задачи, в реда на десетте спирки.

    /usr/bin/python3.13 scripts/build_hw5_laplandia.py
"""
import pathlib
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from english.build import sglobi, za_ocenka, broi_redove     # noqa: E402
from laplandia.zadachi import SPIRKI                          # noqa: E402
from laplandia import otgovori                                # noqa: E402
import build_laplandia as B                                   # noqa: E402
from build_english5 import podskazka, red_greshka, LENTA, TITLI  # noqa: E402

IZHOD = KOREN / 'homework_5_en_u1_laplandia.html'

POHVALI = [
    'Цялата Лапландия свети! 🎉',
    'Браво — остана съвсем малко. 👏',
    'Добро начало. Виж кои редове са в червено и мини пак през тях. 💪',
]

#  Заглавията на десетте упражнения — същите спирки, същият ред.
IMENA = {
    'imam': ('\U0001F98C WHO HAS GOT WHAT?', 'Чувалите на елените',
             'Щракни вярната форма. I, you, we, they → have got. '
             'He, she, it и един човек → has got.'),
    'tozi': ('\U0001F407 THIS, THAT, THESE, THOSE', 'Близо и далече',
             'Щракни вярната показателна дума. Тук или там, едно или повече.'),
    'ima': ('\U0001F3D8️ THERE IS or THERE ARE?', 'Какво има в селото',
            'Щракни вярното начало. Гледай съществителното след празното '
            'място, не думата some или any.'),
    'nqkoi': ('❄️ SOME or ANY?', 'Следи в снега',
              'Щракни some или any. Some в твърдение; any във въпрос и '
              'отрицание.'),
    'sovata': ('\U0001F989 ASK THE OWL', 'Совата пита',
               'Щракни вярната въпросителна дума.'),
    'most': ('\U0001F309 AND, OR or BUT?', 'Мостът от думи',
             'Щракни вярната свързваща дума.'),
    'lupa': ('\U0001F50D CATCH THE MISTAKE', 'Снежната лупа',
             'Щракни СГРЕШЕНАТА дума. Една е, не две.'),
    'sheina': ('\U0001F6F7 LOAD THE SLEDGE', 'Натовари шейната',
               'Щракай думите по ред, за да стане изречението.'),
    'karta': ('\U0001F5FA️ THE SNOWY TOWN', 'Напиши мястото',
              'В урока думите стояха на картата. Тук ги напиши сам — '
              'дадена е само първата буква.'),
    'ranica': ('\U0001F392 THE BACKPACK AND THE GUESTS', 'Напиши думата',
               'Пак по памет: прочети описанието и напиши думата.'),
}

#  Кои спирки стават упражнения с писане вместо с избор.
ZA_PISANE = {'karta', 'ranica'}


def dupkata(z):
    """„I __ a new backpack.“ — както го е виждала в предишните домашни."""
    chasti = [p for p in (z.get('predi', '').strip(), '__',
                          z.get('sled', '').strip()) if p]
    return ' '.join(chasti)


def upr_tap(s):
    """Избор — всеки ред със своите избори, за да не се смесват."""
    redove = []
    for z in s['zadachi']:
        otg, izbori = otgovori.izvedi(z)
        assert otg in izbori, z['id']
        redove.append({'predi': dupkata(z), 'sled': '', 'otgovor': otg,
                       'izbori': izbori, 'zashto': bez_etiketi(z['zashto'])})
    return redove


def upr_pisane(s):
    """Писане по описание, с подсказана първа буква."""
    redove = []
    for z in s['zadachi']:
        otg = z['otgovor'] if 'otgovor' in z else z['duma']
        opisanie = z['opisanie']
        oshte = []
        if 'é' in otg:
            oshte.append(otg.replace('é', 'e'))
        r = {'predi': opisanie, 'sled': '', 'otgovor': otg,
             'podskazka': podskazka(otg),
             'zashto': bez_etiketi(z.get('zashto', ''))}
        if oshte:
            r['oshte'] = oshte
        if not r['zashto']:
            r['zashto'] = 'Думата е от речника на Unit 1.'
        redove.append(r)
    return redove


def bez_etiketi(t):
    return t.replace('<b>', '').replace('</b>', '')


def listut():
    upr = []
    for n, s in enumerate(SPIRKI, 1):
        ime, bg, ukazanie = IMENA[s['kod']]
        obshto = bez_etiketi(s['pravilo'].replace('<br />', ' · '))
        if s['kod'] in ZA_PISANE:
            u = {'vid': 'type', 'dalgo': True, 'redove': upr_pisane(s)}
        elif s['vid'] == 'izbor':
            u = {'vid': 'tap', 'redove': upr_tap(s), 'shirok': True}
        elif s['vid'] == 'lupa':
            u = {'vid': 'greshka',
                 'redove': [red_greshka(z['izr'], z['vqrno'],
                                        bez_etiketi(z['zashto']))
                            for z in s['zadachi'] if not z.get('primer')]}
        else:                                   # подреждането
            u = {'vid': 'red',
                 'redove': [{'otgovor': z['otgovor'],
                             'razburkano': list(z['razburkano']),
                             'zashto': bez_etiketi(z['zashto'])}
                            for z in s['zadachi']]}
        u.update(kod=str(n), ime=ime, bg=bg, ukazanie=ukazanie, zashto=obshto)
        upr.append(u)
    return {
        'slug': 'en5-u1-laplandia', 'shapka': 'grad',
        'title': 'Домашно — Лапландия — 5. клас',
        'opisanie': 'Домашно по английски за 5. клас, Unit 1: преговор на '
                    'have got, this/these, there is/are, some/any, '
                    'въпросителните думи, реда на думите и речника.',
        'lenta': LENTA, 'nadpis': 'Домашно · английски · 5. клас · Unit 1',
        'h1': 'Лапландия<br /><em>Unit 1</em> — преговор',
        'podnaslov': 'Десетте спирки от урока, но тук речникът се ПИШЕ, а не '
                     'се познава от картата. Седемдесет и две задачи — '
                     'същите, върху които работихме заедно.',
        'upr': upr, 'pohvali': POHVALI, 'titli': TITLI,
    }


def main() -> None:
    danni = listut()
    znaka = sglobi(danni, IZHOD)
    a = sum(za_ocenka(u) for u in danni['upr'])
    print('{} · {} упражнения · {} задачи · {} знака'.format(
        IZHOD.name, len(danni['upr']), a, znaka))


if __name__ == '__main__':
    main()
