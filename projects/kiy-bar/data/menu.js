/* ==========================================================================
   КИЙ БАР — данные меню
   --------------------------------------------------------------------------
   Это единственный файл, который нужно править, чтобы обновить меню.
   HTML трогать не нужно — раздел «Меню» строится из этих данных.

   ⚠ ВАЖНО. Позиции и цены ниже — ДЕМОНСТРАЦИОННЫЕ.
   Названия категорий взяты с фотографии меню заведения, а конкретные
   позиции и цены распознать надёжно не удалось. Поэтому каждая позиция
   помечена `demo: true`, а на сайте над меню показывается предупреждение.

   Как заменить позицию на настоящую:
     1. Впишите реальные name / price (и, если есть, note и description).
     2. Удалите строку `demo: true`.
   Когда в файле не останется ни одной позиции с `demo: true`,
   предупреждение на сайте исчезнет автоматически.

   Поля позиции:
     name         — название (обязательно)
     price        — цена в рублях, число. null → «Цена уточняется»
     unit         — к чему относится цена: «за час», «0,5 л», «30 см»… (необязательно)
     description  — короткое описание (необязательно)
     image        — путь к фото, например "assets/images/menu/pizza.webp" (необязательно,
                    добавляйте только настоящие фотографии блюд)
     demo         — true, пока позиция не заменена реальной

   Поля категории:
     id, title    — служебный id (латиница) и название на сайте
     icon         — один из: cue, pizza, burger, snack, beer, bottle, cup, glass, hookah
     note         — подпись под названием категории (необязательно)
     ageLimit     — true для алкоголя и кальяна (покажет отметку 18+)
   ========================================================================== */

window.KIY_MENU = {
  currency: '₽',
  categories: [
    {
      id: 'billiard',
      title: 'Бильярд',
      icon: 'cue',
      note: 'Стоимость игрового времени. Количество столов и действующие тарифы уточняйте по телефону.',
      items: [
        { name: 'Русский бильярд', unit: 'за час', price: 600, description: 'Игровое время за столом для русской пирамиды.', demo: true },
        { name: 'Пул', unit: 'за час', price: 500, description: 'Игровое время за столом для американского пула.', demo: true },
        { name: 'Ночной тариф', unit: 'за час', price: 400, description: 'Пример тарифа на ночное время — замените или удалите.', demo: true },
      ],
    },
    {
      id: 'pizza',
      title: 'Пицца',
      icon: 'pizza',
      items: [
        { name: 'Маргарита', unit: '30 см', price: 590, description: 'Томатный соус, моцарелла, базилик.', demo: true },
        { name: 'Пепперони', unit: '30 см', price: 690, description: 'Томатный соус, моцарелла, пепперони.', demo: true },
        { name: 'Четыре сыра', unit: '30 см', price: 720, description: 'Сливочный соус и смесь сыров.', demo: true },
        { name: 'Мясная', unit: '30 см', price: 760, description: 'Ассорти из мясных начинок.', demo: true },
      ],
    },
    {
      id: 'fastfood',
      title: 'Фаст-фуд',
      icon: 'burger',
      items: [
        { name: 'Бургер классический', price: 450, description: 'Говяжья котлета, сыр, овощи, соус.', demo: true },
        { name: 'Картофель фри', unit: '150 г', price: 220, demo: true },
        { name: 'Наггетсы', unit: '6 шт.', price: 290, description: 'С соусом на выбор.', demo: true },
        { name: 'Хот-дог', price: 260, demo: true },
      ],
    },
    {
      id: 'snacks',
      title: 'Снеки',
      icon: 'snack',
      items: [
        { name: 'Гренки чесночные', price: 250, demo: true },
        { name: 'Начос с соусом', price: 320, demo: true },
        { name: 'Орешки', unit: '100 г', price: 200, demo: true },
        { name: 'Чипсы', price: 180, demo: true },
      ],
    },
    {
      id: 'beer',
      title: 'Пиво',
      icon: 'beer',
      ageLimit: true,
      items: [
        { name: 'Светлое разливное', unit: '0,5 л', price: 290, demo: true },
        { name: 'Тёмное разливное', unit: '0,5 л', price: 310, demo: true },
        { name: 'Пшеничное', unit: '0,5 л', price: 320, demo: true },
        { name: 'Безалкогольное', unit: '0,5 л', price: 250, demo: true },
      ],
    },
    {
      id: 'soft',
      title: 'Безалкогольные напитки',
      icon: 'bottle',
      items: [
        { name: 'Кола', unit: '0,5 л', price: 180, demo: true },
        { name: 'Сок в ассортименте', unit: '0,2 л', price: 150, demo: true },
        { name: 'Вода негазированная', unit: '0,5 л', price: 120, demo: true },
        { name: 'Энергетик', unit: '0,45 л', price: 220, demo: true },
      ],
    },
    {
      id: 'hot',
      title: 'Горячие напитки',
      icon: 'cup',
      items: [
        { name: 'Американо', unit: '250 мл', price: 180, demo: true },
        { name: 'Капучино', unit: '300 мл', price: 220, demo: true },
        { name: 'Чай в чайнике', unit: '600 мл', price: 250, description: 'Чёрный или зелёный.', demo: true },
      ],
    },
    {
      id: 'cold',
      title: 'Холодные напитки',
      icon: 'glass',
      items: [
        { name: 'Лимонад домашний', unit: '0,4 л', price: 260, demo: true },
        { name: 'Морс', unit: '0,4 л', price: 200, demo: true },
        { name: 'Холодный чай', unit: '0,4 л', price: 220, demo: true },
      ],
    },
    {
      id: 'hookah',
      title: 'Кальян',
      icon: 'hookah',
      ageLimit: true,
      note: 'Только для гостей старше 18 лет.',
      items: [
        { name: 'Кальян классический', price: 1200, description: 'Табак на выбор из наличия.', demo: true },
        { name: 'Замена чаши', price: 600, demo: true },
      ],
    },
  ],
};
