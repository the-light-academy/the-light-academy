-- =====================================================================
--  Английски, 5. клас, Unit 1 — домашното „Лапландия“
--  ---------------------------------------------------------------------
--  Преговор на целия Unit 1, построен върху сгрешените задачи от
--  таблото: 173 сгрешени от 270 решени в четирите домашни по юнита.
--  Десет упражнения, 72 задачи:
--
--    1  have got                    6   (I has got, She have got, …)
--    2  this / that / these / those 6   (This books, Those car, …)
--    3  there is / there are        7   (There are a nice park, …)
--    4  some / any                  5
--    5  въпросителните думи         5
--    6  and / or / but              5
--    7  хвани сгрешената дума       7
--    8  подреди думите              6
--    9  местата в града — ПИСАНЕ   12
--   10  предмети, народности,
--       прилагателни — ПИСАНЕ      13
--
--  Листът върви след урока artefakti/urok_5_laplandia.html. В урока
--  речникът се ПОЗНАВА (думите стоят на картата), тук се ПИШЕ.
--
--  Мястото му в платформата: предмет „Английски“, 5. клас, Unit 1 от
--  English Plus 1, част Review. БЕЗ седмица: английският върви по
--  юнити, не по седмици.
--
--  Страницата се сглобява от scripts/build_hw5_laplandia.py, задачите
--  стоят в scripts/laplandia/zadachi.py, а две проверки ги сверяват:
--  scripts/check_laplandia.py (1625 проверки върху самите задачи) и
--  scripts/check_hw5_laplandia.py (че домашното носи точно тях).
--
--  ПУСКА СЕ ТОЛКОВА ПЪТИ, КОЛКОТО ТРЯБВА — нищо не се трие и не се
--  дублира. published нарочно не се пипа при повторно пускане: кога
--  листът отива при учениците се решава от таблото („Сложи в
--  библиотеката“, после „Дай на моите“).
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

  raise notice 'Домашното „Лапландия“ се закача за предмет „%“, Unit 1.', imeto;

  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u1-laplandia',
     'Домашно — Unit 1 · Лапландия (преговор)',
     'homework',
     'homework_5_en_u1_laplandia.html',
     'Преговор на целия Unit 1 върху сгрешените задачи: have got, '
     || 'this/these, there is/are, some/any, въпросителните думи, '
     || 'and/or/but, хвани грешката, редът на думите и речникът на юнита.',
     72,
     false,
     5120,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit1',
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
end
$do$;


-- ---------------------------------------------------------------------
--  Справка: листът, в коя част на юнита е и вижда ли го някой.
-- ---------------------------------------------------------------------
select
  a.sort_order                             as red,
  a.slug,
  a.title,
  s.name                                   as predmet,
  a.grades                                 as klasove,
  a.track || ' / ' || a.section            as chast,
  a.max_points                             as tochki,
  case when a.published then 'вижда се от учениците'
       else 'още не се вижда — пусни го от таблото' end as sustoqnie
from public.assignments a
left join public.subjects s on s.id = a.subject_id
where a.slug = 'en5-u1-laplandia';
