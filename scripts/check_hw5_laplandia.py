#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сверява homework_5_en_u1_laplandia.html — домашното след Лапландия.

Домашното няма свои задачи: то носи същите, които
scripts/check_laplandia.py вече е проверил. Затова тук се доказва точно
това — че носи ТЯХ, цели и непокътнати:

  · всяка от 72-те задачи на урока се явява в домашното точно веднъж;
  · отговорът ѝ в домашното съвпада с изведения от правилото;
  · изреченията не са пипани по пътя;
  · подсказката при писането показва вярната първа буква и вярен брой
    чертички — нито буква повече;
  · в текста не е изтекъл HTML етикет.

Страницата се чете ОБРАТНО: блокът с данните се вади от готовия HTML.

    /usr/bin/python3.13 scripts/check_hw5_laplandia.py
"""
import json
import pathlib
import re
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from laplandia.zadachi import SPIRKI                        # noqa: E402
from laplandia import otgovori                              # noqa: E402
import build_laplandia as B                                 # noqa: E402
import check_laplandia as C                                 # noqa: E402
import build_hw5_laplandia as H                             # noqa: E402

STRANICA = KOREN / 'homework_5_en_u1_laplandia.html'
BROI = 0
GRESHKI = []


def tvurdi(uslovie, kakvo):
    global BROI
    BROI += 1
    if not uslovie:
        GRESHKI.append(kakvo)


def danni_ot_stranicata():
    h = STRANICA.read_text(encoding='utf-8')
    tvurdi('LightSpace' in h, 'липсва лентата на LightSpace')
    tvurdi('class="gate"' in h, 'липсва екранът при липсваща връзка')
    tvurdi("'en5-u1-laplandia'" in h or '"en5-u1-laplandia"' in h,
           'липсва слъгът на листа')
    nach = h.index('const DANNI = ') + len('const DANNI = ')
    krai = h.index('\n;', nach) if '\n;' in h[nach:nach + 200000] else None
    parche = h[nach:]
    #  JSON блокът свършва на реда „};“
    kraj = parche.index('\n};') + 2
    return h, json.loads(parche[:kraj])


def main():
    h, D = danni_ot_stranicata()
    tvurdi(len(D['upr']) == 10, 'упражненията не са десет')

    #  всички задачи на урока, подредени по спирка
    ochakvani = {}
    for s in SPIRKI:
        for z in s['zadachi']:
            if z.get('primer'):
                continue
            if s['vid'] == 'izbor':
                otg, izbori = otgovori.izvedi(z)
                klyuch = C.norm(H.dupkata(z))
                ochakvani[klyuch] = ('tap', otg, izbori, z['id'])
            elif s['vid'] == 'lupa':
                ochakvani[C.norm(z['izr'])] = ('greshka', z['vqrno'], None,
                                               z['id'])
            elif s['vid'] == 'red':
                ochakvani[C.norm(z['otgovor'])] = ('red', z['otgovor'],
                                                   z['razburkano'], z['id'])
            else:
                ochakvani[C.norm(z['opisanie'])] = ('type', z['duma'], None,
                                                    z['id'])
        if s['vid'] == 'izbor' and s['kod'] == 'ranica':
            pass
    #  спирка 10 идва с описание и отговор, а не с правило
    for s in SPIRKI:
        if s['kod'] != 'ranica':
            continue
        for z in s['zadachi']:
            otg, _ = otgovori.izvedi(z)
            ochakvani.pop(C.norm(H.dupkata(z)), None)
            ochakvani[C.norm(z['opisanie'])] = ('type', otg, None, z['id'])

    tvurdi(len(ochakvani) == 72,
           'очакваните задачи са {} вместо 72'.format(len(ochakvani)))

    sreshtnati = []
    redove = 0
    for u in D['upr']:
        tvurdi('<b>' not in json.dumps(u, ensure_ascii=False),
               'изтекъл HTML етикет в упражнение ' + u['ime'])
        for r in u['redove']:
            redove += 1
            if u['vid'] == 'tap':
                klyuch = C.norm(r['predi'])
                tvurdi(klyuch in ochakvani, 'непознат ред: ' + r['predi'])
                if klyuch not in ochakvani:
                    continue
                vid, otg, izbori, ident = ochakvani[klyuch]
                tvurdi(vid == 'tap', 'редът смени вида си: ' + ident)
                tvurdi(r['otgovor'] == otg,
                       'друг отговор в домашното за {}: {} вместо {}'.format(
                           ident, r['otgovor'], otg))
                tvurdi(r['izbori'] == izbori, 'други избори за ' + ident)
                tvurdi(r['otgovor'] in r['izbori'],
                       'отговорът не е сред изборите: ' + ident)
                sreshtnati.append(klyuch)
            elif u['vid'] == 'greshka':
                klyuch = C.norm(r['izr'])
                tvurdi(klyuch in ochakvani, 'непознато изречение: ' + r['izr'])
                if klyuch not in ochakvani:
                    continue
                _, vqrno, _, ident = ochakvani[klyuch]
                tvurdi(C.norm(r['vqrno']) == C.norm(vqrno),
                       'друга поправка за ' + ident)
                #  сгрешената дума — изведена наново, по третия път
                ot_lcs = [i for i, _ in C.lcs_razlika(r['izr'], r['vqrno'])]
                tvurdi(r['greshni'] == ot_lcs,
                       'домашното сочи друга сгрешена дума: ' + ident)
                tvurdi(len(r['greshni']) == 1,
                       'сгрешените думи не са една: ' + ident)
                tvurdi(' '.join(r['dumi']) + r['krai'] == C.norm(r['izr']),
                       'думите не съставят изречението: ' + ident)
                sreshtnati.append(klyuch)
            elif u['vid'] == 'red':
                klyuch = C.norm(r['otgovor'])
                tvurdi(klyuch in ochakvani, 'непознато подреждане: '
                       + r['otgovor'])
                if klyuch not in ochakvani:
                    continue
                _, otg, razb, ident = ochakvani[klyuch]
                dumi = B.razdeli(otg)[0]
                tvurdi(sorted(r['razburkano']) == sorted(dumi),
                       'други парчета за ' + ident)
                tvurdi(r['razburkano'] != dumi,
                       'домашното го дава вече подредено: ' + ident)
                tvurdi(C.norm(r['otgovor']) in set(C.norm(v) for v in C.VQRNO),
                       'подреденото не е от таблото: ' + ident)
                sreshtnati.append(klyuch)
            elif u['vid'] == 'type':
                klyuch = C.norm(r['predi'])
                tvurdi(klyuch in ochakvani, 'непознато описание: ' + r['predi'])
                if klyuch not in ochakvani:
                    continue
                _, otg, _, ident = ochakvani[klyuch]
                tvurdi(r['otgovor'] == otg,
                       'друга дума в домашното за {}: {} вместо {}'.format(
                           ident, r['otgovor'], otg))
                #  подсказката: първа буква и точен брой чертички
                chasti = otg.split(' ')
                ochakvana = '   '.join(
                    c[0].upper() + ''.join(' _' for _ in c[1:]) for c in chasti)
                tvurdi(r['podskazka'] == ochakvana,
                       'подсказката за {} е „{}“, а трябва „{}“'.format(
                           ident, r['podskazka'], ochakvana))
                tvurdi(r['podskazka'].count('_') == len(otg.replace(' ', '')) - len(chasti),
                       'подсказката дава грешен брой букви: ' + ident)
                if 'é' in otg:
                    tvurdi(otg.replace('é', 'e') in r.get('oshte', []),
                           'без „é“ не се признава: ' + ident)
                sreshtnati.append(klyuch)
            else:
                tvurdi(False, 'непознат вид упражнение: ' + u['vid'])

    tvurdi(redove == 72, 'редовете са {} вместо 72'.format(redove))
    tvurdi(len(sreshtnati) == len(set(sreshtnati)),
           'една и съща задача е дадена два пъти')
    lipsvat = set(ochakvani) - set(sreshtnati)
    tvurdi(not lipsvat,
           'задачи от урока ги няма в домашното: '
           + ', '.join(sorted(ochakvani[k][3] for k in lipsvat)))

    print('Домашното „Лапландия“ — сверка')
    print('  проверки:        {}'.format(BROI))
    print('  задачи:          {} (всички от урока, по веднъж)'.format(redove))
    if GRESHKI:
        print('\n  {} ГРЕШКИ:'.format(len(GRESHKI)))
        for g in GRESHKI[:25]:
            print('   · ' + g)
        return 1
    print('  домашното носи точно проверените задачи. ❄')
    return 0


if __name__ == '__main__':
    sys.exit(main())
