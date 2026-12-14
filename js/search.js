// SmartDeskDojo search index & UI
(function() {
  var idx = [
    {t:"Walking Pads Under a Desk: Noise, Belt, Fit", u:"/articles/active-workstation-walking-pads-2026.html", d:"An under-desk pad has to fit the desk and stay quiet on calls. Compare Goplus, WalkingPad, and Yagud on belt size, listed noise, and flat storage.", k:"walking pad treadmill under desk walkingpad goplus yagud active workstation"},
    {t:"AI Mice vs a Normal Mouse: What You Gain", u:"/articles/ai-mice-vs-traditional-productivity-2026.html", d:"Voice buttons are the pitch. Compare AI mice with a normal mouse on published accuracy, hand fit, and whether dictation software already does the job.", k:"mouse ai mice logitech mx master voice productivity ergonomic"},

    {t:"AI Video Generators 2026: 8 Tools Compared", u:"/articles/ai-video-generators-2026-reality-check.html", d:"Runway vs Pika vs Pictory vs Freebeat vs Luma vs InVideo: 8 AI video generators compared from published output and creator reports.", k:"ai video generator runway pika pictory freebeat luma invideo sora kling text to video creative marketing youtube music video"},
    {t:"Best AI Coding Assistants 2026: Claude Code vs Cursor vs Windsurf vs Codex vs OpenCode", u:"/articles/best-ai-coding-assistants-2026.html", d:"Claude Code vs Cursor vs Windsurf vs Codex vs OpenCode: 5 AI coding assistants compared on published workflows.", k:"ai coding assistant claude cursor windsurf codex opencode developer tools vs comparison productivity 2026 trust crisis"},

    {t:"Best AI Productivity Tools 2026: 7 Tools Compared for Desk Workers", u:"/articles/best-ai-productivity-tools-2026.html", d:"Notion AI vs Motion vs Trevor AI vs Reclaim.ai vs Taskade vs ClickUp Brain vs Zapier Central compared for desk-work workflows.", k:"ai productivity tool notion motion trevor reclaim taskade clickup zapier vs comparison desk worker office 2026"},

{t:"Anti-Fatigue Mats So Standing Still Feels OK", u:"/articles/best-anti-fatigue-mats-footrests-2026.html", d:"A standing desk still hurts on a hard floor. Compare anti-fatigue mats and footrests on thickness, surface shape, and shoes versus socks while you stand.", k:"anti fatigue mat footrest standing comfort topo comfilife cushioned floor"},
    {t:"Portable Desk Setup 2026: How to Work From Anywhere Over the Holidays", u:"/articles/portable-desk-setup-work-from-anywhere-2026.html", d:"A light kit for a kitchen table or hotel desk. Eye-level stand, a second screen, and one charger for the week away.", k:"portable desk setup travel hotel kitchen table holiday work from anywhere nexstand k2 moft z arzopa a1 asus zenscreen mb16acv keys-to-go 2 mx anywhere 3s pebble mouse 2 m350s anker nano 100w anker 341 hub bagsmart 2026"},
    {t:"Cold Home Office? Best Under-Desk Heaters & Heated Desk Gear (2026)", u:"/articles/best-under-desk-heaters-cold-home-office-2026.html", d:"Warm the person, not the room. Under-desk panels, heated footrests, and a heated desk pad. Listings checked Dec 7, 2026. A 1500W heater stays on a wall outlet.", k:"under desk heater heated footrest desk pad whisperheat cozy legs toasty toes sophray icasso snailax lasko dreo watts cold home office 2026"},
    {t:"Best Monitors for Working From Home & Coding (2026): One-Cable USB-C Picks", u:"/articles/best-monitors-work-from-home-coding-2026.html", d:"One USB-C cable can replace the dock. Seven work-from-home and coding monitors. Prices checked Dec 10, 2026. Watts, PPI, and a QD-OLED burn-in note.", k:"monitor usb-c thunderbolt 4k qhd oled coding work from home dell u2725qe u2724de u3425we s2725qc s2725dc s3225qc benq rd280u one cable dock ppi 2026"},
    {t:"Desk Mats That Stay Flat: Felt, Leather, Cloth", u:"/articles/best-desk-mats-mousepads-2026.html", d:"A desk mat curls, stains, or slides. Compare felt, leather, and cloth on size and surface, including Grovemade, Orbitkey, and Logitech, before you buy.", k:"desk mat mousepad grovemade orbitkey logitech felt leather rgb"},
 {t:"Best Desk Lamps & Task Lighting 2026: TaoTronics vs BenQ vs LEPOWER", u:"/articles/best-desk-lamps-task-lighting-2026.html", d:"TaoTronics vs BenQ vs LEPOWER vs OttLite: 6 LED desk lamps compared on published CRI, color temperature, and coverage.", k:"desk lamp task lighting led tao tronics benq lepower ottlite architect tasklight eye care CRI color temperature dimmable"},
 {t:"Monitor Risers by Weight: Six Desk Shelves", u:"/articles/best-desk-shelves-monitor-risers-2026.html", d:"A riser has to clear cables and hold the panel. Compare six shelves on listed weight, the gap underneath, and wood versus metal before the monitor goes up.", k:"desk shelf monitor riser Grovemade Aothia ErGear wooden workspace organization ergonomic"},

    {t:"Best Ergonomic Chairs Under $500: 2026 Guide", u:"/articles/best-ergonomic-chairs-under-500-2026.html", d:"Haworth Breck vs Steelcase Series 1 vs Sihoo Doro C300 Pro: ergonomic chairs under $500 compared on adjustments and warranty.", k:"ergonomic chair haworth breck steelcase sihoo budget seating back pain"},
    {t:"Best Ergonomic Keyboards 2026: Split, Wave & Wireless", u:"/articles/best-ergonomic-keyboards-2026.html", d:"Ergo K860 vs Wave Keys vs HP 960 vs Keychron Q11: 7 ergonomic keyboards compared for wrist pain relief and split vs wave design. From $50 to $350.", k:"ergonomic keyboard split wave logitech k860 keychron q11 kinesis freestyle glove80 rsi wrist pain"},
    {t:"Vertical Mice for Wrist Pain: Angle, Hand Size", u:"/articles/best-vertical-ergonomic-mice-2026.html", d:"A vertical mouse changes wrist angle. Compare the MX Vertical, Lift, and others on listed angle, hand size, and which hand the shape actually fits.", k:"ergonomic mouse vertical logitech mx razer pro click keychron anker wrist pain rsi input device"},
    {t:"Logitech MX Vertical vs ProtoArc EM11 NL (2026)", u:"/articles/logitech-mx-vertical-vs-protoarc-em11-nl-2026.html", d:"MX Vertical vs EM11 NL: hand size, 57 vs 58 degrees, DPI, battery, and software. Large hands should look at the EM11 Pro.", k:"logitech mx vertical protoarc em11 nl em11 pro vertical mouse comparison hand size dpi"},
    {t:"Cushion Lab vs Everlasting Comfort Seat Cushion (2026)", u:"/articles/cushion-lab-vs-everlasting-comfort-seat-cushion-2026.html", d:"Cushion Lab vs Everlasting Comfort: contour versus U-cutout, listed dimensions, foam, and covers.", k:"cushion lab everlasting comfort seat cushion memory foam office chair comparison"},
    {t:"Keychron K2 HE vs Q1 HE (2026)", u:"/articles/keychron-k2-he-vs-q1-he-2026.html", d:"Keychron K2 HE vs Q1 HE: 75% magnetic keyboards compared for weight, gasket versus tray mount, knob, and battery.", k:"keychron k2 he q1 he hall effect magnetic keyboard gasket tray knob comparison"},
    {t:"Best Macropads & Stream Decks 2026: Elgato vs Mountain vs QMK", u:"/articles/best-macropads-stream-decks-2026.html", d:"Elgato Stream Deck MK.2 vs Mountain DisplayPad vs Megalodon vs DOIO: 7 macropads compared for shortcuts.", k:"macropad stream deck elgato mountain displaypad megalodon doio qmk shortcut macro"},
    {t:"Seat Cushions for Tailbone Pain: Shape First", u:"/articles/best-seat-cushions-lumbar-support-2026.html", d:"Tailbone pain is often the cushion shape. Compare contour and U-cutout cushions on listed size, foam type, and whether the cover comes off the chair.", k:"seat cushion lumbar support memory foam gel coccyx office chair ergonomic comfort"},
    {t:"Monitor Arms by Panel Weight: Single to Ultrawide", u:"/articles/best-monitor-arms-2026.html", d:"Match the arm to the panel before it sags. Single arms are rated to about 25 lb. Heavy ultrawide arms are rated about 42-59 lb. Check the VESA pattern too.", k:"monitor arm mount vesa amazon basics huanuo ergotron desk clamp screen"},
    {t:"BenQ Halo 2 vs Quntis: Desk Light Without Glare", u:"/articles/best-monitor-light-bars-2026.html", d:"Compare the Halo 2 and Quntis on CRI, color temperature, and where the beam lands. A useful bar lights the desk and leaves the screen free of glare.", k:"monitor light bar benq halo quntis screen lamp eye strain desk lighting"},
    {t:"December Desk Gift: Monitor Light Bar Deals 2026", u:"/articles/cyber-monday-monitor-light-bar-deals-2026.html", d:"December desk-gift price check for monitor light bars. Prices observed Nov 28, 2026. Which BenQ, Quntis, Yeelight, Xiaomi, and ONWAY prices sit under a recent selling range.", k:"december holiday desk gift monitor light bar deals benq screenbar halo 2 screenbar pro quntis yeelight xiaomi onway price"},
    {t:"ANC Headphones for a Loud Home: Sony vs Bose", u:"/articles/best-noise-canceling-headphones-wfh-2026.html", d:"Home noise is a blower, a hallway, or a shared room. Compare Sony, Bose, and AirPods Max on noise canceling, weight, and how the call mic behaves.", k:"headphones noise canceling anc sony xm6 bose airpods max sennheiser momentum wfh focus audio"},
        {t:"Best Standing Desk Converters 2026", u:"/articles/best-standing-desk-converters-2026.html", d:"FlexiSpot M2B vs VariDesk Pro Plus 36 vs VIVO vs Ergotron WorkFit-T compared on width, lift, and keyboard tray.", k:"standing desk converter riser flexispot varidesk vivo ergotron adjustable sit stand workstation"},
    {t:"Best Under-Desk Bikes & Ellipticals 2026 Review", u:"/articles/best-under-desk-exercise-equipment-2026.html", d:"DeskCycle 2 vs Cubii Move vs FlexCycle Plus: under-desk bike and elliptical comparison with real noise levels, resistance types, and final buyer verdicts.", k:"under desk bike elliptical exerciser deskcycle cubii flexcycle pedal workstation active"},
    {t:"Best Under-Desk PC Mounts 2026: VIVO vs Dezctop", u:"/articles/best-under-desk-pc-mounts-2026.html", d:"VIVO vs Dezctop vs Kendall Howard: under-desk PC mounts compared on capacity, fit, and installation.", k:"pc mount under desk computer tower vivo dezctop kendall howard cpu holder"},
    {t:"One USB-C Port? When to Skip Thunderbolt 5", u:"/articles/best-usb-c-docking-stations-thunderbolt-2026.html", d:"One laptop port has to wake the monitors. Compare USB-C, Thunderbolt 4 at 40 Gbps, and Thunderbolt 5 at 80 Gbps, and how many 4K screens each can drive.", k:"docking station thunderbolt usb-c hub caldigit ts5 kensington anker plugable satechi satechi dock setup"},
    {t:"Best USB Mics & Boom Arms for WFH 2026: Your Webcam Is Fine. Your Laptop Mic Isn't.", u:"/articles/best-usb-mics-boom-arms-2026.html", d:"A $200 4K webcam still sounds like a laptop if the mic is in the keyboard. Shure MV7+ vs Rode PodMic USB vs Elgato Wave:3 MK.2 vs HyperX QuadCast 2, plus the boom arms that keep them out of frame.", k:"usb mic boom arm shure mv7 rode podmic elgato wave 3 hyperx quadcast microphone zoom teams discord dynamic condenser wfh"},
    {t:"Best Webcams & Video Lighting 2026: Look Sharp on Every Zoom", u:"/articles/best-webcams-video-lighting-2026.html", d:"Logitech MX Brio vs Insta360 Link 2 Pro vs Obsbot Tiny 3: which 4K webcam makes you look good on Zoom?", k:"webcam camera video lighting logitech brio insta360 obsbot zoom conference"},
    {t:"Desk Too Shallow for a 49-Inch Ultrawide?", u:"/articles/depth-dilemma-ultrawide-desks.html", d:"A 49-inch ultrawide needs more depth than a 24-inch desk. Check 34, 38, and 49-inch panels, and when a monitor arm wins that space back for you.", k:"desk depth ultrawide monitor 49 inch shallow dimension space ergonomics"},
    {t:"Best Hall Effect Keyboard: Check Actuation", u:"/articles/hall-effect-keyboards-productivity-2026.html", d:"Looking for the best hall effect keyboard? Set actuation from about 0.1 mm. It will not make you type faster. Check the layout and the driver for your OS.", k:"keyboard hall effect mechanical wooting royal kludge epomaker typing switches magnetic"},
    {t:"Best Budget Hall Effect Keyboards Under $100 (2026)", u:"/articles/best-budget-hall-effect-keyboards-under-100-2026.html", d:"Seven Amazon hall effect keyboards under $100. Prices checked Dec 3, 2026. HE75 V2, FUN60 Pro, HE68 Lite, C98 HE, C3 HE, and a TMR option. Check the live price.", k:"budget hall effect keyboard under 100 magnetic rapid trigger 8k epomaker he75 he68 monsgeek fun60 royal kludge c98 keychron c3 he gamakay tmr redragon k673 2026"},
    {t:"Clamp the Power Strip to the Desk Edge", u:"/articles/desk-power-management-guide.html", d:"A floor strip yanks cables when the desk rises. Compare clamp-on strips on joule rating, outlets, and USB-C before you mount one at the rear edge.", k:"power strip surge protector desk clamp anker nano tessan tripp lite cable management outlet joule usb-c"},
    {t:"Headphones or Speakers for Work-From-Home?", u:"/articles/desktop-speakers-vs-headphones-wfh-audio.html", d:"Use headphones for shared rooms and calls. Use compact speakers when your ears tire. Compare listed size, and whether one work desk needs both.", k:"desktop speakers headphones wfh audio creative pebble edifier klipsch audioengine headset fatigue music zoom calls"},
    {t:"Dual Monitor Distance for 24, 27, and 32-Inch", u:"/articles/dual-monitor-setup-measurements-ergonomics.html", d:"Neck pain from two screens starts with distance and angle. Measurements for 24, 27, and 32-inch panels: how far, how high, and the desk depth you need.", k:"dual monitor setup measurements distance angle desk depth ergonomics screen size 24 27 32 inch"},
    {t:"Best Laptop Screen Extender: Dual to Quad", u:"/articles/laptop-screen-extenders-2026.html", d:"A laptop screen extender hangs on the lid. Compare a one-cable dual, 14-inch triples, and a 15.6-inch quad on panel size, power draw, and hinge design.", k:"laptop screen extender monitor portable dual triple cybotioe hyangin kyy"},
        {t:"Chair Mats: Hardwood or Carpet, by Size", u:"/articles/office-chair-mats-hardwood-vs-carpet-guide.html", d:"Match the mat to the floor. Hardwood: Floortex Ultimat 48x60 and Amazon Basics 35x47. Carpet: Gorilla Grip studded 36x48 and OFM Essentials 46x60.", k:"chair mat office floor protection hardwood carpet polycarbonate vinyl sizing thickness guide"},
    {t:"Will That Arm Hold a 49-Inch Ultrawide?", u:"/articles/monitor-arm-weight-capacity-guide.html", d:"Ratings assume the screen is pulled in. Standard arms list about 7-25 lb. Heavy arms list up to about 42 lb for a 49-inch ultrawide. Weigh the panel.", k:"monitor arm weight limit capacity VESA ultrawide sag gas spring desk mount"},
    {t:"Standing Desk Cable Management 2026 Guide", u:"/articles/standing-desk-cable-management-guide-2026.html", d:"From $5 zip ties to $150 raceways: standing desk cable management guide with slack math, product tiers, and install tips.", k:"cable management standing desk wires cord organizer tray raceway zip tie"},
    {t:"Best Standing Desks 2026: Top 3 Picks Compared", u:"/articles/standing-desk-revolution-2026.html", d:"Standing desk market hit $9.1B in 2026. Uplift V3 vs FlexiSpot E7 Pro vs Branch Duo: specs, pricing.", k:"standing desk uplift flexispot branch motorized sit stand height adjustable"},
    {t:"Best Budget Standing Desks on Amazon (Under $300) for 2026", u:"/articles/best-budget-standing-desks-under-300-2026.html", d:"Six Amazon standing desks under $300. Prices observed Nov 30, 2026 (Cyber Monday). FlexiSpot EN1, ErGear, E6 Essential, SHW L-desk, and VIVO. Check the live price.", k:"budget standing desk under 300 cheap affordable standing desk 2026 flexispot en1 ergear e6 shw l shaped vivo cyber monday"},
    {t:"Complete Amazon Desk Setup Under $500 (Cyber Monday 2026)", u:"/articles/complete-amazon-desk-setup-under-500-cyber-monday-2026.html", d:"An Amazon standing-desk cart observed at $391.06 on Nov 28, 2026: FlexiSpot EN1, Ticova chair, and accessories. Converter path $406.57.", k:"desk setup under 500 home office budget cyber monday standing desk chair flexispot en1 ticova amazon cart cheap standing desk 2026"},
    {t:"Standing Desk Wobble: 7 Stability Fixes That Work", u:"/articles/standing-desk-wobble-stability-fixes.html", d:"Your desk shakes at max height? 7 fixes ranked by cost and floor type. Leveling feet, crossbars, wall anchors, and when to replace the whole desk.", k:"standing desk wobble fix stability leveling feet crossbar wall anchor replacement"},
    {t:"Under-Desk Treadmills & Walking Pads: Standing Desk Clearance Guide 2026", u:"/articles/under-desk-treadmills-walking-pads-standing-desk.html", d:"Goplus vs WalkingPad A1 Pro vs Urevo Strol Lite: which under-desk treadmill fits under your standing desk? Clearance specs, noise data, and the desk-height math Wirecutter misses.", k:"under desk treadmill walking pad standing desk clearance goplus walkingpad urevo kingsmith lifespan funmily active workstation noise typing"},
    {t:"Secretlab Magnus Pro vs Autonomous Desk Core", u:"/articles/ultimate-ergonomic-desk-setup.html", d:"Secretlab Magnus Pro or the Autonomous Desk Core? Compare listed weight capacity, height range, cable path, and warranty before you pick a frame.", k:"secretlab magnus autonomous smartdesk desk setup ergonomic cable management wobble"},
    {t:"Keyboard Too High? An Under-Desk Tray Fix", u:"/articles/under-desk-keyboard-trays-guide.html", d:"If your elbows shrug when you stand, the keyboard is too high. Compare under-desk trays on clamp versus track, tilt, and whether it clears your legs.", k:"keyboard tray under desk standing desk arm pain clamp track mount ergonomic vivo huanuo fellowes humanscale"},
    {t:"Walking Pad After a Month: Noise and the Belt", u:"/articles/walking-pad-30-day-data-results.html", d:"The first week is easy. A month in, owners hit the novelty drop, call noise, and belts that drift. See which under-desk pads still fit a standing desk.", k:"walking pad treadmill under desk data results step count calorie noise belt tracking 30 days"},
    {t:"Battlestation Ergonomic Calculator", u:"/calculator.html", d:"Find your mathematically perfect chair, desk, and monitor distance. Stop guessing; start building.", k:"calculator ergonomic tool height measurement desk chair monitor distance setup"},
    {t:"About SmartDeskDojo", u:"/about.html", d:"Our mission, testing methodology, and who's behind the Dojo.", k:"about mission methodology contact team"}
  ];

  var query = '', sel = -1, visible = [];
  var container, input, dropdown;

  function createUI() {
    container = document.createElement('div');
    container.id = 'dojo-search';
    container.innerHTML =
      '<div class="ds-wrap">' +
        '<svg class="ds-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>' +
        '<input class="ds-input" type="text" placeholder="Search gear, guides..." autocomplete="off">' +
        '<button class="ds-clear" type="button">&times;</button>' +
      '</div>' +
      '<div class="ds-drop"></div>';

    var nav = document.querySelector('nav > div:last-child');
    nav.parentNode.insertBefore(container, nav);
    input = container.querySelector('.ds-input');
    dropdown = container.querySelector('.ds-drop');
    var clearBtn = container.querySelector('.ds-clear');

    input.addEventListener('input', onInput);
    input.addEventListener('keydown', onKey);
    input.addEventListener('focus', function() { if (input.value) filter(); });
    clearBtn.addEventListener('click', function() { input.value = ''; query = ''; filter(); input.focus(); });
    document.addEventListener('click', function(e) { if (!container.contains(e.target)) hide(); });

    var initial = '';
    try {
      initial = new URLSearchParams(window.location.search).get('s') || '';
    } catch (err) {
      initial = '';
    }
    initial = initial.replace(/\s+/g, ' ').trim();
    if (initial) {
      input.value = initial;
      query = initial.toLowerCase();
      clearBtn.style.display = 'flex';
      filter(true);
    }
  }

  function onInput() {
    query = input.value.trim().toLowerCase();
    var clr = container.querySelector('.ds-clear');
    clr.style.display = query ? 'flex' : 'none';
    if (query.length < 2) { hide(); return; }
    filter();
  }

  function filter(allowShort) {
    visible = [];
    if (!query || (!allowShort && query.length < 2)) { hide(); return; }
    var qs = query.split(/\s+/);
    for (var i = 0; i < idx.length; i++) {
      var hay = (idx[i].t + ' ' + idx[i].d + ' ' + idx[i].k).toLowerCase();
      var match = true;
      for (var j = 0; j < qs.length; j++) {
        if (hay.indexOf(qs[j]) === -1) { match = false; break; }
      }
      if (match) visible.push(i);
    }
    sel = visible.length ? 0 : -1;
    render();
  }

  function render() {
    if (!visible.length) {
      dropdown.innerHTML = '<div class="ds-none">No results for "' + esc(query) + '"</div>';
      dropdown.style.display = 'block';
      return;
    }
    var html = '';
    for (var i = 0; i < visible.length; i++) {
      var a = idx[visible[i]];
      html += '<a class="ds-item' + (i === sel ? ' ds-sel' : '') + '" href="' + a.u + '" data-i="' + i + '">' +
        '<span class="ds-t">' + hl(a.t, query) + '</span>' +
        '<span class="ds-d">' + esc(a.d) + '</span>' +
      '</a>';
    }
    dropdown.innerHTML = html;
    dropdown.style.display = 'block';
  }

  function onKey(e) {
    if (!visible.length) return;
    if (e.key === 'ArrowDown') { e.preventDefault(); sel = Math.min(sel + 1, visible.length - 1); render(); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); sel = Math.max(sel - 1, 0); render(); }
    else if (e.key === 'Enter') { if (sel >= 0 && visible[sel] != null) window.location.href = idx[visible[sel]].u; }
    else if (e.key === 'Escape') { hide(); input.blur(); }
  }

  function hide() { dropdown.style.display = 'none'; sel = -1; }

  function esc(s) {
    var d = document.createElement('div');
    d.appendChild(document.createTextNode(s));
    return d.innerHTML;
  }

  function hl(text, q) {
    var t = esc(text);
    if (!q) return t;
    var words = q.split(/\s+/).filter(function(w){ return w.length > 1; });
    for (var i = 0; i < words.length; i++) {
      var re = new RegExp('(' + words[i].replace(/[-\/\\^$*+?.()|[\]{}]/g, '\\$&') + ')', 'gi');
      t = t.replace(re, '<mark>$1</mark>');
    }
    return t;
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', createUI);
  else createUI();
})();
