/* ==========================================================================
   КИЙ БАР — стоимость игры (раздел «Бильярд»)
   --------------------------------------------------------------------------
   Единственное место, где хранятся тарифы. Таблица на сайте строится
   из этих данных: HTML трогать не нужно.

   ⚠ Цены ниже — ориентировочные значения для запуска сайта, а не
   подтверждённые тарифы клуба. Перед публикацией впишите действующие.

   Поля:
     unit           — подпись к цене («₽ / час»)
     note           — строка под таблицей
     columns[]      — колонки таблицы (будни / выходные):
       id           — служебный ключ (латиница), по нему ищется цена в prices
       title        — заголовок колонки
       days         — подпись под заголовком (необязательно)
     games[]        — строки таблицы (виды бильярда):
       id           — служебный ключ (латиница)
       title        — название на сайте
       subtitle     — короткая подпись (необязательно)
       balls        — 'white' (русский бильярд) или 'color' (пул): мини-иконка шаров
       image        — превью: { src, srcset, fallback, position, alt } (необязательно);
                      position — какая часть фото видна в миниатюре (CSS object-position)
       prices       — { <id колонки>: число }. null → «уточняйте»

   Чтобы убрать вид бильярда, удалите его объект из games.
   ========================================================================== */

window.KIY_TARIFFS = {
  unit: '₽ / час',
  note: 'Стоимость указана за час игры. Свободные столы и действующие тарифы уточняйте по телефону.',

  columns: [
    { id: 'weekdays', title: 'Будни', days: 'Пн — Пт' },
    { id: 'weekends', title: 'Выходные', days: 'Сб — Вс' },
  ],

  games: [
    {
      id: 'russian',
      title: 'Русский бильярд',
      subtitle: 'Пирамида · белые шары',
      balls: 'white',
      image: {
        src: 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Russian-style_billiards_in_Chi%C8%99in%C4%83u_%283105311353%29.jpg/500px-Russian-style_billiards_in_Chi%C8%99in%C4%83u_%283105311353%29.jpg',
        srcset: 'https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Russian-style_billiards_in_Chi%C8%99in%C4%83u_%283105311353%29.jpg/500px-Russian-style_billiards_in_Chi%C8%99in%C4%83u_%283105311353%29.jpg 500w, https://upload.wikimedia.org/wikipedia/commons/thumb/3/30/Russian-style_billiards_in_Chi%C8%99in%C4%83u_%283105311353%29.jpg/960px-Russian-style_billiards_in_Chi%C8%99in%C4%83u_%283105311353%29.jpg 960w',
        fallback: 'assets/images/tariff-russian-480.webp',
        position: '100% 50%',
        alt: 'Белые шары на столе для русского бильярда',
      },
      prices: { weekdays: 600, weekends: 800 },
    },
    {
      id: 'pool',
      title: 'Пул',
      subtitle: 'Американский бильярд',
      balls: 'color',
      image: {
        src: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/Pool_Tournament_%289802016%29.jpg/500px-Pool_Tournament_%289802016%29.jpg',
        srcset: 'https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/Pool_Tournament_%289802016%29.jpg/500px-Pool_Tournament_%289802016%29.jpg 500w, https://upload.wikimedia.org/wikipedia/commons/thumb/0/0a/Pool_Tournament_%289802016%29.jpg/960px-Pool_Tournament_%289802016%29.jpg 960w',
        fallback: 'assets/images/tariff-pool-480.webp',
        position: '50% 50%',
        alt: 'Цветные шары для пула, собранные в треугольник',
      },
      prices: { weekdays: 500, weekends: 700 },
    },
  ],
};
