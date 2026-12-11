// Hikaye şeridi: ok düğmeleri + fareyle sürükleyerek kaydırma
document.querySelectorAll('[data-story]').forEach(function (box) {
  var track = box.querySelector('.story-track');
  var step = function () { var img = track.querySelector('img'); return img ? img.getBoundingClientRect().width : 300; };
  box.querySelector('.prev').addEventListener('click', function () { track.scrollBy({ left: -step(), behavior: 'smooth' }); });
  box.querySelector('.next').addEventListener('click', function () { track.scrollBy({ left: step(), behavior: 'smooth' }); });
  var down = false, startX = 0, startLeft = 0;
  track.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') return; down = true; startX = e.clientX; startLeft = track.scrollLeft; track.classList.add('drag'); });
  window.addEventListener('pointerup', function () { down = false; track.classList.remove('drag'); });
  window.addEventListener('pointermove', function (e) { if (down) track.scrollLeft = startLeft - (e.clientX - startX); });
  function edges() { box.classList.toggle('at-start', track.scrollLeft < 8); box.classList.toggle('at-end', track.scrollLeft + track.clientWidth > track.scrollWidth - 8); }
  track.addEventListener('scroll', edges, { passive: true }); edges();
});
