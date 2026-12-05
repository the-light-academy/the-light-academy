-- =====================================================================
--  Домашно „Движение по река“ — 4. клас, състезателна математика
--  ---------------------------------------------------------------------
--  12 задачи за движение по река, всичките с цели числа (без дроби):
--  скорост по и срещу течението, обратни задачи (течението и
--  собствената скорост от двете скорости), време срещу течението,
--  скорост по часовник, отиване и връщане, лодка и сал, среща по река.
--
--  Листът е homework_4_s_reka.html. Предметът е „Състезателна
--  математика“, без седмица и без раздел — дава се когато потрябва.
--
--  ПУСКА СЕ ТОЛКОВА ПЪТИ, КОЛКОТО ТРЯБВА — нищо не се трие и не се
--  дублира. published нарочно НЕ се пипа при повторно пускане: кога
--  листът отива при учениците се решава от таблото („Сложи в
--  библиотеката“, после „Дай на моите“).
--
--  ПРЕДИ ТОВА трябва веднъж да са минали:
--    · supabase/subjects.sql   (предметът „Състезателна математика“)
--    · supabase/assignments.sql
-- =====================================================================

insert into public.assignments
  (slug, title, kind, url, max_points, published, sort_order, week, subject_id, grades)
values
  ('hw4-s-reka',
   'Домашно — Движение по река',
   'homework',
   'homework_4_s_reka.html',
   12,
   false,
   4101,
   null,
   (select id from public.subjects where slug = 'sastezatelna-matematika'),
   '{4}')
on conflict (slug) do update set
  title       = excluded.title,
  kind        = excluded.kind,
  url         = excluded.url,
  max_points  = excluded.max_points,
  sort_order  = excluded.sort_order,
  week        = excluded.week,
  subject_id  = excluded.subject_id,
  grades      = excluded.grades;
  -- published нарочно липсва тук: то се управлява от таблото.

-- Проверка: редът е вътре и е закачен за предмета.
select a.slug, a.title, s.name as predmet, a.max_points, a.published, a.grades
from public.assignments a
left join public.subjects s on s.id = a.subject_id
where a.slug = 'hw4-s-reka';
