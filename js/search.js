// SmartDeskDojo search index & UI
(function() {
  var idx = [
    {t:"Best Walking Pads 2026: Goplus, WalkingPad, Yagud", u:"/articles/active-workstation-walking-pads-2026.html", d:"Goplus vs WalkingPad vs Yagud: which under-desk treadmill lasts? 5 best walking pads compared: specs, noise data, durability.", k:"walking pad treadmill under desk walkingpad goplus yagud active workstation"},
    {t:"AI Mice vs Traditional Mice (2026)", u:"/articles/ai-mice-vs-traditional-productivity-2026.html", d:"AI Voice Mouse vs GQLQR vs Logitech MX Master 3S: 2026 comparison with voice accuracy benchmarks, ergonomics, and honest verdict.", k:"mouse ai mice logitech mx master voice productivity ergonomic"},

    {t:"AI Video Generators 2026: 8 Tools Compared", u:"/articles/ai-video-generators-2026-reality-check.html", d:"Runway vs Pika vs Pictory vs Freebeat vs Luma vs InVideo: 8 AI video generators compared from published output and creator reports.", k:"ai video generator runway pika pictory freebeat luma invideo sora kling text to video creative marketing youtube music video"},
    {t:"Best AI Coding Assistants 2026: Claude Code vs Cursor vs Windsurf vs Codex vs OpenCode", u:"/articles/best-ai-coding-assistants-2026.html", d:"Claude Code vs Cursor vs Windsurf vs Codex vs OpenCode: 5 AI coding assistants compared on published workflows.", k:"ai coding assistant claude cursor windsurf codex opencode developer tools vs comparison productivity 2026 trust crisis"},

    {t:"Best AI Productivity Tools 2026: 7 Tools Compared for Desk Workers", u:"/articles/best-ai-productivity-tools-2026.html", d:"Notion AI vs Motion vs Trevor AI vs Reclaim.ai vs Taskade vs ClickUp Brain vs Zapier Central compared for desk-work workflows.", k:"ai productivity tool notion motion trevor reclaim taskade clickup zapier vs comparison desk worker office 2026"},

{t:"Best Anti-Fatigue Mats & Footrests 2026", u:"/articles/best-anti-fatigue-mats-footrests-2026.html", d:"Topo vs ComfiLife vs Sky Solutions: 7 anti-fatigue mats and footrests compared for standing desk comfort.", k:"anti fatigue mat footrest standing comfort topo comfilife cushioned floor"},
    {t:"Portable Desk Setup 2026: How to Work From Anywhere", u:"/articles/portable-desk-setup-work-from-anywhere-2026.html", d:"A light kit for a kitchen table or hotel desk. Eye-level stand, a second screen, and one charger for the week away.", k:"portable desk setup travel hotel kitchen table work from anywhere roost v3 moft z arzopa a1 asus zenscreen mb16acv keys-to-go 2 mx anywhere 3s pebble mouse 2 m350s anker nano 100w anker 341 hub bagsmart 2026"},
    {t:"Cold Home Office? Best Under-Desk Heaters & Heated Desk Gear (2026)", u:"/articles/best-under-desk-heaters-cold-home-office-2026.html", d:"Warm the person, not the room. Under-desk panels, heated footrests, and a heated desk pad. A 1500W heater stays on a wall outlet.", k:"under desk heater heated footrest desk pad whisperheat cozy legs toasty toes sophray icasso snailax lasko dreo watts cold home office 2026"},
    {t:"Best Monitors for Working From Home & Coding (2026): One-Cable USB-C Picks", u:"/articles/best-monitors-work-from-home-coding-2026.html", d:"One USB-C cable can replace the dock. Seven work-from-home and coding monitors. Watts, ports, PPI, and a QD-OLED burn-in note.", k:"monitor usb-c thunderbolt 4k qhd oled coding work from home dell u2725qe u2724de u3425we s2725qc s2725dc s3225qc benq rd280u one cable dock ppi 2026"},
    {t:"Best Desk Mats & Mousepads 2027: Wool, XL Cloth", u:"/articles/best-desk-mats-mousepads-2026.html", d:"Graf Lantz merino wool (31 by 19.5 in), Orbitkey vegan leather, and Razer Gigantus V2 3XL cloth. Size and material notes.", k:"desk mat mousepad graf lantz orbitkey logitech razer gigantus felt leather wool cloth"},
 {t:"Best Desk Lamps & Task Lighting 2027: TaoTronics vs BenQ vs LEPOWER", u:"/articles/best-desk-lamps-task-lighting-2026.html", d:"TaoTronics vs BenQ vs LEPOWER vs OttLite: 6 LED desk lamps compared on published CRI, color temperature, and coverage.", k:"desk lamp task lighting led tao tronics benq lepower ottlite architect tasklight eye care CRI color temperature dimmable"},
 {t:"Best Desk Shelves & Monitor Risers 2027: Walnut & Bamboo", u:"/articles/best-desk-shelves-monitor-risers-2026.html", d:"Walnut, bamboo, and budget dual-monitor desk shelves and risers compared on width, under-shelf clearance, and rated load for a best desk shelf buy.", k:"desk shelf monitor riser coreminded aothia boyata walnut bamboo wooden workspace"},

    {t:"Best Office Chairs Under $500 (2026): Ergonomic Picks", u:"/articles/best-ergonomic-chairs-under-500-2026.html", d:"Haworth Breck, Steelcase Series 1, and Sihoo Doro C300 Pro: office chairs in this budget compared on adjustments and warranty.", k:"ergonomic office chair haworth breck steelcase series 1 sihoo c300 pro doro budget seating back pain"},
    {t:"Best Ergonomic Keyboards 2026: Split, Wave & Wireless", u:"/articles/best-ergonomic-keyboards-2026.html", d:"Ergo K860 vs Wave Keys vs HP 960 vs Keychron Q11: 7 ergonomic keyboards compared for wrist pain relief and split vs wave design. Budget, mid-range, and pro tiers.", k:"ergonomic keyboard split wave logitech k860 keychron q11 kinesis freestyle glove80 rsi wrist pain"},
    {t:"Best Ergonomic Mice 2027: Vertical Mouse Comparison", u:"/articles/best-vertical-ergonomic-mice-2026.html", d:"Logitech MX Vertical vs Lift vs Razer Pro Click V2 vs Keychron M5 vs Anker: 6 ergonomic mice compared for wrist angle. Budget, mid-range, and pro tiers.", k:"ergonomic mouse vertical logitech mx razer pro click keychron anker wrist pain rsi input device"},
    {t:"Logitech MX Vertical vs ProtoArc EM11 NL (2026)", u:"/articles/logitech-mx-vertical-vs-protoarc-em11-nl-2026.html", d:"MX Vertical vs EM11 NL: hand size, 57 vs 58 degrees, DPI, battery, and software. Large hands should look at the EM11 Pro.", k:"logitech mx vertical protoarc em11 nl em11 pro vertical mouse comparison hand size dpi"},
    {t:"Cushion Lab vs Everlasting Comfort Seat Cushion (2026)", u:"/articles/cushion-lab-vs-everlasting-comfort-seat-cushion-2026.html", d:"Cushion Lab vs Everlasting Comfort: contour versus U-cutout, listed dimensions, foam, and covers.", k:"cushion lab everlasting comfort seat cushion memory foam office chair comparison"},
    {t:"Keychron K2 HE vs Q1 HE (2026)", u:"/articles/keychron-k2-he-vs-q1-he-2026.html", d:"Keychron K2 HE vs Q1 HE: 75% magnetic keyboards compared for weight, gasket versus tray mount, knob, and battery.", k:"keychron k2 he q1 he hall effect magnetic keyboard gasket tray knob comparison"},
    {t:"Best Macropads & Stream Decks 2026: Elgato vs Mountain vs QMK", u:"/articles/best-macropads-stream-decks-2026.html", d:"Elgato Stream Deck MK.2 vs Mountain DisplayPad vs Megalodon vs Double Knob KB16: macropads compared for shortcuts.", k:"macropad stream deck elgato mountain displaypad megalodon doio qmk shortcut macro"},
    {t:"Best Seat Cushions & Lumbar Supports 2026", u:"/articles/best-seat-cushions-lumbar-support-2026.html", d:"Cushion Lab vs Everlasting Comfort vs ComfiLife vs Purple Double: which cushion relieves tailbone pain? Memory foam vs gel vs polymer for heat retention and chair fit.", k:"seat cushion lumbar support memory foam gel coccyx office chair ergonomic comfort"},
    {t:"Best Monitor Arms 2027: Single, Dual & Ultrawide by Weight", u:"/articles/best-monitor-arms-2026.html", d:"Single, dual, and ultrawide monitor arms compared by listed weight and budget. Picks: HUANUO FlowLift, HUANUO Dual, Ergotron LX, and a 59 lb ultrawide arm.", k:"monitor arm mount vesa amazon basics huanuo ergotron desk clamp screen dual ultrawide"},
    {t:"Ergotron LX vs HX (2026): Which Arm Holds Your Ultrawide?", u:"/articles/ergotron-lx-vs-hx-monitor-arm-2026.html", d:"Pick by panel weight. The LX holds 7-25 lb up to 34 inches. The HX holds 20-42 lb up to 49 inches. The HD pivot is for a deep 1000R screen such as the Odyssey G9.", k:"ergotron lx hx hd pivot ultrawide monitor arm weight 34 49 inch odyssey g9 1000r comparison tall pole dual stacking lx pro"},
    {t:"Best Monitor Light Bar 2027: No Screen Glare", u:"/articles/best-monitor-light-bars-2026.html", d:"Halo 2 adds a backlight and a motion sensor. Quntis is the touch bar with auto-dimming. Compare CRI and whether the beam lights the desk or the screen.", k:"monitor light bar benq halo quntis screen lamp eye strain desk lighting"},
    {t:"BenQ ScreenBar Halo 2 vs Quntis ScreenLinear Pro (2026)", u:"/articles/benq-screenbar-halo-2-vs-quntis-2026.html", d:"Halo 2 for a rear backlight, wireless puck, and 15W USB-C. Quntis ScreenLinear Pro for a 24-27 inch touch bar that can run from a monitor USB port.", k:"benq screenbar halo 2 vs quntis screenlinear pro alternative monitor light bar comparison backlight puck"},
    {t:"Monitor Light Bars 2027: Home Office Buyer Guide", u:"/articles/cyber-monday-monitor-light-bar-deals-2026.html", d:"Monitor light bars for a 2027 home office, compared on clamp fit, USB power, published CRI, and curve. Check the live Amazon price.", k:"monitor light bar 2027 home office buyer guide benq screenbar halo 2 screenbar pro quntis yeelight xiaomi onway clamp usb"},
    {t:"Best ANC Headphones 2026: Sony XM6 vs Bose vs AirPods Max", u:"/articles/best-noise-canceling-headphones-wfh-2026.html", d:"Sony WH-1000XM6 vs Bose QC Ultra 2 vs AirPods Max 2 vs Momentum 5: which ANC headphones crush leaf blowers, kids, and construction noise? Prime Day deal targets inside.", k:"headphones noise canceling anc sony xm6 bose airpods max sennheiser momentum wfh focus audio"},
    {t:"Sony WH-1000XM6 vs Bose QuietComfort Ultra (2nd Gen) (2026): Best ANC Headphones for WFH?", u:"/articles/sony-wh-1000xm6-vs-bose-qc-ultra-2-wfh-2026.html", d:"Sony WH-1000XM6 for call mic clarity. Bose QuietComfort Ultra (2nd Gen) for all-day desk comfort and lossless wired USB-C audio from a laptop or dock.", k:"sony wh-1000xm6 bose quietcomfort ultra 2nd gen anc headphones wfh comparison usb-c calls comfort multipoint"},
        {t:"Best Standing Desk Converters 2026: Varidesk Alternatives Compared", u:"/articles/best-standing-desk-converters-2026.html", d:"Varidesk Pro Plus 36 versus FlexiSpot, VIVO, and Ergotron WorkFit-T. Standing desk converters compared on width, lift, and capacity.", k:"standing desk converter riser flexispot varidesk vari alternatives vivo ergotron adjustable sit stand workstation"},
    {t:"Best Under-Desk Bikes & Ellipticals 2026 Review", u:"/articles/best-under-desk-exercise-equipment-2026.html", d:"DeskCycle 2 vs Cubii Move vs FlexCycle Plus: under-desk bike and elliptical comparison with real noise levels, resistance types, and final buyer verdicts.", k:"under desk bike elliptical exerciser deskcycle cubii flexcycle pedal workstation active"},
    {t:"Best Under-Desk PC Mounts 2026: VIVO vs Dezctop", u:"/articles/best-under-desk-pc-mounts-2026.html", d:"VIVO vs Dezctop vs Kendall Howard: under-desk PC mounts compared on capacity, fit, and installation.", k:"pc mount under desk computer tower vivo dezctop kendall howard cpu holder"},
    {t:"Best Thunderbolt Hub 2027: TB4, TB5 and USB-C Dock Picks", u:"/articles/best-usb-c-docking-stations-thunderbolt-2026.html", d:"Compare Thunderbolt 4, Thunderbolt 5, and budget USB-C docking stations and hubs across budget, mid-range, and pro tiers by ports, 4K, and charging.", k:"docking station thunderbolt usb-c hub caldigit ts5 kensington anker plugable satechi dock setup tb4 tb5 budget mid-range pro"},
    {t:"Best Desk Organizers for a Clean Home Office (2027): Monitor Risers with Drawers, Under-Desk Drawers & Cable Boxes", u:"/articles/best-desk-organizers-home-office-2027.html", d:"Desk organizers for WFH, coding, and gaming setups: a monitor riser with a drawer, stick-on under-desk drawers, cable boxes, a headphone hook, drawer trays, and an optional pegboard.", k:"desk organizer monitor riser drawer under desk bostitch konnect vtopmart cable box d-line yecaye headphone hook eurpmask vivo pegboard home office 2027"},
    {t:"Best KVM Switches for Work Laptop + Gaming PC (2027): Dual-Monitor & High-Refresh Picks", u:"/articles/best-kvm-switches-wfh-gaming-2027.html", d:"Five KVM switches for a work laptop and a gaming PC: dual HDMI, DisplayPort 1.4 at 4K 144Hz, two USB-C laptops, and a USB-only switch that keeps native refresh.", k:"kvm switch idock c10 c20 tesmart displayport 1.4 ugreen hdmi 2.1 usb 3.0 dual monitor 4k 144hz edid mst vrr g-sync freesync work laptop gaming pc 2027"},
    {t:"Thunderbolt 4 vs Thunderbolt 5 Docks (2026): Which Should You Buy for WFH?", u:"/articles/thunderbolt-4-vs-thunderbolt-5-docks-2026.html", d:"Stay on Thunderbolt 4 for dual 4K 60Hz and 100W charging. Step up to Thunderbolt 5 for 80/120 Gbps, 140W, and 6K or high-refresh screens.", k:"thunderbolt 4 thunderbolt 5 dock tb4 tb5 caldigit ts4 ts5 ts5 plus plugable tbt4-ud5 anker prime owc hub 40gbps 80gbps 140w wfh comparison"},
    {t:"Best USB Mics & Boom Arms for WFH 2026: Your Webcam Is Fine. Your Laptop Mic Isn't.", u:"/articles/best-usb-mics-boom-arms-2026.html", d:"A 4K webcam still sounds like a laptop if the mic is in the keyboard. Shure MV7+ vs Rode PodMic USB vs Elgato Wave:3 MK.2 vs HyperX QuadCast 2, plus the boom arms that keep them out of frame.", k:"usb mic boom arm shure mv7 rode podmic elgato wave 3 hyperx quadcast microphone zoom teams discord dynamic condenser wfh"},
    {t:"Best Webcams With Light 2026: Ring Light & Video Lighting", u:"/articles/best-webcams-video-lighting-2026.html", d:"Best webcam with light in 2026: NexiGo N930AF built-in ring light, plus Logitech MX Brio, Insta360 Link 2 Pro, and desk video lighting.", k:"webcam with light best webcam with light ring light nexigo n930af logitech brio insta360 video lighting zoom 2026"},
    {t:"Best Desk Depth for Ultrawide Monitors 2026: 24 Inches Fails", u:"/articles/depth-dilemma-ultrawide-desks.html", d:"A 24-inch desk leaves a 49-inch ultrawide too close. Ergotron HX, a VIVO 49-inch arm, and a 15-inch clamp-on shelf.", k:"desk depth ultrawide monitor 49 inch shallow dimension space ergonomics ergotron hx vivo"},
    {t:"Best Hall Effect Keyboard 2026: Set Actuation", u:"/articles/hall-effect-keyboards-productivity-2026.html", d:"Wooting 60HE+ is the premium pick. Royal Kludge C98 HE adds a numpad. EPOMAKER HE75 V2 is the budget Hall effect keyboard.", k:"keyboard hall effect mechanical wooting royal kludge epomaker typing switches magnetic"},
    {t:"Best Budget Hall Effect Keyboards Under $100 (2027)", u:"/articles/best-budget-hall-effect-keyboards-under-100-2026.html", d:"Seven budget Amazon hall effect keyboards. Prices checked Dec 3, 2026. HE75 V2, FUN60 Pro, HE68 Lite, C98 HE, C3 HE, and a TMR option. Check the live price.", k:"budget hall effect keyboard under 100 magnetic rapid trigger 8k epomaker he75 he68 monsgeek fun60 royal kludge c98 keychron c3 he gamakay tmr redragon k673 2026"},
    {t:"Desk Power Management: Mount Your Power and Kill the Cable Clutter", u:"/articles/desk-power-management-guide.html", d:"Mount your power strip at the desk edge instead of the floor. Anker Nano clamp vs Tessan vs Tripp Lite: desk-clamp power, joule ratings, cable routing.", k:"power strip surge protector desk clamp anker nano tessan tripp lite cable management outlet joule usb-c"},
    {t:"Noise-Cancelling Headphones vs Bookshelf Speakers for WFH", u:"/articles/desktop-speakers-vs-headphones-wfh-audio.html", d:"Noise-cancelling headphones vs desktop or bookshelf speakers for WFH. Headphones for calls and shared rooms; speakers for solo focus.", k:"noise cancelling headphones vs bookshelf speakers desktop computer speakers wfh audio creative pebble edifier klipsch audioengine sony bose zoom calls"},
    {t:"Dual Monitor Setup: Exact Measurements for 24-32 inch Screens", u:"/articles/dual-monitor-setup-measurements-ergonomics.html", d:"Stop guessing at arm's length. Dual monitor measurements for 24, 27, and 32-inch screens: exact distance, angle, desk depth, and which monitor arms work.", k:"dual monitor setup measurements distance angle desk depth ergonomics screen size 24 27 32 inch"},
    {t:"Best Laptop Screen Extender 2027: Dual to Quad", u:"/articles/laptop-screen-extenders-2026.html", d:"A laptop screen extender hangs on the lid. Compare a one-cable dual, 14-inch triples, and a 15.6-inch quad on panel size, power draw, and hinge design.", k:"laptop screen extender monitor portable dual triple cybotioe hyangin kyy"},
        {t:"Best Office Chair Mats for Hardwood & Carpet (2026)", u:"/articles/office-chair-mats-hardwood-vs-carpet-guide.html", d:"Hardwood picks: Floortex Cleartex Ultimat 48x60 and Amazon Basics 35x47 polycarbonate. Carpet picks: Gorilla Grip studded 36x48 and OFM Essentials 46x60.", k:"chair mat office floor protection hardwood carpet polycarbonate vinyl sizing thickness guide"},
    {t:"Monitor Arm Weight Capacity: Will It Hold Your Ultrawide? (2026)", u:"/articles/monitor-arm-weight-capacity-guide.html", d:"Ratings are measured with the arm pulled in. The Ergotron LX is 7-25 lb up to 34 in. The HX is 20-42 lb up to 49 in.", k:"monitor arm weight limit capacity VESA ultrawide sag gas spring desk mount"},
    {t:"Standing Desk Cable Management 2026 Guide", u:"/articles/standing-desk-cable-management-guide-2026.html", d:"From zip ties to raceways: standing desk cable management guide with slack math, product tiers, and install tips.", k:"cable management standing desk wires cord organizer tray raceway zip tie"},
    {t:"Best Standing Desks 2026: Top 3 Picks Compared", u:"/articles/standing-desk-revolution-2026.html", d:"Standing desk market hit 9.1 billion in 2026. Uplift V3 vs FlexiSpot E7 Pro vs Branch Duo: specs, pricing.", k:"standing desk uplift flexispot branch motorized sit stand height adjustable"},
    {t:"Best Budget Standing Desks Under $300: Amazon Picks", u:"/articles/best-budget-standing-desks-under-300-2026.html", d:"Amazon standing desks under $300, compared on height range, wobble, weight capacity, frame type, and warranty.", k:"budget standing desk under 300 cheap affordable standing desk 2026 flexispot en1 ergear e6 shw l shaped vivo amazon picks"},
    {t:"2027 Home Office: Complete Amazon Desk Setup Under $500", u:"/articles/complete-amazon-desk-setup-under-500-cyber-monday-2026.html", d:"An Amazon standing-desk cart with FlexiSpot EN1, Ticova chair, and accessories. Converter path available. Check the live price.", k:"desk setup under 500 home office budget 2027 new year standing desk chair flexispot en1 ticova amazon cart cheap standing desk"},
    {t:"How to Fix a Wobbly Standing Desk: 7 Stability Fixes", u:"/articles/standing-desk-wobble-stability-fixes.html", d:"How to fix a wobbly desk: level the feet, add a crossbar, then a desk stability kit. Standing desks and regular desks, including braces and wall anchors.", k:"standing desk wobble fix stability leveling feet crossbar wall anchor replacement wobbly desk desk stability kit"},
    {t:"Under-Desk Treadmills & Walking Pads: Standing Desk Clearance Guide 2026", u:"/articles/under-desk-treadmills-walking-pads-standing-desk.html", d:"Goplus vs WalkingPad A1 Pro vs UREVO Strol Air: which under-desk treadmill fits under your standing desk? Clearance, noise, and desk-height math.", k:"under desk treadmill walking pad standing desk clearance goplus walkingpad urevo kingsmith lifespan funmily active workstation noise typing"},
    {t:"Secretlab Magnus Pro vs Autonomous 2026 Review", u:"/articles/ultimate-ergonomic-desk-setup.html", d:"Secretlab Magnus Pro vs Autonomous SmartDesk Core: wobble tests, cable management, final verdict.", k:"secretlab magnus autonomous smartdesk desk setup ergonomic cable management wobble"},
    {t:"Under-Desk Keyboard Trays: Fix Desk Height, Kill Arm Pain", u:"/articles/under-desk-keyboard-trays-guide.html", d:"VIVO vs HUANUO vs Fellowes vs Humanscale: which under-desk keyboard tray actually fixes your standing desk height and kills arm pain for good?", k:"keyboard tray under desk standing desk arm pain clamp track mount ergonomic vivo huanuo fellowes humanscale"},
    {t:"Walking Pad After a Month: Noise, Novelty, and Belt Tracking", u:"/articles/walking-pad-30-day-data-results.html", d:"What a month with a walking pad tends to look like: the novelty drop, call noise, belt tracking, and which models fit a standing desk.", k:"walking pad treadmill under desk data results step count calorie noise belt tracking 30 days"},
    {t:"Battlestation Ergonomic Calculator", u:"/calculator.html", d:"Find your mathematically perfect chair, desk, and monitor distance. Stop guessing; start building.", k:"calculator ergonomic tool height measurement desk chair monitor distance setup"},
    {t:"Ergonomic Desk Tools", u:"/tools/", d:"Free standing desk height and monitor distance calculators.", k:"tools calculator standing desk height monitor distance ergonomic"},
    {t:"Standing Desk Height Calculator", u:"/tools/standing-desk-height-calculator.html", d:"Sitting desk, standing desk, chair seat, and monitor top-edge heights from your stature.", k:"standing desk height calculator sitting chair seat monitor elbow ergonomic"},
    {t:"Monitor Distance Calculator", u:"/tools/monitor-distance-calculator.html", d:"Viewing-distance range, text sharpness, and monitor-arm reach from screen size and resolution.", k:"monitor distance calculator viewing distance pixels per degree ultrawide arm"},
    {t:"About SmartDeskDojo", u:"/about.html", d:"How SmartDeskDojo researches standing desks, chairs, and battlestation gear from specs and named sources.", k:"about mission methodology contact team editorial"},
    {t:"Editorial Policy", u:"/editorial-policy.html", d:"Sources, ranking criteria, Amazon-only affiliate independence, corrections, and update cadence.", k:"editorial policy corrections ranking sources affiliate"}
  ];

  var query = '', sel = -1, visible = [];
  var container, input, dropdown;

  function createUI() {
    container = document.getElementById('dojo-search');
    if (!container) return;
    input = container.querySelector('.ds-input');
    dropdown = container.querySelector('.ds-drop');
    var clearBtn = container.querySelector('.ds-clear');
    if (!input || !dropdown || !clearBtn) return;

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
      container.classList.add('is-open');
      var searchBtn = document.querySelector('.search-toggle');
      if (searchBtn) searchBtn.setAttribute('aria-expanded', 'true');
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
