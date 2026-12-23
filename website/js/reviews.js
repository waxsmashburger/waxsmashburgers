// Fills the reviews strip (.proof) with WAX's Google rating and two recent Google reviews from /api/reviews.
// If the API isn't set up or fails, the strip keeps the rating and quotes already in the HTML.
(function () {
  var strip = document.querySelector('.proof[data-reviews]');
  if (!strip || !window.fetch) return;

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  function trim(s, n) {
    return s.length > n ? s.slice(0, n).replace(/\s+\S*$/, '') + '…' : s;
  }

  fetch('/api/reviews/').then(function (r) { return r.ok ? r.json() : null; }).then(function (d) {
    if (!d || !d.rating || !d.reviews || !d.reviews.length) return;

    var summary = el('p');
    var link = el('a');
    link.href = d.url || '#';
    link.target = '_blank';
    link.rel = 'noopener';
    link.appendChild(el('strong', '', d.rating.toFixed(1) + ' on Google'));
    link.appendChild(document.createTextNode(d.count + ' reviews'));
    summary.appendChild(link);

    var quotes = d.reviews.slice(0, 2).map(function (rv) {
      var q = el('blockquote');
      q.appendChild(document.createTextNode('“' + trim(rv.text, 160) + '”'));
      var cite = el('cite');
      var who = el(rv.authorUrl ? 'a' : 'span', '', rv.author);
      if (rv.authorUrl) { who.href = rv.authorUrl; who.target = '_blank'; who.rel = 'noopener nofollow'; }
      cite.appendChild(who);
      cite.appendChild(document.createTextNode(' on Google' + (rv.when ? ', ' + rv.when : '')));
      q.appendChild(cite);
      return q;
    });

    strip.replaceChildren.apply(strip, [summary].concat(quotes));
    strip.classList.add('is-google');
  }).catch(function () {});
})();
