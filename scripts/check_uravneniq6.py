#!/usr/bin/env python3
"""Проверява урока „Везните на уравнението“ — 6. клас.

Урокът е за уравнения, затова проверката решава всяко от тях наново и
по свой път. Нищо не се вярва на доверие:

  1. КОРЕНЪТ. Условието се решава наново със sympy и се сверява с
     написания отговор. Особените уравнения се разпознават от самата
     разлика на двете страни: свие ли се до нула — всяко число е корен;
     свие ли се до друго число — няма решение. Така „всяко число“ и
     „няма решение“ не са на доверие, а са пресметнати.
  2. ВИДЪТ. Задача, обявена за особена, трябва НАИСТИНА да е особена, и
     обратното — обикновено уравнение с точно един корен не бива да е
     обявено за особено.
  3. ЕКРАНЪТ. HTML-ът, който вижда детето, се чете НАЗАД и полученото
     уравнение се сравнява със същото.
  4. РЕШЕНИЕТО се чете на глас, затова се проверява ред по ред: стига
     ли до същия отговор, вярно ли е всяко написано числово равенство и
     пази ли корена всяко написано уравнение.
  5. УСЛОВИЕТО с думи: всяко число от текста трябва да го има и в
     сметката или в решението.
  6. СТРУКТУРАТА: 45 задачи в 6 таба, уникални номера и условия, идея и
     правила навсякъде, и градация във всеки таб.

Общите проверки стоят в scripts/obshto/proverka.py и се ползват и от
уроците за 6. и 7. клас.

Какво НЕ хваща: цифра, зазидана в обяснителна дума, когато същото число
стои и другаде в решението („число, което с 7 прави 12“, където 7 се
среща и в проверената сметка). Мутационният тест го показва — 178 от 183
развалени подробности биват уловени, а останалите са точно от този вид.

    /usr/bin/python3.13 scripts/check_uravneniq6.py
"""
import pathlib
import re
import sys

import sympy

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from obshto.proverka import (  # noqa: E402
    sp, chislo, ot_ekrana, golo, otgovorut_lichi, ravenstvata_sa_verni,
    chislata_v_teksta, ZNACI, _parcheta, _strani)
from uravneniq6.zadachi import TABOVE                    # noqa: E402
from grad6.izraz import izobrazi                         # noqa: E402

STRANICA = KOREN / 'artefakti/urok_6_uravneniq.html'
X = sympy.Symbol('x')

vsichki, padnali = [], []


def ok(ime, uslovie, dop=''):
    vsichki.append(ime)
    if not uslovie:
        padnali.append(ime + (' · ' + str(dop) if dop else ''))


def razlikata(mat):
    """Лявата страна минус дясната, разгърната."""
    lqvo, dqsno = mat.split('=')
    return sympy.expand(sp(lqvo) - sp(dqsno))


def kakvo_e(mat):
    """Какво е уравнението само по себе си: един корен, всяко число или
    нито едно. Решава се от разликата на двете страни, а не от това,
    което пише в отговора."""
    r = razlikata(mat)
    if r == 0:
        return ('vsqko', None)
    if not r.has(X):
        return ('nikoe', None)
    koreni = sympy.solve(sympy.Eq(r, 0), X)
    if len(koreni) != 1:
        return ('stranno', koreni)
    return ('edin', koreni[0])


def _chisto(s):
    """Страна на равенство, изчистена от пунктуацията около нея.

    Скобите са част от израза, затова влизат в парчето — но затварящата
    скоба на изречението („… x − 2 = 4.)“) също. Ако остане, изразът не
    се чете и стъпката се подминава мълчаливо, тоест сбъркана цифра
    минава незабелязано.
    """
    s = (s.replace('\u2212', '-').replace('\u00b7', '*').replace(':', '/')
          .strip(' ./\u00a0'))
    while s.endswith(')') and s.count(')') > s.count('('):
        s = s[:-1].strip(' .\u00a0')
    while s.startswith('(') and s.count('(') > s.count(')'):
        s = s[1:].strip(' .\u00a0')
    return s


def stupkite_sa_naredni(z):
    """Вярна ли е всяка стъпка, написана в решението.

    Стъпките са две по вид и правилото за тях е различно:

      · ТЪЖДЕСТВО — опростяване само на едната страна, например
        „4x − (x + 7) = 3x − 7“. То е вярно за всяко число и затова е
        позволено винаги; самото му тъждество е и доказателството, че
        опростяването е вярно.
      · УРАВНЕНИЕ — следваща стъпка по пътя към корена, например
        „5x − 2x + 6 = 15“. То трябва да има същите корени като
        условието, инак някъде по пътя коренът се е загубил.

    Верига от няколко равенства („2x = 17 − 5 = 12“) се разглежда по
    двойки: всяка съседна двойка е отделна стъпка. Без това цялата
    верига се подминаваше.
    """
    bqha = kakvo_e(z['mat'])
    losho = []
    for parche in _parcheta(z['reshenie'], ZNACI + 'x'):
        if 'x' not in parche:
            continue
        strani = [_chisto(s) for s in parche.split('=')]
        for lqvo, dqsno in zip(strani, strani[1:]):
            if 'x' not in (lqvo + dqsno):
                continue                 # чисто числова двойка — друга проверка
            try:
                sega = kakvo_e('%s=%s' % (lqvo, dqsno))
            except Exception:                              # noqa: BLE001
                losho.append('%s = %s не се чете' % (lqvo, dqsno))
                continue
            if sega[0] == 'vsqko':
                continue                 # опростяване — винаги е наред
            if sega[0] != bqha[0]:
                losho.append('%s = %s → %s, а условието е %s'
                             % (lqvo, dqsno, sega[0], bqha[0]))
            elif sega[0] == 'edin' and sympy.simplify(sega[1] - bqha[1]) != 0:
                losho.append('%s = %s → x = %s вместо x = %s'
                             % (lqvo, dqsno, sega[1], bqha[1]))
    return losho


def deistvieto_e_vqrno(z):
    """Казаното действие трябва да е действието, което върши работа.

    „Прибавяме 9 към двете страни“ и „делим на 3“ са най-важните думи в
    решението — по тях детето работи. Числото в тях стои в изречение и
    никое равенство не го пази, затова се пресмята наново от самото
    условие.
    """
    lqvo, dqsno = z['mat'].split('=')
    #  Прибавя се толкова, колкото да се махне свободният член ОТЛЯВО:
    #  в x − 9 = −4 това е 9, а не нещо от дясната страна.
    otlqvo = sympy.expand(sp(lqvo))
    svoboden = otlqvo.subs(X, 0)
    pred_x = sympy.expand(sp(lqvo) - sp(dqsno)).coeff(X, 1)
    losho = []
    for m in re.finditer(r'[Пп]рибавя(?:ме|йки)?\s+(\d+(?:[.,]\d+)?)', z['reshenie']):
        kazano = sympy.nsimplify(m.group(1).replace(',', '.'), rational=True)
        if sympy.simplify(kazano + svoboden) != 0:
            losho.append('прибавя %s, а трябва %s' % (m.group(1), -svoboden))
    #  „на −3“ и „на (−3)“ също се броят: сравнява се големината.
    for m in re.finditer(r'[Дд]ел(?:им|ейки)[^.]{0,30}?на\s+\(?\s*[-\u2212]?\s*'
                         r'(\d+(?:[.,]\d+)?)', z['reshenie']):
        kazano = sympy.nsimplify(m.group(1).replace(',', '.'), rational=True)
        if sympy.simplify(abs(kazano) - abs(pred_x)) != 0:
            losho.append('дели на %s, а пред x стои %s' % (m.group(1), pred_x))
    return losho


def obshtiqt_znamenatel(z):
    """Казаният общ знаменател трябва да е истинският.

    „Общ знаменател 6“ е най-важното изречение в решението на уравнение
    с дроби — по него детето умножава всичко. Сбъркано там, цялото
    решение е сбъркано, а числото стои в дума и никое равенство не го
    пази. Затова се пресмята наново.
    """
    znamenateli = [int(d) for d in re.findall(r'/\s*(\d+)', z['mat'])]
    if not znamenateli:
        return []
    istinski = znamenateli[0]
    for d in znamenateli[1:]:
        istinski = sympy.ilcm(istinski, d)
    losho = []
    for m in re.finditer(r'(?:знаменател|[Уу]множаваме[^.]{0,30}?по)\s*(\d+)',
                         z['reshenie']):
        if int(m.group(1)) != istinski:
            losho.append('казано %s, а е %s' % (m.group(1), istinski))
    return losho


def protivorechieto(z):
    """Кои неверни равенства в решението НЕ са нарочното противоречие.

    В уравнение без решение най-важният ред е именно едно НЕВЯРНО
    равенство: „остава 5 = −1“. Проверката не бива нито да го брои за
    грешка, нито да подминава истинските грешки. Затова се пресмята
    колко точно се разминават двете страни на условието — и се признава
    само неверният ред, който се разминава със същото.

    Връща (непризнатите неверни редове, намерено ли е противоречието).
    """
    razmina = razlikata(z['mat'])
    losho, namereno = [], False
    for parche in _parcheta(z['reshenie'], ZNACI):
        strani = _strani(parche)
        if not strani:
            continue
        for a, b in zip(strani, strani[1:]):
            if sympy.simplify(a - b) == 0:
                continue
            if sympy.simplify((a - b) - razmina) == 0:
                namereno = True          # това е самото противоречие
            else:
                losho.append(parche.strip())
    return losho, namereno


# ── проверките по видове ────────────────────────────────────────────
def proveri_uravnenie(kude, z):
    vid, koren = kakvo_e(z['mat'])
    ok('%s: има точно един корен' % kude, vid == 'edin', vid)
    if vid != 'edin':
        return
    kazan = str(z['otgovor']).split('=')[-1]
    nash = chislo(kazan)
    ok('%s: казаният корен се чете като число' % kude, nash is not None, kazan)
    if nash is not None:
        ok('%s: коренът съвпада' % kude,
           sympy.simplify(koren - nash) == 0, 'решено x = %s' % koren)
        #  Заместването е втори, независим път до същото.
        lqvo, dqsno = z['mat'].split('=')
        ok('%s: заместването прави равенството вярно' % kude,
           sympy.simplify(sp(lqvo).subs(X, nash) - sp(dqsno).subs(X, nash)) == 0,
           'при x = %s' % nash)


def proveri_osobeno(kude, z):
    vid, _ = kakvo_e(z['mat'])
    kazano = str(z['otgovor']).strip().lower()
    ok('%s: отговорът е един от двата' % kude,
       kazano in ('всяко число', 'няма решение'), z['otgovor'])
    ok('%s: наистина е особено' % kude, vid in ('vsqko', 'nikoe'), vid)
    if vid == 'vsqko':
        ok('%s: двете страни съвпадат, значи всяко число' % kude,
           kazano == 'всяко число', z['otgovor'])
    elif vid == 'nikoe':
        ok('%s: остава невярно число, значи няма решение' % kude,
           kazano == 'няма решение', z['otgovor'])


def proveri_tekst(kude, z):
    stoinost = sp(z['mat'])
    nash = chislo(z['otgovor'])
    ok('%s: отговорът се чете' % kude, nash is not None, z['otgovor'])
    if nash is not None:
        ok('%s: отговорът дава същото' % kude,
           sympy.simplify(nash - stoinost) == 0, 'пресметнато %s' % stoinost)


PROVERKI = {'uravnenie': proveri_uravnenie, 'osobeno': proveri_osobeno,
            'tekst': proveri_tekst}


def main():
    broi, vidqni, uslovia = 0, {}, {}
    ok('шест таба', len(TABOVE) == 6, len(TABOVE))

    for t in TABOVE:
        kude_t = '[%s]' % t['ime']
        for pole in ('kod', 'ime', 'kratko', 'znak', 'ideya'):
            ok('%s има %s' % (kude_t, pole), bool(str(t.get(pole, '')).strip()))
        ok(kude_t + ': идеята е обяснена с изречение',
           len(t['ideya']) > 60, t['ideya'][:40])
        ok(kude_t + ': има поне три правила', len(t.get('pravila', [])) >= 3,
           len(t.get('pravila', [])))

        for i, z in enumerate(t['zadachi'], 1):
            broi += 1
            kude = '%s задача %d' % (kude_t, i)
            ok(kude + ': номерът не се повтаря', z['id'] not in vidqni,
               vidqni.get(z['id']))
            vidqni[z['id']] = kude
            ok(kude + ': условието не се повтаря', z['mat'] not in uslovia,
               uslovia.get(z['mat']))
            uslovia[z['mat']] = kude
            ok(kude + ': има решение с обяснение',
               len(z.get('reshenie', '')) > 25, z.get('reshenie', '')[:25])
            ok(kude + ': има отговор', bool(str(z.get('otgovor', '')).strip()))
            ok(kude + ': решението стига до същия отговор',
               otgovorut_lichi(z), z['otgovor'])

            if z['vid'] == 'osobeno' and 'няма' in str(z['otgovor']):
                #  Тук едно НЕВЯРНО равенство е същината на решението.
                losho, namereno = protivorechieto(z)
                ok(kude + ': всяко друго равенство в решението е вярно',
                   not losho, ' · '.join(losho))
                ok(kude + ': решението показва самото противоречие',
                   namereno, z['reshenie'][-50:])
            else:
                losho = ravenstvata_sa_verni(z['reshenie'])
                ok(kude + ': всяко числово равенство в решението е вярно',
                   not losho, ' · '.join(losho))
            if z['vid'] in ('uravnenie', 'osobeno'):
                losho = stupkite_sa_naredni(z)
                ok(kude + ': всяка стъпка в решението е вярна',
                   not losho, ' · '.join(losho))
                losho = obshtiqt_znamenatel(z)
                ok(kude + ': казаният общ знаменател е истинският',
                   not losho, ' · '.join(losho))
                losho = deistvieto_e_vqrno(z)
                ok(kude + ': казаното действие върши работа',
                   not losho, ' · '.join(losho))
            if z.get('izraz'):
                lipsvat = chislata_v_teksta(z)
                ok(kude + ': числата в условието ги има и в сметката',
                   not lipsvat, ', '.join(lipsvat))

            #  екранът показва същото условие
            if z['vid'] in ('uravnenie', 'osobeno'):
                try:
                    nazad = ot_ekrana(izobrazi(z['mat'], True, True))
                    a1, a2 = z['mat'].split('=')
                    b1, b2 = nazad.split('=')
                    ok(kude + ': екранът показва същото условие',
                       sympy.simplify(sp(a1) - sp(b1)) == 0
                       and sympy.simplify(sp(a2) - sp(b2)) == 0, nazad)
                except Exception as ex:                   # noqa: BLE001
                    padnali.append(kude + ': екранът не се чете · ' + repr(ex))

            f = PROVERKI.get(z['vid'])
            ok(kude + ': познат вид', f is not None, z['vid'])
            if f is None:
                continue
            try:
                f(kude, z)
            except Exception as ex:                       # noqa: BLE001
                padnali.append(kude + ': сметката не тръгва · ' + repr(ex))

        #  градация: последната задача в таба е по-дълга от първата
        purva, posledna = t['zadachi'][0], t['zadachi'][-1]
        ok(kude_t + ': последната задача е по-тежка от първата',
           len(posledna['mat']) + len(posledna.get('izraz', ''))
           > len(purva['mat']) + len(purva.get('izraz', '')),
           '%s → %s' % (purva['mat'], posledna['mat']))

    ok('общо 45 задачи', broi == 45, broi)

    #  Темата е за ВСИЧКИ видове: трябва да ги има и трите.
    vidove = [z['vid'] for t in TABOVE for z in t['zadachi']]
    ok('има и особени уравнения', vidove.count('osobeno') >= 5,
       vidove.count('osobeno'))
    osobeni = [z['otgovor'] for t in TABOVE for z in t['zadachi']
               if z['vid'] == 'osobeno']
    ok('има и „всяко число“, и „няма решение“',
       'всяко число' in osobeni and 'няма решение' in osobeni, osobeni)
    #  И поне едно, чийто корен е нула — то е капанът до особените.
    nuli = [z for t in TABOVE for z in t['zadachi']
            if z['vid'] == 'uravnenie' and golo(z['otgovor']).endswith('=0')]
    ok('има уравнение с корен нула', len(nuli) >= 1)

    #  ── страницата ──────────────────────────────────────────────────
    if STRANICA.exists():
        html = STRANICA.read_text(encoding='utf-8')
        ok('урокът: няма полета за въвеждане',
           '<input' not in html and '<textarea' not in html)
        ok('урокът: всички задачи са вътре',
           html.count('"reshenie": "') == broi, html.count('"reshenie": "'))
        ok('урокът: има бутон за решението', 'Покажи решението' in html)
        ok('урокът: има тикче', 'data-o=' in html)
        ok('урокът: има лента с напредъка', 'id="lenta"' in html)
        ok('урокът: има брояч за домашното', 'за домашно' in html)
        ok('урокът: заглавието е на място',
           '<title>Везните на уравнението</title>' in html)
        ok('урокът: няма своя обвивка',
           '<body' not in html and '<html' not in html)
        ok('урокът: тъмната тема е описана двата пъти',
           'prefers-color-scheme: dark' in html
           and ':root[data-theme="dark"]' in html)
        ok('урокът: полетата пазят ръба на телефона',
           html.count('max(16px, env(safe-area-inset-left, 0px))') >= 1
           and html.count('max(16px, env(safe-area-inset-right, 0px))') >= 1)
    else:
        ok('урокът е сглобен', False, STRANICA.name)

    print('задачи: %d · проверки: %d' % (broi, len(vsichki)))
    if padnali:
        print('ПАДНАЛИ (%d):' % len(padnali))
        for x in padnali:
            print(' -', x)
        sys.exit(1)
    print('✓ всяко уравнение е решено наново и екранът съвпада с него')


if __name__ == '__main__':
    main()
