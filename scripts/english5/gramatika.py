#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Правилата за формите на английския — пресмятани, не преписвани.

Листовете за юнити 3–8 не записват отговори. Те записват обстановката:
кой е подлогът, кой е глаголът, утвърдително ли е или отрицателно,
бройно ли е съществителното. Формата излиза оттук.

Така сбъркана форма няма къде да се напише. А
scripts/check_english5_u3_8.py изкарва същите форми ВТОРИ ПЪТ, по своя
си път, и сверява двете.

Какво има тук:
  prevazhodna   big → the biggest · ugly → the ugliest · the most …
  sravnitelna   big → bigger
  ing_forma     make → making · run → running · lie → lying
  treto_lice    go → goes · study → studies · have → has
  minalo        stop → stopped · carry → carried · go → went
  sega_prod     I + work → I am working · she + not → she isn’t working
  sega_prosto   she + study → she studies · they + not → they don’t study
  minalo_izr    she + go → she went · she + not → she didn’t go
  shte          I + go → I will go · I + not → I won’t go
  shte_praviq   I + go → I am going to go
  obekten       I → me · he → him · they → them
"""

GLASNI = 'aeiou'
NEUDVOQEMI = 'wxy'

#  Неправилните глаголи от Unit 6 и Unit 7 на учебника.
NEPRAVILNI = {
    'be': 'was', 'become': 'became', 'begin': 'began', 'break': 'broke',
    'bring': 'brought', 'build': 'built', 'buy': 'bought', 'catch': 'caught',
    'choose': 'chose', 'come': 'came', 'cut': 'cut', 'do': 'did',
    'drink': 'drank', 'drive': 'drove', 'eat': 'ate', 'fall': 'fell',
    'feel': 'felt', 'find': 'found', 'fly': 'flew', 'get': 'got',
    'give': 'gave', 'go': 'went', 'grow': 'grew', 'have': 'had',
    'hear': 'heard', 'keep': 'kept', 'know': 'knew', 'leave': 'left',
    'lose': 'lost', 'make': 'made', 'meet': 'met', 'put': 'put',
    'read': 'read', 'ride': 'rode', 'run': 'ran', 'say': 'said',
    'see': 'saw', 'sell': 'sold', 'send': 'sent', 'sing': 'sang',
    'sit': 'sat', 'sleep': 'slept', 'speak': 'spoke', 'spend': 'spent',
    'stand': 'stood', 'swim': 'swam', 'take': 'took', 'teach': 'taught',
    'tell': 'told', 'think': 'thought', 'understand': 'understood',
    'wear': 'wore', 'win': 'won', 'write': 'wrote',
}

#  Прилагателни, които не се подчиняват на правилото.
NEPRAVILNI_PRIL = {
    'good': ('better', 'the best'),
    'bad': ('worse', 'the worst'),
    'far': ('further', 'the furthest'),
    'little': ('less', 'the least'),
    'many': ('more', 'the most'),
    'much': ('more', 'the most'),
}

MESTOIMENIQ = {'i': 'me', 'you': 'you', 'he': 'him', 'she': 'her',
               'it': 'it', 'we': 'us', 'they': 'them'}

MN_PODLOZI = {'i', 'you', 'we', 'they'}
ED_PODLOZI = {'he', 'she', 'it'}


# ── звукове и срички ─────────────────────────────────────────────────
def grupi_glasni(duma):
    """Колко групи от съседни гласни има в думата — груба сметка за срички."""
    d = duma.lower()
    if d.endswith('e') and not d.endswith(('ee', 'oe', 'ye', 'ie')):
        d = d[:-1]                       # нямото „е“ не прави сричка
    broi, predi = 0, False
    for b in d:
        sega = b in GLASNI
        if sega and not predi:
            broi += 1
        predi = sega
    return max(broi, 1)


def udvoqva_li(duma):
    """Къса дума, която свършва на съгласна-гласна-съгласна → удвоява."""
    d = duma.lower()
    if len(d) < 3 or grupi_glasni(d) != 1:
        return False
    a, b, c = d[-3], d[-2], d[-1]
    return (a not in GLASNI and b in GLASNI
            and c not in GLASNI and c not in NEUDVOQEMI)


def udvoqva_l(duma):
    """Британското правило: travel → travelled, cancel → cancelling.

    Крайното „l“ след ЕДНА гласна се удвоява. След две гласни — не
    (feel, cool), затова се гледа и буквата преди гласната.
    """
    d = duma.lower()
    return (len(d) >= 3 and d.endswith('l') and d[-2] in GLASNI
            and d[-3] not in GLASNI)


def suglasna_i_y(duma):
    d = duma.lower()
    return len(d) > 1 and d.endswith('y') and d[-2] not in GLASNI


# ── прилагателни ─────────────────────────────────────────────────────
def kratko_li(pril):
    """Къса ли е думата — взема -er/-est, или дълга — взема more/most."""
    d = pril.lower()
    if d in NEPRAVILNI_PRIL:
        return True
    srichki = grupi_glasni(d)
    if srichki == 1:
        return True
    if srichki == 2 and (d.endswith('y') or d.endswith('er')
                         or d.endswith('le') or d.endswith('ow')):
        return True
    return False


def _nastavka(pril, kratka, dulga):
    d = pril.lower()
    if d in NEPRAVILNI_PRIL:
        return NEPRAVILNI_PRIL[d][0 if kratka == 'er' else 1]
    if not kratko_li(d):
        return dulga + ' ' + d
    if suglasna_i_y(d):
        osnova = d[:-1] + 'i'
    elif d.endswith('e'):
        osnova = d[:-1]
    elif udvoqva_li(d):
        osnova = d + d[-1]
    else:
        osnova = d
    return osnova + kratka


def sravnitelna(pril):
    """big → bigger · ugly → uglier · dangerous → more dangerous"""
    return _nastavka(pril, 'er', 'more')


def prevazhodna(pril):
    """big → the biggest · ugly → the ugliest · the most dangerous"""
    d = pril.lower()
    if d in NEPRAVILNI_PRIL:
        return NEPRAVILNI_PRIL[d][1]
    if not kratko_li(d):
        return 'the most ' + d
    return 'the ' + _nastavka(d, 'est', 'most')


# ── глаголни форми ───────────────────────────────────────────────────
def ing_forma(glagol):
    """make → making · run → running · lie → lying · see → seeing"""
    d = glagol.lower()
    if d.endswith('ie'):
        return d[:-2] + 'ying'
    if d.endswith('e') and not d.endswith(('ee', 'oe', 'ye')):
        return d[:-1] + 'ing'
    if udvoqva_li(d) or udvoqva_l(d):
        return d + d[-1] + 'ing'
    return d + 'ing'


def treto_lice(glagol):
    """go → goes · study → studies · watch → watches · have → has"""
    d = glagol.lower()
    if d == 'have':
        return 'has'
    if d == 'be':
        return 'is'
    if d == 'do':
        return 'does'
    if d == 'go':
        return 'goes'
    if suglasna_i_y(d):
        return d[:-1] + 'ies'
    if d.endswith(('s', 'sh', 'ch', 'x', 'z', 'o')):
        return d + 'es'
    return d + 's'


def minalo(glagol):
    """stop → stopped · carry → carried · like → liked · go → went"""
    d = glagol.lower()
    if d in NEPRAVILNI:
        return NEPRAVILNI[d]
    if d.endswith('e'):
        return d + 'd'
    if suglasna_i_y(d):
        return d[:-1] + 'ied'
    if udvoqva_li(d) or udvoqva_l(d):
        return d + d[-1] + 'ed'
    return d + 'ed'


def pravilen_li(glagol):
    return glagol.lower() not in NEPRAVILNI


# ── цели изречения ───────────────────────────────────────────────────
def _bit(podlog, minalo_li=False):
    """Коя форма на to be иска този подлог."""
    d = podlog.lower().strip()
    if minalo_li:
        if d == 'i' or d in ED_PODLOZI:
            return 'was'
        if d in MN_PODLOZI:
            return 'were'
        return 'was' if edinichen(podlog) else 'were'
    if d == 'i':
        return 'am'
    if d in ED_PODLOZI:
        return 'is'
    if d in MN_PODLOZI:
        return 'are'
    return 'is' if edinichen(podlog) else 'are'


def edinichen(podlog):
    """Един ли е подлогът — по последната му дума."""
    d = podlog.lower().strip().rstrip('.,?!').split()
    if not d:
        return True
    posledna = d[-1]
    if posledna in MN_PODLOZI:
        return False
    if posledna in ED_PODLOZI or posledna == 'i':
        return posledna != 'i'
    if posledna in ('people', 'children', 'men', 'women'):
        return False
    if posledna.endswith('ss') or posledna in ('bus', 'glass', 'news'):
        return True
    return not posledna.endswith('s')


def sega_prod(podlog, glagol, vid='tv'):
    """I + work → am working · she + not → isn’t working · ? → Is she working"""
    bit = _bit(podlog)
    ing = ing_forma(glagol)
    if vid == 'tv':
        return bit + ' ' + ing
    if vid == 'otr':
        return {'am': 'am not', 'is': 'isn’t', 'are': 'aren’t'}[bit] + ' ' + ing
    return bit.capitalize() if vid == 'vup_bit' else bit + ' ' + ing


def sega_prosto(podlog, glagol, vid='tv'):
    """she + study → studies · she + not → doesn’t study · they → study"""
    ed = podlog.lower().strip() not in MN_PODLOZI and edinichen(podlog)
    if vid == 'tv':
        return treto_lice(glagol) if ed else glagol.lower()
    if vid == 'otr':
        return ('doesn’t ' if ed else 'don’t ') + glagol.lower()
    return ('Does' if ed else 'Do')


def minalo_izr(glagol, vid='tv'):
    """go → went · not → didn’t go · ? → Did"""
    if vid == 'tv':
        return minalo(glagol)
    if vid == 'otr':
        return 'didn’t ' + glagol.lower()
    return 'Did'


def shte(glagol, vid='tv'):
    """go → will go · not → won’t go"""
    return ('will ' if vid == 'tv' else 'won’t ') + glagol.lower()


def shte_praviq(podlog, glagol, vid='tv'):
    """I + visit → am going to visit · she + not → isn’t going to visit"""
    bit = _bit(podlog)
    if vid == 'tv':
        return bit + ' going to ' + glagol.lower()
    if vid == 'otr':
        return ({'am': 'am not', 'is': 'isn’t', 'are': 'aren’t'}[bit]
                + ' going to ' + glagol.lower())
    return bit.capitalize()


def bese(chislo, vid='tv'):
    """there was / there were / there wasn’t / Were there"""
    mn = (chislo == 'mn')
    if vid == 'tv':
        return 'There were' if mn else 'There was'
    if vid == 'otr':
        return 'There weren’t' if mn else 'There wasn’t'
    return 'Were there' if mn else 'Was there'


def obekten(mestoimenie):
    """I → me · he → him · they → them"""
    return MESTOIMENIQ[mestoimenie.lower().strip()]


def moga(glagol, vid='tv'):
    """can + основна форма. Без „to“ и без „-s“ — това са двете грешки."""
    return ('can ' if vid == 'tv' else 'can’t ') + glagol.lower()


# ── правила, които зависят от самото изречение ───────────────────────
PROD_BELEZI = ('now', 'at the moment', 'today', 'look!', 'listen!',
               'right now', 'this week')
PROSTO_BELEZI = ('every day', 'every week', 'every morning', 'usually',
                 'always', 'often', 'never', 'sometimes', 'on mondays',
                 'at the weekend', 'twice a week')


def kogato(izrechenie):
    """Сега, в този миг → продължително. Всеки ден → просто.

    Решава ОБСТОЯТЕЛСТВОТО за време в изречението, не нещо записано
    отстрани. Ако в изречението има белези и от двата вида или от
    никой, връща None — тогава задачата е негодна.
    """
    t = ' ' + izrechenie.lower().replace('’', '’') + ' '
    prod = any(b in t for b in PROD_BELEZI)
    prosto = any(b in t for b in PROSTO_BELEZI)
    if prod == prosto:
        return None
    return 'prod' if prod else 'prosto'


#  Небройните съществителни от Unit 5.
NEBROINI = {'rice', 'bread', 'water', 'milk', 'cheese', 'meat', 'sugar',
            'butter', 'fruit', 'pasta', 'juice', 'tea', 'coffee', 'soup',
            'chocolate', 'food', 'money', 'time'}


def broino(duma):
    return duma.lower().strip() not in NEBROINI


def edno_ili_nqkolko(duma, mnojestveno=False):
    """a / an / some — по бройността и по първия звук."""
    d = duma.lower().strip()
    if mnojestveno or not broino(d):
        return 'some'
    return 'an' if d[0] in 'aeiou' else 'a'


def kolichestvo(vid, broino_li, s_how=False):
    """some / any / much / many — по вида на изречението и бройността."""
    if s_how:
        return 'many' if broino_li else 'much'
    return 'some' if vid == 'tv' else 'any'


def izvedi(red):
    """Отговорът на един ред — пресметнат от правилото му."""
    p = red['pravilo']
    vid = p[0]
    if vid == 'prev':
        return prevazhodna(p[1])
    if vid == 'srav':
        return sravnitelna(p[1])
    if vid == 'ing':
        return ing_forma(p[1])
    if vid == '3l':
        return treto_lice(p[1])
    if vid == 'min':
        return minalo(p[1])
    if vid == 'moga':
        return moga(p[1], p[2] if len(p) > 2 else 'tv')
    if vid == 'prod':
        return sega_prod(p[1], p[2], p[3] if len(p) > 3 else 'tv')
    if vid == 'prosto':
        return sega_prosto(p[1], p[2], p[3] if len(p) > 3 else 'tv')
    if vid == 'minizr':
        return minalo_izr(p[1], p[2] if len(p) > 2 else 'tv')
    if vid == 'shte':
        return shte(p[1], p[2] if len(p) > 2 else 'tv')
    if vid == 'going':
        return shte_praviq(p[1], p[2], p[3] if len(p) > 3 else 'tv')
    if vid == 'bese':
        return bese(p[1], p[2] if len(p) > 2 else 'tv')
    if vid == 'obekt':
        return obekten(p[1])
    if vid == 'vreme':
        #  сега продължително или сега просто — решава обстоятелството
        kak = kogato(red['predi'] + ' ' + red.get('sled', ''))
        assert kak, 'няма ясно обстоятелство за време: ' + red['predi']
        return (sega_prod(p[1], p[2]) if kak == 'prod'
                else sega_prosto(p[1], p[2]))
    if vid == 'edno':
        return edno_ili_nqkolko(p[1], len(p) > 2 and p[2] == 'mn')
    if vid == 'kol':
        return kolichestvo(p[1], broino(p[2]), len(p) > 3 and p[3])
    if vid == 'duma':
        return p[1]
    raise AssertionError('непознато правило: ' + repr(p))
