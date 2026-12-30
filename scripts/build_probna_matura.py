#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сглобява пробната матура за платформата — същите задачи като PDF-а.

Задачите идват от scripts/nvo/zadachi.py, за да няма две истини: онова,
което е на хартия, и онова, което е на екрана, се пишат от едно място и
минават през една и съща проверка.

Устройство на листа:
  Първи модул   90 минути · задачи 1–18 с избор + табличка за 19–21
  Втори модул   90 минути · задачи 22–24, описват се с думи и цифри

Първият модул се проверява сам. Вторият отива за ръчна проверка —
както е и на истинското НВО, където втората част се оценява по стъпки.
"""
import json
import re
import sys
from pathlib import Path

KOREN = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from nvo.zadachi import (BUKVI, CHAST1_IZBOR, CHAST1_SVOBODEN,  # noqa: E402
                         CHAST2)

OSNOVA = KOREN / 'homework_7_w17.html'
IZHOD = KOREN / 'probna_matura_7_srok1.html'
SLUG = 'pm7-srok1'
MINUTI = 90


def bez_markeri(s):
    return s.replace('<m>', '').replace('</m>', '')


def cql(x):
    """Цяло число се пише като цяло: „60“, не „60.0“."""
    return int(x) if abs(x - round(x)) < 1e-9 else x


def stila_ot_osnovata():
    """Стилът се взема от съществуващ лист, за да изглежда еднакво."""
    tekst = OSNOVA.read_text(encoding='utf-8')
    m = re.search(r'<style>(.*?)</style>', tekst, re.S)
    assert m, 'в основата няма стил'
    return m.group(1)


DOPULNITELEN_STIL = """
/*  Пробната матура добавя към листа три неща: лента с времето, която
    стои отгоре, табличката за кратките отговори и полетата за втория
    модул. Всичко друго е както при домашните.  */
.mod-bar { position: sticky; top: 0; z-index: 30; display: flex;
  align-items: center; justify-content: space-between; gap: 12px;
  padding: 10px 14px; margin: 0 0 18px;
  background: var(--card, #fff); border: 1px solid var(--line, #d9d9e3);
  border-radius: 14px; box-shadow: 0 2px 10px rgba(0,0,0,.06); }
.mod-bar__ime { font-weight: 700; }
.mod-bar__time { font-variant-numeric: tabular-nums; font-size: 1.22rem;
  font-weight: 700; padding: 4px 12px; border-radius: 999px;
  background: color-mix(in srgb, var(--accent, #3b5bdb) 12%, transparent); }
.mod-bar__time.malko { background: #fde8e8; color: #a61b1b; }
.mod-bar__time.svurshi { background: #eee; color: #666; }
.zakluchen { opacity: .55; pointer-events: none; }
.start-kart { border: 1px solid var(--line, #d9d9e3); border-radius: 16px;
  padding: 20px 22px; margin: 0 0 20px; background: var(--card, #fff); }
.start-kart h2 { margin: 0 0 8px; font-size: 1.12rem; }
.start-kart ul { margin: 8px 0 14px; padding-left: 20px; }
.start-kart li { margin: 4px 0; }
.godina-etiket { font-size: .76rem; color: var(--muted, #6b6b76);
  white-space: nowrap; margin-left: 6px; }
table.tabl { width: 100%; border-collapse: collapse; margin: 10px 0 0; }
table.tabl th, table.tabl td { border: 1px solid var(--line, #d9d9e3);
  padding: 8px 10px; text-align: left; }
table.tabl th { background: color-mix(in srgb, var(--ink, #1a1a1f) 5%, transparent);
  font-size: .86rem; }
table.tabl td.nom { width: 68px; font-weight: 700; text-align: center; }
table.tabl input { width: 100%; border: 0; background: transparent;
  font: inherit; color: inherit; padding: 4px 2px; }
table.tabl input:focus { outline: 2px solid var(--accent, #3b5bdb);
  outline-offset: 2px; border-radius: 6px; }
.m2-podt { margin: 10px 0 0; }
.m2-podt label { display: block; margin: 0 0 4px; font-weight: 600; }
.m2-podt textarea { width: 100%; min-height: 76px; resize: vertical;
  border: 1px solid var(--line, #d9d9e3); border-radius: 10px;
  padding: 8px 10px; font: inherit; color: inherit;
  background: var(--card, #fff); }
.m2-podt textarea:focus { outline: 2px solid var(--accent, #3b5bdb);
  outline-offset: 1px; }
.m2-hint { font-size: .84rem; color: var(--muted, #6b6b76); margin: 2px 0 0; }
.fr { display: inline-block; vertical-align: middle; text-align: center;
  margin: 0 .18em; line-height: 1.15; font-size: .94em; }
.fr .t { display: block; border-bottom: 1px solid currentColor;
  padding: 0 .32em; }
.fr .b { display: block; padding: 0 .32em; }
.vyarno-red { background: color-mix(in srgb, #2f9e44 14%, transparent); }
.greshno-red { background: color-mix(in srgb, #e03131 12%, transparent); }
.klyuch-red { font-size: .86rem; color: var(--muted, #6b6b76); }
/*  Копчетата изглеждат като на домашните — същият стил като в дока.  */
.check-btn { font-family: 'Fredoka'; font-weight: 600; font-size: 15.5px;
  border: none; border-radius: 11px; padding: 11px 20px; cursor: pointer;
  color: #2D1F0E; background: var(--accent);
  transition: transform .1s ease, opacity .15s ease; }
.check-btn:hover { opacity: .92; }
.check-btn:active { transform: scale(.97); }
.check-btn:disabled { opacity: .5; cursor: default; transform: none; }
"""


def danni():
    """Задачите, подредени за екрана. Номерацията е като на хартия."""
    n = 0
    mc = []
    for z in CHAST1_IZBOR:
        n += 1
        mc.append({'n': n, 'godina': z['godina'], 'tam': z['nomer_tam'],
                   'uslovie': bez_markeri(z['uslovie']), 'opts': z['opts'],
                   'veren': BUKVI.index(z['klyuch']), 'tochki': z['tochki'],
                   'tema': z['tema']})
    redove, svobodni = [], []
    for z in CHAST1_SVOBODEN:
        n += 1
        svobodni.append({'n': n, 'godina': z['godina'], 'tam': z['nomer_tam'],
                         'uslovie': bez_markeri(z['uslovie']),
                         'podtochki': z['podtochki'], 'tema': z['tema'],
                         'tablica': z['nomer_tam'] == 19})
        if z['podtochki']:
            for i, (tekst, tochno) in enumerate(z['otgovori']):
                redove.append({
                    'etiket': '%d%s' % (n, 'АБВГД'[i]),
                    'vupros': z['podtochki'][i],
                    'otgovor': list(tochno) if isinstance(tochno, tuple)
                               else [tochno],
                    'pokazvan': re.sub(r'<[^>]+>', '', tekst),
                    'tochki': round(z['tochki'] / len(z['otgovori']), 2)})
        else:
            tekst, tochno = z['otgovori'][0]
            redove.append({
                'etiket': str(n), 'vupros': '',
                'otgovor': list(tochno) if isinstance(tochno, tuple)
                           else [tochno],
                'pokazvan': re.sub(r'<[^>]+>', '', tekst),
                'tochki': z['tochki']})
    modul2 = []
    for z in CHAST2:
        n += 1
        modul2.append({
            'n': n, 'godina': z['godina'], 'tam': z['nomer_tam'],
            'uslovie': bez_markeri(z['uslovie']), 'tema': z['tema'],
            'tochki': z['tochki'],
            'podtochki': [{'bukva': 'АБВГД'[i], 'vupros': p,
                           'otgovor': re.sub(r'<[^>]+>', '',
                                             z['otgovori'][i][0]),
                           'tochki': round(z['tochki'] / len(z['podtochki']), 2)}
                          for i, p in enumerate(z['podtochki'])]})
    return mc, svobodni, redove, modul2


TABLICA_AGENCII = (
    '<table class="tabl" style="margin-bottom:6px">'
    '<tr><th>Туристическа агенция</th><th>„Атлас“</th><th>„Блян“</th>'
    '<th>„Мечта“</th></tr>'
    '<tr><td>% от продадените пакети</td><td>…..%</td><td>30%</td>'
    '<td>50%</td></tr></table>')


def sglobi():
    mc, svobodni, redove, modul2 = danni()
    m1_tochki = (sum(z['tochki'] for z in mc)
                 + sum(r['tochki'] for r in redove))
    m2_tochki = sum(z['tochki'] for z in modul2)
    osnova = OSNOVA.read_text(encoding='utf-8')
    glava = osnova[:osnova.index('<style>')]
    glava = glava.replace(
        'Домашно — Текстови задачи: движение — 7. клас',
        'Пробна матура по математика — 7. клас, първи срок')
    glava = re.sub(r'<meta name="description"[^>]*>',
                   '<meta name="description" content="Пробна матура по '
                   'математика за 7. клас върху материала от първия срок: '
                   'два модула по 90 минути, задачи от официалните тестове '
                   'на НВО 2020–2026. За ученици с профил в платформата." />',
                   glava)
    glava = glava.replace('Домашно · 7. клас · седмица 17',
                          'Пробна матура · 7. клас')
    glava = glava.replace('<span class="tlp-bar__short">Домашно</span>',
                          '<span class="tlp-bar__short">Матура</span>')

    telo = """
<p class="gate" id="gate" hidden></p>

<div class="wrap" id="sheet" hidden>
  <header class="hw">
    <div class="eyebrow"><span class="dot"></span>Пробна матура · 7. клас</div>
    <h1>Пробна матура — <em>материалът до края на първия срок</em></h1>
    <div class="subhead">Двайсет и четири задачи в два модула по 90 минути,
      всичките взети от официалните тестове на НВО за 2020–2026 г. До всяка
      задача пише от коя година е. Първият модул се проверява веднага,
      вторият го проверява учителят.</div>
  </header>

  <div class="start-kart" id="startKart">
    <h2>Преди да започнеш</h2>
    <ul>
      <li><b>Първи модул — 90 минути.</b> Задачи 1–18 с избираем отговор и
        табличка за задачи 19–21.</li>
      <li><b>Втори модул — 90 минути.</b> Задачи 22–24: описваш решението
        с думи и цифри.</li>
      <li>Времето тръгва, щом натиснеш копчето, и върви дори да затвориш
        страницата. Като свърши, модулът се предава сам.</li>
      <li>Вторият модул се отваря чак след като предадеш първия.</li>
    </ul>
    <button type="button" class="check-btn" id="startM1">Започни първия
      модул</button>
  </div>

  <section id="modul1" hidden>
    <div class="mod-bar">
      <span class="mod-bar__ime">Първи модул · задачи 1–21</span>
      <span class="mod-bar__time" id="chasovnik1">90:00</span>
    </div>
    <div class="questions" id="vuprosi1"></div>
    <h2 class="podnaslov" style="margin-top:22px">Задачи с кратък свободен
      отговор</h2>
    <p class="m2-hint">Запиши отговорите в табличката — само число или
      кратък отговор, без решението.</p>
    <div id="svobodni1"></div>
    <button type="button" class="check-btn" id="predaiM1" style="margin-top:18px">
      Предай първия модул</button>
  </section>

  <section id="modul2" hidden style="margin-top:26px">
    <div class="mod-bar">
      <span class="mod-bar__ime">Втори модул · задачи 22–24</span>
      <span class="mod-bar__time" id="chasovnik2">90:00</span>
    </div>
    <div id="vuprosi2"></div>
    <button type="button" class="check-btn" id="predaiM2" style="margin-top:18px">
      Предай втория модул</button>
  </section>

  <div class="result-panel" id="resultPanel" hidden>
    <h2 id="rezZaglavie">Готово</h2>
    <p id="rezTekst"></p>
    <div id="rezKlyuch"></div>
    <p class="save-note" id="saveNote" hidden></p>
  </div>
</div>
"""

    skript = """
const SLUG = %(slug)s;
const MINUTI = %(minuti)d;
const MC = %(mc)s;
const SVOBODNI = %(svobodni)s;
const REDOVE = %(redove)s;
const MODUL2 = %(modul2)s;
const M1_TOCHKI = %(m1)s, M2_TOCHKI = %(m2)s;
const BUKVI = ['А', 'Б', 'В', 'Г'];
const TABLICA_AGENCII = %(tabl)s;

const izbrano = {};          /* номер на задача → индекс на избрания отговор */
let predaden1 = false, predaden2 = false;

/* ------------------------------------------------------------------ *
 *  Времето
 *  Началото се пази в браузъра, за да не се подновява при презареждане:
 *  иначе модулът щеше да се кара отначало всеки път.
 * ------------------------------------------------------------------ */
function kluch(modul){ return 'pm7-' + modul + '-nachalo'; }

function trugni(modul){
  if(!localStorage.getItem(kluch(modul))){
    localStorage.setItem(kluch(modul), String(Date.now()));
  }
}

function ostavashti(modul){
  const n = Number(localStorage.getItem(kluch(modul)) || 0);
  if(!n) return MINUTI * 60;
  return Math.max(0, MINUTI * 60 - Math.floor((Date.now() - n) / 1000));
}

function pishiVreme(modul){
  const el = document.getElementById('chasovnik' + modul);
  const s = ostavashti(modul);
  const m = Math.floor(s / 60), sek = s %% 60;
  el.textContent = String(m).padStart(2, '0') + ':' + String(sek).padStart(2, '0');
  el.classList.toggle('malko', s > 0 && s <= 300);
  el.classList.toggle('svurshi', s === 0);
  return s;
}

function karajVreme(modul, kogatoSvurshi){
  const tik = () => {
    if(ostavashti(modul) === 0){ pishiVreme(modul); kogatoSvurshi(); return; }
    pishiVreme(modul);
    setTimeout(tik, 1000);
  };
  tik();
}

/* ------------------------------------------------------------------ *
 *  Рисуване
 * ------------------------------------------------------------------ */
function etiket(z){
  return '<span class="godina-etiket">[НВО ' + z.godina + ', зад. ' +
         z.tam + ']</span>';
}

function risuvaiMC(){
  document.getElementById('vuprosi1').innerHTML = MC.map(z => {
    const izbori = z.opts.map((o, i) =>
      '<button type="button" class="choice" data-q="' + z.n + '" data-c="' + i +
      '"><span class="choice-letter">' + BUKVI[i] + '</span>' +
      '<span class="choice-text">' + o + '</span></button>').join('');
    return '<article class="q" id="q' + z.n + '"><div class="q-head">' +
      '<span class="qnum">' + z.n + '</span>' +
      '<div class="q-text">' + z.uslovie + etiket(z) + '</div></div>' +
      '<div class="choices">' + izbori + '</div></article>';
  }).join('');
  document.querySelectorAll('.choice').forEach(b => {
    b.addEventListener('click', () => {
      if(predaden1) return;
      const q = Number(b.dataset.q), c = Number(b.dataset.c);
      izbrano[q] = c;
      document.querySelectorAll('.choice[data-q="' + q + '"]')
        .forEach(x => x.classList.remove('selected'));
      b.classList.add('selected');
    });
  });
}

function risuvaiSvobodni(){
  const parcheta = SVOBODNI.map(z => {
    const moi = REDOVE.filter(r => r.etiket.replace(/[^0-9]/g, '') ===
                                   String(z.n));
    const redove = moi.map(r =>
      '<tr><td class="nom">' + r.etiket + '</td>' +
      (r.vupros ? '<td>' + r.vupros + '</td>' : '') +
      '<td><input type="text" data-red="' + r.etiket +
      '" autocomplete="off" placeholder="отговор"></td></tr>').join('');
    const shapka = moi[0] && moi[0].vupros
      ? '<tr><th>№</th><th>Въпрос</th><th>Твоят отговор</th></tr>'
      : '<tr><th>№</th><th>Твоят отговор</th></tr>';
    return '<article class="q"><div class="q-head">' +
      '<span class="qnum">' + z.n + '</span><div class="q-text">' +
      z.uslovie + etiket(z) + (z.tablica ? TABLICA_AGENCII : '') +
      '</div></div><table class="tabl">' + shapka + redove +
      '</table></article>';
  });
  document.getElementById('svobodni1').innerHTML = parcheta.join('');
}

function risuvaiModul2(){
  document.getElementById('vuprosi2').innerHTML = MODUL2.map(z => {
    const podt = z.podtochki.map(p =>
      '<div class="m2-podt"><label for="m2-' + z.n + p.bukva + '">' +
      p.bukva + ')&nbsp; ' + p.vupros + '</label>' +
      '<textarea id="m2-' + z.n + p.bukva + '" data-z="' + z.n +
      '" data-b="' + p.bukva + '" placeholder="Опиши решението с думи и ' +
      'цифри"></textarea></div>').join('');
    return '<article class="q"><div class="q-head">' +
      '<span class="qnum">' + z.n + '</span><div class="q-text">' +
      z.uslovie + etiket(z) + '</div></div>' + podt + '</article>';
  }).join('');
}

/* ------------------------------------------------------------------ *
 *  Четене на написаното
 *  Приема „90“, „90 места“, „216 000 лв.“, „1,6 m/s“, „20%%“ — цифрите
 *  са едно и също нещо, както и да са записани наоколо.
 * ------------------------------------------------------------------ */
function chisla(tekst, edno){
  /*  Запетаята значи две различни неща: в „1,6“ е десетична, а в
      „36, 54, 90“ дели числата. Решава се по това колко числа чакаме:
      при един отговор запетаята е десетична, при няколко — разделител.  */
  let t = String(tekst);
  t = edno ? t.replace(/\\s/g, '').replace(/,/g, '.')
           : t.replace(/,/g, ' ').replace(/(\\d)[  ](?=\\d{3}\\b)/g, '$1');
  return (t.match(/-?\\d+(?:\\.\\d+)?(?:\\/\\d+)?/g) || []).map(s => {
    if(s.indexOf('/') > -1){
      const [a, b] = s.split('/');
      return Number(a) / Number(b);
    }
    return Number(s);
  });
}

function verenRed(r, dadeno){
  const edno = r.otgovor.length === 1;
  const moite = chisla(dadeno, edno);
  const tryabva = r.otgovor.map(o => chisla(o, true)[0]);
  if(!moite.length) return false;
  if(tryabva.length === 1) return Math.abs(moite[0] - tryabva[0]) < 1e-9;
  const sort = a => a.slice().sort((p, q) => p - q);
  if(moite.length !== tryabva.length) return false;
  const A = sort(moite), B = sort(tryabva);
  return A.every((v, i) => Math.abs(v - B[i]) < 1e-9);
}

/* ------------------------------------------------------------------ *
 *  Предаване
 * ------------------------------------------------------------------ */
function predaiModul1(samo){
  if(predaden1) return;
  predaden1 = true;
  document.getElementById('modul1').classList.add('zakluchen');
  document.getElementById('predaiM1').disabled = true;
  document.getElementById('modul2').hidden = false;
  trugni(2);
  karajVreme(2, () => predaiModul2(true));
  risuvaiModul2();
  document.getElementById('modul2').scrollIntoView({behavior: 'smooth'});
  if(samo){
    const n = document.getElementById('saveNote');
    n.textContent = 'Времето за първия модул свърши — предаден е сам.';
    n.hidden = false;
  }
}

function sbiraiModul1(){
  const zapisi = [];
  let tochki = 0;
  MC.forEach(z => {
    const pick = (z.n in izbrano) ? izbrano[z.n] : null;
    const veren = pick === z.veren;
    if(veren) tochki += z.tochki;
    zapisi.push({id: 'q' + z.n, kind: 'mc', prompt: 'Задача ' + z.n,
      earned: veren ? z.tochki : 0, max: z.tochki, correct: veren,
      options: z.opts, correctIndex: z.veren, chosenIndex: pick,
      correctAnswer: z.opts[z.veren]});
  });
  REDOVE.forEach(r => {
    const pole = document.querySelector('input[data-red="' + r.etiket + '"]');
    const dadeno = pole ? pole.value.trim() : '';
    const veren = dadeno !== '' && verenRed(r, dadeno);
    if(veren) tochki += r.tochki;
    zapisi.push({id: 'q' + r.etiket, kind: 'free',
      prompt: 'Задача ' + r.etiket, earned: veren ? r.tochki : 0,
      max: r.tochki, correct: veren, studentAnswer: dadeno || '(няма отговор)',
      correctAnswer: r.pokazvan});
    if(pole){
      pole.closest('tr').classList.add(veren ? 'vyarno-red' : 'greshno-red');
    }
  });
  return {tochki: tochki, zapisi: zapisi};
}

async function predaiModul2(samo){
  if(predaden2) return;
  predaden2 = true;
  document.getElementById('modul2').classList.add('zakluchen');
  document.getElementById('predaiM2').disabled = true;

  const m1 = sbiraiModul1();
  const svobodni = [];
  MODUL2.forEach(z => {
    z.podtochki.forEach(p => {
      const pole = document.getElementById('m2-' + z.n + p.bukva);
      svobodni.push({id: 'q' + z.n + p.bukva, taskId: 'q' + z.n,
        points: p.tochki, prompt: 'Задача ' + z.n + ' ' + p.bukva + ') ' +
        p.vupros, studentAnswer: (pole && pole.value.trim()) ||
        '(няма отговор)', solution: p.otgovor});
    });
  });

  const panel = document.getElementById('resultPanel');
  panel.hidden = false;
  document.getElementById('rezZaglavie').textContent = 'Матурата е предадена';
  document.getElementById('rezTekst').innerHTML =
    'Първи модул: <b>' + m1.tochki + ' от ' + M1_TOCHKI + ' точки</b>. ' +
    'Вторият модул (' + M2_TOCHKI + ' точки) отива при учителя за проверка.' +
    (samo ? ' Времето свърши — предаде се сам.' : '');
  document.getElementById('rezKlyuch').innerHTML =
    '<p class="klyuch-red">Верните отговори на първия модул са отбелязани '
    + 'по-горе: зелено е вярно, червено — сгрешено.</p>';
  MC.forEach(z => {
    const kart = document.getElementById('q' + z.n);
    if(!kart) return;
    kart.querySelectorAll('.choice').forEach((b, i) => {
      if(i === z.veren) b.classList.add('correct');
      else if(izbrano[z.n] === i) b.classList.add('wrong');
    });
  });
  panel.scrollIntoView({behavior: 'smooth'});

  const note = document.getElementById('saveNote');
  try{
    await TLA.saveAttempt(SLUG, {
      autoScore: m1.tochki, autoMax: M1_TOCHKI,
      manualMax: M2_TOCHKI, records: m1.zapisi, part2: svobodni
    });
    note.textContent = '✓ Резултатът е записан в профила ти.';
  } catch (err) {
    note.textContent = 'Резултатът не беше записан: ' + (err.message || err);
  }
  note.hidden = false;
}

/* ------------------------------------------------------------------ */
document.getElementById('signOutBtn')
  .addEventListener('click', () => TLA.signOut());

function pochni(){
  document.getElementById('startKart').hidden = true;
  document.getElementById('modul1').hidden = false;
  trugni(1);
  karajVreme(1, () => predaiModul1(true));
}

(async function(){
  const gate = document.getElementById('gate');
  const sheet = document.getElementById('sheet');
  if(typeof TLA === 'undefined' || !TLA.isConfigured()){
    gate.textContent = 'Няма връзка с платформата. Отворете матурата отново по-късно.';
    gate.hidden = false;
    return;
  }
  const auth = await TLA.requireAuth();
  if(!auth) return;
  sheet.hidden = false;
  risuvaiMC();
  risuvaiSvobodni();
  document.getElementById('startM1').addEventListener('click', pochni);
  document.getElementById('predaiM1').addEventListener('click',
    () => predaiModul1(false));
  document.getElementById('predaiM2').addEventListener('click',
    () => predaiModul2(false));
  /*  Ако времето на първия модул вече е текло, продължава оттам.  */
  if(localStorage.getItem(kluch(1))) pochni();
})();
""" % {'slug': json.dumps(SLUG, ensure_ascii=False),
       'minuti': MINUTI,
       'mc': json.dumps(mc, ensure_ascii=False),
       'svobodni': json.dumps(svobodni, ensure_ascii=False),
       'redove': json.dumps(redove, ensure_ascii=False),
       'modul2': json.dumps(modul2, ensure_ascii=False),
       'm1': cql(m1_tochki), 'm2': cql(m2_tochki),
       'tabl': json.dumps(TABLICA_AGENCII, ensure_ascii=False)}

    kraj = """
<script src="https://cdn.jsdelivr.net/npm/@supabase/supabase-js@2"></script>
<script src="assets/supabase-config.js"></script>
<script src="assets/auth.js"></script>
<script>%s</script>

<p class="page-legal">© 2026 The Light Academy. Всички права запазени.</p>
</body>
</html>
""" % skript

    bar = osnova[osnova.index('<header class="tlp-bar">'):
                 osnova.index('<p class="gate"')]
    bar = bar.replace('Домашно · 7. клас · седмица 17', 'Пробна матура · 7. клас')
    bar = bar.replace('<span class="tlp-bar__short">Домашно</span>',
                      '<span class="tlp-bar__short">Матура</span>')
    return (glava + '<style>' + stila_ot_osnovata() + DOPULNITELEN_STIL
            + '</style>\n' + bar + telo + kraj)


def main():
    IZHOD.write_text(sglobi(), encoding='utf-8')
    mc, svobodni, redove, modul2 = danni()
    print('%s · %.1f KB' % (IZHOD.name, IZHOD.stat().st_size / 1024))
    print('  първи модул: %d с избор + %d реда в табличката'
          % (len(mc), len(redove)))
    print('  втори модул: %d задачи, %d подточки'
          % (len(modul2), sum(len(z['podtochki']) for z in modul2)))


if __name__ == '__main__':
    main()
