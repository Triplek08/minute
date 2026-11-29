/* Minute — behaviour for the three supplied screens.

   index.html holds the supplied design unchanged. This file:
     1. shows one screen at a time when a navigation link is clicked,
     2. reads the controls (addresses, order size, courier, time of day, weather),
     3. asks the Streamlit app for an estimate from the trained model, and
     4. writes the answer into the design's own fields.

   No estimate is calculated here. Every number comes back from Python. */
(() => {
  'use strict';

  // ---- Talking to Streamlit -------------------------------------------------
  // Streamlit runs this page inside a frame and passes messages in and out.
  const streamlit = {
    post(type, data) {
      window.parent.postMessage({ isStreamlitMessage: true, type, ...data }, '*');
    },
    ready() { this.post('streamlit:componentReady', { apiVersion: 1 }); },
    setHeight(height) { this.post('streamlit:setFrameHeight', { height }); },
    send(value) { this.post('streamlit:setComponentValue', { value, dataType: 'json' }); },
  };

  // ---- What the design's choices mean ----------------------------------------
  const SIZES = {
    small: { label: 'Small order (1–2 items)', items: '1–2 items', prep: [8, 10] },
    medium: { label: 'Medium order (3–5 items)', items: '3–5 items', prep: [12, 15] },
    large: { label: 'Large order (6+ items)', items: '6+ items', prep: [18, 22] },
  };
  // Each group of chips on the Route timeline screen has two choices, in this order.
  const CONDITIONS = {
    courier: ['bike', 'car'],
    window: ['peak', 'offpeak'],
    weather: ['clear', 'rain'],
  };
  const TITLES = {
    estimator: 'Minute — Food Delivery Time Estimator',
    route: 'Minute — Route Breakdown & Timeline',
    timing: 'Minute — Timing Factors & Peak Hours',
  };
  const HANDOFF_MINUTES = 3;
  const WAIT_LIMIT_MS = 20000;

  const $ = (id) => document.getElementById(id);
  const routeView = document.querySelector('[data-view="route"]');

  const form = $('estimator-form');
  const pickupInput = $('pickup-input');
  const dropoffInput = $('dropoff-input');
  const resultCard = $('result-card');
  const sizeChips = document.querySelectorAll('.size-chip');
  const conditionChips = document.querySelectorAll('.cond-chip');
  const presetButtons = document.querySelectorAll('.preset-route-btn');

  const state = {
    // The last route the model gave an estimate for.
    route: { pickup: pickupInput.value, dropoff: dropoffInput.value, miles: 2.1 },
    size: 'medium',
    conditions: { courier: 0, window: 0, weather: 0 },
    result: null,
    estimatorShowsResult: true,
    requestId: 0,
    answeredId: -1,
    pending: null,
    waitTimer: null,
  };

  // Routes whose distance is already known, taken from the sample-route buttons.
  const knownRoutes = new Map();
  const routeKey = (pickup, dropoff) => `${pickup.trim().toLowerCase()}|${dropoff.trim().toLowerCase()}`;
  presetButtons.forEach((button) => {
    const { presetPickup, presetDropoff, presetMiles } = button.dataset;
    knownRoutes.set(routeKey(presetPickup, presetDropoff), Number(presetMiles));
    knownRoutes.set(routeKey(presetDropoff, presetPickup), Number(presetMiles));
  });

  function knownMiles(pickup, dropoff) {
    const key = routeKey(pickup, dropoff);
    if (knownRoutes.has(key)) return knownRoutes.get(key);
    const last = state.route;
    if (key === routeKey(last.pickup, last.dropoff) || key === routeKey(last.dropoff, last.pickup)) {
      return last.miles;
    }
    return null; // Python looks the addresses up.
  }

  // ---- Small text helpers -----------------------------------------------------
  function arrivalClock(minutesFromNow) {
    const arrival = new Date(Date.now() + minutesFromNow * 60000);
    const hours = arrival.getHours();
    const mins = arrival.getMinutes();
    const ampm = hours >= 12 ? 'PM' : 'AM';
    const displayHour = hours % 12 === 0 ? 12 : hours % 12;
    const displayMin = mins < 10 ? '0' + mins : String(mins);
    return '~' + displayHour + ':' + displayMin + ' ' + ampm;
  }

  const range = (low, high) => (low === high ? String(low) : low + '–' + high);
  const signed = (minutes) => (minutes < 0 ? '-' : '+') + Math.abs(minutes);
  // "742 Valencia St, Mission" -> "742 Valencia St"
  const streetAddress = (address) => address.split(',')[0].trim();
  // "742 Valencia St, Mission" -> "Valencia St"
  const streetName = (address) => streetAddress(address).replace(/^\d+[A-Za-z]?\s+/, '');

  // ---- Chips ------------------------------------------------------------------
  function selectChip(chip, group) {
    group.forEach((item) => {
      const isSelected = item === chip;
      item.setAttribute('aria-pressed', isSelected ? 'true' : 'false');
      item.setAttribute('data-component-id', isSelected ? 'chip-filter-selected' : 'chip-filter');
      if (isSelected) {
        item.classList.remove('bg-light-surface', 'text-light-on-surface', 'border-light-outline-variant', 'hover:bg-light-surface-container-low');
        item.classList.add('bg-light-primary', 'text-light-on-primary', 'border-light-primary');
      } else {
        item.classList.remove('bg-light-primary', 'text-light-on-primary', 'border-light-primary');
        item.classList.add('bg-light-surface', 'text-light-on-surface', 'border-light-outline-variant', 'hover:bg-light-surface-container-low');
      }
    });
  }

  const chipsIn = (group) => Array.from(document.querySelectorAll(`.cond-chip[data-group="${group}"]`));

  // ---- Asking for an estimate -------------------------------------------------
  function requestEstimate(route, fromForm) {
    state.requestId += 1;
    state.pending = { route, fromForm };
    resultCard.classList.add('opacity-60');
    clearTimeout(state.waitTimer);
    state.waitTimer = setTimeout(() => {
      if (!state.pending) return;
      const wasFromForm = state.pending.fromForm;
      state.pending = null;
      resultCard.classList.remove('opacity-60');
      if (wasFromForm) showEstimatorMessage('Lookup unavailable');
    }, WAIT_LIMIT_MS);

    streamlit.send({
      id: state.requestId,
      pickup: route.pickup,
      dropoff: route.dropoff,
      miles: route.miles,
      size: state.size,
      courier: CONDITIONS.courier[state.conditions.courier],
      window: CONDITIONS.window[state.conditions.window],
      weather: CONDITIONS.weather[state.conditions.weather],
    });
  }

  function receive(response) {
    if (!response || response.id !== state.requestId || response.id === state.answeredId) return;
    state.answeredId = response.id;
    const fromForm = state.pending ? state.pending.fromForm : true;
    state.pending = null;
    clearTimeout(state.waitTimer);
    resultCard.classList.remove('opacity-60');

    if (!response.ok) {
      if (fromForm) showEstimatorMessage(response.message);
      return;
    }
    state.route = { pickup: response.pickup, dropoff: response.dropoff, miles: response.miles };
    state.result = response;
    if (fromForm) state.estimatorShowsResult = true;
    paint();
  }

  // ---- Writing the answer into the screens --------------------------------------
  function setBars(bars, result) {
    const prep = (result.prep_min + result.prep_max) / 2;
    const transit = (result.transit_min + result.transit_max) / 2;
    const total = prep + transit + result.buffer;
    [prep, transit, result.buffer].forEach((minutes, index) => {
      if (bars[index]) bars[index].style.width = ((minutes / total) * 100).toFixed(2) + '%';
    });
  }

  function showEstimatorMessage(message) {
    state.estimatorShowsResult = false;
    const prep = SIZES[state.size].prep;
    $('eta-range').textContent = '—';
    $('eta-clock').textContent = message;
    $('prep-time').textContent = prep[0] + '–' + prep[1] + ' min';
    $('transit-time').textContent = '—';
    $('buffer-time').textContent = HANDOFF_MINUTES + ' min';
  }

  function paint() {
    const result = state.result;
    if (!result) return;
    const miles = result.miles.toFixed(1) + ' mi';
    const etaWindow = range(result.lower, result.upper);
    const clock = arrivalClock(result.estimate);
    const prep = range(result.prep_min, result.prep_max) + ' min';
    const transit = range(result.transit_min, result.transit_max) + ' min · ' + miles;
    const buffer = result.buffer + ' min';

    // Estimator screen.
    if (state.estimatorShowsResult) {
      $('eta-range').textContent = etaWindow;
      $('eta-clock').textContent = clock;
      $('prep-time').textContent = prep;
      $('transit-time').textContent = transit;
      $('buffer-time').textContent = buffer;
      setBars([$('bar-prep'), $('bar-transit'), $('bar-buffer')], result);
    }

    // Route timeline screen.
    const heading = routeView.querySelector('main h1');
    heading.textContent = streetAddress(result.pickup) + ' → ' + streetAddress(result.dropoff);
    heading.nextElementSibling.textContent = miles + ' · ' + SIZES[state.size].label;
    $('tl-eta-range').textContent = etaWindow;
    $('tl-eta-clock').textContent = clock;
    $('tl-prep').textContent = prep;
    $('tl-transit').textContent = transit;
    $('tl-buffer').textContent = buffer;
    $('tl-prep').closest('.flex-1').querySelector('p').textContent =
      SIZES[state.size].items + ' cooked, sealed, and staged for courier pickup.';
    $('tl-transit').closest('.flex-1').querySelector('p').textContent =
      'Travel from ' + streetName(result.pickup) + ' to ' + streetName(result.dropoff) + ' accounting for intersections.';
    setBars($('tl-eta-range').closest('article').querySelectorAll('[aria-hidden="true"] > div'), result);

    // The second chip in each group shows what the model says that choice changes.
    Object.keys(CONDITIONS).forEach((group) => {
      const label = chipsIn(group)[1].querySelector('span');
      label.textContent = label.textContent.replace(/\([^)]*\)/, '(' + signed(result.deltas[group]) + ' min)');
    });
  }

  // ---- Estimator screen controls ------------------------------------------------
  sizeChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      state.size = chip.getAttribute('data-size');
      selectChip(chip, sizeChips);
      if (!state.estimatorShowsResult) {
        const prep = SIZES[state.size].prep;
        $('prep-time').textContent = prep[0] + '–' + prep[1] + ' min';
      }
      requestEstimate(state.route, false);
    });
  });

  function useRoute(pickup, dropoff, miles) {
    pickupInput.value = pickup;
    dropoffInput.value = dropoff;
    requestEstimate({ pickup, dropoff, miles }, true);
  }

  presetButtons.forEach((button) => {
    button.addEventListener('click', () => {
      useRoute(button.dataset.presetPickup, button.dataset.presetDropoff, Number(button.dataset.presetMiles));
    });
  });

  $('nav-sample-btn').addEventListener('click', () => {
    useRoute('188 Bedford Ave, Williamsburg', '92 Crosby St, SoHo', 3.4);
  });

  $('swap-btn').addEventListener('click', () => {
    const pickup = dropoffInput.value;
    const dropoff = pickupInput.value;
    pickupInput.value = pickup;
    dropoffInput.value = dropoff;
    const miles = pickup.trim() && dropoff.trim() ? knownMiles(pickup, dropoff) : null;
    if (state.estimatorShowsResult && miles !== null) {
      requestEstimate({ pickup: pickup.trim(), dropoff: dropoff.trim(), miles }, true);
    }
  });

  $('reset-btn').addEventListener('click', () => {
    pickupInput.value = '';
    dropoffInput.value = '';
    state.requestId += 1; // any answer still on its way is ignored
    state.pending = null;
    clearTimeout(state.waitTimer);
    resultCard.classList.remove('opacity-60');
    showEstimatorMessage('Enter addresses');
  });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const pickup = pickupInput.value.trim();
    const dropoff = dropoffInput.value.trim();
    if (!pickup || !dropoff) {
      showEstimatorMessage('Enter addresses');
      return;
    }
    requestEstimate({ pickup, dropoff, miles: knownMiles(pickup, dropoff) }, true);
  });

  // ---- Route timeline screen controls -------------------------------------------
  conditionChips.forEach((chip) => {
    chip.addEventListener('click', () => {
      const group = chip.getAttribute('data-group');
      const chips = chipsIn(group);
      state.conditions[group] = chips.indexOf(chip);
      selectChip(chip, chips);
      requestEstimate(state.route, false);
    });
  });

  const copyButton = $('copy-summary-btn');
  copyButton.addEventListener('click', () => {
    const heading = routeView.querySelector('main h1');
    const summary = [
      'Minute estimate: ' + heading.textContent,
      heading.nextElementSibling.textContent,
      $('tl-eta-range').textContent + ' min door to door, arriving ' + $('tl-eta-clock').textContent,
    ].join(' · ');

    const label = copyButton.querySelector('span');
    const done = () => {
      label.textContent = 'Copied';
      setTimeout(() => { label.textContent = 'Copy summary'; }, 1500);
    };
    const fallback = () => {
      const box = document.createElement('textarea');
      box.value = summary;
      box.setAttribute('readonly', '');
      box.style.position = 'fixed';
      box.style.opacity = '0';
      document.body.appendChild(box);
      box.select();
      try { document.execCommand('copy'); } catch (_) { /* nothing more to try */ }
      box.remove();
      done();
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(summary).then(done, fallback);
    } else {
      fallback();
    }
  });

  // ---- Moving between the three screens -----------------------------------------
  function scrollToTop() {
    try {
      const page = window.parent.document;
      const main = page.querySelector('[data-testid="stMain"]') || page.scrollingElement;
      if (main) main.scrollTo(0, 0);
      window.parent.scrollTo(0, 0);
    } catch (_) {
      document.body.scrollIntoView();
    }
  }

  function reportHeight() {
    streamlit.setHeight(Math.ceil(document.documentElement.getBoundingClientRect().height));
  }

  let currentView = 'estimator';

  function setPageTitle() {
    try {
      if (window.parent.document.title !== TITLES[currentView]) window.parent.document.title = TITLES[currentView];
    } catch (_) {
      document.title = TITLES[currentView];
    }
  }

  // Streamlit puts its own page title back whenever it re-runs the app, so the
  // title of the visible screen is restored each time that happens.
  try {
    const titleElement = window.parent.document.querySelector('title');
    if (titleElement) new MutationObserver(setPageTitle).observe(titleElement, { childList: true, characterData: true, subtree: true });
  } catch (_) { /* the title simply stays as Streamlit sets it */ }

  // The design is three separate pages. To keep the browser's Back button and
  // refresh working the same way, the visible screen is kept in the address
  // bar as ?view=route or ?view=timing.
  function viewInAddressBar() {
    try {
      const view = new URLSearchParams(window.parent.location.search).get('view');
      return TITLES[view] ? view : 'estimator';
    } catch (_) {
      return 'estimator';
    }
  }

  function show(view, remember) {
    currentView = view;
    document.querySelectorAll('[data-view]').forEach((screen) => {
      screen.hidden = screen.dataset.view !== view;
    });
    if (remember && view !== viewInAddressBar()) {
      try {
        const address = new URL(window.parent.location.href);
        if (view === 'estimator') address.searchParams.delete('view');
        else address.searchParams.set('view', view);
        window.parent.history.pushState(null, '', address);
      } catch (_) { /* the address bar is out of reach; the screens still switch */ }
    }
    setPageTitle();
    reportHeight();
    scrollToTop();
  }

  try {
    window.parent.addEventListener('popstate', () => show(viewInAddressBar(), false));
  } catch (_) { /* Back and Forward fall back to the browser's default */ }

  // The design links its screens with file paths. Those links switch screens here.
  document.addEventListener('click', (event) => {
    const link = event.target.closest('a[href]');
    if (!link) return;
    const href = link.getAttribute('href');
    if (href === '#top') {
      event.preventDefault();
      scrollToTop();
      return;
    }
    const view = href.includes('LandingEstimator') ? 'estimator'
      : href.includes('RouteBreakdown') ? 'route'
        : href.includes('TimingFactors') ? 'timing'
          : null;
    if (view) {
      event.preventDefault();
      show(view, true);
    }
  });

  // ---- Start --------------------------------------------------------------------
  let started = false;
  window.addEventListener('message', (event) => {
    if (!event.data || event.data.type !== 'streamlit:render') return;
    const args = event.data.args || {};
    if (!started) {
      started = true;
      // The app sends the estimate for the pre-filled route with the first render.
      if (!args.response) requestEstimate(state.route, true);
    }
    receive(args.response);
    reportHeight();
  });

  if (window.ResizeObserver) new ResizeObserver(reportHeight).observe(document.body);
  window.addEventListener('load', reportHeight);
  if (viewInAddressBar() !== 'estimator') show(viewInAddressBar(), false);
  streamlit.ready();
  reportHeight();
})();
