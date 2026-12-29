#!/usr/bin/env bash
#
#  Пуска SQL файлове от supabase/ срещу базата.
#
#  Вика се от .github/workflows/supabase.yml, но работи и на ръка:
#
#      export SUPABASE_DB_URL='postgresql://...'
#      scripts/pusni_sql.sh --na-sucho supabase/domashni-nivo-v.sql
#      scripts/pusni_sql.sh supabase/domashni-nivo-v.sql
#
#  Какво пуска и какво НЕ:
#
#    пуска      само файлове направо в supabase/ (не в подпапки) —
#               това са файловете със задания, уроци и предмети, които
#               се пишат наново при всяка промяна и са направени да се
#               пускат по много пъти без вреда;
#
#    прескача   supabase/schema*.sql — надстройките на схемата се
#               пускат веднъж и с поглед върху тях; не е работа на
#               автоматика;
#
#    отказва    файловете от списъка ЗАБРАНЕНИ (еднократни и
#               разрушителни), както и всеки файл, в който има
#               разрушителна команда извън коментар.
#
#  При --na-sucho всичко минава в транзакция, която накрая се връща:
#  вижда се дали SQL-ът изобщо работи, без да се променя нищо.
set -euo pipefail

#  Еднократни или разрушителни — никога не се пускат автоматично.
ZABRANENI=(
  "iztrij-prepodavatel.sql"   # трие преподавател и всичко негово
  "schema-v4.sql"             # часовете; стои само на работния клон
)

#  Команди, които не бива да се срещат в автоматично пускан файл.
RAZRUSHITELNI='drop[[:space:]]+table|drop[[:space:]]+schema|drop[[:space:]]+column|truncate|delete[[:space:]]+from'

na_sucho=0
failove=()
for dovod in "$@"; do
  case "$dovod" in
    --na-sucho|--dry-run) na_sucho=1 ;;
    -*) echo "непознат довод: $dovod" >&2; exit 2 ;;
    *) failove+=("$dovod") ;;
  esac
done

if [ "${#failove[@]}" -eq 0 ]; then
  echo "Няма променени SQL файлове за пускане."
  exit 0
fi

if [ -z "${SUPABASE_DB_URL:-}" ]; then
  echo "ГРЕШКА: няма SUPABASE_DB_URL." >&2
  echo "        В GitHub се слага като Secret, а на ръка — с export." >&2
  exit 1
fi

#  ── проверка на връзката, преди да се вика psql ─────────────────────
#  При Session pooler потребителят е „postgres.<код на проекта>“, не
#  просто „postgres“. Сбърка ли се, psql казва само „password
#  authentication failed“ и човек търси грешката в паролата.
#  Паролата никъде не се изписва.
hostut="${SUPABASE_DB_URL##*@}"
bez_shema="${SUPABASE_DB_URL#*://}"
potrebitel="${bez_shema%%:*}"
case "$hostut" in
  *pooler.supabase.com*)
    if [ "$potrebitel" = "postgres" ]; then
      echo "ГРЕШКА: при Session pooler потребителят трябва да е" >&2
      echo "        postgres.<кода на проекта>, а в ключа стои само „postgres“." >&2
      echo "        Низът идва от Supabase → Project Settings → Database →" >&2
      echo "        Connection string → раздел „Session pooler“." >&2
      exit 1
    fi
    ;;
  *db.*.supabase.co*)
    echo "ВНИМАНИЕ: това е прекият адрес, който работи само по IPv6." >&2
    echo "          Машините на GitHub са по IPv4 и връзката ще увисне." >&2
    echo "          Вземи низа от раздела „Session pooler“." >&2
    ;;
esac

#  ── отсяване ────────────────────────────────────────────────────────
za_puskane=()
preskochen=()
for f in "${failove[@]}"; do
  ime="$(basename "$f")"
  papka="$(dirname "$f")"

  if [ "$papka" != "supabase" ]; then
    preskochen+=("$f — не е направо в supabase/")
    continue
  fi
  if [ ! -f "$f" ]; then
    preskochen+=("$f — файлът го няма (изтрит?)")
    continue
  fi
  if [[ "$ime" == schema*.sql ]]; then
    preskochen+=("$ime — надстройка на схемата, пуска се на ръка")
    continue
  fi
  zabranen=0
  for z in "${ZABRANENI[@]}"; do
    [ "$ime" = "$z" ] && zabranen=1
  done
  if [ "$zabranen" -eq 1 ]; then
    echo "ОТКАЗ: $ime е в списъка на забранените за автоматично пускане." >&2
    exit 1
  fi

  #  Разрушителна команда ИЗВЪН коментар. Редовете с „--“ отпадат, за
  #  да не се спъне проверката в обяснителен коментар.
  if sed 's/--.*//' "$f" | grep -qiE "$RAZRUSHITELNI"; then
    echo "ОТКАЗ: в $ime има разрушителна команда извън коментар." >&2
    sed 's/--.*//' "$f" | grep -inE "$RAZRUSHITELNI" | head -3 >&2
    exit 1
  fi

  za_puskane+=("$f")
done

#  Подредба: винаги една и съща, за да е повторимо.
if [ "${#za_puskane[@]}" -gt 1 ]; then
  mapfile -t za_puskane < <(printf '%s\n' "${za_puskane[@]}" | sort)
fi

for p in "${preskochen[@]:-}"; do
  [ -n "$p" ] && echo "прескочен: $p"
done

if [ "${#za_puskane[@]}" -eq 0 ]; then
  echo "Няма какво да се пуска."
  exit 0
fi

#  ── пускане ─────────────────────────────────────────────────────────
echo
if [ "$na_sucho" -eq 1 ]; then
  echo "НА СУХО: всичко минава в транзакция, която се връща накрая."
fi
echo "За пускане: ${#za_puskane[@]} файла"
echo

for f in "${za_puskane[@]}"; do
  echo "── $f"
  if [ "$na_sucho" -eq 1 ]; then
    {
      echo "begin;"
      cat "$f"
      echo
      echo "rollback;"
    } | psql "$SUPABASE_DB_URL" -v ON_ERROR_STOP=1 --quiet 2>&1 | sed 's/^/   /'
  else
    psql "$SUPABASE_DB_URL" -v ON_ERROR_STOP=1 --quiet -f "$f" 2>&1 | sed 's/^/   /'
  fi
  echo "   ✓ мина"
  echo
done

echo "Готово: ${#za_puskane[@]} файла."
