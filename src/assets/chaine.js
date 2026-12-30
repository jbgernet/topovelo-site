// Chaîne de vélo de la méthode : maillons en huit, tous de même taille, reliés par leurs rivets.
// Comme sur une vraie chaîne, un maillon externe (devant) alterne avec un maillon interne (derrière).
// Un maillon externe orange par verbe, dessiné d'après la position réelle des textes.
(function () {
  var UBAC = '#1B4A4A', LICHEN = '#9FB8B0', TRACE = '#EC7433', PAPIER = '#F4F1EB';
  function f(v) { return v.toFixed(1); }

  // Plaque en huit entre deux axes a et b, de rayon R à ses extrémités
  function plaque(a, b, R, couleur, bord) {
    var dx = b[0] - a[0], dy = b[1] - a[1], L = Math.hypot(dx, dy), angle = Math.atan2(dy, dx) * 180 / Math.PI;
    var x = .36 * R, y = .933 * R, c = .27 * L, d = y - c * .386, arc = 'A' + f(R) + ' ' + f(R) + ' 0 1 1 ';
    return '<path transform="translate(' + f(a[0]) + ' ' + f(a[1]) + ') rotate(' + f(angle) + ')" d="M' + f(x) + ' ' + f(-y) +
      'C' + f(x + c) + ' ' + f(-d) + ' ' + f(L - x - c) + ' ' + f(-d) + ' ' + f(L - x) + ' ' + f(-y) + arc + f(L - x) + ' ' + f(y) +
      'C' + f(L - x - c) + ' ' + f(d) + ' ' + f(x + c) + ' ' + f(d) + ' ' + f(x) + ' ' + f(y) + arc + f(x) + ' ' + f(-y) +
      'Z" fill="' + couleur + '" stroke="' + PAPIER + '" stroke-width="' + bord + '" paint-order="stroke"/>';
  }

  // axes : positions successives des rivets ; orange : indices des maillons mis en avant
  function chaine(axes, R, orange) {
    var fond = '', avant = '', rivets = '', bord = f(Math.max(2, R * .28)), n = axes.length - 1;
    function actif(i) { return orange.indexOf(i) >= 0; }
    for (var i = 0; i < n; i++) {
      if (i % 2) fond += plaque(axes[i], axes[i + 1], R, UBAC, bord);
      else avant += plaque(axes[i], axes[i + 1], R, actif(i) ? TRACE : UBAC, bord);
    }
    axes.forEach(function (p, j) {
      rivets += '<circle cx="' + f(p[0]) + '" cy="' + f(p[1]) + '" r="' + f(R * .3) + '" fill="' + (actif(j) || actif(j - 1) ? UBAC : LICHEN) + '"/>';
    });
    return fond + avant + rivets;
  }

  function dessine(zone) {
    var axes = [], orange = [], R, i, j;
    if (matchMedia('(min-width:900px)').matches) {
      // Ordinateur : 4 maillons par colonne, le premier est orange
      var pas = zone.clientWidth / 16;
      R = pas * .27;
      for (i = 0; i < 16; i++) axes.push([R + i * pas, 24]);
      orange = [0, 4, 8, 12];
    } else {
      // Mobile : un maillon orange en face de chaque verbe, nombre pair de maillons entre deux verbes, le pas s'ajuste à la hauteur des textes
      var p = 33, y = [].map.call(zone.querySelectorAll('.verbes li'), function (li) { return li.offsetTop + 4; });
      R = 9.5;
      y.forEach(function (haut, k) {
        var dernier = k === y.length - 1, D = dernier ? 3 * p : y[k + 1] - haut;
        var nb = dernier ? 4 : Math.max(2, 2 * Math.round(D / p / 2));
        orange.push(axes.length);
        for (j = 0; j < nb; j++) axes.push([14, haut + (dernier ? j * p : D * j / nb)]);
      });
    }
    zone.querySelector('svg.chaine').innerHTML = chaine(axes, R, orange);
  }

  var zones = document.querySelectorAll('.methode-chaine');
  function tout() { zones.forEach(dessine); }
  tout();
  if (document.fonts) document.fonts.ready.then(tout);
  if (window.ResizeObserver) { var ro = new ResizeObserver(tout); zones.forEach(function (z) { ro.observe(z); }); }
  else addEventListener('resize', tout);
})();
