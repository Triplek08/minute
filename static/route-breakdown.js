(() => {
  const chips = document.querySelectorAll('.cond-chip');
  const copyButton = document.getElementById('copy-summary-btn');
  const routeTitle = document.querySelector('main h1');
  const routeMeta = routeTitle?.nextElementSibling;
  const etaRange = document.getElementById('tl-eta-range');
  const etaClock = document.getElementById('tl-eta-clock');
  const prepLabel = document.getElementById('tl-prep');
  const transitLabel = document.getElementById('tl-transit');

  function selectChip(chip) {
    const group = chip.dataset.group;
    document.querySelectorAll(`.cond-chip[data-group="${group}"]`).forEach((item) => {
      const selected = item === chip;
      item.setAttribute('aria-pressed', String(selected));
      item.setAttribute('data-component-id', selected ? 'chip-filter-selected' : 'chip-filter');
      item.classList.toggle('bg-light-primary', selected);
      item.classList.toggle('text-light-on-primary', selected);
      item.classList.toggle('border-light-primary', selected);
      item.classList.toggle('bg-light-surface', !selected);
      item.classList.toggle('text-light-on-surface', !selected);
      item.classList.toggle('border-light-outline-variant', !selected);
    });
  }

  function getSavedState() {
    try {
      return JSON.parse(localStorage.getItem('minuteLastEstimate') || 'null');
    } catch {
      return null;
    }
  }

  function selectedFeatures(base) {
    const inputs = { ...base };
    const courier = document.querySelector('.cond-chip[data-group="courier"][aria-pressed="true"]')?.textContent || '';
    const window = document.querySelector('.cond-chip[data-group="window"][aria-pressed="true"]')?.textContent || '';
    const weather = document.querySelector('.cond-chip[data-group="weather"][aria-pressed="true"]')?.textContent || '';
    inputs.Vehicle_Type = courier.includes('Car') ? 'Car' : 'Bike';
    inputs.Time_of_Day = window.includes('Off-peak') ? 'Afternoon' : 'Evening';
    inputs.Traffic_Level = inputs.Time_of_Day === 'Evening' ? 'High' : 'Low';
    inputs.Weather = weather.includes('Rain') ? 'Rainy' : 'Clear';
    return inputs;
  }

  async function recalculate() {
    const saved = getSavedState() || {
      miles: 2.1,
      size: 'medium',
      prepRange: { min: 12, max: 15 },
      pickup: '742 Valencia St, Mission',
      dropoff: '415 Howard St, SoMa',
    };
    const base = saved?.inputs || {
      Distance_km: 3.38,
      Preparation_Time_min: 14,
      Courier_Experience_yrs: 3,
      Weather: 'Clear',
      Traffic_Level: 'High',
      Time_of_Day: 'Evening',
      Vehicle_Type: 'Bike',
    };
    const inputs = selectedFeatures(base);
    try {
      const response = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inputs),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'The model could not make an estimate.');
      etaRange.textContent = `${result.lower_minutes}–${result.upper_minutes}`;
      etaClock.textContent = `~${new Date(Date.now() + result.estimate_minutes * 60000).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}`;
      const prep = saved?.prepRange || { min: 12, max: 15 };
      const transitMid = Math.max(1, Math.round(result.estimate_minutes - inputs.Preparation_Time_min - 3));
      prepLabel.textContent = `${prep.min}–${prep.max} min`;
      transitLabel.textContent = `${transitMid} min · ${(inputs.Distance_km / 1.60934).toFixed(1)} mi`;
      if (routeTitle && saved) routeTitle.textContent = `${saved.pickup} → ${saved.dropoff}`;
      if (routeMeta && saved) routeMeta.textContent = `${saved.miles.toFixed(1)} mi · ${saved.size} order`;
      let note = document.getElementById('model-window-note');
      if (!note) {
        note = document.createElement('p');
        note.id = 'model-window-note';
        note.className = 'font-body text-body-md text-light-secondary';
        note.setAttribute('aria-live', 'polite');
        document.querySelector('#tl-eta-range')?.closest('article')?.append(note);
      }
      note.textContent = `Range uses the model’s ${result.test_mae_minutes}-minute average test error; it is not a guaranteed arrival time.`;
      saved.inputs = inputs;
      saved.result = result;
      localStorage.setItem('minuteLastEstimate', JSON.stringify(saved));
    } catch (error) {
      let notice = document.getElementById('route-error');
      if (!notice) {
        notice = document.createElement('p');
        notice.id = 'route-error';
        notice.className = 'font-body text-body-md text-light-error';
        notice.setAttribute('role', 'alert');
        etaRange?.closest('article')?.append(notice);
      }
      notice.textContent = error.message;
    }
  }

  chips.forEach((chip) => chip.addEventListener('click', () => {
    selectChip(chip);
    recalculate();
  }));

  copyButton?.addEventListener('click', async () => {
    const saved = getSavedState();
    const summary = `${routeTitle?.textContent || 'Delivery route'}: ${etaRange?.textContent || '—'} min. ${routeMeta?.textContent || ''}`;
    try {
      await navigator.clipboard.writeText(summary);
      const label = copyButton.querySelector('span');
      if (label) {
        label.textContent = 'Copied';
        setTimeout(() => { label.textContent = 'Copy summary'; }, 1500);
      }
    } catch {
      window.prompt('Copy this estimate summary:', summary);
    }
  });

  const saved = getSavedState();
  if (saved?.inputs) {
    const conditions = {
      courier: saved.inputs.Vehicle_Type === 'Car' ? 1 : 0,
      window: saved.inputs.Time_of_Day === 'Afternoon' ? 1 : 0,
      weather: saved.inputs.Weather === 'Rainy' ? 1 : 0,
    };
    Object.entries(conditions).forEach(([group, position]) => {
      const choices = document.querySelectorAll(`.cond-chip[data-group="${group}"]`);
      if (choices[position]) selectChip(choices[position]);
    });
  }
  recalculate();
})();
