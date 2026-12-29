(function (root, factory) {
    var api = factory();
    if (typeof module === 'object' && module.exports) {
        module.exports = api;
    }
    root.MonitorDistanceCalc = api;
})(typeof self !== 'undefined' ? self : this, function () {
    var CM_PER_IN = 2.54;
    var ASPECTS = {
        '16:9': [16, 9],
        '21:9': [21, 9],
        '32:9': [32, 9]
    };
    var RESOLUTIONS = {
        '1080p': { '16:9': [1920, 1080], '21:9': [2560, 1080], '32:9': [3840, 1080] },
        '1440p': { '16:9': [2560, 1440], '21:9': [3440, 1440], '32:9': [5120, 1440] },
        '4K': { '16:9': [3840, 2160], '21:9': [5120, 2160], '32:9': [7680, 2160] }
    };

    function round1(n) {
        return Math.round(n * 10) / 10;
    }

    function screenSize(diagonal, aspectKey) {
        var aspect = ASPECTS[aspectKey];
        var hyp = Math.sqrt(aspect[0] * aspect[0] + aspect[1] * aspect[1]);
        return {
            width: diagonal * aspect[0] / hyp,
            height: diagonal * aspect[1] / hyp
        };
    }

    function pixelsPerDegree(pixelCount, sizeInches, distanceInches) {
        var angleDeg = 2 * Math.atan((sizeInches / 2) / distanceInches) * 180 / Math.PI;
        return pixelCount / angleDeg;
    }

    function sharpnessLabel(ppd) {
        if (ppd >= 60) {
            return {
                key: 'sharp',
                text: 'Text should look sharp at this distance. Horizontal pixels per degree are at or above 60, a common “retina-like” threshold for desk viewing.'
            };
        }
        if (ppd >= 40) {
            return {
                key: 'acceptable',
                text: 'Text should look acceptable. Horizontal pixels per degree sit between 40 and 60. Small type may look slightly soft; raise scaling if needed.'
            };
        }
        return {
            key: 'soft',
            text: 'Pixels may be visible. Horizontal pixels per degree are under 40. Use a higher resolution, sit toward the far end of the range, or increase text size.'
        };
    }

    function validate(input) {
        var errors = [];
        var diagonal = Number(input.diagonal);
        if (!isFinite(diagonal) || diagonal < 13 || diagonal > 65) {
            errors.push('Enter a screen size between 13 and 65 inches, measured on the diagonal.');
        }
        if (!RESOLUTIONS[input.resolution]) {
            errors.push('Choose 1080p, 1440p, or 4K.');
        }
        if (!ASPECTS[input.aspect]) {
            errors.push('Choose a 16:9, 21:9, or 32:9 aspect ratio.');
        }
        return { ok: errors.length === 0, errors: errors, diagonal: diagonal };
    }

    function calculate(input) {
        var check = validate(input);
        if (!check.ok) return { ok: false, errors: check.errors };

        var size = screenSize(check.diagonal, input.aspect);
        var pixels = RESOLUTIONS[input.resolution][input.aspect];
        var width = size.width;

        // OSHA preferred viewing distance is 20–40 inches. Larger and wider panels
        // sit toward the far end of that band so the full width stays in view.
        var minDist = Math.max(20, Math.min(36, width * 0.95));
        var maxCap = width > 30 ? 48 : 40;
        var maxDist = Math.max(minDist + 4, Math.min(maxCap, width * 1.35));
        var mid = (minDist + maxDist) / 2;
        var ppd = pixelsPerDegree(pixels[0], width, mid);
        var sharp = sharpnessLabel(ppd);

        var armNote;
        if (maxDist >= 28) {
            armNote = 'A 24-inch desk with a stock stand often cannot place the screen this far from your eyes. Clamp a monitor arm at the rear edge and set its reach so the panel stays inside '
                + round1(minDist) + '–' + round1(maxDist) + ' inches ('
                + round1(minDist * CM_PER_IN) + '–' + round1(maxDist * CM_PER_IN) + ' cm).';
        } else {
            armNote = 'If the desk is deep enough, a stock stand can work. If you use an arm, set its reach so the screen stays inside '
                + round1(minDist) + '–' + round1(maxDist) + ' inches ('
                + round1(minDist * CM_PER_IN) + '–' + round1(maxDist * CM_PER_IN) + ' cm) from your eyes.';
        }

        return {
            ok: true,
            widthIn: round1(width),
            heightIn: round1(size.height),
            widthCm: round1(width * CM_PER_IN),
            heightCm: round1(size.height * CM_PER_IN),
            pixels: pixels,
            minIn: round1(minDist),
            maxIn: round1(maxDist),
            minCm: round1(minDist * CM_PER_IN),
            maxCm: round1(maxDist * CM_PER_IN),
            midIn: round1(mid),
            ppd: round1(ppd),
            sharpness: sharp,
            armNote: armNote
        };
    }

    return {
        ASPECTS: ASPECTS,
        RESOLUTIONS: RESOLUTIONS,
        calculate: calculate,
        validate: validate,
        screenSize: screenSize,
        pixelsPerDegree: pixelsPerDegree
    };
});

if (typeof document !== 'undefined') {
    (function () {
        var form = document.getElementById('distanceCalcForm');
        if (!form) return;

        var errorBox = document.getElementById('distanceCalcError');
        var results = document.getElementById('distanceCalcResults');
        var live = document.getElementById('distanceCalcLive');

        function readInput() {
            return {
                diagonal: document.getElementById('screenSize').value,
                resolution: document.getElementById('resolution').value,
                aspect: document.getElementById('aspect').value
            };
        }

        function showError(messages) {
            errorBox.hidden = false;
            errorBox.textContent = messages.join(' ');
            results.hidden = true;
            live.textContent = messages.join(' ');
        }

        function run() {
            var result = MonitorDistanceCalc.calculate(readInput());
            if (!result.ok) {
                showError(result.errors);
                return;
            }
            errorBox.hidden = true;
            errorBox.textContent = '';
            document.getElementById('distanceValue').textContent =
                result.minIn.toFixed(1) + '–' + result.maxIn.toFixed(1) + ' in / '
                + result.minCm.toFixed(1) + '–' + result.maxCm.toFixed(1) + ' cm';
            document.getElementById('screenGeomValue').textContent =
                result.widthIn.toFixed(1) + ' × ' + result.heightIn.toFixed(1) + ' in ('
                + result.pixels[0] + ' × ' + result.pixels[1] + ')';
            document.getElementById('ppdValue').textContent = result.ppd.toFixed(1) + ' PPD at '
                + result.midIn.toFixed(1) + ' in';
            document.getElementById('sharpnessValue').textContent = result.sharpness.text;
            document.getElementById('armNoteValue').textContent = result.armNote;
            results.hidden = false;
            live.textContent = 'Recommended viewing distance ' + result.minIn.toFixed(1) + ' to '
                + result.maxIn.toFixed(1) + ' inches. ' + result.sharpness.text + ' ' + result.armNote;
        }

        form.addEventListener('submit', function (event) {
            event.preventDefault();
            run();
        });
        form.addEventListener('input', function () {
            if (!results.hidden || errorBox.hidden === false) run();
        });
        form.addEventListener('change', function () {
            if (!results.hidden || errorBox.hidden === false) run();
        });
    })();
}
