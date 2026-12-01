#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Разваля листовете за юнити 3–8 поред и гледа хваща ли ги проверката.

Всяка задача се разваля по един начин наведнъж и
scripts/check_english5_u3_8.py трябва да изпищи за всяка. Каквото не се
хване, се изписва долу — то е мярката докъде стига проверката.

    /usr/bin/python3.13 scripts/mutirai_english5_u3_8.py
"""
import copy
import pathlib
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

import check_english5_u3_8 as C                      # noqa: E402
from english5 import gramatika as G                  # noqa: E402

HVANATI = 0
PROPUSNATI = []


def probvai(ime, razvali, samo_ekrana=False):
    global HVANATI
    zapis = copy.deepcopy(C.UNITI)
    #  Таблиците се пазят като копия, но се ВРЪЩАТ на място: ако се
    #  подменят с нов обект, следващите развали мутират стар речник,
    #  който никой вече не чете, и минават за „неуловени“.
    tablici = [C.PREVAZHODNI, C.ING, C.MINALO, C.BIT, C.OBEKTNI, C.BELEZI]
    stari_tablici = [dict(t) for t in tablici]
    C.BROI = 0
    C.GRESHKI = []
    try:
        razvali()
        if samo_ekrana:
            C.sveri_ekrana()
        else:
            C.sveri_zadachite()
    except Exception as e:                           # noqa: BLE001
        C.GRESHKI.append('гръм: ' + repr(e)[:80])
    finally:
        C.UNITI[:] = zapis
        for jiva, stara in zip(tablici, stari_tablici):
            jiva.clear()
            jiva.update(stara)
    if C.GRESHKI:
        HVANATI += 1
    else:
        PROPUSNATI.append(ime)


def vseki_red():
    for u in C.UNITI:
        for e in u['upr']:
            for r in e['redove']:
                yield u, e, r


def nameri(kod, belejka):
    for u in C.UNITI:
        if u['kod'] != kod:
            continue
        for e in u['upr']:
            for r in e['redove']:
                if (r.get('predi') or r.get('opisanie') or r.get('otgovor')
                        or r.get('izr')) == belejka:
                    return r
    raise KeyError(belejka)


def razvali_pravilata():
    """Подменя правилото на всяка задача — отговорът става друг."""
    zameni = {
        'prev': ('prev', 'small'), 'ing': ('ing', 'play'),
        'min': ('min', 'play'), 'moga': ('moga', 'swim'),
        'obekt': ('obekt', 'it'), 'minizr': ('minizr', 'play'),
        'shte': ('shte', 'rain'), 'bese': ('bese', 'ed'),
        'edno': ('edno', 'rice'), 'kol': ('kol', 'tv', 'bread'),
        'duma': ('duma', 'xxx'),
    }
    for u, e, r in list(vseki_red()):
        if r['vid'] not in ('duma', 'forma', 'izbor'):
            continue
        vid = r['pravilo'][0]
        if vid not in zameni:
            continue
        star = G.izvedi(r)
        nov_pravilo = zameni[vid]
        probno = dict(r, pravilo=nov_pravilo)
        try:
            if G.izvedi(probno) == star:
                continue
        except Exception:                            # noqa: BLE001
            continue
        kod, belejka = u['kod'], (r.get('predi') or r.get('opisanie'))

        def razvali(k=kod, b=belejka, np=nov_pravilo):
            nameri(k, b)['pravilo'] = np
        probvai('{} · {} → {}'.format(kod, belejka, nov_pravilo), razvali)


def razvali_tablicite():
    """Подменя по една форма в изписаните таблици на проверката."""
    #  само ключове, които някоя задача наистина използва — иначе
    #  развалата е в празното и „неуловена“ по невинна причина
    polzvani = set()
    for _, _, r in vseki_red():
        for pravilo in (r.get('pravilo'), r.get('popravka')):
            for chast in (pravilo or ()):
                if isinstance(chast, str):
                    polzvani.add(chast.lower())
    def vsichki_otgovori():
        out = []
        for _, _, r in vseki_red():
            for vzemi, dovod in ((C.moq_otgovor, r.get('pravilo')),
                                 (lambda q: C.poprava(q['popravka']),
                                  r.get('popravka'))):
                if not dovod:
                    continue
                try:
                    out.append(vzemi(r))
                except Exception as e:           # noqa: BLE001
                    out.append('гръм:' + repr(e)[:40])
        return out

    predi = vsichki_otgovori()
    for ime, tablica in [('PREVAZHODNI', C.PREVAZHODNI), ('ING', C.ING),
                         ('MINALO', C.MINALO), ('BIT', C.BIT),
                         ('OBEKTNI', C.OBEKTNI)]:
        for klyuch in [k for k in tablica if k.lower() in polzvani][:8]:
            #  Ако подмяната не мени нито един отговор, развалата е в
            #  празното — такава не бива да се брои нито за хваната,
            #  нито за пропусната.
            staro = tablica[klyuch]
            tablica[klyuch] = 'xxx'
            razlichno = vsichki_otgovori() != predi
            tablica[klyuch] = staro
            if not razlichno:
                continue

            def razvali(t=tablica, k=klyuch):
                t[k] = 'xxx'
            probvai('{}[{}] сменена'.format(ime, klyuch), razvali)


def razvali_obqsneniqta():
    for u, e, r in list(vseki_red()):
        if r['vid'] not in ('duma', 'forma', 'izbor'):
            continue
        kod = u['kod']
        belejka = r.get('predi') or r.get('opisanie')

        def razvali(k=kod, b=belejka):
            nameri(k, b)['zashto'] = 'Помисли пак.'
        probvai('{} · обяснението на „{}“'.format(kod, belejka), razvali)


def razvali_lupata():
    for u, e, r in list(vseki_red()):
        if r['vid'] != 'greshka':
            continue
        kod, izr = u['kod'], r['izr']

        def smeni(k=kod, i=izr):
            q = nameri(k, i)
            dumi = q['vqrno'].split()
            dumi[len(dumi) // 2] = 'xxx'
            q['vqrno'] = ' '.join(dumi)
        probvai('{} · поправката на „{}“'.format(kod, izr[:34]), smeni)

        def bez_greshka(k=kod, i=izr):
            q = nameri(k, i)
            q['vqrno'] = q['izr']
        probvai('{} · „{}“ без грешка'.format(kod, izr[:34]), bez_greshka)

        def bez_pravilo(k=kod, i=izr):
            nameri(k, i)['popravka'] = None
        probvai('{} · „{}“ без правило за поправката'.format(kod, izr[:30]),
                bez_pravilo)

        def chuzhda_popravka(k=kod, i=izr):
            nameri(k, i)['popravka'] = ('duma', 'zzz')
        probvai('{} · „{}“ с чужда поправка'.format(kod, izr[:30]),
                chuzhda_popravka)


def razvali_podrejdaneto():
    for u, e, r in list(vseki_red()):
        if r['vid'] != 'red':
            continue
        kod, otg = u['kod'], r['otgovor']

        def naredi(k=kod, o=otg):
            q = nameri(k, o)
            q['razburkano'] = q['otgovor'].rstrip('.?!').split()
        probvai('{} · „{}“ идва подредена'.format(kod, otg[:30]), naredi)

        def lipsva_duma(k=kod, o=otg):
            q = nameri(k, o)
            q['razburkano'] = q['razburkano'][:-1] + ['xxx']
        probvai('{} · „{}“ с чуждо парче'.format(kod, otg[:30]), lipsva_duma)


def razvali_rechnika():
    """Разменя описанията в едно упражнение — думата вече не пасва."""
    for u in C.UNITI:
        for e in u['upr']:
            redove = [r for r in e['redove'] if r['vid'] == 'duma']
            if len(redove) < 2:
                continue
            for n, r in enumerate(redove):
                kod, moe = u['kod'], r['opisanie']
                chuzhdo = redove[(n + 1) % len(redove)]['opisanie']

                def razmeni(k=kod, m=moe, c=chuzhdo):
                    nameri(k, m)['opisanie'] = c
                probvai('{} · чуждо описание на „{}“'.format(kod, moe[:34]),
                        razmeni)


def razvali_stranicite():
    import build_english5_u3_8 as B
    for danni, pat in B.vsichki():
        izvor = pat.read_text(encoding='utf-8')
        vremenno = pat.with_name('.probno_' + pat.name)

        def s_promqna(ime, staro, novo):
            def razvali():
                tekst = izvor.replace(staro, novo, 1)
                assert tekst != izvor, 'мутацията не се приложи: ' + ime
                vremenno.write_text(tekst, encoding='utf-8')
                #  проверката чете по име на файл, затова се подменя той
                pat.write_text(tekst, encoding='utf-8')
            def vurni():
                pat.write_text(izvor, encoding='utf-8')
            try:
                probvai(ime, razvali, samo_ekrana=True)
            finally:
                vurni()
                if vremenno.exists():
                    vremenno.unlink()

        #  подменен отговор на първия ред
        import json
        nach = izvor.index('const DANNI = ') + len('const DANNI = ')
        parche = izvor[nach:]
        D = json.loads(parche[:parche.index('\n};') + 2])
        pruv = D['upr'][0]['redove'][0]['otgovor']
        s_promqna(pat.name + ' · подменен отговор',
                  '"otgovor": "' + pruv + '"', '"otgovor": "xxx"')
        s_promqna(pat.name + ' · сменен слъг',
                  '"slug": "' + D['slug'] + '"', '"slug": "drug"')
        if '"podskazka"' in izvor:
            k = izvor.index('"podskazka": "') + len('"podskazka": "')
            stara = izvor[k:izvor.index('"', k)]
            s_promqna(pat.name + ' · развалена подсказка',
                      '"podskazka": "' + stara + '"', '"podskazka": "Z _"')


def main():
    C.BROI = 0
    C.GRESHKI = []
    C.sveri_zadachite()
    C.sveri_ekrana()
    assert not C.GRESHKI, 'чистото не минава: ' + str(C.GRESHKI[:3])
    print('чистото минава ({} проверки)'.format(C.BROI))

    razvali_pravilata()
    razvali_tablicite()
    razvali_obqsneniqta()
    razvali_lupata()
    razvali_podrejdaneto()
    razvali_rechnika()
    razvali_stranicite()

    obshto = HVANATI + len(PROPUSNATI)
    print('хванати {} от {} развали'.format(HVANATI, obshto))
    if PROPUSNATI:
        print('\nНЕ се хващат ({}):'.format(len(PROPUSNATI)))
        for p in PROPUSNATI[:25]:
            print('   · ' + p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
