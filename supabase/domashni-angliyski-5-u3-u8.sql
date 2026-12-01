-- =====================================================================
--  Английски, 5. клас — домашните за юнити 3–8 (English Plus 1)
--  ---------------------------------------------------------------------
--  По един лист за юнит, върху главната граматика на юнита и речника
--  му. Във всеки шест упражнения, последното е „хвани грешката“.
--
--    Unit 3 · Wild life         37 задачи  (homework_5_en_u3_wildlife.html)
--    Unit 4 · Learning world    36 задачи  (homework_5_en_u4_learning.html)
--    Unit 5 · Food and health   37 задачи  (homework_5_en_u5_food.html)
--    Unit 6 · Sport             36 задачи  (homework_5_en_u6_sport.html)
--    Unit 7 · Growing up        35 задачи  (homework_5_en_u7_growing.html)
--    Unit 8 · Going away        35 задачи  (homework_5_en_u8_going.html)
--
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

  --  Unit 3 · Wild life — Превъзходна степен и can за умение
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u3-wildlife',
     'Домашно — Unit 3 · Wild life',
     'homework',
     'homework_5_en_u3_wildlife.html',
     'Домашно по английски за 5. клас, Unit 3: превъзходна степен и can за умение. Речникът на юнита, граматиката и „хвани грешката“.',
     37,
     false,
     5130,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit3',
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

  --  Unit 4 · Learning world — Present continuous срещу present simple
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u4-learning',
     'Домашно — Unit 4 · Learning world',
     'homework',
     'homework_5_en_u4_learning.html',
     'Домашно по английски за 5. клас, Unit 4: present continuous срещу present simple. Речникът на юнита, граматиката и „хвани грешката“.',
     36,
     false,
     5140,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit4',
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

  --  Unit 5 · Food and health — Бройни и небройни съществителни, some / any / much / many
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u5-food',
     'Домашно — Unit 5 · Food and health',
     'homework',
     'homework_5_en_u5_food.html',
     'Домашно по английски за 5. клас, Unit 5: бройни и небройни съществителни, some / any / much / many. Речникът на юнита, граматиката и „хвани грешката“.',
     37,
     false,
     5150,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit5',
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

  --  Unit 6 · Sport — there was / there were и past simple
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u6-sport',
     'Домашно — Unit 6 · Sport',
     'homework',
     'homework_5_en_u6_sport.html',
     'Домашно по английски за 5. клас, Unit 6: there was / there were и past simple. Речникът на юнита, граматиката и „хвани грешката“.',
     36,
     false,
     5160,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit6',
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

  --  Unit 7 · Growing up — Past simple — отрицание и въпроси, обектни местоимения
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u7-growing',
     'Домашно — Unit 7 · Growing up',
     'homework',
     'homework_5_en_u7_growing.html',
     'Домашно по английски за 5. клас, Unit 7: past simple — отрицание и въпроси, обектни местоимения. Речникът на юнита, граматиката и „хвани грешката“.',
     35,
     false,
     5170,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit7',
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

  --  Unit 8 · Going away — be going to и will / won’t
  insert into public.assignments
    (slug, title, kind, url, description, max_points, published,
     sort_order, week, subject_id, grades, track, section)
  values
    ('en5-u8-going',
     'Домашно — Unit 8 · Going away',
     'homework',
     'homework_5_en_u8_going.html',
     'Домашно по английски за 5. клас, Unit 8: be going to и will / won’t. Речникът на юнита, граматиката и „хвани грешката“.',
     35,
     false,
     5180,
     null,          --  английският не върви по седмици, а по юнити
     predmet,
     '{5}',
     'ep1_unit8',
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
where a.slug in ('en5-u3-wildlife', 'en5-u4-learning', 'en5-u5-food', 'en5-u6-sport', 'en5-u7-growing', 'en5-u8-going')
order by a.sort_order;
