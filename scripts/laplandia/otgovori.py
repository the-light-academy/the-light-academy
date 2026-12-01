#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Отговорът се ИЗВЕЖДА от правилото, а не се пише на ръка.

В scripts/laplandia/zadachi.py задачите от спирки 1–6 нямат поле
`otgovor`: имат само `pravilo` — числото на подлога, вида на
изречението, близо или далече. Верният отговор и изборите излизат
оттук.

Така сбъркан отговор не може да се промъкне: няма къде да се напише.
А scripts/check_laplandia.py извежда същите отговори ВТОРИ ПЪТ, по
своя си път, и сверява двете.
"""

#  Апострофът е типографски (’), както е в учебника и в таблото.
IMAM = {
    ('mn', 'tv'): ('have got', ['have got', 'has got']),
    ('ed', 'tv'): ('has got', ['have got', 'has got']),
    ('mn', 'otr'): ('haven’t got', ['haven’t got', 'hasn’t got']),
    ('ed', 'otr'): ('hasn’t got', ['haven’t got', 'hasn’t got']),
    ('mn', 'vup'): ('Have', ['Has', 'Have']),
    ('ed', 'vup'): ('Has', ['Has', 'Have']),
}
TOZI = {
    (True, 'ed'): 'This',
    (True, 'mn'): 'These',
    (False, 'ed'): 'That',
    (False, 'mn'): 'Those',
}
TOZI_IZBORI = ['This', 'That', 'These', 'Those']
SVURZKA = {'ed': 'is', 'mn': 'are'}
IMA = {
    ('ed', 'tv'): ('There is', ['There is', 'There are']),
    ('mn', 'tv'): ('There are', ['There is', 'There are']),
    ('ed', 'otr'): ('There isn’t', ['There isn’t', 'There aren’t']),
    ('mn', 'otr'): ('There aren’t', ['There isn’t', 'There aren’t']),
    ('ed', 'vup'): ('Is there', ['Is there', 'Are there']),
    ('mn', 'vup'): ('Are there', ['Is there', 'Are there']),
}
NQKOI = {'tv': 'some', 'vup': 'any', 'otr': 'any'}
VUPROS = {'chovek': 'Who', 'neshto': 'What', 'mqsto': 'Where',
          'broi': 'How many'}
VUPROS_IZBORI = ['Who', 'What', 'Where', 'How many']
MOST = {'subira': 'and', 'izbor': 'or', 'obratno': 'but'}
MOST_IZBORI = ['and', 'or', 'but']


def izvedi(z):
    """(верен отговор, избори) за една задача с правило."""
    p = z['pravilo']
    vid = p[0]
    if vid == 'imam':
        return IMAM[(p[1], p[2])]
    if vid == 'tozi':
        return TOZI[(p[1], p[2])], list(TOZI_IZBORI)
    if vid == 'svurzka':
        return SVURZKA[p[1]], ['is', 'are']
    if vid == 'ima':
        return IMA[(p[1], p[2])]
    if vid == 'nqkoi':
        return NQKOI[p[1]], ['some', 'any']
    if vid == 'vupros':
        return VUPROS[p[1]], list(VUPROS_IZBORI)
    if vid == 'most':
        return MOST[p[1]], list(MOST_IZBORI)
    if vid == 'duma':
        return z['otgovor'], list(z['izbori'])
    raise AssertionError('непознато правило: ' + repr(p))
