// Alra Intelligence: the contact form. The page is complete without this file;
// with it, the form sends the message and says on screen exactly what happened.
(function () {
  'use strict';
  var EMAIL = 'ahmad@alraintelligence.com';
  var ENDPOINT = 'https://alra-api.vercel.app/api/request';
  var form = document.getElementById('contact-form');
  if (!form) return;
  var off = document.getElementById('form-off');
  if (off) off.hidden = true;
  form.hidden = false;
  var errEl = document.getElementById('form-error');
  var sendBtn = document.getElementById('send');
  var result = document.getElementById('form-result');
  var resultTitle = document.getElementById('result-title');
  var resultText = document.getElementById('result-text');
  var briefWrap = document.getElementById('brief-wrap');
  var briefEl = document.getElementById('brief');
  var mailBtn = document.getElementById('brief-mail');
  var copyBtn = document.getElementById('brief-copy');

  function val(name) { return (form.elements[name].value || '').trim(); }

  function brief() {
    return [
      'Message via alraintelligence.com', '',
      'Name:  ' + val('name'),
      'Email: ' + val('email'),
      'Firm:  ' + val('company'), '',
      val('goal')
    ].join('\n');
  }

  function show(title, text, withBrief) {
    resultTitle.textContent = title;
    resultText.textContent = text;
    briefWrap.hidden = !withBrief;
    form.hidden = true;
    result.hidden = false;
    result.focus();
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(val('email'));
    if (!val('name') || !emailOk || !val('company') || !val('goal')) {
      errEl.hidden = false;
      errEl.focus();
      return;
    }
    errEl.hidden = true;
    sendBtn.disabled = true;
    sendBtn.textContent = 'Sending';
    var subject = 'Website message: ' + val('company');
    var tz = '';
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ''; } catch (err) { tz = ''; }

    var ctl = ('AbortController' in window) ? new AbortController() : null;
    var timer = ctl ? window.setTimeout(function () { ctl.abort(); }, 12000) : null;
    fetch(ENDPOINT, {
      signal: ctl ? ctl.signal : undefined,
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
      body: JSON.stringify({
        website: form.elements.website.value || '',
        name: val('name'), email: val('email'), company: val('company'),
        goal: val('goal'), timezone: tz, kind: 'message', subject: subject
      })
    }).then(function (r) {
      if (timer) window.clearTimeout(timer);
      if (!r.ok) throw new Error('not sent');
    }).then(function () {
      show('Sent.',
        'Your message is in Alra’s inbox, and a confirmation is on its way to ' + val('email') +
        '. Alra replies by email, usually within one business day.', false);
    }).catch(function () {
      if (timer) window.clearTimeout(timer);
      var text = brief();
      briefEl.value = text;
      mailBtn.setAttribute('href', 'mailto:' + EMAIL + '?subject=' + encodeURIComponent(subject) +
        '&body=' + encodeURIComponent(text));
      show('Not sent yet.',
        'The form could not reach Alra from your network, so nothing has been sent. Your message is below: ' +
        'send it from your own email to ' + EMAIL + '.', true);
    });
  });

  copyBtn.addEventListener('click', function () {
    briefEl.focus();
    briefEl.select();
    var done = function () { copyBtn.textContent = 'Copied'; };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(briefEl.value).then(done, function () {});
    } else {
      try { document.execCommand('copy'); done(); } catch (err) { /* selection is enough */ }
    }
  });
})();
