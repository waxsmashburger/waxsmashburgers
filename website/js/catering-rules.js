/* WAX catering rules: the one place for the price, the minimum and the booth hours.
   The quote form (js/forms.js) and the email function (api/contact.js) both read this file.
   The page copy repeats these numbers in plain HTML; update it to match if they change. */
(function (g) {
  var R = {
    pricePerPerson: 20,
    minGuests: 100,       // any part of the event inside booth hours
    minGuestsOther: 50,   // all other times
    travelFeeFrom: 100,   // dollars, events more than travelMiles from West LA
    travelMiles: 10,
    // Booth hours by weekday (0 = Sunday), in minutes after midnight. 1440 is midnight at the end of the day.
    booth: { 2: [1020, 1380], 3: [1020, 1380], 4: [1020, 1440], 5: [1020, 1440], 6: [1020, 1440] }
  };

  function mins(t) {
    var m = /^(\d{1,2}):(\d{2})/.exec(t || '');
    return m && +m[1] < 24 && +m[2] < 60 ? +m[1] * 60 + +m[2] : null;
  }

  // The event as minutes from 1970-01-01 (calendar time, no time zone). An end at or before the start
  // means the event runs past midnight. With no end yet, the start time alone is checked.
  R.span = function (date, start, end) {
    var p = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date || ''), s = mins(start), e = mins(end);
    if (!p || s === null) return null;
    var dayStart = Date.UTC(+p[1], +p[2] - 1, +p[3]) / 6e4;
    var overnight = e !== null && e <= s;
    if (e === null) e = s + 1; else if (overnight) e += 1440;
    return { day: dayStart, weekday: new Date(dayStart * 6e4).getUTCDay(), start: dayStart + s, end: dayStart + e, overnight: overnight };
  };

  // True when any part of the event falls inside booth hours, on the event day or the day before or after.
  R.duringBooth = function (date, start, end) {
    var w = R.span(date, start, end);
    if (!w) return false;
    for (var k = -1; k <= 1; k++) {
      var b = R.booth[(w.weekday + k + 7) % 7], d = w.day + k * 1440;
      if (b && w.start < d + b[1] && w.end > d + b[0]) return true;
    }
    return false;
  };

  // The guest minimum that applies to this event: 100 during booth hours, 50 otherwise.
  R.minFor = function (date, start, end) {
    return R.duringBooth(date, start, end) ? R.minGuests : R.minGuestsOther;
  };

  R.underMinimum = function (guests, date, start, end) {
    var n = +guests;
    return n > 0 && !!R.span(date, start, end) && n < R.minFor(date, start, end);
  };

  // "19:00" -> "7:00 PM"
  R.time = function (t) {
    var m = mins(t);
    if (m === null) return t || '';
    var h = Math.floor(m / 60), mm = m % 60;
    return (h % 12 || 12) + ':' + (mm < 10 ? '0' : '') + mm + ' ' + (h < 12 ? 'AM' : 'PM');
  };

  g.WAX_CATERING = R;
})(typeof window !== 'undefined' ? window : globalThis);
