(function () {
    var HEIGHT_MIN = 40;
    var HEIGHT_MAX = 90;
    var WEIGHT_MIN = 50;
    var WEIGHT_MAX = 450;
    var message = 'Enter a height from 40 to 90 inches and a weight from 50 to 450 pounds. The report needs both.';

    function inRange(value, min, max) {
        return Number.isFinite(value) && value >= min && value <= max;
    }

    document.querySelectorAll('form.setup-report-form').forEach(function (form) {
        var error = form.querySelector('.setup-report-error');
        form.addEventListener('submit', function (event) {
            var height = parseFloat(form.elements.h.value);
            var weight = parseFloat(form.elements.w.value);
            var heightOk = inRange(height, HEIGHT_MIN, HEIGHT_MAX);
            var weightOk = inRange(weight, WEIGHT_MIN, WEIGHT_MAX);
            form.elements.h.setAttribute('aria-invalid', heightOk ? 'false' : 'true');
            form.elements.w.setAttribute('aria-invalid', weightOk ? 'false' : 'true');
            if (heightOk && weightOk) {
                if (error) error.hidden = true;
                return;
            }
            event.preventDefault();
            if (!error) return;
            error.hidden = false;
            error.textContent = message;
        });
    });
})();
