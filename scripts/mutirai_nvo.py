#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Проверката на проверката.

Разваля по едно нещо в задачите и гледа дали check_nvo го хваща. Ако
някоя развала мине незабелязано, проверката не струва.
"""
import copy
import io
import os
import re
import sys
from contextlib import redirect_stdout

sys.path.insert(0, __file__.rsplit('/', 1)[0])
os.environ['BEZ_LISTA'] = '1'   # листът е отпреди развалите
import nvo.zadachi as Z  # noqa: E402

BUKVI = ['А', 'Б', 'В', 'Г']


def hvashta_li():
    for m in [k for k in sys.modules if k.startswith('check_nvo')]:
        del sys.modules[m]
    try:
        with redirect_stdout(io.StringIO()):
            __import__('check_nvo')
        return False                      # мина → не е хванала
    except SystemExit as e:
        return e.code != 0


hvanati = razvali = 0
propusnati = []
cel_izbor = Z.CHAST1_IZBOR
cel_free = Z.CHAST1_SVOBODEN + Z.CHAST2
chisti_izbor = copy.deepcopy(cel_izbor)
chisti_free = [copy.deepcopy(z) for z in cel_free]


def vurni():
    for z, ch in zip(cel_izbor, chisti_izbor):
        z.clear()
        z.update(copy.deepcopy(ch))
    for z, ch in zip(cel_free, chisti_free):
        z.clear()
        z.update(copy.deepcopy(ch))


def probvай(opisanie, razvali_go):
    global hvanati, razvali
    vurni()
    if razvali_go() is False:
        return
    razvali += 1
    if hvashta_li():
        hvanati += 1
    else:
        propusnati.append(opisanie)
    vurni()


#  1. грешна буква в ключа
for i, z in enumerate(cel_izbor):
    def r(i=i):
        drug = [b for b in BUKVI if b != cel_izbor[i]['klyuch']][0]
        cel_izbor[i]['klyuch'] = drug
    probvай('зад. %d: подменена буква в ключа' % (i + 1), r)

#  2. развален верен вариант (числото в него)
for i, z in enumerate(cel_izbor):
    def r(i=i):
        k = BUKVI.index(cel_izbor[i]['klyuch'])
        star = cel_izbor[i]['opts'][k]
        nov = re.sub(r'(\d)', lambda m: str((int(m.group(1)) + 1) % 10), star,
                     count=1)
        if nov == star:
            return False
        cel_izbor[i]['opts'][k] = nov
    probvай('зад. %d: развален верният вариант' % (i + 1), r)

#  3. развалено условие (знак или число)
for i, z in enumerate(cel_izbor):
    def r(i=i):
        star = cel_izbor[i]['uslovie']
        nov = star.replace('&minus;', '+', 1)
        if nov == star:
            nov = re.sub(r'(\d)', lambda m: str((int(m.group(1)) + 1) % 10),
                         star, count=1)
        if nov == star:
            return False
        cel_izbor[i]['uslovie'] = nov
    probvай('зад. %d: развалено условие' % (i + 1), r)

#  4. развалена точна стойност в ключа на свободните
for i, z in enumerate(cel_free):
    for j in range(len(z['otgovori'])):
        def r(i=i, j=j):
            tekst, tochno = cel_free[i]['otgovori'][j]
            if isinstance(tochno, tuple):
                nov = tuple(['0'] + list(tochno[1:]))
            else:
                nov = '(' + str(tochno) + ')+1'
            cel_free[i]['otgovori'][j] = (tekst, nov)
        probvай('свободна %d, подточка %d: развален ключ' % (i + 1, j + 1), r)

#  5. напечатаният отговор се разминава с ключа
for i, z in enumerate(cel_free):
    for j in range(len(z['otgovori'])):
        def r(i=i, j=j):
            tekst, tochno = cel_free[i]['otgovori'][j]
            nov = re.sub(r'(\d)', lambda m: str((int(m.group(1)) + 1) % 10),
                         tekst, count=1)
            if nov == tekst:
                return False
            cel_free[i]['otgovori'][j] = (nov, tochno)
        probvай('свободна %d, подточка %d: разминат текст' % (i + 1, j + 1), r)

vurni()
print('развали: %d · хванати: %d' % (razvali, hvanati))
if propusnati:
    print('ПРОПУСНАТИ (%d):' % len(propusnati))
    for p in propusnati:
        print(' -', p)
    sys.exit(1)
print('✓ проверката хваща всяка развала')
