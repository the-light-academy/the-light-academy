#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сглобява пробното НВО за 7. клас като PDF.

Листът е нарочно близък до истинския по подредба — две части, същите
видове задачи, същият ред на указанията. Но НЕ се представя за
документ на министерството: отгоре стои името на школата, пише, че е
пробен, и е казано откъде са задачите.
"""
import html
import re
import subprocess
import sys
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from nvo.zadachi import (BUKVI, CHAST1_IZBOR, CHAST1_SVOBODEN,  # noqa: E402
                         CHAST2)

HROM = '/opt/pw-browsers/chromium'

STIL = """
@page { size: A4; margin: 18mm 16mm 16mm 16mm; }
* { box-sizing: border-box; }
body { font-family: "Liberation Serif", "DejaVu Serif", Times, serif;
       font-size: 11.6pt; line-height: 1.45; color: #000; margin: 0; }
.shapka { text-align: center; margin-bottom: 14pt; }
.shapka .shkola { font-size: 10pt; letter-spacing: .16em;
                  text-transform: uppercase; color: #444; }
.shapka h1 { font-size: 13pt; margin: 8pt 0 2pt; font-weight: bold;
             letter-spacing: .02em; }
.shapka h2 { font-size: 12pt; margin: 0 0 4pt; font-weight: bold; }
.shapka .podzag { font-size: 11pt; font-style: italic; }
.ot-kade { margin: 10pt auto 0; max-width: 150mm; font-size: 9.2pt;
           line-height: 1.4; color: #333; border: .6pt solid #999;
           padding: 6pt 9pt; text-align: left; }
hr.cherta { border: 0; border-top: 1pt solid #000; margin: 10pt 0 14pt; }
.chast { text-align: center; font-weight: bold; font-size: 12pt;
         margin: 0 0 8pt; }
.ukazanie { font-style: italic; text-decoration: underline;
            text-align: center; margin: 0 auto 14pt; max-width: 150mm;
            font-size: 10.6pt; line-height: 1.5; }
.podnaslov { text-align: center; font-weight: bold; margin: 16pt 0 8pt; }
.zadacha { margin: 0 0 11pt; page-break-inside: avoid; }
.zadacha .red { display: flex; gap: 6pt; align-items: baseline; }
.zadacha .nom { font-weight: bold; min-width: 17pt; }
.zadacha .telo { flex: 1; text-align: justify; }
.godina { font-size: 8.4pt; color: #666; white-space: nowrap;
          margin-left: 5pt; }
.varianti { margin: 4pt 0 0 23pt; }
.varianti div { margin: 1.5pt 0; }
.podt { margin: 3pt 0 0 23pt; }
.podt div { margin: 2pt 0; }
.fr { display: inline-block; vertical-align: middle; text-align: center;
      margin: 0 .18em; line-height: 1.15; font-size: .94em;
      position: relative; top: -.06em; }
.fr .t { display: block; border-bottom: .8pt solid #000; padding: 0 .32em; }
.fr .b { display: block; padding: 0 .32em; }
.varianti div, .zadacha .telo { line-height: 1.5; }
sup { font-size: .72em; vertical-align: .55em; }
sub { font-size: .72em; }
table.dan { border-collapse: collapse; margin: 7pt 0 0 23pt;
            font-size: 10.4pt; }
table.dan td, table.dan th { border: .7pt solid #000; padding: 3pt 8pt;
                             text-align: center; }
.nova-stranica { page-break-before: always; }
table.klyuch { border-collapse: collapse; width: 100%; font-size: 10.2pt;
               margin-top: 10pt; }
table.klyuch th, table.klyuch td { border: .7pt solid #000; padding: 3.5pt 5pt; }
table.klyuch th { background: #eee; font-size: 9.6pt; }
table.klyuch td.c { text-align: center; }
table.klyuch td.tema { color: #333; font-size: 9.6pt; }
.obshto td { font-weight: bold; background: #f4f4f4; }
.kraj { margin-top: 12pt; font-size: 9.4pt; color: #333; font-style: italic; }
"""


def bez_markeri(s):
    return s.replace('<m>', '').replace('</m>', '')


def etiket(z):
    return ('<span class="godina">[НВО %d, зад. %d]</span>'
            % (z['godina'], z['nomer_tam']))


TABLICA_AGENCII = """
<table class="dan">
  <tr><th>Туристическа агенция</th><th>„Атлас“</th><th>„Блян“</th>
      <th>„Мечта“</th></tr>
  <tr><td>% от продадените пакети</td><td>…..%</td><td>30%</td>
      <td>50%</td></tr>
</table>"""


def zadacha_izbor(n, z):
    varianti = ''.join(
        '<div>%s)&nbsp; %s</div>' % (BUKVI[i], o)
        for i, o in enumerate(z['opts']))
    return ('<div class="zadacha"><div class="red">'
            '<div class="nom">%d.</div><div class="telo">%s %s'
            '<div class="varianti">%s</div></div></div></div>'
            % (n, bez_markeri(z['uslovie']), etiket(z), varianti))


def zadacha_svoboden(n, z, tablica=''):
    podt = ''
    if z['podtochki']:
        podt = '<div class="podt">%s</div>' % ''.join(
            '<div>%s)&nbsp; %s</div>' % ('АБВГД'[i], p)
            for i, p in enumerate(z['podtochki']))
    return ('<div class="zadacha"><div class="red">'
            '<div class="nom">%d.</div><div class="telo">%s %s%s%s'
            '</div></div></div>'
            % (n, bez_markeri(z['uslovie']), etiket(z), tablica, podt))


def shapka(podzaglavie):
    return """<div class="shapka">
  <div class="shkola">The Light Academy</div>
  <h1>ПРОБНО НАЦИОНАЛНО ВЪНШНО ОЦЕНЯВАНЕ</h1>
  <h2>ПО МАТЕМАТИКА – VII клас</h2>
  <div class="podzag">%s</div>
</div>""" % podzaglavie


def sglobi():
    n = 0
    parcheta = [shapka('Учебният материал до края на първия срок')]
    parcheta.append("""<div class="ot-kade">
  <b>Това не е изпит на министерството.</b> Всички задачи са взети
  дословно от официалните тестове на НВО по математика за VII клас от
  2020 до 2026 година; в скоби до всяка задача е отбелязано от кой тест
  и под кой номер е била там. Подбрани са само задачи по теми, които
  сме взели до тази седмица. Затова тук няма геометрия, неравенства,
  квадратни уравнения, задачи за капитали, смеси и работа, вероятности
  и статистика — те идват през втория срок.
</div>""")
    parcheta.append('<hr class="cherta">')

    parcheta.append('<div class="chast">ПЪРВА ЧАСТ (90 минути)</div>')
    parcheta.append('<div class="ukazanie">Отговорите на задачите от 1. до '
                    '%d. включително отбелязвайте в листа за отговори.</div>'
                    % len(CHAST1_IZBOR))
    for z in CHAST1_IZBOR:
        n += 1
        parcheta.append(zadacha_izbor(n, z))

    parcheta.append('<div class="podnaslov">Задачи с кратък свободен '
                    'отговор</div>')
    parcheta.append('<div class="ukazanie">Отговорите на задачите от %d. до '
                    '%d. включително запишете на съответното място в листа '
                    'за отговори. Ако задачите съдържат различни подусловия, '
                    'първо запишете А) или Б) и срещу всяка буква напишете '
                    'отговора, който считате за правилен.</div>'
                    % (n + 1, n + len(CHAST1_SVOBODEN)))
    for z in CHAST1_SVOBODEN:
        n += 1
        tabl = TABLICA_AGENCII if z['nomer_tam'] == 19 else ''
        parcheta.append(zadacha_svoboden(n, z, tabl))

    parcheta.append('<div class="nova-stranica"></div>')
    parcheta.append(shapka('Учебният материал до края на първия срок'))
    parcheta.append('<div class="chast">ВТОРА ЧАСТ (90 минути)</div>')
    parcheta.append('<div class="ukazanie">Пълните решения с необходимите '
                    'обосновки на задачите от %d. до %d. включително '
                    'запишете в свитъка за белова.</div>'
                    % (n + 1, n + len(CHAST2)))
    for z in CHAST2:
        n += 1
        parcheta.append(zadacha_svoboden(n, z))

    #  --- ключът -------------------------------------------------------
    parcheta.append('<div class="nova-stranica"></div>')
    parcheta.append(shapka('Ключ с верните отговори'))
    redove = []
    k = 0
    for z in CHAST1_IZBOR:
        k += 1
        redove.append('<tr><td class="c">%d</td><td class="tema">%s</td>'
                      '<td class="c">НВО %d, зад. %d</td><td class="c">'
                      '<b>%s)</b> %s</td><td class="c">%d</td></tr>'
                      % (k, z['tema'], z['godina'], z['nomer_tam'],
                         z['klyuch'], z['opts'][BUKVI.index(z['klyuch'])],
                         z['tochki']))
    for z in CHAST1_SVOBODEN + CHAST2:
        k += 1
        redove.append('<tr><td class="c">%d</td><td class="tema">%s</td>'
                      '<td class="c">НВО %d, зад. %d</td><td>%s</td>'
                      '<td class="c">%d</td></tr>'
                      % (k, z['tema'], z['godina'], z['nomer_tam'],
                         z['otgovor'], z['tochki']))
    vsички = CHAST1_IZBOR + CHAST1_SVOBODEN + CHAST2
    redove.append('<tr class="obshto"><td class="c" colspan="4">Общо</td>'
                  '<td class="c">%d</td></tr>'
                  % sum(z['tochki'] for z in vsички))
    parcheta.append('<table class="klyuch"><tr><th>№</th><th>Тема</th>'
                    '<th>Откъде е взета</th><th>Верен отговор</th>'
                    '<th>Точки</th></tr>%s</table>' % ''.join(redove))
    parcheta.append('<div class="kraj">Първа част — %d точки. Втора част — '
                    '%d точки. Задачите от втората част се оценяват по '
                    'стъпки, както в официалните тестове.</div>'
                    % (sum(z['tochki'] for z in CHAST1_IZBOR + CHAST1_SVOBODEN),
                       sum(z['tochki'] for z in CHAST2)))

    return ('<!DOCTYPE html><html lang="bg"><head><meta charset="utf-8">'
            '<title>Пробно НВО по математика — VII клас, първи срок</title>'
            '<style>%s</style></head><body>%s</body></html>'
            % (STIL, '\n'.join(parcheta)))


def main():
    html_put = KOREN / 'probno_nvo_7_srok1.html'
    pdf_put = KOREN / 'probno_nvo_7_srok1.pdf'
    html_put.write_text(sglobi(), encoding='utf-8')
    subprocess.run(
        [HROM, '--headless', '--no-sandbox', '--disable-gpu',
         '--no-pdf-header-footer', '--print-to-pdf=%s' % pdf_put,
         html_put.as_uri()],
        check=True, capture_output=True, timeout=180)
    print('%s · %.1f KB' % (html_put.name, html_put.stat().st_size / 1024))
    print('%s · %.1f KB' % (pdf_put.name, pdf_put.stat().st_size / 1024))


if __name__ == '__main__':
    main()
