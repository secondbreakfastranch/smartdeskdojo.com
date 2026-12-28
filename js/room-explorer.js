(function () {
    var explorer = document.querySelector('.room-explorer');
    if (!explorer) return;

    var pills = explorer.querySelectorAll('.room-pill[data-hotspot]');
    if (!pills.length) return;

    function setActive(id, on) {
        var hotspot = id ? document.getElementById(id) : null;
        if (!hotspot) return;
        hotspot.classList.toggle('is-active', on);
    }

    pills.forEach(function (pill) {
        var id = pill.getAttribute('data-hotspot');
        pill.addEventListener('mouseenter', function () { setActive(id, true); });
        pill.addEventListener('mouseleave', function () { setActive(id, false); });
        pill.addEventListener('focus', function () { setActive(id, true); });
        pill.addEventListener('blur', function () { setActive(id, false); });
    });
})();
