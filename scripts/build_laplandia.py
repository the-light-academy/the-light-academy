#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сглобява artefakti/urok_5_laplandia.html — „Сиянието над Лапландия“.

Преговор на Unit 1 по английски за 5. клас, построен ВЪРХУ сгрешените
задачи от таблото: 173 сгрешени от 270 решени в четири домашни. Десет
спирки в снежна Лапландия, 72 задачи, пет различни вида взаимодействие,
рисунки, тихи звуци и сияние, което се разпалва с всеки верен отговор.

Страницата е АРТЕФАКТ: няма свои <html>, <head> и <body>.

Задачите стоят в scripts/laplandia/zadachi.py и се сверяват наново от
scripts/check_laplandia.py — той извежда всеки отговор от граматичното
правило, а не го чете от файла.

    /usr/bin/python3.13 scripts/build_laplandia.py
"""
import json
import pathlib
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from laplandia.zadachi import SPIRKI, SGRADI        # noqa: E402
from laplandia import otgovori                      # noqa: E402

IZHOD = KOREN / 'artefakti/urok_5_laplandia.html'

# =====================================================================
#  Разположение: една колона. Отгоре сияние и шапка, после залепена
#  лента с десетте спирки, после задачите на отворената спирка. Долу —
#  залепена лента с напредъка, която е и броячът на домашното.
#  Снегът е на <canvas> зад всичко; сиянието е SVG и светлее с напредъка.
# =====================================================================
CSS = r"""<style>
:root{
  /* светло: ден в Лапландия — лед, сняг, топли лампи */
  --neb:#E7F0F9;            /* ледено небе */
  --neb-dolu:#F6FAFD;
  --karta:#FFFFFF;          /* снежна карта */
  --karta-2:#F2F7FC;
  --ramka:#CFDFEE;
  --mastilo:#15212E;
  --mastilo-blqdo:#51677D;
  --led:#13628F;            /* акцентът — синьото на леда */
  --led-meko:#DFECF8;
  --led-ramka:#A8CAE5;
  --zlato:#8E6310;          /* топлата лампа — верният отговор */
  --zlato-meko:#FBEFD7;
  --zlato-ramka:#E3C68B;
  --greshka:#A5321C;
  --greshka-meko:#FBE7E1;
  --greshka-ramka:#E6B3A4;
  --siqnie-a:#2B9C8C;       /* сиянието: тюркоаз и лилаво */
  --siqnie-b:#6A5AC0;
  --sneg:#FFFFFF;
  --sneg-prozr:0.72;
  --bor:#2A4A55;
  --senka:210 40% 25%;
  --sil:#223445;            /* силуетите на животните */
  --font-glava:"Rubik",system-ui,sans-serif;
  --font-tekst:"Manrope",system-ui,sans-serif;
  --font-ang:"Spectral",Georgia,serif;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    --neb:#060B14;          /* полярна нощ */
    --neb-dolu:#0A1220;
    --karta:#111C2A;
    --karta-2:#16232F;
    --ramka:#25384A;
    --mastilo:#E7EFF8;
    --mastilo-blqdo:#93A7BE;
    --led:#6FBFF2;
    --led-meko:#0D2334;
    --led-ramka:#2B4D68;
    --zlato:#EDBB63;
    --zlato-meko:#2D2210;
    --zlato-ramka:#5A431A;
    --greshka:#F3947F;
    --greshka-meko:#33150F;
    --greshka-ramka:#6A2C20;
    --siqnie-a:#56E3BA;
    --siqnie-b:#9E88F8;
    --sneg:#EAF4FF;
    --sneg-prozr:0.85;
    --bor:#0F2730;
    --senka:210 70% 2%;
    --sil:#0B1620;
    color-scheme: dark;
  }
}
:root[data-theme="dark"]{
  --neb:#060B14; --neb-dolu:#0A1220;
  --karta:#111C2A; --karta-2:#16232F; --ramka:#25384A;
  --mastilo:#E7EFF8; --mastilo-blqdo:#93A7BE;
  --led:#6FBFF2; --led-meko:#0D2334; --led-ramka:#2B4D68;
  --zlato:#EDBB63; --zlato-meko:#2D2210; --zlato-ramka:#5A431A;
  --greshka:#F3947F; --greshka-meko:#33150F; --greshka-ramka:#6A2C20;
  --siqnie-a:#56E3BA; --siqnie-b:#9E88F8;
  --sneg:#EAF4FF; --sneg-prozr:0.85;
  --bor:#0F2730; --senka:210 70% 2%; --sil:#0B1620;
  color-scheme: dark;
}

*{ box-sizing:border-box; }
body{
  margin:0;
  background:
    linear-gradient(180deg, var(--neb) 0%, var(--neb-dolu) 46%, var(--neb) 100%);
  color:var(--mastilo);
  font-family:var(--font-tekst);
  font-size:16px; line-height:1.55;
  -webkit-text-size-adjust:100%;
}
.gyra{
  padding-left:max(16px, env(safe-area-inset-left, 0px));
  padding-right:max(16px, env(safe-area-inset-right, 0px));
}
.sredi{ max-width:62rem; margin:0 auto; }

/* ── снегът и сиянието ───────────────────────────────────────────── */
#snqg{
  position:fixed; inset:0; width:100%; height:100%;
  pointer-events:none; z-index:0;
}
.siqnie{
  position:fixed; top:0; left:0; right:0; height:min(46vh, 340px);
  pointer-events:none; z-index:0;
  opacity:calc(0.2 + 0.8 * var(--qrko, 0));
  transition:opacity 1.1s ease;
}
.siqnie svg{ width:100%; height:100%; display:block; }
.siqnie .vulna{ animation:plava 26s ease-in-out infinite alternate; }
.siqnie .vulna--2{ animation-duration:34s; animation-direction:alternate-reverse; }
.siqnie .vulna--3{ animation-duration:44s; }
@keyframes plava{
  from{ transform:translateX(-5%) scaleY(0.88); }
  to{ transform:translateX(6%) scaleY(1.12); }
}

/* ── шапка ───────────────────────────────────────────────────────── */
.shapka{ position:relative; z-index:2; padding-block:2.6rem 1.4rem; }
.nadpis{
  margin:0 0 .5rem; font-size:.74rem; font-weight:700;
  letter-spacing:.16em; text-transform:uppercase; color:var(--led);
}
h1{
  margin:0 0 .7rem; font-family:var(--font-glava); font-weight:700;
  font-size:clamp(2rem, 7vw, 3.1rem); line-height:1.08;
  letter-spacing:-.02em; text-wrap:balance;
}
h1 .iskra{
  background:linear-gradient(96deg, var(--siqnie-a), var(--siqnie-b) 72%);
  -webkit-background-clip:text; background-clip:text; color:transparent;
}
.podnaslov{
  margin:0; max-width:40rem; font-size:1.03rem; color:var(--mastilo-blqdo);
  text-wrap:pretty;
}
.zvuk{
  position:fixed; z-index:30;
  top:calc(env(safe-area-inset-top, 0px) + .7rem);
  right:calc(env(safe-area-inset-right, 0px) + .7rem);
  width:2.7rem; height:2.7rem; border-radius:50%;
  border:1px solid var(--ramka); background:var(--karta); color:var(--mastilo);
  font-size:1.05rem; cursor:pointer; display:grid; place-items:center;
  box-shadow:0 2px 10px hsl(var(--senka)/.14);
}
.zvuk:hover{ border-color:var(--led-ramka); }

/* ── лампите на спирките в шапката ───────────────────────────────── */
.lampi{
  display:flex; flex-wrap:wrap; gap:.4rem; margin-top:1.2rem;
  align-items:center;
}
.lampa{
  width:.72rem; height:.72rem; border-radius:50%;
  background:var(--ramka); transition:background .4s, box-shadow .4s;
}
.lampa.gori{
  background:var(--zlato);
  box-shadow:0 0 0 3px color-mix(in srgb, var(--zlato) 22%, transparent),
             0 0 12px color-mix(in srgb, var(--zlato) 60%, transparent);
}
.lampi__broi{
  margin-left:.5rem; font-size:.8rem; font-weight:700;
  color:var(--mastilo-blqdo); font-variant-numeric:tabular-nums;
}

/* ── лентата със спирките ────────────────────────────────────────── */
.tabove{
  position:sticky; top:env(safe-area-inset-top, 0px); z-index:20;
  background:color-mix(in srgb, var(--neb) 88%, transparent);
  backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px);
  border-block:1px solid var(--ramka);
}
.tabove__in{
  display:flex; gap:.4rem; overflow-x:auto; scrollbar-width:thin;
  padding-block:.6rem;
}
.tab{
  flex:0 0 auto; min-width:0; display:flex; align-items:center; gap:.42rem;
  padding:.46rem .72rem; border-radius:999px; cursor:pointer;
  border:1px solid var(--ramka); background:var(--karta);
  color:var(--mastilo-blqdo);
  font-family:var(--font-tekst); font-size:.86rem; font-weight:700;
  white-space:nowrap; transition:background .18s, color .18s, border-color .18s;
}
.tab:hover{ border-color:var(--led-ramka); color:var(--mastilo); }
.tab[aria-selected="true"]{
  background:var(--led); border-color:var(--led); color:#fff;
}
.tab__n{
  font-size:.72rem; font-weight:800; opacity:.78;
  font-variant-numeric:tabular-nums;
}
.tab[aria-selected="true"] .tab__n{ opacity:.9; }
.tab.pulna .tab__n::after{ content:" ✓"; }

/* ── спирка ──────────────────────────────────────────────────────── */
.spirka{ position:relative; z-index:2; padding-block:1.6rem 7rem; }
.spirka[hidden]{ display:none !important; }
.glava{
  display:grid; grid-template-columns:minmax(0,1fr) auto; gap:1.2rem;
  align-items:center; margin-bottom:1.1rem;
}
.glava h2{
  margin:0 0 .35rem; font-family:var(--font-glava); font-weight:700;
  font-size:clamp(1.35rem, 4.4vw, 1.9rem); line-height:1.15;
  letter-spacing:-.01em;
}
.vodach{ margin:0; color:var(--mastilo-blqdo); max-width:34rem; text-wrap:pretty; }
.scena{
  width:clamp(140px, 30vw, 210px); aspect-ratio:8/5; max-width:100%;
}
.scena svg{ width:100%; height:100%; display:block; overflow:visible; }
@media (max-width:620px){
  .glava{ grid-template-columns:minmax(0,1fr); }
  .scena{ width:min(210px, 56%); order:-1; }
}
.pravilo{
  display:flex; gap:.8rem; align-items:flex-start;
  padding:.85rem 1rem; margin-bottom:1.3rem;
  border:1px solid var(--led-ramka); border-radius:14px;
  background:var(--led-meko); font-size:.95rem; line-height:1.5;
}
.pravilo__z{ flex:0 0 auto; font-size:1.1rem; line-height:1.3; }
.pravilo b{ font-family:var(--font-ang); font-weight:600; }

/* ── карти със задачи ────────────────────────────────────────────── */
.zadachi{ display:flex; flex-direction:column; gap:.75rem; }
/* Горе има залепена лента, долу — лентата с напредъка. Без този отстъп
   превъртането до една карта я вкарва точно под тях. */
.z, .gradche, .spirka, #kutiqDomashno{
  scroll-margin-top:5.5rem; scroll-margin-bottom:7rem;
}
.z{
  display:grid; grid-template-columns:2rem minmax(0,1fr); gap:.3rem .7rem;
  padding:.9rem 1rem; border:1px solid var(--ramka); border-radius:14px;
  background:var(--karta);
  box-shadow:0 1px 3px hsl(var(--senka)/.07);
  transition:border-color .2s, background .2s;
}
.z--verna{ border-color:var(--zlato-ramka); background:var(--zlato-meko); }
.z--greshna{ border-color:var(--greshka-ramka); }
.z--primer{ border-style:dashed; background:var(--karta-2); }
.z--toi{ border-color:var(--led); box-shadow:0 0 0 3px var(--led-meko); }
.z__n{
  grid-column:1; font-family:var(--font-glava); font-weight:600;
  font-size:.86rem; color:var(--mastilo-blqdo); padding-top:.12rem;
  font-variant-numeric:tabular-nums;
}
.z--verna .z__n{ color:var(--zlato); }
.z__telo{ grid-column:2; min-width:0; display:flex; flex-direction:column; gap:.6rem; }
.izr{
  font-family:var(--font-ang); font-size:1.08rem; line-height:1.7;
  letter-spacing:.005em; word-break:break-word;
}
.opisanie{ font-family:var(--font-ang); font-size:1.03rem; line-height:1.6; }
.dupka{
  display:inline-block; min-width:4.6rem; text-align:center;
  border-bottom:2px dashed var(--led-ramka); color:var(--mastilo-blqdo);
}
.dupka.pulna{
  border-bottom-color:var(--zlato); color:var(--zlato); font-weight:600;
}
.chipove{ display:flex; flex-wrap:wrap; gap:.42rem; }
.chip{
  padding:.4rem .78rem; border-radius:10px; cursor:pointer;
  border:1px solid var(--led-ramka); background:var(--led-meko);
  color:var(--mastilo); font-family:var(--font-ang); font-size:1rem;
  font-weight:600; transition:transform .12s, background .18s, border-color .18s;
}
.chip:hover{ transform:translateY(-1px); border-color:var(--led); }
.chip.verna{
  background:var(--zlato); border-color:var(--zlato); color:#fff; cursor:default;
}
.chip.greshna{
  background:var(--greshka-meko); border-color:var(--greshka-ramka);
  color:var(--greshka); text-decoration:line-through;
}
.chip:disabled{ cursor:default; transform:none; }
.chip.tresi{ animation:tresi .32s; }
@keyframes tresi{
  0%,100%{ transform:translateX(0); } 20%{ transform:translateX(-5px); }
  40%{ transform:translateX(5px); } 60%{ transform:translateX(-3px); }
  80%{ transform:translateX(3px); }
}

/* думи за щракане — лупата и шейната */
.duma{
  display:inline-block; padding:.1rem .3rem; border-radius:6px;
  cursor:pointer; transition:background .15s, color .15s;
}
.duma:hover{ background:var(--led-meko); }
.duma.sgreshena{
  background:var(--greshka-meko); color:var(--greshka);
  text-decoration:line-through; cursor:default;
}
.duma.mina{ background:var(--greshka-meko); cursor:default; }
.duma.gotova{ cursor:default; }
.duma.gotova:hover{ background:transparent; }
.popravka{
  display:inline-block; margin-left:.3rem; padding:.05rem .4rem;
  border-radius:6px; background:var(--zlato); color:#fff;
  font-weight:600; font-size:.95rem;
}
.shejna{
  min-height:3rem; display:flex; flex-wrap:wrap; gap:.3rem; align-items:center;
  padding:.5rem .6rem; border-radius:12px;
  border:2px dashed var(--led-ramka); background:var(--karta-2);
  font-family:var(--font-ang); font-size:1.05rem;
}
.shejna:empty::before{
  content:"щракай думите отдолу…"; color:var(--mastilo-blqdo);
  font-family:var(--font-tekst); font-size:.88rem;
}
.shejna--verna{ border-style:solid; border-color:var(--zlato); background:var(--zlato-meko); }
.shejna--greshna{ border-style:solid; border-color:var(--greshka-ramka); }
.tovar{
  padding:.18rem .46rem; border-radius:8px; background:var(--karta);
  border:1px solid var(--ramka); cursor:pointer;
}
.shejna--verna .tovar{ cursor:default; border-color:var(--zlato-ramka); }
.parcheta{ display:flex; flex-wrap:wrap; gap:.38rem; }
.parche{
  padding:.34rem .64rem; border-radius:9px; cursor:pointer;
  border:1px solid var(--led-ramka); background:var(--led-meko);
  color:var(--mastilo); font-family:var(--font-ang); font-size:1rem;
  transition:transform .12s, opacity .18s;
}
.parche:hover{ transform:translateY(-1px); }
.parche[hidden]{ display:none !important; }

/* ── долната лента ───────────────────────────────────────────────── */
.dolu{
  position:fixed; left:0; right:0; bottom:0; z-index:25;
  background:color-mix(in srgb, var(--karta) 94%, transparent);
  backdrop-filter:blur(14px); -webkit-backdrop-filter:blur(14px);
  border-top:1px solid var(--ramka);
  padding-bottom:env(safe-area-inset-bottom, 0px);
  box-shadow:0 -2px 14px hsl(var(--senka)/.1);
}
.dolu__in{
  display:flex; align-items:center; gap:.8rem; flex-wrap:wrap;
  padding-block:.6rem .66rem;
}
.lenta{
  flex:1 1 9rem; min-width:7rem; height:.52rem; border-radius:999px;
  background:var(--ramka); overflow:hidden;
}
.lenta__p{
  height:100%; width:0%; border-radius:999px;
  background:linear-gradient(90deg, var(--siqnie-a), var(--siqnie-b));
  transition:width .5s ease;
}
.broi{
  font-size:.86rem; font-weight:700; color:var(--mastilo-blqdo);
  font-variant-numeric:tabular-nums; white-space:nowrap;
}
.broi b{ color:var(--zlato); }
.but{
  padding:.38rem .8rem; border-radius:999px; cursor:pointer;
  border:1px solid var(--ramka); background:var(--karta-2);
  color:var(--mastilo); font-family:var(--font-tekst);
  font-size:.84rem; font-weight:700; white-space:nowrap;
}
.but:hover{ border-color:var(--led-ramka); }
.but--glaven{ background:var(--led); border-color:var(--led); color:#fff; }

#kutiqDomashno{
  position:relative; z-index:2; margin-bottom:7rem;
  padding:1.1rem 1.2rem; border:1px solid var(--zlato-ramka);
  border-radius:16px; background:var(--zlato-meko);
}
#kutiqDomashno[hidden]{ display:none !important; }
#kutiqDomashno h3{
  margin:0 0 .6rem; font-family:var(--font-glava); font-size:1.05rem;
}
#kutiqDomashno ul{ margin:.2rem 0 .9rem; padding-left:1.2rem; }
#kutiqDomashno li{ margin-bottom:.2rem; }
#kutiqDomashno .gr{ font-weight:700; color:var(--zlato); }

/* ── „защо“ ──────────────────────────────────────────────────────── */
.zashto{
  display:flex; gap:.55rem; align-items:flex-start;
  padding:.6rem .75rem; border-radius:11px;
  background:var(--karta-2); border:1px solid var(--ramka);
  font-size:.92rem; line-height:1.52;
}
.zashto[hidden]{ display:none !important; }
.zashto b{ font-family:var(--font-ang); font-weight:600; color:var(--zlato); }
.zashto__z{ flex:0 0 auto; }
.bZashto{
  align-self:flex-start; padding:.22rem .55rem; border-radius:8px;
  border:1px dashed var(--ramka); background:transparent;
  color:var(--mastilo-blqdo); cursor:pointer;
  font-family:var(--font-tekst); font-size:.78rem; font-weight:700;
}
.bZashto:hover{ border-color:var(--led-ramka); color:var(--led); }

/* ── картата на градчето ─────────────────────────────────────────── */
.gradche{
  margin-bottom:1.1rem; border:1px solid var(--ramka); border-radius:16px;
  background:var(--karta); overflow-x:auto;
  box-shadow:0 1px 3px hsl(var(--senka)/.07);
}
.gradche svg{ display:block; width:100%; min-width:540px; height:auto; }
.sgrada{ cursor:pointer; }
.sgrada .telo{ transition:fill .25s; }
.sgrada:hover .telo{ fill:var(--led-meko); }
.sgrada .prozorec{ fill:var(--ramka); transition:fill .3s; }
.sgrada.svetne .prozorec{ fill:var(--zlato); }
.sgrada.svetne .telo{ fill:var(--zlato-meko); }
.sgrada .etiket{
  font-family:var(--font-ang); font-size:11px; font-weight:600;
  fill:var(--mastilo-blqdo); pointer-events:none;
}
.sgrada.svetne .etiket{ fill:var(--zlato); }
.sgrada.tresi{ animation:tresi .32s; }

.s-sneg{ fill:var(--sneg); }
.s-karta{ fill:var(--karta-2); }
.s-sil{ fill:var(--sil); }
.s-bor{ fill:var(--bor); }
.s-led{ fill:var(--led); }
.s-topla{ fill:var(--zlato); }
.s-ram{ stroke:var(--ramka); }
.o-sil{ stroke:var(--sil); fill:none; stroke-linecap:round; }
.o-led{ stroke:var(--led); fill:none; stroke-linecap:round; }

:focus-visible{ outline:3px solid var(--led); outline-offset:2px; border-radius:6px; }

@media (prefers-reduced-motion: reduce){
  *, *::before, *::after{
    animation-duration:.001ms !important; animation-iteration-count:1 !important;
    transition-duration:.001ms !important;
  }
}
</style>
"""

# =====================================================================
#  Рисунките. Животните са геометрични силуети от по няколко полигона —
#  четат се добре и малки, и не изглеждат детски. Всеки цвят идва от
#  клас (.s-sil, .s-sneg, .s-topla…), за да работи и в двете теми.
# =====================================================================
SIQNIE = """<div class="siqnie" aria-hidden="true">
<svg viewBox="0 0 400 240" preserveAspectRatio="none">
 <defs>
  <linearGradient id="siqA" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" style="stop-color:var(--siqnie-a);stop-opacity:0" />
   <stop offset=".42" style="stop-color:var(--siqnie-a);stop-opacity:.62" />
   <stop offset="1" style="stop-color:var(--siqnie-a);stop-opacity:0" />
  </linearGradient>
  <linearGradient id="siqB" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" style="stop-color:var(--siqnie-b);stop-opacity:0" />
   <stop offset=".5" style="stop-color:var(--siqnie-b);stop-opacity:.5" />
   <stop offset="1" style="stop-color:var(--siqnie-b);stop-opacity:0" />
  </linearGradient>
  <filter id="siqMek" x="-25%" y="-40%" width="150%" height="180%">
   <feGaussianBlur stdDeviation="13" />
  </filter>
 </defs>
 <g filter="url(#siqMek)">
  <path class="vulna" fill="url(#siqA)"
        d="M-50 58 C 60 6 130 104 230 48 S 380 14 450 70 L450 136
           C 370 88 270 162 190 112 S 40 142 -50 122 Z" />
  <path class="vulna vulna--2" fill="url(#siqB)"
        d="M-50 96 C 70 44 160 136 250 86 S 390 58 450 104 L450 168
           C 360 128 260 190 180 152 S 50 176 -50 158 Z" />
  <path class="vulna vulna--3" fill="url(#siqA)"
        d="M-50 24 C 90 -16 170 64 270 20 S 400 2 450 40 L450 88
           C 380 54 280 112 190 72 S 60 98 -50 80 Z" />
 </g>
</svg>
</div>"""


def _zemq(visochina=78):
    """Снежната земя и два бора — общото дъно на всяка сцена."""
    return (
        '<path class="s-sneg" d="M0 {v} Q34 {a} 70 {b} Q112 {c} 160 {d} '
        'V100 H0 Z" />'
        '<path class="s-bor" d="M16 {t} l9 20 h-18 z" opacity=".55" />'
        '<path class="s-bor" d="M146 {u} l11 24 h-22 z" opacity=".45" />'
    ).format(v=visochina, a=visochina - 11, b=visochina - 4,
             c=visochina + 6, d=visochina - 8,
             t=visochina - 22, u=visochina - 26)


SCENI = {}

#  Елен с чувал на гърба, обърнат надясно.
SCENI['elen'] = _zemq(80) + """
<g class="s-sil">
 <polygon points="54,56 96,53 100,68 58,72" />
 <polygon points="62,71 68,71 67,92 61,92" />
 <polygon points="73,71 78,71 77,90 72,90" />
 <polygon points="88,69 93,69 92,92 87,92" />
 <polygon points="95,68 100,68 100,90 95,90" />
 <polygon points="94,57 107,37 115,40 105,61" />
 <polygon points="105,33 126,40 123,51 103,47" />
 <polygon points="54,56 44,49 50,64" />
</g>
<g class="o-sil" stroke-width="2.4">
 <path d="M110 33 L107 16" /><path d="M108 22 L97 15" />
 <path d="M108 19 L119 8" /><path d="M112 27 L124 22" />
</g>
<path class="s-topla" d="M64 53 q0 -11 8 -14 l3 -5 l3 5 q8 3 8 14 z" />
<path class="o-sil" stroke-width="1.6" d="M66 50 h20" />
<circle class="s-sneg" cx="120" cy="41" r="1.6" />"""

#  Едно зайче близо и две далече — картинката на this/these/that/those.
SCENI['zaek'] = _zemq(80) + """
<g class="s-sil">
 <polygon points="30,84 33,62 44,55 55,62 58,84" />
 <polygon points="22,68 31,57 40,61 37,72 25,74" />
 <polygon points="26,57 23,33 29,31 32,55" />
 <polygon points="33,57 36,35 42,37 38,56" />
 <polygon points="28,84 46,84 46,90 26,90" />
 <circle cx="57" cy="70" r="4" />
</g>
<g class="s-sil" opacity=".42">
 <polygon points="112,74 114,62 121,58 128,62 130,74" />
 <polygon points="107,65 112,59 118,61 116,68 109,69" />
 <polygon points="110,59 108,46 112,45 114,58" />
 <polygon points="115,59 117,47 121,48 118,58" />
 <polygon points="133,76 135,66 141,63 147,66 148,76" />
 <polygon points="129,69 133,64 138,66 136,71 131,72" />
 <polygon points="131,64 130,53 134,52 135,63" />
</g>
<circle class="s-sneg" cx="78" cy="30" r="1.8" />
<circle class="s-sneg" cx="96" cy="44" r="1.3" />"""

#  Три къщи със светнали прозорци — селото.
SCENI['selo'] = _zemq(84) + """
<g>
 <polygon class="s-sil" points="16,86 16,62 34,50 52,62 52,86" />
 <rect class="s-topla" x="24" y="66" width="8" height="8" rx="1" />
 <rect class="s-topla" x="38" y="66" width="8" height="8" rx="1" />
 <polygon class="s-sneg" points="34,47 56,62 12,62" />
</g>
<g>
 <polygon class="s-sil" points="62,86 62,54 82,40 102,54 102,86" />
 <rect class="s-topla" x="70" y="59" width="9" height="9" rx="1" />
 <rect class="s-topla" x="85" y="59" width="9" height="9" rx="1" />
 <rect class="s-topla" x="77" y="74" width="10" height="12" rx="1" />
 <polygon class="s-sneg" points="82,37 106,54 58,54" />
</g>
<g>
 <polygon class="s-sil" points="112,86 112,64 128,53 144,64 144,86" />
 <rect class="s-topla" x="120" y="68" width="7" height="7" rx="1" />
 <polygon class="s-sneg" points="128,50 148,64 108,64" />
</g>
<g class="o-led" stroke-width="1.6" opacity=".7">
 <path d="M54 34 l0 -8 M50 30 l8 0 M51 29 l6 6 M57 29 l-6 6" />
</g>"""

#  Следи в снега, които се губят в далечината.
SCENI['sledi'] = _zemq(70) + """
<g class="s-sil" opacity=".85">
 <ellipse cx="28" cy="90" rx="5" ry="3.4" />
 <ellipse cx="42" cy="86" rx="4.6" ry="3.1" />
 <ellipse cx="55" cy="83" rx="4.1" ry="2.8" />
 <ellipse cx="68" cy="80" rx="3.6" ry="2.5" />
 <ellipse cx="80" cy="77" rx="3.1" ry="2.1" />
 <ellipse cx="92" cy="75" rx="2.6" ry="1.8" />
 <ellipse cx="103" cy="73" rx="2.1" ry="1.5" />
 <ellipse cx="113" cy="72" rx="1.7" ry="1.2" />
 <ellipse cx="122" cy="71" rx="1.3" ry="1" />
</g>
<g class="s-sil" opacity=".45">
 <ellipse cx="34" cy="80" rx="4.2" ry="2.8" />
 <ellipse cx="47" cy="77" rx="3.7" ry="2.5" />
 <ellipse cx="60" cy="75" rx="3.2" ry="2.1" />
 <ellipse cx="72" cy="73" rx="2.7" ry="1.8" />
 <ellipse cx="84" cy="71" rx="2.2" ry="1.5" />
</g>
<circle class="s-sneg" cx="104" cy="34" r="2" />
<circle class="s-sneg" cx="126" cy="48" r="1.4" />
<circle class="s-sneg" cx="46" cy="26" r="1.5" />"""

#  Снежна сова на клон.
SCENI['sova'] = _zemq(86) + """
<g class="s-sil">
 <polygon points="58,74 55,48 68,36 92,36 105,48 102,74" />
 <polygon points="55,52 46,66 57,70" />
 <polygon points="105,52 114,66 103,70" />
 <polygon points="64,36 62,24 72,32" />
 <polygon points="96,36 98,24 88,32" />
 <polygon points="68,74 74,74 73,84 67,84" />
 <polygon points="86,74 92,74 93,84 87,84" />
</g>
<circle class="s-sneg" cx="71" cy="49" r="8" />
<circle class="s-sneg" cx="89" cy="49" r="8" />
<circle class="s-led" cx="71" cy="49" r="4.4" />
<circle class="s-led" cx="89" cy="49" r="4.4" />
<circle class="s-sil" cx="71" cy="49" r="2" />
<circle class="s-sil" cx="89" cy="49" r="2" />
<polygon class="s-topla" points="80,55 84,62 76,62" />
<g class="s-sneg" opacity=".75">
 <path d="M62 60 q18 7 36 0 q-18 5 -36 0 z" />
</g>
<rect class="s-sil" x="40" y="84" width="80" height="4" rx="2" />"""

#  Ледения мост над замръзналата река.
SCENI['most'] = """
<path class="s-sneg" d="M0 62 Q18 56 34 60 V100 H0 Z" />
<path class="s-sneg" d="M126 60 Q144 55 160 60 V100 H160 H126 Z" />
<path class="s-led" opacity=".25" d="M34 66 H126 V100 H34 Z" />
<g class="o-led" stroke-width="1.4" opacity=".6">
 <path d="M44 78 h20 M78 86 h22 M58 92 h26 M96 74 h16" />
</g>
<path class="s-karta" stroke="var(--led-ramka)" stroke-width="1.6"
      d="M28 62 Q80 30 132 62 L132 70 Q80 40 28 70 Z" />
<g class="o-led" stroke-width="2.2">
 <path d="M48 50 v12" /><path d="M68 42 v16" />
 <path d="M92 42 v16" /><path d="M112 50 v12" />
</g>
<path class="s-bor" d="M14 48 l8 16 h-16 z" opacity=".5" />
<path class="s-bor" d="M148 44 l9 18 h-18 z" opacity=".45" />
<circle class="s-sneg" cx="80" cy="22" r="2" />"""

#  Лупа във формата на снежинка над един ред думи.
SCENI['lupa'] = """
<rect class="s-karta" x="10" y="34" width="140" height="44" rx="8"
      stroke="var(--ramka)" stroke-width="1.4" />
<g class="s-sil" opacity=".3">
 <rect x="22" y="44" width="26" height="5" rx="2.5" />
 <rect x="54" y="44" width="16" height="5" rx="2.5" />
 <rect x="76" y="44" width="34" height="5" rx="2.5" />
 <rect x="22" y="60" width="18" height="5" rx="2.5" />
 <rect x="80" y="60" width="28" height="5" rx="2.5" />
</g>
<rect class="s-topla" x="46" y="60" width="28" height="5" rx="2.5" />
<g class="o-led" stroke-width="3.2">
 <circle cx="98" cy="54" r="26" fill="none" />
 <path d="M117 73 L138 92" />
</g>
<g class="o-led" stroke-width="1.6" opacity=".85">
 <path d="M98 34 v40 M80 44 l36 20 M80 64 l36 -20" />
 <path d="M98 40 l-5 -5 M98 40 l5 -5 M98 68 l-5 5 M98 68 l5 5" />
</g>
<circle class="s-sneg" cx="26" cy="22" r="1.6" />
<circle class="s-sneg" cx="134" cy="20" r="1.2" />"""

#  Шейна с три сандъка.
SCENI['sheina'] = _zemq(82) + """
<g class="s-topla">
 <rect x="54" y="46" width="22" height="20" rx="2" />
 <rect x="80" y="52" width="18" height="14" rx="2" />
 <rect x="62" y="30" width="16" height="14" rx="2" opacity=".75" />
</g>
<g class="s-sil">
 <rect x="48" y="66" width="60" height="6" rx="3" />
 <rect x="56" y="72" width="5" height="8" />
 <rect x="94" y="72" width="5" height="8" />
 <path class="o-sil" stroke-width="3.4" fill="none"
       d="M44 86 h68 q10 0 10 -9 q0 -5 -6 -5" />
</g>
<g class="o-sil" stroke-width="2" opacity=".6">
 <path d="M36 60 q8 4 12 8" />
</g>
<circle class="s-sneg" cx="122" cy="34" r="2" />
<circle class="s-sneg" cx="30" cy="42" r="1.5" />"""

#  Раница с джоб, до нея фотоапарат.
SCENI['ranica'] = _zemq(84) + """
<g class="s-sil">
 <path d="M44 86 V50 q0 -14 16 -14 h12 q16 0 16 14 v36 z" />
 <path class="o-sil" stroke-width="3" fill="none"
       d="M58 38 q0 -12 12 -12 q12 0 12 12" />
</g>
<rect class="s-topla" x="52" y="60" width="28" height="18" rx="4" />
<g class="o-sil" stroke-width="1.8" opacity=".5">
 <path d="M52 54 h28" />
</g>
<g class="s-sil">
 <rect x="104" y="60" width="34" height="24" rx="4" />
 <rect x="112" y="54" width="12" height="7" rx="2" />
</g>
<circle class="s-led" cx="121" cy="72" r="8" />
<circle class="s-sneg" cx="121" cy="72" r="3.4" />
<circle class="s-topla" cx="133" cy="65" r="2" />
<circle class="s-sneg" cx="94" cy="28" r="2" />
<circle class="s-sneg" cx="28" cy="36" r="1.5" />"""


# =====================================================================
#  Картата на снежното градче. Дванайсетте сгради се чертаят от един
#  списък с координати — така нито една не може да остане без задача и
#  етикетите не могат да се разминат с рисунката.
#
#  Етикетите с думите СЕ ВИЖДАТ нарочно: това е преговор, не изпит.
#  Детето чете описанието на английски и намира сградата. Писането по
#  памет остава за домашното в платформата.
# =====================================================================
#            дума,          x,   y,   ш,   в,  икона
PLAN = [
    ('park',           26,  54, 124, 190, 'park'),
    ('library',       170,  54, 112,  84, 'knigi'),
    ('cinema',        296,  54, 104,  84, 'film'),
    ('theatre',       414,  54, 112,  84, 'maska'),
    ('hotel',         540,  54, 154,  84, 'leglo'),
    ('café',          170, 158,  96,  76, 'chasha'),
    ('restaurant',    280, 158, 120,  76, 'vilica'),
    ('shop',          414, 158,  96,  76, 'torba'),
    ('market',        524, 158, 170,  76, 'palatka'),
    ('bridge',        300, 250, 130,  58, 'most'),
    ('train station',  40, 314, 210,  56, 'vlak'),
    ('monument',      470, 306, 120,  64, 'kolona'),
]

IKONI = {
    'knigi': '<g class="s-sil" opacity=".62">'
             '<rect x="{a}" y="{b}" width="22" height="5" rx="1.5" />'
             '<rect x="{c}" y="{d}" width="18" height="5" rx="1.5" />'
             '<rect x="{a}" y="{e}" width="24" height="5" rx="1.5" /></g>',
    'film': '<g class="s-sil" opacity=".62">'
            '<rect x="{a}" y="{b}" width="26" height="18" rx="2" />'
            '<circle class="s-karta" cx="{f}" cy="{g}" r="1.7" />'
            '<circle class="s-karta" cx="{h}" cy="{g}" r="1.7" />'
            '<circle class="s-karta" cx="{f}" cy="{i}" r="1.7" />'
            '<circle class="s-karta" cx="{h}" cy="{i}" r="1.7" /></g>',
    'maska': '<g class="s-sil" opacity=".62">'
             '<path d="M{a} {b} q11 -4 22 0 q0 16 -11 20 q-11 -4 -11 -20 z" />'
             '<circle class="s-karta" cx="{f}" cy="{j}" r="1.9" />'
             '<circle class="s-karta" cx="{h}" cy="{j}" r="1.9" /></g>',
    'leglo': '<g class="s-sil" opacity=".62">'
             '<rect x="{a}" y="{w}" width="26" height="5" rx="1.5" />'
             '<rect x="{a}" y="{b}" width="3" height="14" rx="1.5" />'
             '<rect x="{l}" y="{x}" width="9" height="5" rx="2.5" />'
             '<rect x="{a}" y="{y}" width="2" height="4" />'
             '<rect x="{z}" y="{y}" width="2" height="4" /></g>',
    'chasha': '<g class="s-sil" opacity=".62">'
              '<path d="M{a} {b} h15 v8 q0 6 -7.5 6 q-7.5 0 -7.5 -6 z" />'
              '<path d="M{q} {d} q5 0 5 4 q0 4 -5 4" fill="none" '
              'stroke="var(--sil)" stroke-width="2" />'
              '<rect x="{c}" y="{u}" width="21" height="2" rx="1" /></g>',
    'vilica': '<g class="s-sil" opacity=".62">'
              '<rect x="{a}" y="{b}" width="2" height="7" rx="1" />'
              '<rect x="{t}" y="{b}" width="2" height="7" rx="1" />'
              '<rect x="{n}" y="{b}" width="2" height="7" rx="1" />'
              '<rect x="{a}" y="{u}" width="10" height="2" rx="1" />'
              '<rect x="{t}" y="{v}" width="2" height="10" rx="1" />'
              '<path d="M{p} {b} q4 2 4 7 v10 h-3 v-10 q0 -4 -1 -7 z" /></g>',
    'torba': '<g class="s-sil" opacity=".62">'
             '<path d="M{a} {k} h22 l-2 16 h-18 z" />'
             '<path d="M{l} {k} q0 -8 6 -8 q6 0 6 8" fill="none" '
             'stroke="var(--sil)" stroke-width="2" /></g>',
    'palatka': '<g class="s-sil" opacity=".62">'
               '<path d="M{a} {k} l13 -11 l13 11 z" />'
               '<rect x="{a}" y="{k}" width="26" height="4" /></g>',
    'vlak': '<g class="s-sil" opacity=".62">'
            '<rect x="{a}" y="{b}" width="30" height="14" rx="3" />'
            '<rect x="{l}" y="{q}" width="6" height="5" rx="1" />'
            '<circle cx="{f}" cy="{r}" r="3" /><circle cx="{h}" cy="{r}" r="3" /></g>',
    'kolona': '',
    'park': '',
    'most': '',
}


def ikona(vid, x, y):
    """Иконата на сградата, чертана спрямо горния ѝ ляв ъгъл."""
    shablon = IKONI[vid]
    if not shablon:
        return ''
    return shablon.format(
        a=x, b=y, c=x - 3, d=y + 3, e=y + 14, f=x + 6, g=y + 4,
        h=x + 20, i=y + 13, j=y + 7, k=y + 4, l=x + 5, m=y + 2,
        n=x + 8, o=y + 7, p=x + 18, q=y - 4, r=y + 17,
        t=x + 4, u=y + 16, v=y + 7, w=y + 10, x=y + 5, y=y + 15,
        z=x + 24)


def prozorci(x, y, sh, vis, redove=1):
    """Редица прозорци, които светват при верен отговор."""
    broi = max(2, min(5, int(sh // 28)))
    stupka = sh / (broi + 1)
    out = []
    for r in range(redove):
        py = y + vis - 30 - r * 15
        for i in range(broi):
            px = x + stupka * (i + 1) - 5
            out.append('<rect class="prozorec" x="{:.1f}" y="{}" width="10" '
                       'height="10" rx="2" />'.format(px, py))
    return ''.join(out)


def sgrada(duma, x, y, sh, vis, vid):
    """Една сграда: тяло, икона, прозорци и етикет с думата."""
    etiket_y = y + vis - 9
    sredi = x + sh / 2
    telo = ('<rect class="telo" x="{}" y="{}" width="{}" height="{}" rx="8" '
            'fill="var(--karta-2)" stroke="var(--ramka)" stroke-width="1.6" />'
            ).format(x, y, sh, vis)
    vutre = ''

    if vid == 'park':
        telo = ('<rect class="telo" x="{}" y="{}" width="{}" height="{}" rx="18" '
                'fill="var(--karta-2)" stroke="var(--ramka)" stroke-width="1.6" '
                'stroke-dasharray="7 5" />').format(x, y, sh, vis)
        for i, (bx, by, r) in enumerate([(32, 34, 1), (74, 20, 1), (22, 86, 1),
                                         (86, 74, 1), (52, 120, 1)]):
            vutre += ('<path class="s-bor" d="M{} {} l13 28 h-26 z" opacity=".7" />'
                      ).format(x + bx, y + by)
        for lx, ly in [(26, 150), (70, 150), (48, 56)]:
            vutre += ('<circle class="prozorec" cx="{}" cy="{}" r="5" />'
                      ).format(x + lx, y + ly)
    elif vid == 'most':
        telo = ''
        vutre = ('<path class="telo" fill="var(--karta-2)" stroke="var(--ramka)" '
                 'stroke-width="1.8" d="M{x0} {y1} Q{xm} {y0} {x1} {y1} '
                 'L{x1} {y2} Q{xm} {y0p} {x0} {y2} Z" />').format(
                     x0=x, x1=x + sh, xm=x + sh / 2, y0=y + 2, y1=y + 30,
                     y2=y + 40, y0p=y + 14)
        for i in range(4):
            lx = x + 16 + i * (sh - 32) / 3
            vutre += ('<circle class="prozorec" cx="{:.1f}" cy="{}" r="4.5" />'
                      ).format(lx, y + 8 + abs(i - 1.5) * 5)
    elif vid == 'kolona':
        vutre = ('<rect class="s-sil" x="{}" y="{}" width="16" height="30" rx="2" '
                 'opacity=".7" />'
                 '<rect class="s-sil" x="{}" y="{}" width="36" height="7" rx="2" '
                 'opacity=".7" />').format(
                     sredi - 8, y + 10, sredi - 18, y + 40)
        vutre += ('<circle class="prozorec" cx="{}" cy="{}" r="4.5" />'
                  '<circle class="prozorec" cx="{}" cy="{}" r="4.5" />').format(
                      sredi - 30, y + 38, sredi + 30, y + 38)
    else:
        vutre = ikona(vid, x + 12, y + 14) + prozorci(x, y, sh, vis)

    #  Прозрачното поле отгоре прави ЦЯЛАТА сграда щракаема. Без него
    #  средата на мост с дъга пада върху реката отдолу и щракането
    #  отива на грешно място.
    hvat = ('<rect class="hvat" x="{}" y="{}" width="{}" height="{}" '
            'fill="#000" opacity="0" pointer-events="all" />').format(
                x, y, sh, vis)
    return ('<g class="sgrada" data-duma="{d}" tabindex="0" role="button" '
            'aria-label="{d}">{telo}{vutre}'
            '<text class="etiket" x="{sx:.1f}" y="{ey}" text-anchor="middle">'
            '{d}</text>{hvat}</g>').format(d=duma, telo=telo, vutre=vutre,
                                           sx=sredi, ey=etiket_y, hvat=hvat)


def karta_svg():
    assert sorted(p[0] for p in PLAN) == sorted(SGRADI), \
        'картата и списъкът на сградите се разминават'
    parcheta = [
        '<svg viewBox="0 0 720 380" role="img" '
        'aria-label="Карта на снежното градче с дванайсет сгради">',
        '<rect class="s-karta" x="0" y="0" width="720" height="380" />',
        #  замръзналата река
        '<rect class="s-led" x="0" y="258" width="720" height="42" opacity=".22" />',
        '<g class="o-led" stroke-width="1.6" opacity=".5">'
        '<path d="M40 272 h44 M120 286 h58 M470 270 h50 M560 288 h66 '
        'M240 292 h40" /></g>',
        #  улиците
        '<g stroke="var(--ramka)" stroke-width="9" fill="none" opacity=".85">'
        '<path d="M0 148 H720" /><path d="M0 246 H720" />'
        '<path d="M364 148 V250" /><path d="M364 308 V330" /></g>',
    ]
    for duma, x, y, sh, vis, vid in PLAN:
        parcheta.append(sgrada(duma, x, y, sh, vis, vid))
    parcheta.append('</svg>')
    return '<div class="gradche">' + ''.join(parcheta) + '</div>'


# =====================================================================
#  Подготовка на задачите за страницата.
# =====================================================================
def razdeli(izr):
    """„Who is your best friend?“ → (['Who',…,'friend'], '?')"""
    krai = ''
    while izr and izr[-1] in '.?!':
        krai = izr[-1] + krai
        izr = izr[:-1]
    return izr.split(), krai


def sgreshenite(izr, vqrno):
    """Кои думи са сгрешени — ИЗВЕДЕНО от двете изречения, не написано.

    Или е подмяна на същия брой думи, или една дума в повече.
    Връща списък от (номер на думата, с какво се заменя) — заменя се с
    празно, когато думата просто е излишна.
    """
    a, ka = razdeli(izr)
    b, kb = razdeli(vqrno)
    assert ka == kb, 'краят на изречението се различава: ' + izr
    if len(a) == len(b):
        raz = [(i, b[i]) for i, (x, y) in enumerate(zip(a, b)) if x != y]
        assert raz, 'в изречението няма грешка: ' + izr
        return raz
    assert len(a) == len(b) + 1, 'разликата не е точно една дума: ' + izr
    for i in range(len(b)):
        if a[i] != b[i]:
            return [(i, '')]
    return [(len(a) - 1, '')]


def danni():
    """Задачите такива, каквито ги чете страницата."""
    spirki = []
    for s in SPIRKI:
        zz = []
        for z in s['zadachi']:
            d = {'id': z['id'], 'zashto': z['zashto']} if 'zashto' in z else {'id': z['id']}
            if z.get('primer'):
                d['primer'] = True
            if s['vid'] == 'izbor':
                otg, izbori = otgovori.izvedi(z)
                predi, sled = z.get('predi', ''), z.get('sled', '')
                d.update(predi=predi, sled=sled, izbori=izbori, otgovor=otg)
                if 'opisanie' in z:
                    d['opisanie'] = z['opisanie']
                    d['etiket'] = z['opisanie']
                else:
                    d['etiket'] = (predi + ' ___ ' + sled).strip()
            elif s['vid'] == 'lupa':
                dumi, krai = razdeli(z['izr'])
                greshni = sgreshenite(z['izr'], z['vqrno'])
                d.update(dumi=dumi, krai=krai, vqrno=z['vqrno'],
                         greshni=[g[0] for g in greshni],
                         popravki=dict((str(i), w) for i, w in greshni),
                         etiket=z['izr'])
            elif s['vid'] == 'red':
                dumi, krai = razdeli(z['otgovor'])
                assert sorted(dumi) == sorted(z['razburkano']), \
                    'разбърканите думи не са същите: ' + z['id']
                assert dumi != z['razburkano'], 'вече е подредено: ' + z['id']
                d.update(dumi=dumi, krai=krai, razburkano=z['razburkano'],
                         otgovor=z['otgovor'],
                         etiket=' / '.join(z['razburkano']))
            elif s['vid'] == 'karta':
                d.update(duma=z['duma'], opisanie=z['opisanie'],
                         etiket=z['opisanie'],
                         zashto='<b>' + z['duma'] + '</b> — ' + z['prevod'] +
                                '. Описанието казва за какво служи мястото.')
            zz.append(d)
        spirki.append({'kod': s['kod'], 'ime': s['ime'], 'kratko': s['kratko'],
                       'vid': s['vid'], 'vodach': s['vodach'],
                       'pravilo': s['pravilo'], 'scena': SCENI[s['scena']]
                       if s['scena'] in SCENI else '',
                       'zadachi': zz})
    return {'spirki': spirki}


TQLO = r"""
<canvas id="snqg" aria-hidden="true"></canvas>
__SIQNIE__
<button id="bZvuk" class="zvuk" type="button" aria-pressed="true"
        title="Звуците">&#128276;</button>

<header class="shapka gyra">
 <div class="sredi">
  <p class="nadpis">Unit 1 &middot; 5. клас &middot; преговор на сгрешеното</p>
  <h1>Сиянието над <span class="iskra">Лапландия</span></h1>
  <p class="podnaslov">Сиянието е угаснало и гората е тъмна. Елените, зайчетата
   и снежната сова чакат помощ. Всеки верен отговор запалва по една светлина —
   щом подминеш и десетата спирка, сиянието пламва над цялата Лапландия.</p>
  <div class="lampi" id="lampi" aria-hidden="true"></div>
 </div>
</header>

<nav class="tabove" aria-label="Десетте спирки">
 <div class="tabove__in gyra sredi" id="tabove" role="tablist"></div>
</nav>

<main class="gyra sredi" id="plot"></main>

<section class="gyra sredi" id="kutiqDomashno" hidden>
 <h3>За домашно остават тези</h3>
 <div id="spisukDomashno"></div>
 <p style="margin:0;font-size:.88rem;color:var(--mastilo-blqdo)">
  Щом решиш някоя, тя излиза от списъка сама.</p>
</section>

<div class="dolu">
 <div class="dolu__in gyra sredi">
  <div class="lenta"><div class="lenta__p" id="lenta"></div></div>
  <span class="broi" id="broi">решени <b>0</b> &middot; за домашно 72</span>
  <button class="but but--glaven" id="bDomashno" type="button">Домашното</button>
  <button class="but" id="bIzchisti" type="button">Изчисти</button>
 </div>
</div>
"""

SKRIPT = r"""<script>
var D = __DANNI__;
var KLYUCH = 'tla-laplandia', KLYUCH_ZVUK = 'tla-laplandia-zvuk';
var VSICHKO = 0;
D.spirki.forEach(function(s){
  s.zadachi.forEach(function(z){ if(!z.primer) VSICHKO++; });
});

var S = {};          /* решените: id → 1 */
var G = {};          /* сгрешените опити: id → брой */
var Z = true;        /* звукът включен ли е */
var tekushta = 0;    /* отворената спирка */
var aktivna = {};    /* за картата: коя карта чака отговор */

function vzemi(){
  try{
    var p = localStorage.getItem(KLYUCH);
    if(p){ var o = JSON.parse(p); S = o.s || {}; G = o.g || {}; }
    var z = localStorage.getItem(KLYUCH_ZVUK);
    if(z !== null) Z = (z === '1');
  }catch(e){ S = {}; G = {}; }
}
function zapazi(){
  try{ localStorage.setItem(KLYUCH, JSON.stringify({ s:S, g:G })); }catch(e){}
}
function zapaziZvuk(){
  try{ localStorage.setItem(KLYUCH_ZVUK, Z ? '1' : '0'); }catch(e){}
}

/* ── звуците: правят се тук, няма външни файлове ─────────────────── */
var ac = null;
function kutiq(){
  if(ac === null){
    try{ ac = new (window.AudioContext || window.webkitAudioContext)(); }
    catch(e){ ac = false; }
  }
  return ac || null;
}
function ton(c, chestota, kogato, dalgo, sila, vid){
  var o = c.createOscillator(), g = c.createGain();
  o.type = vid || 'sine';
  o.frequency.setValueAtTime(chestota, kogato);
  g.gain.setValueAtTime(0.0001, kogato);
  g.gain.exponentialRampToValueAtTime(sila, kogato + 0.012);
  g.gain.exponentialRampToValueAtTime(0.0001, kogato + dalgo);
  o.connect(g); g.connect(c.destination);
  o.start(kogato); o.stop(kogato + dalgo + 0.02);
}
function shum(c, dalgo){
  var n = Math.floor(c.sampleRate * dalgo);
  var b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0);
  for(var i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
  var s = c.createBufferSource(); s.buffer = b; return s;
}
function zvuk(vid){
  if(!Z) return;
  var c = kutiq(); if(!c) return;
  if(c.state === 'suspended'){ try{ c.resume(); }catch(e){} }
  var t = c.currentTime + 0.01;
  if(vid === 'skrip'){                      /* сняг под стъпка */
    var s = shum(c, 0.1), f = c.createBiquadFilter(), g = c.createGain();
    f.type = 'bandpass'; f.frequency.value = 1700; f.Q.value = 0.8;
    g.gain.setValueAtTime(0.05, t);
    g.gain.exponentialRampToValueAtTime(0.0008, t + 0.1);
    s.connect(f); f.connect(g); g.connect(c.destination);
    s.start(t); s.stop(t + 0.11);
  }else if(vid === 'zvan'){                 /* светлинка — верен отговор */
    ton(c, 1318.5, t, 0.42, 0.04, 'sine');
    ton(c, 1975.5, t + 0.07, 0.5, 0.028, 'sine');
    ton(c, 2637.0, t + 0.14, 0.6, 0.014, 'triangle');
  }else if(vid === 'tup'){                  /* глухо — не е вярно */
    ton(c, 168, t, 0.2, 0.045, 'sine');
    ton(c, 112, t + 0.02, 0.24, 0.03, 'sine');
  }else if(vid === 'siqnie'){               /* цяла спирка е минала */
    [659.3, 784.0, 987.8, 1318.5, 1568.0].forEach(function(f, i){
      ton(c, f, t + i * 0.095, 0.95, 0.026, 'sine');
    });
    var s2 = shum(c, 1.1), f2 = c.createBiquadFilter(), g2 = c.createGain();
    f2.type = 'highpass'; f2.frequency.value = 2600;
    g2.gain.setValueAtTime(0.0001, t);
    g2.gain.linearRampToValueAtTime(0.02, t + 0.35);
    g2.gain.exponentialRampToValueAtTime(0.0001, t + 1.1);
    s2.connect(f2); f2.connect(g2); g2.connect(c.destination);
    s2.start(t); s2.stop(t + 1.12);
  }
}

/* ── снегът ──────────────────────────────────────────────────────── */
var tiho = false;
try{ tiho = matchMedia('(prefers-reduced-motion: reduce)').matches; }catch(e){}
(function snqg(){
  var cv = document.getElementById('snqg');
  if(!cv || !cv.getContext) return;
  var cx = cv.getContext('2d'), dpr = Math.min(window.devicePixelRatio || 1, 2);
  var flakes = [], cvqt = 'rgba(255,255,255,.7)', broqch = 0;
  function razmer(){
    cv.width = Math.floor(innerWidth * dpr);
    cv.height = Math.floor(innerHeight * dpr);
    var kolko = Math.round(Math.min(90, innerWidth / 11));
    flakes = [];
    for(var i = 0; i < kolko; i++) flakes.push(nov(true));
  }
  function nov(nav){
    return { x: Math.random() * cv.width,
             y: nav ? Math.random() * cv.height : -10,
             r: (0.7 + Math.random() * 1.9) * dpr,
             v: (0.18 + Math.random() * 0.55) * dpr,
             f: Math.random() * 6.28,
             a: 0.25 + Math.random() * 0.6 };
  }
  function cvqtut(){
    try{
      var s = getComputedStyle(document.documentElement);
      var c = (s.getPropertyValue('--sneg') || '#fff').trim();
      var p = parseFloat(s.getPropertyValue('--sneg-prozr')) || 0.75;
      cv.style.opacity = String(p);
      cvqt = c;
    }catch(e){}
  }
  function kadur(){
    if(!document.hidden){
      if(broqch % 90 === 0) cvqtut();
      broqch++;
      cx.clearRect(0, 0, cv.width, cv.height);
      cx.fillStyle = cvqt;
      for(var i = 0; i < flakes.length; i++){
        var f = flakes[i];
        f.y += f.v; f.f += 0.012;
        f.x += Math.sin(f.f) * 0.32 * dpr;
        if(f.y > cv.height + 8) flakes[i] = nov(false);
        cx.globalAlpha = f.a;
        cx.beginPath(); cx.arc(f.x, f.y, f.r, 0, 6.2832); cx.fill();
      }
      cx.globalAlpha = 1;
    }
    requestAnimationFrame(kadur);
  }
  razmer();
  addEventListener('resize', razmer);
  cvqtut();
  if(tiho){
    cx.fillStyle = cvqt;
    flakes.forEach(function(f){
      cx.globalAlpha = f.a;
      cx.beginPath(); cx.arc(f.x, f.y, f.r, 0, 6.2832); cx.fill();
    });
    cx.globalAlpha = 1;
  }else{
    requestAnimationFrame(kadur);
  }
})();

/* ── дребни помощници ────────────────────────────────────────────── */
function $(s){ return document.querySelector(s); }
function el(vid, klas, tekst){
  var e = document.createElement(vid);
  if(klas) e.className = klas;
  if(tekst !== undefined) e.textContent = tekst;
  return e;
}
function nereshenite(s){
  return s.zadachi.filter(function(z){ return !z.primer && !S[z.id]; });
}
function reshenite(s){
  return s.zadachi.filter(function(z){ return !z.primer && S[z.id]; }).length;
}
function broiZadachi(s){
  return s.zadachi.filter(function(z){ return !z.primer; }).length;
}
"""

SKRIPT2 = r"""
/* ── построяване на страницата ───────────────────────────────────── */
function scenata(kod, svg){
  var d = el('div', 'scena');
  d.innerHTML = '<svg viewBox="0 0 160 100" aria-hidden="true">' + svg + '</svg>';
  return d;
}

function telo_izbor(s, z){
  var t = el('div', 'z__telo');
  if(z.opisanie){
    t.appendChild(el('p', 'opisanie', z.opisanie));
  }else{
    var p = el('p', 'izr');
    if(z.predi) p.appendChild(document.createTextNode(z.predi + ' '));
    var d = el('span', 'dupka', '?'); d.id = 'd-' + z.id;
    p.appendChild(d);
    if(z.sled) p.appendChild(document.createTextNode(' ' + z.sled));
    t.appendChild(p);
  }
  var kut = el('div', 'chipove');
  z.izbori.forEach(function(w){
    var b = el('button', 'chip', w);
    b.type = 'button'; b.dataset.w = w;
    b.addEventListener('click', function(){
      if(S[z.id]) return;
      if(w === z.otgovor){
        uspeh(s, z);
      }else{
        b.classList.add('greshna', 'tresi');
        b.disabled = true;
        setTimeout(function(){ b.classList.remove('tresi'); }, 340);
        provali(z);
      }
    });
    kut.appendChild(b);
  });
  t.appendChild(kut);
  return t;
}

function telo_lupa(s, z){
  var t = el('div', 'z__telo');
  var p = el('p', 'izr'); p.id = 'izr-' + z.id;
  z.dumi.forEach(function(w, i){
    var sp = el('span', 'duma', w);
    sp.dataset.i = String(i);
    sp.setAttribute('role', 'button'); sp.tabIndex = 0;
    function shtrak(){
      if(S[z.id] || z.primer) return;
      if(z.greshni.indexOf(i) >= 0){
        uspeh(s, z);
      }else{
        sp.classList.add('mina');
        provali(z);
      }
    }
    sp.addEventListener('click', shtrak);
    sp.addEventListener('keydown', function(e){
      if(e.key === 'Enter' || e.key === ' '){ e.preventDefault(); shtrak(); }
    });
    p.appendChild(sp);
    if(i < z.dumi.length - 1) p.appendChild(document.createTextNode(' '));
  });
  if(z.krai) p.appendChild(document.createTextNode(z.krai));
  t.appendChild(p);
  if(z.primer){
    p.querySelectorAll('.duma').forEach(function(w){
      var i = parseInt(w.dataset.i, 10);
      w.classList.add('gotova'); w.tabIndex = -1;
      if(z.greshni.indexOf(i) >= 0){
        w.classList.add('sgreshena');
        var nova = z.popravki[String(i)];
        if(nova) w.parentNode.insertBefore(el('span', 'popravka', nova),
                                          w.nextSibling);
      }
    });
  }
  return t;
}

function telo_red(s, z){
  var t = el('div', 'z__telo');
  var sh = el('div', 'shejna'); sh.id = 'sh-' + z.id;
  var pa = el('div', 'parcheta'); pa.id = 'pa-' + z.id;
  var vzeti = [];

  function pisi(){
    sh.innerHTML = '';
    vzeti.forEach(function(i, mqsto){
      var b = el('span', 'tovar', z.razburkano[i]);
      b.addEventListener('click', function(){
        if(S[z.id]) return;
        vzeti.splice(mqsto, 1);
        var p = pa.querySelector('[data-i="' + i + '"]');
        if(p) p.hidden = false;
        sh.classList.remove('shejna--greshna');
        pisi();
        zvuk('skrip');
      });
      sh.appendChild(b);
    });
    if(S[z.id] && z.krai) sh.appendChild(document.createTextNode(z.krai));
  }

  z.razburkano.forEach(function(w, i){
    var b = el('button', 'parche', w);
    b.type = 'button'; b.dataset.i = String(i);
    b.addEventListener('click', function(){
      if(S[z.id]) return;
      vzeti.push(i);
      b.hidden = true;
      sh.classList.remove('shejna--greshna');
      pisi();
      if(vzeti.length === z.dumi.length){
        var kazano = vzeti.map(function(k){ return z.razburkano[k]; }).join(' ');
        if(kazano === z.dumi.join(' ')){
          uspeh(s, z);
        }else{
          sh.classList.add('shejna--greshna');
          provali(z);
        }
      }else{
        zvuk('skrip');
      }
    });
    pa.appendChild(b);
  });
  t.appendChild(sh); t.appendChild(pa);
  pisi();
  return t;
}

function telo_karta(s, z){
  var t = el('div', 'z__telo');
  t.appendChild(el('p', 'opisanie', z.opisanie));
  return t;
}

function kartichka(s, z, nomer){
  var k = el('div', 'z');
  k.id = 'z-' + z.id;
  if(z.primer) k.classList.add('z--primer');
  k.appendChild(el('div', 'z__n', z.primer ? '✎' : String(nomer)));
  var t;
  if(s.vid === 'izbor') t = telo_izbor(s, z);
  else if(s.vid === 'lupa') t = telo_lupa(s, z);
  else if(s.vid === 'red') t = telo_red(s, z);
  else t = telo_karta(s, z);

  var b = el('button', 'bZashto', 'Защо?');
  b.type = 'button';
  var zb = el('div', 'zashto'); zb.id = 'zb-' + z.id; zb.hidden = true;
  zb.innerHTML = '<span class="zashto__z">❄</span><span>' +
    (z.zashto || '') + (z.vqrno ? '<br /><b>' + z.vqrno + '</b>' : '') + '</span>';
  b.addEventListener('click', function(){
    zb.hidden = !zb.hidden;
    b.textContent = zb.hidden ? 'Защо?' : 'Скрий';
    zvuk('skrip');
  });
  if(z.primer){ zb.hidden = false; t.appendChild(zb); }
  else { t.appendChild(b); t.appendChild(zb); }
  k.appendChild(t);

  if(s.vid === 'karta'){
    k.addEventListener('click', function(){
      if(S[z.id]) return;
      aktivna[s.kod] = z.id;
      beleji(s);
    });
  }
  return k;
}

function gradi(){
  var tabove = $('#tabove'), plot = $('#plot'), lampi = $('#lampi');
  D.spirki.forEach(function(s, i){
    var b = el('button', 'tab'); b.type = 'button';
    b.id = 'tab-' + s.kod; b.setAttribute('role', 'tab');
    b.setAttribute('aria-controls', 'sp-' + s.kod);
    b.appendChild(el('span', '', s.kratko));
    var n = el('span', 'tab__n'); n.id = 'n-' + s.kod;
    b.appendChild(n);
    b.addEventListener('click', function(){ otvori(i); });
    tabove.appendChild(b);

    var l = el('span', 'lampa'); l.id = 'lampa-' + s.kod;
    lampi.appendChild(l);

    var sec = el('section', 'spirka'); sec.id = 'sp-' + s.kod;
    sec.setAttribute('role', 'tabpanel');
    sec.setAttribute('aria-labelledby', 'tab-' + s.kod);
    var gl = el('div', 'glava'), lqvo = el('div');
    lqvo.appendChild(el('h2', '', (i + 1) + '. ' + s.ime));
    lqvo.appendChild(el('p', 'vodach', s.vodach));
    gl.appendChild(lqvo);
    if(s.scena) gl.appendChild(scenata(s.kod, s.scena));
    sec.appendChild(gl);

    var pr = el('div', 'pravilo');
    pr.innerHTML = '<span class="pravilo__z">❄</span><span>' +
                   s.pravilo + '</span>';
    sec.appendChild(pr);

    if(s.vid === 'karta'){
      var g = el('div');
      g.innerHTML = D.karta;
      var svg = g.firstChild;
      sec.appendChild(svg);
      svg.querySelectorAll('.sgrada').forEach(function(sg){
        function shtrak(){
          var iskana = aktivna[s.kod];
          if(!iskana) return;
          var z = s.zadachi.filter(function(q){ return q.id === iskana; })[0];
          if(!z || S[z.id]) return;
          if(sg.dataset.duma === z.duma){
            uspeh(s, z);
          }else{
            sg.classList.add('tresi');
            setTimeout(function(){ sg.classList.remove('tresi'); }, 340);
            provali(z);
          }
        }
        sg.addEventListener('click', shtrak);
        sg.addEventListener('keydown', function(e){
          if(e.key === 'Enter' || e.key === ' '){ e.preventDefault(); shtrak(); }
        });
      });
    }

    var kut = el('div', 'zadachi');
    var nomer = 0;
    s.zadachi.forEach(function(z){
      if(!z.primer) nomer++;
      kut.appendChild(kartichka(s, z, nomer));
    });
    sec.appendChild(kut);
    plot.appendChild(sec);
  });
  var br = el('span', 'lampi__broi'); br.id = 'lampiBroi';
  lampi.appendChild(br);
}

/* ── състояние на екрана ─────────────────────────────────────────── */
function pokaji(s, z){
  var k = document.getElementById('z-' + z.id);
  if(!k) return;
  k.classList.add('z--verna');
  k.classList.remove('z--toi');
  k.classList.remove('z--greshna');
  if(s.vid === 'izbor'){
    var d = document.getElementById('d-' + z.id);
    if(d){ d.textContent = z.otgovor; d.classList.add('pulna'); }
    k.querySelectorAll('.chip').forEach(function(c){
      c.disabled = true;
      if(c.dataset.w === z.otgovor){
        c.classList.add('verna'); c.classList.remove('greshna');
      }
    });
  }else if(s.vid === 'lupa'){
    k.querySelectorAll('.duma').forEach(function(w){
      var i = parseInt(w.dataset.i, 10);
      w.classList.add('gotova'); w.classList.remove('mina');
      w.tabIndex = -1;
      if(z.greshni.indexOf(i) >= 0){
        w.classList.add('sgreshena');
        var nova = z.popravki[String(i)];
        var sled = w.nextElementSibling;
        var veche = sled && sled.classList.contains('popravka');
        if(nova && !veche){
          var sp = el('span', 'popravka', nova);
          w.parentNode.insertBefore(sp, w.nextSibling);
        }
      }
    });
  }else if(s.vid === 'red'){
    var sh = document.getElementById('sh-' + z.id);
    var pa = document.getElementById('pa-' + z.id);
    if(sh){
      sh.classList.add('shejna--verna');
      sh.classList.remove('shejna--greshna');
      sh.innerHTML = '';
      z.dumi.forEach(function(w){ sh.appendChild(el('span', 'tovar', w)); });
      if(z.krai) sh.appendChild(document.createTextNode(z.krai));
    }
    if(pa) pa.querySelectorAll('.parche').forEach(function(p){ p.hidden = true; });
  }else if(s.vid === 'karta'){
    var sg = document.querySelector('#sp-' + s.kod +
             ' .sgrada[data-duma="' + z.duma + '"]');
    if(sg) sg.classList.add('svetne');
  }
  var zb = document.getElementById('zb-' + z.id);
  if(zb) zb.hidden = false;
  var bz = k.querySelector('.bZashto');
  if(bz) bz.textContent = 'Скрий';
}

function beleji(s){
  /* картата: откроява коя карта чака отговор */
  if(s.vid !== 'karta') return;
  var ostavat = nereshenite(s);
  if(!aktivna[s.kod] || S[aktivna[s.kod]]){
    aktivna[s.kod] = ostavat.length ? ostavat[0].id : null;
  }
  s.zadachi.forEach(function(z){
    var k = document.getElementById('z-' + z.id);
    if(k) k.classList.toggle('z--toi', z.id === aktivna[s.kod] && !S[z.id]);
  });
}

function uspeh(s, z){
  if(S[z.id]) return;
  S[z.id] = 1; zapazi();
  pokaji(s, z);
  var gotova = nereshenite(s).length === 0;
  zvuk(gotova ? 'siqnie' : 'zvan');
  beleji(s);
  obnovi();
}

function provali(z){
  G[z.id] = (G[z.id] || 0) + 1; zapazi();
  zvuk('tup');
  var zb = document.getElementById('zb-' + z.id);
  if(zb){
    zb.hidden = false;
    var k = document.getElementById('z-' + z.id);
    if(k){
      k.classList.add('z--greshna');
      var bz = k.querySelector('.bZashto');
      if(bz) bz.textContent = 'Скрий';
    }
  }
}

function obnovi(){
  var vseki = 0, pulni = 0;
  D.spirki.forEach(function(s){
    var r = reshenite(s), v = broiZadachi(s);
    vseki += r;
    if(r === v) pulni++;
    var n = document.getElementById('n-' + s.kod);
    if(n) n.textContent = r + '/' + v;
    var t = document.getElementById('tab-' + s.kod);
    if(t) t.classList.toggle('pulna', r === v);
    var l = document.getElementById('lampa-' + s.kod);
    if(l) l.classList.toggle('gori', r === v);
  });
  var dql = VSICHKO ? vseki / VSICHKO : 0;
  document.documentElement.style.setProperty('--qrko', dql.toFixed(3));
  $('#lenta').style.width = (dql * 100).toFixed(1) + '%';
  $('#broi').innerHTML = 'решени <b>' + vseki + '</b> · за домашно ' +
                         (VSICHKO - vseki);
  var lb = $('#lampiBroi');
  if(lb) lb.textContent = pulni + ' от 10 спирки светят';
  if(!$('#kutiqDomashno').hidden) risuvaiDomashno();
}

function otvori(i){
  tekushta = i;
  D.spirki.forEach(function(s, k){
    var sec = document.getElementById('sp-' + s.kod);
    if(sec) sec.hidden = (k !== i);
    var t = document.getElementById('tab-' + s.kod);
    if(t) t.setAttribute('aria-selected', k === i ? 'true' : 'false');
  });
  beleji(D.spirki[i]);
  zvuk('skrip');
  var t2 = document.getElementById('tab-' + D.spirki[i].kod);
  if(t2 && t2.scrollIntoView) t2.scrollIntoView({ block:'nearest', inline:'center' });
}

function risuvaiDomashno(){
  var k = $('#spisukDomashno');
  k.innerHTML = '';
  var imaOste = false;
  D.spirki.forEach(function(s, i){
    var ost = nereshenite(s);
    if(!ost.length) return;
    imaOste = true;
    var p = el('p', 'gr', (i + 1) + '. ' + s.ime + ' — ' + ost.length);
    p.style.margin = '.5rem 0 .1rem';
    k.appendChild(p);
    var ul = el('ul');
    ost.forEach(function(z){ ul.appendChild(el('li', '', z.etiket)); });
    k.appendChild(ul);
  });
  if(!imaOste){
    k.appendChild(el('p', '', 'Няма нищо за домашно — всичките 72 задачи са ' +
                               'решени и сиянието гори с пълна сила. ❄'));
  }
}

/* ── пускане ─────────────────────────────────────────────────────── */
vzemi();
gradi();
D.spirki.forEach(function(s){
  s.zadachi.forEach(function(z){ if(S[z.id]) pokaji(s, z); });
});
otvori(0);
obnovi();

$('#bZvuk').addEventListener('click', function(){
  Z = !Z; zapaziZvuk();
  var b = $('#bZvuk');
  b.innerHTML = Z ? '&#128276;' : '&#128277;';
  b.setAttribute('aria-pressed', Z ? 'true' : 'false');
  if(Z) zvuk('zvan');
});
(function(){
  var b = $('#bZvuk');
  b.innerHTML = Z ? '&#128276;' : '&#128277;';
  b.setAttribute('aria-pressed', Z ? 'true' : 'false');
})();

$('#bDomashno').addEventListener('click', function(){
  var kut = $('#kutiqDomashno');
  kut.hidden = !kut.hidden;
  $('#bDomashno').textContent = kut.hidden ? 'Домашното' : 'Скрий домашното';
  if(!kut.hidden){
    risuvaiDomashno();
    kut.scrollIntoView({ behavior:'smooth', block:'center' });
  }
  zvuk('skrip');
});

$('#bIzchisti').addEventListener('click', function(){
  S = {}; G = {}; zapazi();
  document.querySelectorAll('.spirka').forEach(function(n){ n.remove(); });
  $('#tabove').innerHTML = ''; $('#lampi').innerHTML = '';
  gradi(); otvori(tekushta); obnovi();
});

addEventListener('keydown', function(e){
  if(e.target && /INPUT|TEXTAREA/.test(e.target.tagName)) return;
  if(e.key === 'ArrowRight' && tekushta < D.spirki.length - 1) otvori(tekushta + 1);
  if(e.key === 'ArrowLeft' && tekushta > 0) otvori(tekushta - 1);
});
</script>"""


def main() -> None:
    d = danni()
    d['karta'] = karta_svg()
    blok = json.dumps(d, ensure_ascii=False, separators=(',', ':'))
    stranica = (
        '<title>Сиянието над Лапландия</title>\n'
        '<meta name="claude:viewport-fit-sides" content="cover" />\n'
        '<link rel="preconnect" href="https://fonts.googleapis.com" />\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />\n'
        '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
        'family=Rubik:wght@500;600;700&family=Manrope:wght@400;600;700;800'
        '&family=Spectral:wght@500;600&display=swap" />\n'
        + CSS
        + TQLO.replace('__SIQNIE__', SIQNIE)
        + (SKRIPT + SKRIPT2).replace('__DANNI__', blok)
    )
    IZHOD.write_text(stranica, encoding='utf-8')
    broi = sum(len([z for z in s['zadachi'] if not z.get('primer')])
               for s in SPIRKI)
    print('{} · {} спирки · {} задачи · {} знака'.format(
        IZHOD.name, len(SPIRKI), broi, len(stranica)))


if __name__ == '__main__':
    main()
