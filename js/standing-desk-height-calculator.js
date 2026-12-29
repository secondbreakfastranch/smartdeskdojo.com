(function (root, factory) {
    var api = factory();
    if (typeof module === 'object' && module.exports) {
        module.exports = api;
    }
    root.StandingDeskHeightCalc = api;
})(typeof self !== 'undefined' ? self : this, function () {
    var IN_PER_CM = 1 / 2.54;
    var CM_PER_IN = 2.54;

    // Starting ratios from stature. Seat uses popliteal height near 0.25 of stature.
    // Work-surface heights follow elbow height so forearms can sit near parallel to the floor.
    // Monitor top-edge uses estimated eye height (OSHA: top of screen at or slightly below eye level).
    var RATIOS = {
        seat: 0.25,
        sitDesk: 0.40,
        standDesk: 0.62,
        sitEye: 0.68,
        standEye: 0.93
    };

    function round1(n) {
        return Math.round(n * 10) / 10;
    }

    function toInches(value, unit) {
        return unit === 'cm' ? value * IN_PER_CM : value;
    }

    function fromInches(inches, unit) {
        return unit === 'cm' ? inches * CM_PER_IN : inches;
    }

    function heightToInches(input) {
        if (input.unit === 'cm') {
            var cm = Number(input.cm);
            return isFinite(cm) ? cm * IN_PER_CM : NaN;
        }
        var feet = Number(input.feet);
        var inches = input.inches === '' || input.inches == null ? 0 : Number(input.inches);
        if (!isFinite(feet) || !isFinite(inches)) return NaN;
        return feet * 12 + inches;
    }

    function isWholeNumber(raw) {
        if (raw === '' || raw == null) return false;
        var text = String(raw).trim();
        if (!/^-?\d+$/.test(text)) return false;
        var n = Number(text);
        return isFinite(n) && n === Math.trunc(n);
    }

    function validate(input) {
        var errors = [];
        if (input.unit !== 'cm') {
            if (!isWholeNumber(input.feet)) {
                errors.push('Enter feet as a whole number.');
            }
            if (input.inches !== '' && input.inches != null) {
                var inches = Number(input.inches);
                if (!isFinite(inches) || inches < 0 || inches >= 12) {
                    errors.push('Inches must be at least 0 and less than 12.');
                }
            }
        }
        var heightIn = heightToInches(input);
        if (!isFinite(heightIn) || heightIn < 48 || heightIn > 84) {
            errors.push('Enter a height between 4 ft 0 in and 7 ft 0 in (122–213 cm).');
        }
        var shoe = input.shoe === '' || input.shoe == null ? 0 : Number(input.shoe);
        var shoeIn = isFinite(shoe) ? toInches(shoe, input.unit === 'cm' ? 'cm' : 'in') : NaN;
        var shoeMax = input.unit === 'cm' ? 8 : 3;
        if (!isFinite(shoe) || shoe < 0 || shoe > shoeMax) {
            errors.push(input.unit === 'cm'
                ? 'Shoe height is optional. If you enter it, use 0–8 cm.'
                : 'Shoe height is optional. If you enter it, use 0–3 inches.');
        }
        return { ok: errors.length === 0, errors: errors, heightIn: heightIn, shoeIn: isFinite(shoeIn) ? shoeIn : 0 };
    }

    function measure(inches) {
        return {
            in: round1(inches),
            cm: round1(inches * CM_PER_IN)
        };
    }

    function calculate(input) {
        var check = validate(input);
        if (!check.ok) {
            return { ok: false, errors: check.errors };
        }
        var h = check.heightIn;
        var s = check.shoeIn;
        return {
            ok: true,
            heightIn: round1(h),
            shoeIn: round1(s),
            seat: measure(RATIOS.seat * h),
            sitDesk: measure(RATIOS.sitDesk * h),
            standDesk: measure(RATIOS.standDesk * h + s),
            sitMonitor: measure(RATIOS.sitEye * h),
            standMonitor: measure(RATIOS.standEye * h + s)
        };
    }

    function formatPair(pair) {
        return pair.in.toFixed(1) + ' in / ' + pair.cm.toFixed(1) + ' cm';
    }

    return {
        RATIOS: RATIOS,
        calculate: calculate,
        validate: validate,
        formatPair: formatPair,
        heightToInches: heightToInches,
        fromInches: fromInches
    };
});

if (typeof document !== 'undefined') {
    (function () {
        var form = document.getElementById('heightCalcForm');
        if (!form) return;

        var unitInputs = form.querySelectorAll('input[name="unit"]');
        var imperialFields = document.getElementById('imperialFields');
        var metricFields = document.getElementById('metricFields');
        var shoeInput = document.getElementById('shoeHeight');
        var shoeHint = document.getElementById('shoeHint');
        var errorBox = document.getElementById('heightCalcError');
        var results = document.getElementById('heightCalcResults');
        var live = document.getElementById('heightCalcLive');

        function currentUnit() {
            var checked = form.querySelector('input[name="unit"]:checked');
            return checked ? checked.value : 'imperial';
        }

        var previousUnit = currentUnit();

        function round1(n) {
            return Math.round(n * 10) / 10;
        }

        function convertInputs(fromUnit, toUnit) {
            if (fromUnit === toUnit) return;
            var heightIn = NaN;
            if (fromUnit === 'imperial') {
                var feetRaw = document.getElementById('heightFeet').value;
                var inchesRaw = document.getElementById('heightInches').value;
                if (feetRaw !== '' || inchesRaw !== '') {
                    var feet = feetRaw === '' ? 0 : Number(feetRaw);
                    var inches = inchesRaw === '' ? 0 : Number(inchesRaw);
                    if (isFinite(feet) && isFinite(inches)) heightIn = feet * 12 + inches;
                }
            } else {
                var cmRaw = document.getElementById('heightCm').value;
                if (cmRaw !== '') {
                    var cm = Number(cmRaw);
                    if (isFinite(cm)) heightIn = cm / 2.54;
                }
            }
            if (isFinite(heightIn)) {
                if (toUnit === 'cm') {
                    document.getElementById('heightCm').value = round1(heightIn * 2.54).toFixed(1);
                } else {
                    var totalIn = round1(heightIn);
                    var ft = Math.floor(totalIn / 12);
                    var inch = round1(totalIn - ft * 12);
                    if (inch >= 12) {
                        ft += 1;
                        inch = round1(inch - 12);
                    }
                    document.getElementById('heightFeet').value = String(ft);
                    document.getElementById('heightInches').value = inch.toFixed(1);
                }
            }
            if (shoeInput.value !== '') {
                var shoe = Number(shoeInput.value);
                if (isFinite(shoe)) {
                    var converted = fromUnit === 'cm' ? shoe / 2.54 : shoe * 2.54;
                    shoeInput.value = round1(converted).toFixed(1);
                }
            }
        }

        function setUnit(unit) {
            var metric = unit === 'cm';
            imperialFields.hidden = metric;
            metricFields.hidden = !metric;
            document.getElementById('heightFeet').required = !metric;
            document.getElementById('heightInches').required = !metric;
            document.getElementById('heightCm').required = metric;
            shoeInput.max = metric ? '8' : '3';
            shoeInput.step = metric ? '0.1' : '0.1';
            shoeHint.textContent = metric
                ? 'Optional. Height added by your shoe heel, in centimetres. Leave blank for 0.'
                : 'Optional. Height added by your shoe heel, in inches. Leave blank for 0.';
            document.getElementById('shoeLabel').textContent = metric ? 'Shoe height (cm)' : 'Shoe height (inches)';
        }

        function readInput() {
            var unit = currentUnit();
            return {
                unit: unit === 'cm' ? 'cm' : 'in',
                feet: document.getElementById('heightFeet').value,
                inches: document.getElementById('heightInches').value,
                cm: document.getElementById('heightCm').value,
                shoe: shoeInput.value
            };
        }

        function showError(messages) {
            errorBox.hidden = false;
            errorBox.textContent = messages.join(' ');
            results.hidden = true;
            live.textContent = messages.join(' ');
        }

        function clearError() {
            errorBox.hidden = true;
            errorBox.textContent = '';
        }

        function render(result) {
            document.getElementById('seatValue').textContent = StandingDeskHeightCalc.formatPair(result.seat);
            document.getElementById('sitDeskValue').textContent = StandingDeskHeightCalc.formatPair(result.sitDesk);
            document.getElementById('standDeskValue').textContent = StandingDeskHeightCalc.formatPair(result.standDesk);
            document.getElementById('sitMonitorValue').textContent = StandingDeskHeightCalc.formatPair(result.sitMonitor);
            document.getElementById('standMonitorValue').textContent = StandingDeskHeightCalc.formatPair(result.standMonitor);
            results.hidden = false;
            live.textContent = 'Chair seat ' + StandingDeskHeightCalc.formatPair(result.seat)
                + '. Sitting desk ' + StandingDeskHeightCalc.formatPair(result.sitDesk)
                + '. Standing desk ' + StandingDeskHeightCalc.formatPair(result.standDesk)
                + '. Sitting monitor top edge ' + StandingDeskHeightCalc.formatPair(result.sitMonitor)
                + '. Standing monitor top edge ' + StandingDeskHeightCalc.formatPair(result.standMonitor) + '.';
        }

        function run() {
            var result = StandingDeskHeightCalc.calculate(readInput());
            if (!result.ok) {
                showError(result.errors);
                return;
            }
            clearError();
            render(result);
        }

        unitInputs.forEach(function (input) {
            input.addEventListener('change', function () {
                var nextUnit = currentUnit();
                convertInputs(previousUnit, nextUnit);
                previousUnit = nextUnit;
                setUnit(nextUnit);
                if (!results.hidden || errorBox.hidden === false) run();
            });
        });

        form.addEventListener('submit', function (event) {
            event.preventDefault();
            run();
        });

        form.addEventListener('input', function () {
            if (!results.hidden || errorBox.hidden === false) run();
        });

        setUnit(currentUnit());
    })();
}
