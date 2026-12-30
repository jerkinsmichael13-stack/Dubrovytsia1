/* Позначає в змісті розділ, який зараз читають; на телефоні зміст спершу згорнутий. */
(function () {
    var d = document.querySelector('.i-zm details'), a = [].slice.call(document.querySelectorAll('.i-zm a')), s = [].slice.call(document.querySelectorAll('.i-s'));
    if (!d) return;
    if (window.matchMedia('(max-width:820px)').matches) {
        d.open = false;
        d.addEventListener('click', function (e) { if (e.target.closest('a')) d.open = false; });
    }
    var zh = -1;
    function upd() {
        var n = 0;
        s.forEach(function (x, i) { if (x.getBoundingClientRect().top < window.innerHeight * .4) n = i; });
        if (n === zh) return;
        zh = n;
        a.forEach(function (x, i) { if (i === n) x.setAttribute('aria-current', 'true'); else x.removeAttribute('aria-current'); });
    }
    window.addEventListener('scroll', upd, { passive: true });
    upd();
})();
