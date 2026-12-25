/* Request form: validates in the browser and prepares a message for WhatsApp / Telegram.
   Nothing is sent to a server — the visitor sends the prepared text from their messenger. */
(function () {
  'use strict';

  var WHATSAPP_NUMBER = '79319635016';
  var TELEGRAM_USERNAME = 'I_Da_auto';
  var COUNTRIES = ['Европа', 'Корея', 'Китай', 'Пока не определился'];
  var LIMITS = { country: 40, budget: 80, city: 80, model: 150, use: 80, service: 150, comment: 1000, website: 200 };
  var CTRL = /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f]/;

  function clean(v) { return typeof v === 'string' ? v.trim() : ''; }

  function validate(input) {
    var errors = {}, data = {};
    Object.keys(LIMITS).forEach(function (key) {
      data[key] = clean(input[key]);
      if (data[key].length > LIMITS[key]) errors[key] = 'Не более ' + LIMITS[key] + ' символов.';
      else if (CTRL.test(data[key])) errors[key] = 'Уберите недопустимые символы.';
    });
    if (COUNTRIES.indexOf(data.country) === -1) errors.country = 'Выберите страну или вариант «Помогите выбрать».';
    data.consent = input.consent === true;
    if (!data.consent) errors.consent = 'Подтвердите согласие на обработку персональных данных.';
    return { data: data, errors: errors };
  }

  var form = document.getElementById('car-form');
  if (!form) return;
  var $ = function (s) { return document.querySelector(s); };
  var feedback = $('#form-feedback');
  var message = $('#feedback-message');
  var attempted = false;
  var preparedText = '';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function fieldFor(key) {
    if (key === 'country') return form.querySelector('[name="country"]');
    return document.getElementById(key);
  }

  function payload() {
    var fd = new FormData(form), o = {};
    fd.forEach(function (v, k) { o[k] = typeof v === 'string' ? v : ''; });
    o.consent = $('#consent').checked;
    var c = form.querySelector('[name="country"]:checked');
    o.country = c ? c.value : '';
    return o;
  }

  function showErrors(errors, focus) {
    ['country', 'consent', 'budget', 'city', 'model', 'comment'].forEach(function (key) {
      var err = document.getElementById(key + '-error');
      if (!err) return;
      err.textContent = errors[key] || '';
      err.hidden = !errors[key];
      var controls = key === 'country' ? form.querySelectorAll('[name="country"]') : [fieldFor(key)];
      Array.prototype.forEach.call(controls, function (c) { c && c.setAttribute('aria-invalid', String(!!errors[key])); });
    });
    if (focus) {
      var first = ['country', 'model', 'budget', 'city', 'comment', 'consent'].filter(function (k) { return errors[k]; })[0];
      if (first) {
        var el = fieldFor(first);
        el.focus({ preventScroll: true });
        scrollToEl(el.closest('fieldset, .f, .consent') || el);
      }
    }
  }

  function scrollToEl(el) {
    if (window.__lenis) window.__lenis.scrollTo(el, { offset: -140, duration: 1 });
    else el.scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
  }

  function invalidate() {
    preparedText = '';
    feedback.hidden = true;
    $('#copy-status').hidden = true;
    $('#copy-manual').hidden = true;
    $('#send-whatsapp').removeAttribute('href');
    $('#send-telegram').removeAttribute('href');
  }

  function compose(d) {
    return [
      'Заявка AS-Import&Sales Cars',
      'Направление: ' + d.country,
      'Автомобиль: ' + (d.model || '—'),
      'Бюджет: ' + (d.budget || '—'),
      'Город получения: ' + (d.city || '—'),
      d.use ? 'Тип кузова: ' + d.use : '',
      d.service ? 'Услуга: ' + d.service : '',
      'Пожелания: ' + (d.comment || '—')
    ].filter(Boolean).join('\n');
  }

  function status(text, state) {
    message.textContent = text;
    feedback.dataset.state = state;
    feedback.hidden = false;
  }

  form.addEventListener('input', function () {
    invalidate();
    if (attempted) showErrors(validate(payload()).errors);
  });
  form.addEventListener('change', function () {
    invalidate();
    if (attempted) showErrors(validate(payload()).errors);
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    attempted = true;
    invalidate();
    var checked = validate(payload());
    var hasErrors = Object.keys(checked.errors).length > 0;
    showErrors(checked.errors, true);
    if (hasErrors || checked.data.website) {
      $('#prepared-channels').hidden = true;
      $('#prepared-fallback').hidden = true;
      status('Проверьте заполнение полей и согласие на обработку персональных данных.', 'error');
      return;
    }
    preparedText = compose(checked.data);
    var encoded = encodeURIComponent(preparedText);
    $('#send-whatsapp').href = 'https://wa.me/' + WHATSAPP_NUMBER + '?text=' + encoded;
    $('#send-telegram').href = 'https://t.me/' + encodeURIComponent(TELEGRAM_USERNAME) + '?text=' + encoded;
    $('#prepared-channels').hidden = false;
    $('#prepared-fallback').hidden = false;
    status('Сообщение подготовлено. Выберите мессенджер и нажмите «Отправить» — заявка у нас.', 'prepared');
    feedback.focus({ preventScroll: true });
    scrollToEl(feedback);
  });

  $('#copy-request').addEventListener('click', function () {
    if (!preparedText) return;
    var s = $('#copy-status'), manual = $('#copy-manual');
    function fallback() {
      manual.textContent = preparedText; manual.hidden = false;
      s.textContent = 'Не удалось скопировать автоматически — выделите текст ниже.'; s.hidden = false;
    }
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(preparedText).then(function () {
        s.textContent = 'Текст заявки скопирован.'; s.hidden = false;
      }, fallback);
    } else fallback();
  });

  /* ---- Prefill from car cards and service rows ---- */
  var selNote = $('#selection-note'), selLabel = $('#selection-label');
  var srvNote = $('#service-note'), srvLabel = $('#service-label');
  var modelEl = $('#model');
  var modelFromCard = '';

  function selectCar(model, country, kind) {
    var radio = form.querySelector('[name="country"][value="' + country + '"]');
    if (radio) radio.checked = true;
    if (!modelEl.value || modelEl.value === modelFromCard) { modelEl.value = model; modelFromCard = model; }
    $('#use').value = kind || '';
    selLabel.innerHTML = '';
    var b = document.createElement('b'); b.textContent = model;
    selLabel.append('Вы выбрали: ', b, ' · ' + country);
    selNote.hidden = false;
    invalidate();
    if (attempted) showErrors(validate(payload()).errors);
  }
  function selectService(name) {
    $('#service').value = name;
    srvLabel.innerHTML = '';
    var b = document.createElement('b'); b.textContent = name;
    srvLabel.append('Услуга: ', b);
    srvNote.hidden = false;
    invalidate();
  }
  $('#clear-use').addEventListener('click', function () {
    $('#use').value = '';
    if (modelEl.value === modelFromCard) modelEl.value = '';
    modelFromCard = '';
    selNote.hidden = true;
    modelEl.focus();
    invalidate();
  });
  $('#clear-service').addEventListener('click', function () {
    $('#service').value = ''; srvNote.hidden = true; invalidate();
  });

  /* Прокрутка к форме: на телефоне сразу к карточке, на компьютере к началу раздела */
  function toForm(note) {
    var target = window.innerWidth < 1000 ? document.querySelector('.card') : document.getElementById('request');
    var y = target.getBoundingClientRect().top + window.pageYOffset - (window.innerWidth < 1000 ? 88 : 0);
    if (window.__lenis) window.__lenis.scrollTo(y, { duration: 1.3 });
    else window.scrollTo({ top: y, behavior: reduce ? 'auto' : 'smooth' });
    setTimeout(function () { note.focus({ preventScroll: true }); }, reduce ? 0 : 1200);
  }
  var cityFromMap = '';
  function setCity(name) {
    var c = $('#city'); if (c.value && c.value !== cityFromMap) return;
    c.value = cityFromMap = name; invalidate();
  }
  function setCountry(name) {
    var radio = form.querySelector('[name="country"][value="' + name + '"]');
    if (radio) { radio.checked = true; invalidate(); if (attempted) showErrors(validate(payload()).errors); }
  }

  document.addEventListener('click', function (e) {
    var car = e.target.closest('[data-select-model]');
    var srv = e.target.closest('[data-select-service]');
    if (car) {
      selectCar(car.dataset.selectModel, car.dataset.selectCountry, car.dataset.selectKind);
      var target = document.getElementById('request');
      toForm(selNote);
    } else if (srv) {
      selectService(srv.dataset.selectService);
      toForm(srvNote);
    }
  });

  window.ASForm = { validate: validate, selectCar: selectCar, selectService: selectService, setCity: setCity, setCountry: setCountry };
})();
