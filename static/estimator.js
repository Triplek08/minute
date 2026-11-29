(() => {
  const form = document.getElementById('estimator-form');
  const pickupInput = document.getElementById('pickup-input');
  const dropoffInput = document.getElementById('dropoff-input');
  const resultCard = document.getElementById('result-card');
  const errorEl = document.getElementById('estimate-error');
  const submitButton = document.getElementById('calculate-btn');
  const sizeChips = document.querySelectorAll('.size-chip');
  const presetButtons = document.querySelectorAll('.preset-route-btn');
  const sizeRanges = {
    small: { min: 8, max: 10 },
    medium: { min: 12, max: 15 },
    large: { min: 18, max: 22 },
  };
  let orderSize = 'medium';
  let miles = 2.1;
  let routeWasEdited = false;

  function displayArrival(minutes) {
    const arrival = new Date(Date.now() + minutes * 60000);
    return `~${arrival.toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' })}`;
  }

  function approximateMilesFromAddressText(pickup, dropoff) {
    const text = `${pickup}|${dropoff}`.trim();
    if (!text) return 2.1;
    let hash = 0;
    for (let i = 0; i < text.length; i += 1) {
      hash = (hash * 31 + text.charCodeAt(i)) % 45;
    }
    return Number((1.1 + hash / 10).toFixed(1));
  }

  function activeFeatures(routeMiles, range) {
    return {
      Distance_km: Number((routeMiles * 1.60934).toFixed(2)),
      Preparation_Time_min: Math.round((range.min + range.max) / 2),
      Courier_Experience_yrs: 3,
      Weather: 'Clear',
      Traffic_Level: 'Medium',
      Time_of_Day: 'Evening',
      Vehicle_Type: 'Bike',
    };
  }

  function setSelectedChip(chip) {
    const selected = chip.getAttribute('data-size') !== null;
    const group = selected ? '.size-chip' : `.cond-chip[data-group="${chip.dataset.group}"]`;
    document.querySelectorAll(group).forEach((item) => {
      const active = item === chip;
      item.setAttribute('aria-pressed', String(active));
      item.setAttribute('data-component-id', active ? 'chip-filter-selected' : 'chip-filter');
      item.classList.toggle('bg-light-primary', active);
      item.classList.toggle('text-light-on-primary', active);
      item.classList.toggle('border-light-primary', active);
      item.classList.toggle('bg-light-surface', !active);
      item.classList.toggle('text-light-on-surface', !active);
      item.classList.toggle('border-light-outline-variant', !active);
    });
  }

  function applyConditions(inputs) {
    const choices = {
      courier: inputs.Vehicle_Type === 'Car' ? 1 : 0,
      window: inputs.Time_of_Day === 'Afternoon' ? 1 : 0,
      weather: inputs.Weather === 'Rainy' ? 1 : 0,
    };
    Object.entries(choices).forEach(([group, position]) => {
      const chips = document.querySelectorAll(`.cond-chip[data-group="${group}"]`);
      if (chips[position]) setSelectedChip(chips[position]);
    });
  }

  async function requestEstimate(routeMiles = miles) {
    const pickup = pickupInput.value.trim();
    const dropoff = dropoffInput.value.trim();
    if (!pickup || !dropoff) {
      errorEl.textContent = 'Enter both the pickup and drop-off addresses.';
      errorEl.hidden = false;
      return;
    }

    const range = sizeRanges[orderSize];
    const inputs = activeFeatures(routeMiles, range);
    const savedInputs = JSON.parse(localStorage.getItem('minuteLastEstimate') || 'null')?.inputs;
    const vehicleChip = document.querySelector('.cond-chip[data-group="courier"][aria-pressed="true"]');
    const windowChip = document.querySelector('.cond-chip[data-group="window"][aria-pressed="true"]');
    const weatherChip = document.querySelector('.cond-chip[data-group="weather"][aria-pressed="true"]');
    inputs.Vehicle_Type = vehicleChip ? (vehicleChip.textContent.includes('Car') ? 'Car' : 'Bike') : (savedInputs?.Vehicle_Type || 'Bike');
    inputs.Time_of_Day = windowChip ? (windowChip.textContent.includes('Off-peak') ? 'Afternoon' : 'Evening') : (savedInputs?.Time_of_Day || 'Evening');
    inputs.Traffic_Level = windowChip ? (inputs.Time_of_Day === 'Evening' ? 'High' : 'Low') : (savedInputs?.Traffic_Level || 'High');
    inputs.Weather = weatherChip ? (weatherChip.textContent.includes('Rain') ? 'Rainy' : 'Clear') : (savedInputs?.Weather || 'Clear');

    errorEl.hidden = true;
    resultCard.classList.add('opacity-60');
    submitButton.disabled = true;
    const buttonLabel = submitButton.querySelector('[data-design-text-token="label-lg"]');
    if (buttonLabel) buttonLabel.textContent = 'Calculating…';

    try {
      const response = await fetch('/api/predict', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inputs),
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'The model could not make an estimate.');

      const midpointPrep = inputs.Preparation_Time_min;
      const buffer = 3;
      const transitLow = Math.max(1, result.lower_minutes - midpointPrep - buffer);
      const transitHigh = Math.max(transitLow, result.upper_minutes - midpointPrep - buffer);
      document.getElementById('eta-range').textContent = `${result.lower_minutes}–${result.upper_minutes}`;
      document.getElementById('eta-clock').textContent = displayArrival(result.estimate_minutes);
      document.getElementById('prep-time').textContent = `${range.min}–${range.max} min`;
      document.getElementById('transit-time').textContent = `${transitLow}–${transitHigh} min · ${routeMiles.toFixed(1)} mi`;
      document.getElementById('buffer-time').textContent = `${buffer} min`;
      let modelNote = document.getElementById('model-window-note');
      if (!modelNote) {
        modelNote = document.createElement('p');
        modelNote.id = 'model-window-note';
        modelNote.className = 'font-body text-body-md text-light-secondary';
        modelNote.setAttribute('aria-live', 'polite');
        resultCard.append(modelNote);
      }
      modelNote.textContent = `The range is based on the model’s ${result.test_mae_minutes}-minute average test error. It is not a guaranteed arrival time.`;

      localStorage.setItem('minuteLastEstimate', JSON.stringify({
        inputs,
        result,
        miles: routeMiles,
        size: orderSize,
        prepRange: range,
        pickup,
        dropoff,
      }));
    } catch (error) {
      errorEl.textContent = error.message;
      errorEl.hidden = false;
    } finally {
      resultCard.classList.remove('opacity-60');
      submitButton.disabled = false;
      if (buttonLabel) buttonLabel.textContent = 'Estimate delivery';
    }
  }

  sizeChips.forEach((chip) => chip.addEventListener('click', () => {
    orderSize = chip.dataset.size;
    setSelectedChip(chip);
  }));

  document.querySelectorAll('.cond-chip').forEach((chip) => chip.addEventListener('click', () => {
    setSelectedChip(chip);
  }));

  presetButtons.forEach((button) => button.addEventListener('click', () => {
    pickupInput.value = button.dataset.presetPickup;
    dropoffInput.value = button.dataset.presetDropoff;
    miles = Number(button.dataset.presetMiles);
    routeWasEdited = false;
  }));

  [pickupInput, dropoffInput].forEach((input) => input.addEventListener('input', () => {
    routeWasEdited = true;
  }));

  document.getElementById('nav-sample-btn')?.addEventListener('click', () => {
    const sample = document.querySelector('.preset-route-btn[data-preset-miles="3.4"]');
    if (sample) sample.click();
  });

  document.getElementById('swap-btn').addEventListener('click', () => {
    [pickupInput.value, dropoffInput.value] = [dropoffInput.value, pickupInput.value];
  });

  document.getElementById('reset-btn').addEventListener('click', () => {
    form.reset();
    orderSize = 'medium';
    miles = 2.1;
    routeWasEdited = false;
    setSelectedChip(document.querySelector('.size-chip[data-size="medium"]'));
    document.getElementById('eta-range').textContent = '—';
    document.getElementById('eta-clock').textContent = 'Enter addresses';
    document.getElementById('prep-time').textContent = '12–15 min';
    document.getElementById('transit-time').textContent = '—';
    document.getElementById('buffer-time').textContent = '3 min';
    errorEl.hidden = true;
  });

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    if (routeWasEdited) miles = approximateMilesFromAddressText(pickupInput.value, dropoffInput.value);
    requestEstimate(miles);
  });

  const previous = JSON.parse(localStorage.getItem('minuteLastEstimate') || 'null');
  if (previous) {
    pickupInput.value = previous.pickup || pickupInput.value;
    dropoffInput.value = previous.dropoff || dropoffInput.value;
    miles = previous.miles || miles;
    orderSize = previous.size || orderSize;
    const chip = document.querySelector(`.size-chip[data-size="${orderSize}"]`);
    if (chip) setSelectedChip(chip);
    applyConditions(previous.inputs || activeFeatures(miles, sizeRanges[orderSize]));
    requestEstimate(miles);
  }
})();
