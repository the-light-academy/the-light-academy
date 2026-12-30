#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Проверка на пробната матура в платформата.

Листът на екрана и листът на хартия идват от едни и същи задачи. Тук
готовият HTML се чете НАОПАКИ — вадят се блоковете, които браузърът
изпълнява — и се сверява със задачите и с реда за базата. Целта е
едно: онова, което детето вижда и което му се признава за вярно, да е
същото, което е в PDF-а и в официалния ключ.
"""
import json
import re
import sys
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from nvo.zadachi import (BUKVI, CHAST1_IZBOR, CHAST1_SVOBODEN,  # noqa: E402
                         CHAST2)

LIST = KOREN / 'probna_matura_7_srok1.html'
SQL = KOREN / 'supabase' / 'probna-matura-7.sql'

minali = 0
padnali = []


def ok(uslovie, kakvo):
    global minali
    if uslovie:
        minali += 1
    else:
        padnali.append(kakvo)


def bez_markeri(s):
    return s.replace('<m>', '').replace('</m>', '')


def vzemi(tekst, ime):
    """Блокът, който браузърът изпълнява, прочетен обратно."""
    nachalo = tekst.index('const %s = ' % ime) + len('const %s = ' % ime)
    kraj = tekst.index('\n', nachalo)
    return json.loads(tekst[nachalo:kraj].rstrip().rstrip(';'))


if not LIST.exists():
    sys.exit('няма го %s — пусни scripts/build_probna_matura.py' % LIST.name)

t = LIST.read_text(encoding='utf-8')
MC = vzemi(t, 'MC')
REDOVE = vzemi(t, 'REDOVE')
MODUL2 = vzemi(t, 'MODUL2')

ok('<m>' not in t, 'листът: маркерите <m> са изтекли на екрана')
ok(len(MC) == len(CHAST1_IZBOR),
   'задачите с избор са %d, а трябва %d' % (len(MC), len(CHAST1_IZBOR)))
ok(len(MODUL2) == len(CHAST2),
   'задачите във втория модул са %d, а трябва %d' % (len(MODUL2), len(CHAST2)))

#  --- първи модул, задачите с избор -----------------------------------
for i, (eкран, iztochnik) in enumerate(zip(MC, CHAST1_IZBOR), 1):
    ime = 'избор №%d' % i
    ok(eкран['n'] == i, ime + ': номерът на екрана е %d' % eкран['n'])
    ok(eкран['uslovie'] == bez_markeri(iztochnik['uslovie']),
       ime + ': условието на екрана се разминава с източника')
    ok(eкран['opts'] == iztochnik['opts'], ime + ': вариантите се разминават')
    ok(eкран['veren'] == BUKVI.index(iztochnik['klyuch']),
       '%s: на екрана за верен минава %s, а ключът сочи %s'
       % (ime, BUKVI[eкран['veren']], iztochnik['klyuch']))
    ok(eкран['tochki'] == iztochnik['tochki'], ime + ': точките се разминават')
    ok((eкран['godina'], eкран['tam'])
       == (iztochnik['godina'], iztochnik['nomer_tam']),
       ime + ': годината не е същата')

#  --- първи модул, табличката -----------------------------------------
ochakvani = []
for z in CHAST1_SVOBODEN:
    for tekst, tochno in z['otgovori']:
        ochakvani.append(list(tochno) if isinstance(tochno, tuple)
                         else [tochno])
ok(len(REDOVE) == len(ochakvani),
   'редовете в табличката са %d, а отговорите %d'
   % (len(REDOVE), len(ochakvani)))
for i, (red, chakan) in enumerate(zip(REDOVE, ochakvani), 1):
    ok(red['otgovor'] == chakan,
       'табличка, ред %d (%s): чака се %s, а е записано %s'
       % (i, red['etiket'], chakan, red['otgovor']))
    ok(red['etiket'] and red['pokazvan'],
       'табличка, ред %d: липсва етикет или показван отговор' % i)
    ok(red['tochki'] > 0, 'табличка, ред %d: нула точки' % i)

#  --- втори модул ------------------------------------------------------
for eкран, iztochnik in zip(MODUL2, CHAST2):
    ime = 'втори модул, зад. %d' % eкран['n']
    ok(eкран['uslovie'] == bez_markeri(iztochnik['uslovie']),
       ime + ': условието се разминава')
    ok(len(eкран['podtochki']) == len(iztochnik['podtochki']),
       ime + ': подточките са %d, а трябва %d'
       % (len(eкран['podtochki']), len(iztochnik['podtochki'])))
    for j, p in enumerate(eкран['podtochki']):
        ok(p['vupros'] == iztochnik['podtochki'][j],
           '%s, подточка %s: въпросът се разминава' % (ime, p['bukva']))
        chakan = re.sub(r'<[^>]+>', '', iztochnik['otgovori'][j][0])
        ok(p['otgovor'] == chakan,
           '%s, подточка %s: образецът е „%s“, а трябва „%s“'
           % (ime, p['bukva'], p['otgovor'], chakan))

#  --- точките --------------------------------------------------------
m1 = sum(z['tochki'] for z in MC) + sum(r['tochki'] for r in REDOVE)
m2 = sum(z['tochki'] for z in MODUL2)
ok(abs(m1 - 60) < .01, 'първият модул събира %s точки вместо 60' % m1)
ok(abs(m2 - 30) < .01, 'вторият модул събира %s точки вместо 30' % m2)
for z in MODUL2:
    sbor = sum(p['tochki'] for p in z['podtochki'])
    ok(abs(sbor - z['tochki']) < .01,
       'зад. %d: подточките събират %s, а задачата е за %s'
       % (z['n'], sbor, z['tochki']))
ok(re.search(r'M1_TOCHKI\s*=\s*60\b', t) is not None
   and re.search(r'M2_TOCHKI\s*=\s*30\b', t) is not None,
   'листът: обявените точки не са 60 и 30')
ok("autoMax: M1_TOCHKI" in t and "manualMax: M2_TOCHKI" in t,
   'листът: точките не се подават на платформата')

#  --- времето и модулите ----------------------------------------------
ok('const MINUTI = 90' in t, 'листът: времето не е 90 минути')
ok(t.count('mod-bar__time') >= 2, 'листът: няма два часовника')
ok('localStorage.setItem(kluch(modul)' in t,
   'листът: времето не се пази и ще се поднови при презареждане')
ok("document.getElementById('modul2').hidden = false" in t,
   'листът: вторият модул не се отваря след предаване на първия')
ok('predaiModul1(true)' in t and 'predaiModul2(true)' in t,
   'листът: модулът не се предава сам, когато времето свърши')

#  --- редът за базата --------------------------------------------------
if SQL.exists():
    s = SQL.read_text(encoding='utf-8')
    slug = re.search(r"const SLUG = \"([a-z0-9-]+)\"", t)
    ok(slug and ("'%s'" % slug.group(1)) in s,
       'слъгът на листа го няма в SQL-а')
    ok("'probna_matura_7_srok1.html'" in s,
       'SQL-ът не сочи към файла на листа')
    ok(re.search(r'^\s+90,\s*$', s, re.M) is not None,
       'SQL-ът не обявява 90 точки')
    ok("'exam'" in s, 'SQL-ът не го записва като изпит')
    #  Коментарът за published е добре дошъл; редът published = … не е.
    sled = s.split('do update set')[1]
    bez_komentari = re.sub(r'--[^\n]*', '', sled)
    ok(re.search(r'\bpublished\s*=', bez_komentari) is None,
       'SQL-ът пипа published — то се решава от таблото')
    ok("'{7}'" in s, 'SQL-ът не е за 7. клас')
else:
    ok(False, 'няма SQL файл за пробната матура')

print('минали проверки: %d' % minali)
if padnali:
    print('ПАДНАЛИ (%d):' % len(padnali))
    for p in padnali:
        print(' -', p)
    sys.exit(1)
print('✓ екранът, хартията и базата казват едно и също')
