#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сглобява шестте листа за юнити 3–8 по английски, 5. клас.

По един лист за юнит, всеки с шест упражнения: речникът на юнита,
главната му граматика и накрая „хвани грешката“. Общо 216 задачи.

Задачите стоят в scripts/english5/u3_u8.py и НЯМАТ записани отговори —
формите се пресмятат от scripts/english5/gramatika.py. Проверява се от
scripts/check_english5_u3_8.py, който ги пресмята наново по свой път.

    /usr/bin/python3.13 scripts/build_english5_u3_8.py
"""
import pathlib
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from english.build import sglobi, za_ocenka                  # noqa: E402
from english5.u3_u8 import UNITI                             # noqa: E402
from english5 import gramatika as G                          # noqa: E402
from build_english5 import podskazka, red_greshka, LENTA, TITLI  # noqa: E402

POHVALI = [
    'Целият юнит ти е в джоба! 🎉',
    'Браво! Остана съвсем малко. 👏',
    'Добро начало — виж кои редове светят в червено и мини пак през тях. 💪',
]

#  слъг, име на файла, част от юнита
LISTOVE = {
    'u3': ('en5-u3-wildlife', 'homework_5_en_u3_wildlife.html'),
    'u4': ('en5-u4-learning', 'homework_5_en_u4_learning.html'),
    'u5': ('en5-u5-food', 'homework_5_en_u5_food.html'),
    'u6': ('en5-u6-sport', 'homework_5_en_u6_sport.html'),
    'u7': ('en5-u7-growing', 'homework_5_en_u7_growing.html'),
    'u8': ('en5-u8-going', 'homework_5_en_u8_going.html'),
}


def bez_etiketi(t):
    """Двигателят на платформата екранира HTML — етикетите биха се
    видели дословно. Затова тук се махат."""
    return t.replace('<b>', '').replace('</b>', '')


def red_duma(r):
    otg = G.izvedi(r)
    return {'predi': r['opisanie'], 'sled': '', 'otgovor': otg,
            'podskazka': podskazka(otg), 'zashto': bez_etiketi(r['zashto'])}


def red_forma(r):
    return {'predi': r['predi'], 'sled': r.get('sled', ''),
            'otgovor': G.izvedi(r), 'zashto': bez_etiketi(r['zashto'])}


def red_izbor(r):
    otg = G.izvedi(r)
    assert otg in r['izbori'], 'отговорът не е сред изборите: ' + r['predi']
    return {'predi': r['predi'], 'sled': r.get('sled', ''), 'otgovor': otg,
            'izbori': list(r['izbori']), 'zashto': bez_etiketi(r['zashto'])}


def red_podredi(r):
    return {'otgovor': r['otgovor'], 'razburkano': list(r['razburkano']),
            'zashto': bez_etiketi(r['zashto'])}


def upr(e, n):
    """Едно упражнение във вида, който двигателят чака."""
    obsht = {'kod': str(n), 'ime': e['ime'], 'bg': e['bg'],
             'ukazanie': e['ukazanie'], 'zashto': bez_etiketi(e['zashto'])}
    vid = e['vid']
    if vid == 'duma':
        obsht.update(vid='type', dalgo=True,
                     redove=[red_duma(r) for r in e['redove']])
    elif vid == 'forma':
        obsht.update(vid='type', dalgo=True,
                     redove=[red_forma(r) for r in e['redove']])
    elif vid == 'izbor':
        obsht.update(vid='tap', shirok=e.get('shirok', False),
                     redove=[red_izbor(r) for r in e['redove']])
    elif vid == 'red':
        obsht.update(vid='red',
                     redove=[red_podredi(r) for r in e['redove']])
    elif vid == 'greshka':
        obsht.update(vid='greshka',
                     redove=[red_greshka(r['izr'], r['vqrno'], bez_etiketi(r['zashto']))
                             for r in e['redove']])
    else:
        raise AssertionError('непознат вид упражнение: ' + vid)
    return obsht


def listut(u):
    slug, _ = LISTOVE[u['kod']]
    return {
        'slug': slug, 'shapka': 'grad',
        'title': 'Домашно — {} — 5. клас'.format(u['ime']),
        'opisanie': 'Домашно по английски за 5. клас, Unit {}: {}.'.format(
            u['nomer'], u['tema'].lower()),
        'lenta': LENTA,
        'nadpis': 'Домашно · английски · 5. клас · Unit {}'.format(u['nomer']),
        'h1': u['h1'],
        'podnaslov': u['podnaslov'],
        'upr': [upr(e, n) for n, e in enumerate(u['upr'], 1)],
        'pohvali': POHVALI, 'titli': TITLI,
    }


def vsichki():
    return [(listut(u), KOREN / LISTOVE[u['kod']][1]) for u in UNITI]


def main() -> None:
    obshto = 0
    for danni, pat in vsichki():
        znaka = sglobi(danni, pat)
        a = sum(za_ocenka(e) for e in danni['upr'])
        obshto += a
        print('{:<38} {} упражнения · {:>3} задачи · {} знака'.format(
            pat.name, len(danni['upr']), a, znaka))
    print('общо: {} задачи в {} листа'.format(obshto, len(UNITI)))


if __name__ == '__main__':
    main()
