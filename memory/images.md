# Тема: изображения и фото

Читать, только если задача загружает или меняет картинки.

1. В Tilda — только по публичной ссылке (`upload_image` → `image_url`), никогда base64.
2. Залить файл: `sh scripts/gh-upload.sh <файл>` → попадает в `media/<имя>`. Ссылка для Tilda: `https://raw.githubusercontent.com/ag107/kvt-website/main/media/<имя>`. Перед отправкой — `curl -s -o /dev/null -w "%{http_code}" <ссылка>` = 200.
3. В блок ставится ссылка `static.tildacdn.com`, которую вернул `upload_image`. Файл не менялся — ссылку можно переиспользовать.
4. Ссылки в `_work/scans/download.sh` — старые версии документов; новые сканы заливать всегда.
5. Большие картинки не открывать (переполняют контекст). Скриншоты для архитектора — снимать и загружать (`GH_PATH=review/<ID>/<имя>.png sh scripts/gh-upload.sh <файл>`), самому не открывать.
7. Обработка портретов — `memory/photo-editing.md`.
6. Указатель фото — `_work/photos_index.csv`.
