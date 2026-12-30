-- =====================================================================
--  Пробна матура по математика за 7. клас — материалът от първия срок
--
--  Качването става само: щом този файл влезе в main, GitHub го подава
--  на базата. Листът НЕ стига до учениците от това — published стои
--  непобутнат и се решава от таблото.
--
--  Задачите са от официалните тестове на НВО за 2020–2026 г. Листът е
--  в два модула по 90 минути: първият се проверява сам (60 точки),
--  вторият отива за ръчна проверка (30 точки).
-- =====================================================================

insert into public.assignments
  (slug, title, kind, url, description, max_points, published, sort_order,
   week, subject_id, grades)
values
  ('pm7-srok1',
   'Пробна матура · първи срок · два модула по 90 минути',
   'exam',
   'probna_matura_7_srok1.html',
   'Пробна матура по математика за 7. клас върху материала до края на първия срок: 24 задачи от официалните тестове на НВО 2020–2026 в два модула по 90 минути. Първи модул — 18 задачи с избираем отговор и табличка за задачи 19–21 (60 точки). Втори модул — три задачи с описано решение (30 точки, проверяват се на ръка).',
   90,
   false,
   751,
   17,
   (select id from public.subjects where slug = 'matematika'),
   '{7}')
on conflict (slug) do update set
  title       = excluded.title,
  kind        = excluded.kind,
  url         = excluded.url,
  description = excluded.description,
  max_points  = excluded.max_points,
  sort_order  = excluded.sort_order,
  week        = excluded.week,
  subject_id  = excluded.subject_id,
  grades      = excluded.grades;
  -- published нарочно липсва тук: то се управлява от таблото.


-- Какво има в базата сега ----------------------------------------------
select a.grades::text                        as klas,
       a.week                                as sedmica,
       case when a.kind = 'exam' then 'изпит' else 'домашно' end as vid,
       a.title                               as list,
       a.max_points                          as tochki,
       case when a.published then 'да' else 'не' end as v_biblioteka
  from public.assignments a
 where a.slug = 'pm7-srok1';
