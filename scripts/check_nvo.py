#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Проверка на пробното НВО.

Отговорите в zadachi.py са преписани от официалните ключове на МОН.
Тук НЕ им се вярва: всеки се изкарва наново по независим път и се
сравнява с онова, което ще се отпечата на листа.

Пътят е нарочно друг. Текстът на вариантите се чете ОБРАТНО — от
HTML-а, който отива в PDF-а — и се превръща в математика със sympy.
Сметката се прави отделно, без да поглежда буквата от ключа. Ако съм
преписал грешно условие, грешен вариант или грешна буква, двете няма
да се срещнат.
"""
import inspect
import re
import sys
from fractions import Fraction as F

sys.path.insert(0, __file__.rsplit('/', 1)[0])

from sympy import (Rational, expand, factor, simplify, solve,  # noqa: E402
                   symbols, sympify)

from nvo.zadachi import (BUKVI, CHAST1_IZBOR, CHAST1_SVOBODEN,  # noqa: E402
                         CHAST2, VSICHKI)

x, y, a, b = symbols('x y a b')
from sympy import Abs  # noqa: E402,F401

M_MARKER = re.compile(r'<m>(.*?)</m>', re.S)
CHISLO = re.compile(r'\d+(?:[.,]\d+)?')


def izrazi_ot_uslovie(uslovie):
    """Ваденето на математиката от текста, който ще се отпечата."""
    return [sympify(ot_html(p)) for p in M_MARKER.findall(uslovie)]


def chisla_vun_ot_izraza(uslovie):
    """Числата в прозата — те не минават през sympify, затова се
    сверяват с онова, с което смята проверката."""
    bez = M_MARKER.sub(' ', uslovie)
    bez = re.sub(r'<sup>.*?</sup>|<[^>]+>|&[a-z]+;', ' ', bez)
    return [c.replace(',', '.') for c in CHISLO.findall(bez)]


MOI_POMOSHTNICI = ('KOREN', 'KORENI_MODUL', 'NE_UCHASTVA', 'AGENCII',
                   'MNOGOCHLEN', 'KAMION', 'GORIVO')


def iztochnik_na_smetkata(chk):
    """Текстът на сметката плюс телата на МОИТЕ помощници, които вика."""
    parcheta = [chk]
    for ime in MOI_POMOSHTNICI:
        if re.search(r'\b%s\b' % ime, chk):
            parcheta.append(inspect.getsource(globals()[ime]))
    return '\n'.join(parcheta).replace(',', '.')
NQMA = 'няма решение'

minali = 0
padnali = []


def ok(uslovie, kakvo):
    global minali
    if uslovie:
        minali += 1
    else:
        padnali.append(kakvo)


# ---------------------------------------------------------------------
#  Четене на отпечатания текст обратно до математика
# ---------------------------------------------------------------------
def ot_html(s):
    """HTML на един вариант → низ, който sympy разбира."""
    #  Цифра, залепена за дроб, е смесено число, не умножение:
    #  5 2/25 значи 5 + 2/25. Слага се знакът, преди да се чете дробта.
    s = re.sub(r'(?<=\d)(?=<span class="fr">)', '+', s)
    #  дробите са <span class="fr"><span class="t">горе</span>
    #                                <span class="b">долу</span></span>
    while True:
        m = re.search(r'<span class="fr"><span class="t">(.*?)</span>'
                      r'<span class="b">(.*?)</span></span>', s)
        if not m:
            break
        s = s[:m.start()] + '((%s)/(%s))' % (m.group(1), m.group(2)) + s[m.end():]
    s = re.sub(r'<sup>(.*?)</sup>', r'**(\1)', s)
    s = re.sub(r'<sub>.*?</sub>', '', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = (s.replace('&minus;', '-').replace('&middot;', '*')
          .replace('&nbsp;', ' ').replace('−', '-').replace('·', '*'))
    #  мерните единици не са част от числото
    for ed in ('m/s', 'km/h', 'лв.', 'места', 'пакета', 'km', 'cm', 'L'):
        s = s.replace(ed, '')
    s = re.sub(r'(\d),(\d)', r'\1.\2', s)          # 1,6 → 1.6
    while '|' in s:                                 # |3-8| → Abs(3-8)
        nov = re.sub(r'\|([^|]*)\|', r'Abs(\1)', s, count=1)
        if nov == s:
            break
        s = nov
    s = s.strip()
    #  подразбиращо се умножение
    s = re.sub(r'(\d)\s*([xyab(])', r'\1*\2', s)
    #  две букви една до друга са произведение: ab е a·b, не име „ab“
    for _ in range(3):
        s = re.sub(r'\b([xyab])([xyab])\b', r'\1*\2', s)
    s = re.sub(r'\)\s*\(', r')*(', s)
    s = re.sub(r'([xyab])\s*\(', r'\1*(', s)
    return s


CHAS = re.compile(r'^(\d+)\s*ч\.\s*(\d+)\s*мин\.$')


def kato_stoynost(tekst):
    """Напечатаният отговор → число, ако изобщо се чете като число."""
    chist = ot_html(tekst).replace('%', '').strip()
    m = CHAS.match(chist)
    if m:
        return Rational(int(m.group(1))) + Rational(int(m.group(2)), 60)
    chist = bez_interval(re.sub(r'[„“]', '', chist))
    chist = re.sub(r'^[A-Za-z]\s*=\s*', '', chist).strip()
    if ' и ' in chist:
        try:
            return frozenset(sympify(d.strip()) for d in chist.split(' и '))
        except Exception:
            return None
    if re.search(r'[А-Яа-я]', chist):
        #  „Атлас“ 36, „Блян“ 54, „Мечта“ 90 → числата в реда
        chisla = CHISLO.findall(chist)
        if not chisla:
            return None
        return (frozenset(sympify(c) for c in chisla) if len(chisla) > 1
                else sympify(chisla[0]))
    try:
        return sympify(chist)
    except Exception:
        return None


def stoynost(opt):
    """Вариант → число, израз, множество корени или „няма решение“."""
    if 'няма решение' in opt:
        return NQMA
    chisti = ot_html(opt)
    if ' и ' in chisti:
        return frozenset(sympify(d.strip()) for d in chisti.split(' и '))
    return sympify(chisti)


# ---------------------------------------------------------------------
#  Независимите сметки
# ---------------------------------------------------------------------
def KOREN(izraz):
    """Корен на уравнение израз = 0 — чрез sympy, не на ръка."""
    reshenia = solve(izraz, x)
    assert len(reshenia) == 1, reshenia
    return reshenia[0]


def KORENI_MODUL(izraz):
    """Корените на модулно уравнение — чрез обхождане, не чрез случаи."""
    return frozenset(Rational(k, 2) for k in range(-400, 401)
                     if izraz.subs(x, Rational(k, 2)) == 0)


def NE_UCHASTVA(mnogochlen, opts):
    """Кой от вариантите НЕ е множител на многочлена."""
    vun = []
    for o in opts:
        chastno, ostatuk = divmod(mnogochlen.as_poly(x), o.as_poly(x))
        if ostatuk.as_expr() != 0:
            vun.append(o)
    assert len(vun) == 1, vun
    return vun[0]


def AGENCII():
    vsichki, prodadeni_dql = 240, Rational(75, 100)
    prodadeni = vsichki * prodadeni_dql
    atlas_prots = 100 - 30 - 50
    return (atlas_prots, prodadeni,
            (prodadeni * Rational(atlas_prots, 100),
             prodadeni * Rational(30, 100),
             prodadeni * Rational(50, 100)),
            prodadeni * 1200)


def MNOGOCHLEN():
    M = x**4 + 2*x**3 - 2*x - 1
    return factor(M), frozenset(solve(M, x))


def KAMION():
    #  t е часовете след 9:00 до настигането
    t = symbols('t', positive=True)
    kamion = 45 + 60*t                      # от град A
    trugva = Rational(10) + Rational(45, 60) - Rational(9)
    kola = 85*(t - trugva)                  # тръгва в 10 ч. и 45 мин.
    t0 = solve(kamion - kola, t)[0]
    chas_nastigane = 9 + t0
    do_nastiganeto = 85*(t0 - trugva)
    AC = do_nastiganeto + 34
    ostatuk_chasove = Rational(34, 85)
    pristiga = chas_nastigane + ostatuk_chasove
    gorivo = AC * Rational(6, 100)
    return chas_nastigane, pristiga, AC, gorivo


def GORIVO():
    stoyan = Rational(100, 8) * (x + 15)
    ivan = Rational(100, 12) * (2*x - 10)
    x0 = solve(stoyan - ivan - 150, x)[0]
    return stoyan, ivan, 2*x0, stoyan.subs(x, x0)


SREDA = {'F': F, 'x': x, 'y': y, 'a': a, 'b': b, 'Rational': Rational,
         'expand': expand, 'simplify': simplify, 'factor': factor,
         'solve': solve, 'sympify': sympify, 'abs': abs, 'KOREN': KOREN,
         'KORENI_MODUL': KORENI_MODUL, 'NE_UCHASTVA': NE_UCHASTVA,
         'AGENCII': AGENCII, 'MNOGOCHLEN': MNOGOCHLEN, 'KAMION': KAMION,
         'GORIVO': GORIVO, 'lambda': None}
del SREDA['lambda']


def ravni(presmetnato, ot_lista):
    if ot_lista is NQMA or presmetnato is NQMA:
        return presmetnato == ot_lista
    if isinstance(ot_lista, frozenset):
        return (isinstance(presmetnato, frozenset)
                and {sympify(v) for v in presmetnato}
                == {sympify(v) for v in ot_lista})
    return simplify(sympify(presmetnato) - ot_lista) == 0


def bez_markeri(s):
    return s.replace('<m>', '').replace('</m>', '')


def bez_interval(s):
    return re.sub(r'(?<=\d)[  ](?=\d)', '', s)


# =====================================================================
print('ПРОБНО НВО — 7. клас, първи срок\n')

#  --- задачите с избираем отговор --------------------------------------
for i, z in enumerate(CHAST1_IZBOR, 1):
    ime = '№%d (НВО %d, зад. %d)' % (i, z['godina'], z['nomer_tam'])
    ok(len(z['opts']) == 4, ime + ': вариантите не са четири')
    ok(z['klyuch'] in BUKVI, ime + ': буквата от ключа е непозната')
    try:
        varianti = [stoynost(o) for o in z['opts']]
    except Exception as e:
        ok(False, ime + ': вариант не се чете — ' + repr(e)[:70])
        continue
    try:
        izrazi = izrazi_ot_uslovie(z['uslovie'])
    except Exception as e:
        ok(False, ime + ': изразът в условието не се чете — ' + repr(e)[:70])
        continue
    sreda = dict(SREDA, OPTS=varianti, IZRAZI=izrazi,
                 IZ=izrazi[0] if izrazi else None)
    ok(('IZ' in z['chk']) == bool(izrazi),
       ime + ': изразът в условието и сметката не си говорят')
    #  всяко число от прозата трябва да се среща в сметката
    iztochnik = iztochnik_na_smetkata(z['chk'])
    lipsvashti = [c for c in chisla_vun_ot_izraza(z['uslovie'])
                  if c not in iztochnik and c.rstrip('0').rstrip('.')
                  not in iztochnik]
    ok(not lipsvashti,
       '%s: числата %s ги има в условието, но не и в сметката'
       % (ime, ', '.join(lipsvashti)))
    try:
        presmetnato = eval(z['chk'], sreda)
    except Exception as e:
        ok(False, ime + ': сметката гръмна — ' + repr(e)[:70])
        continue
    tryabva = varianti[BUKVI.index(z['klyuch'])]
    ok(ravni(presmetnato, tryabva),
       '%s: ключът сочи „%s“, а сметката дава „%s“'
       % (ime, z['opts'][BUKVI.index(z['klyuch'])], presmetnato))
    #  никой друг вариант да не е също верен
    drugi = [BUKVI[j] for j, v in enumerate(varianti)
             if j != BUKVI.index(z['klyuch']) and ravni(presmetnato, v)]
    ok(not drugi, '%s: и %s са верни отговори' % (ime, ', '.join(drugi)))
    ok(len({str(v) for v in varianti}) == 4, ime + ': два еднакви варианта')
    ok(len(z['uslovie']) > 30, ime + ': условието е подозрително късо')
    ok(2 <= z['tochki'] <= 4, ime + ': странен брой точки')

#  --- свободните отговори ----------------------------------------------
for i, z in enumerate(CHAST1_SVOBODEN + CHAST2, len(CHAST1_IZBOR) + 1):
    ime = '№%d (НВО %d, зад. %d)' % (i, z['godina'], z['nomer_tam'])
    try:
        izrazi = izrazi_ot_uslovie(z['uslovie'])
    except Exception as e:
        ok(False, ime + ': изразът в условието не се чете — ' + repr(e)[:70])
        continue
    iztochnik = iztochnik_na_smetkata(z['chk'])
    lipsvashti = [c for c in chisla_vun_ot_izraza(z['uslovie'])
                  if c not in iztochnik and c.rstrip('0').rstrip('.')
                  not in iztochnik]
    ok(not lipsvashti,
       '%s: числата %s ги има в условието, но не и в сметката'
       % (ime, ', '.join(lipsvashti)))
    try:
        presmetnato = eval(z['chk'], dict(SREDA, IZRAZI=izrazi,
                                          IZ=izrazi[0] if izrazi else None))
    except Exception as e:
        ok(False, ime + ': сметката гръмна — ' + repr(e)[:70])
        continue
    stoynosti = presmetnato if isinstance(presmetnato, tuple) else (presmetnato,)
    ok(len(stoynosti) == len(z['otgovori']),
       '%s: сметката дава %d стойности, а ключът %d'
       % (ime, len(stoynosti), len(z['otgovori'])))
    for nomer, (dvoyka, moe) in enumerate(zip(z['otgovori'], stoynosti), 1):
        tekst, tochno = dvoyka
        #  (а) сметката срещу официалния ключ
        if isinstance(tochno, tuple):
            ochakvano = frozenset(sympify(t) for t in tochno)
            moe_mn = frozenset(sympify(v) for v in moe)
            ok(moe_mn == ochakvano,
               '%s, подточка %d: ключът дава %s, сметката %s'
               % (ime, nomer, set(ochakvano), set(moe_mn)))
        else:
            ok(simplify(sympify(moe) - sympify(tochno)) == 0,
               '%s, подточка %d: ключът дава %s, сметката %s'
               % (ime, nomer, tochno, moe))
        #  (б) и напечатаното срещу същия ключ — да не се разминат
        napechatano = kato_stoynost(tekst)
        kakto_pishe = re.sub(r'<[^>]+>', '', tekst)
        if napechatano is None:
            ok(False, '%s, подточка %d: „%s“ не се чете като стойност'
               % (ime, nomer, kakto_pishe))
        elif isinstance(tochno, tuple):
            ok(isinstance(napechatano, frozenset)
               and napechatano == frozenset(sympify(t) for t in tochno),
               '%s, подточка %d: на листа пише „%s“, а ключът %s'
               % (ime, nomer, kakto_pishe, set(tochno)))
        else:
            ok(not isinstance(napechatano, frozenset)
               and simplify(napechatano - sympify(tochno)) == 0,
               '%s, подточка %d: на листа пише „%s“, а ключът %s'
               % (ime, nomer, kakto_pishe, tochno))
    ok(len(z['otgovor']) > 3, ime + ': отговорът е празен')
    if z['podtochki']:
        ok(len(z['podtochki']) == len(z['otgovori']),
           '%s: %d подточки, но %d отговора'
           % (ime, len(z['podtochki']), len(z['otgovori'])))
    ok(len(z['uslovie']) > 40, ime + ': условието е подозрително късо')

#  --- готовият лист, прочетен наопаки ----------------------------------
import os  # noqa: E402

PUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   'probno_nvo_7_srok1.html')
#  При мутационния тест листът не се пресглобява, затова проверката му
#  се изключва — иначе всяка развала би се „хващала“ наужким, само
#  защото листът е отпреди нея, и нямаше да проличи дали сметките вършат
#  работа.
if os.path.exists(PUT) and not os.environ.get('BEZ_LISTA'):
    gotov = open(PUT, encoding='utf-8').read()
    ok('<m>' not in gotov and '</m>' not in gotov,
       'листът: маркерите <m> са изтекли в отпечатаното')
    ok(gotov.count('class="zadacha"') == len(VSICHKI),
       'листът: задачите са %d, а трябва %d'
       % (gotov.count('class="zadacha"'), len(VSICHKI)))
    for i, z in enumerate(VSICHKI, 1):
        ime = 'листът, №%d' % i
        ok('<div class="nom">%d.</div>' % i in gotov, ime + ': номерът липсва')
        ok('[НВО %d, зад. %d]' % (z['godina'], z['nomer_tam']) in gotov,
           ime + ': годината не е отбелязана')
        gol = re.sub(r'<[^>]+>', '', bez_markeri(z['uslovie']))[:40]
        ok(gol.strip() and gol in re.sub(r'<[^>]+>', '', gotov),
           ime + ': условието не е на листа')
        if z['vid'] == 'mc':
            for b, o in zip(BUKVI, z['opts']):
                ok('<div>%s)&nbsp; %s</div>' % (b, o) in gotov,
                   '%s: вариант %s липсва' % (ime, b))
            #  ключът в таблицата сочи същата буква и същия текст
            ok('<b>%s)</b> %s' % (z['klyuch'],
                                  z['opts'][BUKVI.index(z['klyuch'])]) in gotov,
               ime + ': ключът в таблицата не съвпада с варианта')
        else:
            ok(z['otgovor'] in gotov, ime + ': отговорът липсва в ключа')
            for podt in z['podtochki']:
                ok(podt in gotov, ime + ': подточка липсва')
    ok('<td class="c">%d</td></tr>' % sum(z['tochki'] for z in VSICHKI) in gotov,
       'листът: общият брой точки не е верен')
    tochki_redove = len(re.findall(r'<td class="c">НВО \d+, зад\. \d+</td>',
                                   gotov))
    ok(tochki_redove == len(VSICHKI),
       'листът: редовете в ключа са %d, а задачите %d'
       % (tochki_redove, len(VSICHKI)))
else:
    print('(листът още не е сглобен — пропускам проверката му)')

print('минали проверки: %d' % minali)
if padnali:
    print('ПАДНАЛИ (%d):' % len(padnali))
    for p in padnali:
        print(' -', p)
    sys.exit(1)
print('✓ всеки отговор е изкаран наново и съвпада с официалния ключ')
