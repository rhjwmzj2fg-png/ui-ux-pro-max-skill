/* ==========================================================================
   КИЙ БАР — резервные изображения
   Фотографии подключены прямыми ссылками (Wikimedia Commons). У каждой есть локальная
   копия в assets/images: если внешняя ссылка не ответила, браузер сразу
   переключается на неё.

   Разметка:
     <img src="https://…" srcset="https://… 800w, …"
          data-fallback="assets/images/имя-800.webp"
          data-fallback-srcset="assets/images/имя-800.webp 800w, …">
     <source srcset="https://…" data-fallback-srcset="assets/images/…">  (в <picture>)
     <a href="https://…" data-fallback-href="assets/images/…">         (галерея)

   Скрипт подключён в <head> без defer: обработчик ошибок должен появиться
   раньше, чем начнут загружаться картинки.
   ========================================================================== */
(function () {
  'use strict';

  function swap(img) {
    if (!img || img.getAttribute('data-fallback-used') === 'true') return false;
    var src = img.getAttribute('data-fallback');
    if (!src) return false;
    img.setAttribute('data-fallback-used', 'true');

    var picture = img.parentNode && img.parentNode.nodeName === 'PICTURE' ? img.parentNode : null;
    if (picture) {
      Array.prototype.forEach.call(picture.querySelectorAll('source'), function (source) {
        var fb = source.getAttribute('data-fallback-srcset');
        if (fb) source.setAttribute('srcset', fb);
        else source.parentNode.removeChild(source);
      });
    }
    var set = img.getAttribute('data-fallback-srcset');
    if (set) img.setAttribute('srcset', set);
    else img.removeAttribute('srcset');
    img.setAttribute('src', src);

    // ссылка галереи на большое фото тоже переключается на локальную копию
    var link = img.closest && img.closest('[data-fallback-href]');
    if (link) link.setAttribute('href', link.getAttribute('data-fallback-href'));
    return true;
  }

  // Ошибки загрузки не всплывают, поэтому ловим их на фазе перехвата
  document.addEventListener('error', function (e) {
    var t = e.target;
    if (t && t.nodeName === 'IMG') swap(t);
  }, true);

  window.KIY_MEDIA = { swap: swap };
})();
