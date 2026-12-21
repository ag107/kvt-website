#!/bin/sh
# Данные для FAQ юристов (21.12): запросы Вебмастера (2 недели) и фразы Метрики (год)
# по трём страницам юристов, затем загрузка в репозиторий. Запуск из корня проекта:
#     sh scripts/lawyers-data.sh
set -e
PAGES="/avtoyuristy /strahovye-spory /spory-s-avtoservisom"
for p in $PAGES; do
  python3 scripts/webmaster-export.py --url "$p"
done
python3 scripts/metrika-phrases.py --url /avtoyuristy --url /strahovye-spory --url /spory-s-avtoservisom
for f in site_v2/sonnet/data/webmaster/queries_avtoyuristy.csv \
         site_v2/sonnet/data/webmaster/queries_strahovye-spory.csv \
         site_v2/sonnet/data/webmaster/queries_spory-s-avtoservisom.csv \
         site_v2/sonnet/data/metrika/phrases_avtoyuristy.csv \
         site_v2/sonnet/data/metrika/phrases_strahovye-spory.csv \
         site_v2/sonnet/data/metrika/phrases_spory-s-avtoservisom.csv; do
  [ -f "$f" ] && sh scripts/gh-upload.sh "$f" || echo "нет файла: $f"
done
echo "Готово."
