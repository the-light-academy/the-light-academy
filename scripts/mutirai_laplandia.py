#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Разваля „Сиянието над Лапландия“ поред и гледа хваща ли го проверката.

Проверка, която нищо не хваща, е по-лоша от никаква: тя дава спокойствие
без основание. Затова тук всяка задача се разваля поред — по един начин
наведнъж — и scripts/check_laplandia.py трябва да изпищи за всяка.

Каквото НЕ се хване, се изписва долу. То е мярката докъде стига
проверката.

    /usr/bin/python3.13 scripts/mutirai_laplandia.py
"""
import copy
import pathlib
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

import check_laplandia as C                           # noqa: E402
from laplandia import otgovori                        # noqa: E402

HVANATI = 0
PROPUSNATI = []
CHISTO = None


def probvai(ime, razvali, samo_ekrana=False):
    """Разваля, пуска проверката, връща всичко както е било."""
    global HVANATI
    zapis = copy.deepcopy(C.SPIRKI)
    nastrana = otgovori.izvedi
    C.BROI = 0
    C.GRESHKI = []
    try:
        razvali()
        if samo_ekrana:
            C.sveri_ekrana()
        else:
            C.sveri_zadachite()
    except Exception as e:                            # noqa: BLE001
        C.GRESHKI.append('гръм: ' + repr(e)[:90])
    finally:
        C.SPIRKI[:] = zapis
        otgovori.izvedi = nastrana
        C.STRANICA = KOREN / 'artefakti/urok_5_laplandia.html'
    if C.GRESHKI:
        HVANATI += 1
    else:
        PROPUSNATI.append(ime)


def zadacha(kod, ident):
    for s in C.SPIRKI:
        if s['kod'] != kod:
            continue
        for z in s['zadachi']:
            if z['id'] == ident:
                return z
    raise KeyError(ident)


# ── 1. подменен отговор на задача с избор ────────────────────────────
def podmeni_otgovora():
    for s in list(C.SPIRKI):
        if s['vid'] != 'izbor':
            continue
        for z in list(s['zadachi']):
            otg, izbori = otgovori.izvedi(z)
            for drug in izbori:
                if drug == otg:
                    continue

                def razvali(ident=z['id'], nov=drug, stari=otgovori.izvedi):
                    def podmenen(q):
                        o, i = stari(q)
                        return (nov, i) if q['id'] == ident else (o, i)
                    otgovori.izvedi = podmenen

                probvai('отговорът на {} → „{}“'.format(z['id'], drug), razvali)


# ── 2. развалена поправка в „Снежната лупа“ ──────────────────────────
def razvali_lupata():
    for z in [q for s in C.SPIRKI if s['vid'] == 'lupa' for q in s['zadachi']]:
        def smeni(ident=z['id']):
            q = zadacha('lupa', ident)
            dumi = q['vqrno'].split()
            dumi[len(dumi) // 2] = 'xxx'
            q['vqrno'] = ' '.join(dumi)
        probvai('поправката на {} е сменена'.format(z['id']), smeni)

        def obarni(ident=z['id']):
            q = zadacha('lupa', ident)
            q['izr'], q['vqrno'] = q['vqrno'], q['izr']
        probvai('{} сочи вярното като сгрешено'.format(z['id']), obarni)


# ── 3. „разбъркано“, което вече е подредено, и разбъркан отговор ─────
def razvali_sheinata():
    for z in [q for s in C.SPIRKI if s['vid'] == 'red' for q in s['zadachi']]:
        def naredi(ident=z['id']):
            q = zadacha('sheina', ident)
            q['razburkano'] = C.B.razdeli(q['otgovor'])[0]
        probvai('{} идва вече подредена'.format(z['id']), naredi)

        def razburkai(ident=z['id']):
            q = zadacha('sheina', ident)
            dumi, krai = C.B.razdeli(q['otgovor'])
            dumi[0], dumi[1] = dumi[1], dumi[0]
            q['otgovor'] = ' '.join(dumi) + krai
        probvai('{} има разместен отговор'.format(z['id']), razburkai)


# ── 4. картата: разменени сгради и разменени описания ────────────────
def razvali_kartata():
    zz = [q for s in C.SPIRKI if s['vid'] == 'karta' for q in s['zadachi']]
    for n, z in enumerate(zz):
        drug = zz[(n + 1) % len(zz)]

        def smeni_sgradata(ident=z['id'], nova=drug['duma']):
            zadacha('karta', ident)['duma'] = nova
        probvai('{} сочи друга сграда'.format(z['id']), smeni_sgradata)

        def smeni_opisanieto(ident=z['id'], novo=drug['opisanie']):
            zadacha('karta', ident)['opisanie'] = novo
        probvai('{} с чуждо описание'.format(z['id']), smeni_opisanieto)


# ── 5. обяснение, което не казва отговора ───────────────────────────
def razvali_obqsnenieto():
    for s in list(C.SPIRKI):
        for z in list(s['zadachi']):
            if 'zashto' not in z:
                continue

            def izchisti(kod=s['kod'], ident=z['id']):
                zadacha(kod, ident)['zashto'] = 'Помисли пак.'
            probvai('обяснението на {} не казва отговора'.format(z['id']),
                    izchisti)


# ── 6. развалена страница ───────────────────────────────────────────
def razvali_stranicata():
    izvor = (KOREN / 'artefakti/urok_5_laplandia.html').read_text(
        encoding='utf-8')
    vremenno = KOREN / 'artefakti/.probna_laplandia.html'

    def s_promqna(ime, staro, novo, broi=1):
        def razvali():
            tekst = izvor.replace(staro, novo, broi)
            assert tekst != izvor, 'мутацията не се е приложила: ' + ime
            vremenno.write_text(tekst, encoding='utf-8')
            C.STRANICA = vremenno
        probvai(ime, razvali, samo_ekrana=True)

    s_promqna('надписът на библиотеката е сменен',
              '>library</text>', '>bibliotека</text>')
    s_promqna('сграда с друго data-duma',
              'data-duma="cinema"', 'data-duma="disco"')
    s_promqna('липсва жетон на голия :root', '--zlato:#8E6310;', '')
    s_promqna('кирилска буква в име на променлива',
              'function obnovi()', 'function obnовi()')
    s_promqna('скриптът вече не чете полето greshni',
              'z.greshni', 'z.greshnite', 99)
    s_promqna('подменен отговор в данните на екрана',
              '"otgovor":"have got"', '"otgovor":"has got"')
    s_promqna('подменени избори в данните',
              '"izbori":["some","any"]', '"izbori":["some","several"]')
    s_promqna('липсва метаданното за полетата',
              '<meta name="claude:viewport-fit-sides" content="cover" />', '')
    s_promqna('липсва дясното поле',
              'padding-right:max(16px, env(safe-area-inset-right, 0px))',
              'padding-right:16px')
    s_promqna('липсва тъмната тема по избор',
              ':root[data-theme="dark"]{', ':root[data-tema="dark"]{')
    s_promqna('body остава без фон',
              'background:\n    linear-gradient', 'backgrоund:\n    linear-gradient')
    s_promqna('изпусната задача', '{"id":"nqkoi-5"', '{"izpusnata":"nqkoi-5"')
    s_promqna('сменено изречение на екрана',
              '"sled":"a nice park near my house."',
              '"sled":"a nice parks near my house."')
    s_promqna('разместена сгрешена дума', '"greshni":[1]', '"greshni":[2]')
    if vremenno.exists():
        vremenno.unlink()


def main():
    #  първо: чистото трябва да минава
    C.BROI = 0
    C.GRESHKI = []
    C.sveri_zadachite()
    C.sveri_ekrana()
    assert not C.GRESHKI, 'чистото не минава: ' + str(C.GRESHKI[:3])
    print('чистото минава ({} проверки)'.format(C.BROI))

    podmeni_otgovora()
    razvali_lupata()
    razvali_sheinata()
    razvali_kartata()
    razvali_obqsnenieto()
    razvali_stranicata()

    obshto = HVANATI + len(PROPUSNATI)
    print('хванати {} от {} развали'.format(HVANATI, obshto))
    if PROPUSNATI:
        print('\nНЕ се хващат ({}):'.format(len(PROPUSNATI)))
        for p in PROPUSNATI:
            print('   · ' + p)
    return 0


if __name__ == '__main__':
    sys.exit(main())
