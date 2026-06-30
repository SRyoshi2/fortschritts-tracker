<script>
  /** Formular: Neues Ziel erstellen */
  import { navigate, goals } from '../lib/store.js'
  import { api } from '../lib/api.js'
  import { showToast } from '../lib/toast.js'

  // Formular-Zustand
  let title = ''
  let description = ''
  let goalType = 'checklist'
  let startDate = new Date().toISOString().split('T')[0]
  let endDate = ''
  let targetCount = 7
  let reminderDaysBefore = 1

  // Checklisten-Items
  let checklistItems = [{ text: '' }]

  let submitting = false
  let errors = {}

  function addItem() {
    checklistItems = [...checklistItems, { text: '' }]
  }

  function removeItem(index) {
    checklistItems = checklistItems.filter((_, i) => i !== index)
  }

  function validate() {
    errors = {}
    if (!title.trim()) errors.title = 'Bitte einen Titel eingeben.'
    if (!startDate) errors.startDate = 'Startdatum erforderlich.'
    if (!endDate) errors.endDate = 'Enddatum erforderlich.'
    if (endDate && startDate && endDate < startDate) errors.endDate = 'Enddatum muss nach dem Startdatum liegen.'
    if (goalType === 'checklist') {
      const validItems = checklistItems.filter(i => i.text.trim())
      if (validItems.length === 0) errors.items = 'Mindestens eine Aufgabe eingeben.'
    }
    if (goalType === 'counter' && (!targetCount || targetCount < 1)) {
      errors.targetCount = 'Bitte eine Zielanzahl eingeben.'
    }
    return Object.keys(errors).length === 0
  }

  async function handleSubmit() {
    if (!validate()) return
    submitting = true

    try {
      const payload = {
        title: title.trim(),
        description: description.trim() || null,
        goal_type: goalType,
        start_date: startDate,
        end_date: endDate,
        reminder_days_before: reminderDaysBefore,
        checklist_items: goalType === 'checklist'
          ? checklistItems.filter(i => i.text.trim()).map((i, idx) => ({ text: i.text.trim(), order_index: idx }))
          : [],
        target_count: goalType === 'counter' ? Number(targetCount) : null,
      }

      const newGoal = await api.goals.create(payload)
      goals.update(g => [newGoal, ...g])
      showToast('Ziel wurde erstellt! 🎯')
      navigate('detail', newGoal.id)
    } catch (e) {
      showToast(e.message, 'error')
    } finally {
      submitting = false
    }
  }
</script>

<div class="create-page">
  <div class="page-header">
    <button class="btn btn-ghost btn-sm" on:click={() => navigate('home')}>← Zurück</button>
    <h1>Neues Ziel erstellen</h1>
  </div>

  <form class="card form" on:submit|preventDefault={handleSubmit}>

    <!-- Zeitraum -->
    <div class="form-row two-col">
      <div class="form-group">
        <label class="label" for="startDate">Startdatum</label>
        <input id="startDate" type="date" class="input" bind:value={startDate} />
        {#if errors.startDate}<span class="error">{errors.startDate}</span>{/if}
      </div>
      <div class="form-group">
        <label class="label" for="endDate">Enddatum</label>
        <input id="endDate" type="date" class="input" bind:value={endDate} min={startDate} />
        {#if errors.endDate}<span class="error">{errors.endDate}</span>{/if}
      </div>
    </div>

    <!-- Titel -->
    <div class="form-group">
      <label class="label" for="title">Titel des Ziels</label>
      <input
        id="title"
        type="text"
        class="input"
        placeholder="z.B. Diese Woche achte ich auf gute Ernährung"
        bind:value={title}
        maxlength="200"
      />
      {#if errors.title}<span class="error">{errors.title}</span>{/if}
    </div>

    <!-- Beschreibung -->
    <div class="form-group">
      <label class="label" for="description">Beschreibung <span class="optional">(optional)</span></label>
      <textarea
        id="description"
        class="input"
        placeholder="Kurze Beschreibung des Ziels…"
        bind:value={description}
        rows="3"
      ></textarea>
    </div>

    <!-- Zieltyp -->
    <div class="form-group">
      <span class="label">Zieltyp</span>
      <div class="type-selector">
        <button
          type="button"
          class="type-btn"
          class:active={goalType === 'checklist'}
          on:click={() => goalType = 'checklist'}
        >
          <span class="type-icon">☑</span>
          <span class="type-label">Checkliste</span>
          <span class="type-desc">Einzelne Aufgaben abhaken</span>
        </button>
        <button
          type="button"
          class="type-btn"
          class:active={goalType === 'counter'}
          on:click={() => goalType = 'counter'}
        >
          <span class="type-icon">🔢</span>
          <span class="type-label">Anzahl-Tracker</span>
          <span class="type-desc">Tagesziel täglich erfassen</span>
        </button>
      </div>
    </div>

    <!-- Checkliste: Items -->
    {#if goalType === 'checklist'}
      <div class="form-group">
        <span class="label">Aufgaben</span>
        {#each checklistItems as item, i}
          <div class="item-row">
            <input
              type="text"
              class="input"
              placeholder="Aufgabe {i + 1}"
              bind:value={item.text}
            />
            {#if checklistItems.length > 1}
              <button type="button" class="btn btn-ghost btn-sm remove-btn" on:click={() => removeItem(i)}>✕</button>
            {/if}
          </div>
        {/each}
        {#if errors.items}<span class="error">{errors.items}</span>{/if}
        <button type="button" class="btn btn-ghost btn-sm add-btn" on:click={addItem}>
          + Aufgabe hinzufügen
        </button>
      </div>
    {/if}

    <!-- Counter: Zielanzahl -->
    {#if goalType === 'counter'}
      <div class="form-group">
        <label class="label" for="targetCount">Zielanzahl (Tage / Einheiten)</label>
        <input
          id="targetCount"
          type="number"
          class="input"
          style="max-width: 160px"
          min="1"
          bind:value={targetCount}
        />
        {#if errors.targetCount}<span class="error">{errors.targetCount}</span>{/if}
        <p class="hint">z.B. 7 = Ziel an 7 Tagen im Zeitraum erreichen</p>
      </div>
    {/if}

    <!-- Erinnerung -->
    <div class="form-group">
      <label class="label" for="reminder">Erinnerungsmail senden</label>
      <div style="display:flex; align-items:center; gap:10px;">
        <input
          id="reminder"
          type="number"
          class="input"
          style="max-width: 80px"
          min="0"
          max="30"
          bind:value={reminderDaysBefore}
        />
        <span style="color: var(--text-muted); font-size:14px;">Tage vor Ablauf</span>
      </div>
      <p class="hint">Setzt SMTP-Konfiguration in den Einstellungen voraus.</p>
    </div>

    <!-- Submit -->
    <div class="form-actions">
      <button type="button" class="btn btn-ghost" on:click={() => navigate('home')}>Abbrechen</button>
      <button type="submit" class="btn btn-primary btn-lg" disabled={submitting}>
        {submitting ? 'Wird erstellt…' : '🎯 Ziel erstellen'}
      </button>
    </div>
  </form>
</div>

<style>
  .create-page {
    max-width: 680px;
    margin: 0 auto;
    padding: 32px 20px;
  }
  .page-header {
    margin-bottom: 24px;
  }
  .page-header h1 {
    font-size: 26px;
    font-weight: 800;
    margin-top: 12px;
  }
  .form { display: flex; flex-direction: column; gap: 24px; }
  .form-group { display: flex; flex-direction: column; gap: 8px; }
  .form-row.two-col {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 16px;
  }
  .optional { font-weight: 400; color: var(--text-muted); text-transform: none; letter-spacing: 0; }
  .error { font-size: 13px; color: var(--danger); }
  .hint { font-size: 13px; color: var(--text-muted); }

  .type-selector {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 12px;
  }
  .type-btn {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 6px;
    padding: 20px 16px;
    border-radius: var(--radius);
    border: 2px solid var(--border);
    background: var(--surface);
    cursor: pointer;
    transition: all 0.15s ease;
  }
  .type-btn:hover { border-color: var(--primary); background: var(--primary-light); }
  .type-btn.active { border-color: var(--primary); background: var(--primary-light); }
  .type-icon { font-size: 28px; }
  .type-label { font-size: 15px; font-weight: 700; color: var(--text); }
  .type-desc { font-size: 12px; color: var(--text-muted); text-align: center; }

  .item-row {
    display: flex;
    gap: 8px;
    align-items: center;
    margin-bottom: 8px;
  }
  .item-row .input { flex: 1; }
  .remove-btn { color: var(--danger); flex-shrink: 0; }
  .add-btn { align-self: flex-start; margin-top: 4px; }

  .form-actions {
    display: flex;
    justify-content: flex-end;
    gap: 12px;
    padding-top: 8px;
    border-top: 1px solid var(--border);
  }

  @media (max-width: 480px) {
    .form-row.two-col { grid-template-columns: 1fr; }
    .type-selector { grid-template-columns: 1fr; }
    .form-actions { flex-direction: column-reverse; }
  }
</style>
