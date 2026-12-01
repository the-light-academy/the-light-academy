#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Пише supabase/domashni-angliyski-5-u3-u8.sql — шестте реда в базата.

Точките се вземат от самите листове, за да не се разминат с тях.

    /usr/bin/python3.13 scripts/gen_english5_u3_8_sql.py
"""
import pathlib
import sys

KOREN = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(KOREN / 'scripts'))

from english.build import za_ocenka                        # noqa: E402
from english5.u3_u8 import UNITI                           # noqa: E402
import build_english5_u3_8 as B                            # noqa: E402

IZHOD = KOREN / 'supabase/domashni-angliyski-5-u3-u8.sql'

GLAVA = """-- =====================================================================
--  Английски, 5. клас — домашните за юнити 3–8 (English Plus 1)
--  ---------------------------------------------------------------------
--  По един лист за юнит, върху главната граматика на юнита и речника
--  му. Във всеки шест упражнения, последното е „хвани грешката“.
--
{spisuk}--
--  Мястото им в платформата: предмет „Английски“, 5. клас, всеки лист
--  в своя юнит, част Review. БЕЗ седмица: английският върви по юнити.
--
--  Страниците се сглобяват от scripts/build_english5_u3_8.py. Задачите
--  стоят в scripts/english5/u3_u8.py и НЯМАТ записани отговори —
--  формите се пресмятат от scripts/english5/gramatika.py.
--  scripts/check_english5_u3_8.py ги пресмята наново по свой път.
--
--  ПУСКА СЕ ТОЛКОВА ПЪТИ, КОЛКОТО ТРЯБВА — нищо не се трие и не се
--  дублира. published нарочно не се пипа при повторно пускане: кога
--  един лист отива при учениците се решава от таблото.
--
--  Файлът е написан от scripts/gen_english5_u3_8_sql.py — не го
--  редактирай на ръка.
--
--  ПРЕДИ ТОВА трябва веднъж да са минали:
--    · supabase/schema.sql и надстройките след него
--    · supabase/schema-v8.sql   (колоните track и section)
--    · supabase/schema-v13.sql  (оттам идва предметът „Английски“)
-- =====================================================================

do $do$
declare
  predmet uuid;
  imeto   text;
begin
  select id, name into predmet, imeto
    from public.subjects
   where slug = 'angliiski';

  if predmet is null then
    select id, name into predmet, imeto
      from public.subjects
     where coalesce(active, true)
       and (name ilike '%нглийск%' or name ilike '%english%')
     order by length(name), name
     limit 1;
  end if;

  if predmet is null then
    raise exception using
      message = 'Няма предмет „Английски“ в public.subjects.',
      hint    = 'Пусни първо supabase/schema-v13.sql или създай предмета от таблото.';
  end if;

  raise notice 'Шестте листа се закачат за предмет „%“, юнити 3–8.', imeto;
"""

RED = """
  --  Unit {nomer} · {ime} — {tema}
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('{slug}',
     '{titul}',
     'homework',
     '{fail}',
     '{opisanie}',
     {tochki},
     false,
     {red},
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{{5}}',
     'ep1_unit{nomer}',
     'review')
  on conflict (slug) do update set
    title       = excluded.title,
    kind        = excluded.kind,
    url         = excluded.url,
    description = excluded.description,
    max_points  = excluded.max_points,
    sort_order  = excluded.sort_order,
    week        = excluded.week,
    subject_id  = excluded.subject_id,
    grades      = excluded.grades,
    track       = excluded.track,
    section     = excluded.section;
    -- published нарочно липсва тук: то се управлява от таблото.
"""

KRAI = """end
$do$;


-- ---------------------------------------------------------------------
--  Справка: шестте листа, в кой юнит са и вижда ли ги някой.
-- ---------------------------------------------------------------------
select
  a.sort_order                             as red,
  a.slug,
  a.title,
  a.track                                  as yunit,
  a.grades                                 as klasove,
  a.max_points                             as tochki,
  case when a.published then 'вижда се от учениците'
       else 'още не се вижда — пусни го от таблото' end as sustoqnie
from public.assignments a
where a.slug in ({slugove})
order by a.sort_order;
"""


def ap(t):
    return t.replace("'", "''")


def main() -> None:
    redove, spisuk, slugove = [], [], []
    for n, (danni, pat) in enumerate(B.vsichki()):
        u = UNITI[n]
        tochki = sum(za_ocenka(e) for e in danni['upr'])
        slug = danni['slug']
        slugove.append("'" + slug + "'")
        spisuk.append('--    Unit {} · {:<16} {:>3} задачи  ({})\n'.format(
            u['nomer'], u['ime'], tochki, pat.name))
        redove.append(RED.format(
            nomer=u['nomer'], ime=u['ime'], tema=u['tema'],
            slug=slug, fail=pat.name, tochki=tochki,
            titul=ap('Домашно — Unit {} · {}'.format(u['nomer'], u['ime'])),
            opisanie=ap('Домашно по английски за 5. клас, Unit {}: {}. '
                        'Речникът на юнита, граматиката и „хвани '
                        'грешката“.'.format(u['nomer'], u['tema'].lower())),
            red=5130 + n * 10))
    tekst = (GLAVA.format(spisuk=''.join(spisuk)) + ''.join(redove)
             + KRAI.format(slugove=', '.join(slugove)))
    IZHOD.write_text(tekst, encoding='utf-8')
    print(IZHOD.name, '·', len(redove), 'реда ·', len(tekst), 'знака')


if __name__ == '__main__':
    main()
