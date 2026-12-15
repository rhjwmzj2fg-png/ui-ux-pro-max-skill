# Фото автомобилей — сборка

Все снимки берутся с Wikimedia Commons под свободными лицензиями (CC0, CC BY, CC BY-SA).
Для каждого слота в `selection.json` записаны несколько кандидатов: файл, автор, лицензия,
ссылка на страницу. `pick` — какой кандидат используется, `focus` — точка кадрирования.

```bash
pip install pillow
python3 tools/photos/build.py sheet    # превью кандидатов: tools/photos/.cache/sheets/<slot>.jpg
python3 tools/photos/build.py build    # скачать, кадрировать, обработать, вписать авторов
# поменять кандидата или кадр для одного слота:
python3 tools/photos/build.py build bmw-x5 --pick bmw-x5=2 --focus bmw-x5=0.45,0.6
```

`build` пишет `assets/img/cars/<slot>-<ширина>.{jpg,webp}`, `tools/photos/credits.json`,
подписи «Фото: автор · лицензия» на карточках `index.html` и страницу `credits.html`.
Папку `tools/` на хостинг выкладывать не нужно.
