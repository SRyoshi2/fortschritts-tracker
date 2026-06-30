<script>
  /** Ziel-Detailseite: Fortschritt tracken */
  import { onMount } from 'svelte'
  import { navigate, goals, selectedGoalId } from '../lib/store.js'
  import { api } from '../lib/api.js'
  import { showToast } from '../lib/toast.js'
  import ProgressBar from '../components/ProgressBar.svelte'

  let goal = null
  let progress = null
  let loading = true
  let deleting = false
  let newEntryNote = ''
  let todayEntry = null

  // Inline-Bearbeitung Checkliste
  let editingItemId = null
  let editingItemText = ''

  // Neues Checklisten-Item
  let newItemText = ''
  let addingItem = false

  // Zielanzahl bearbeiten (Counter)
  let editingTargetCount = false
  let targetCountDraft = 0

  const today = new Date().toISOString().split('T')[0]

  async function loadGoal() {
    loading = true
    try {
      goal = await api.goals.get($selectedGoalId)
      progress = await api.goals.progress($selectedGoalId)
      if (goal.goal_type === 'counter') {
        todayEntry = goal.counter_entries.find(e => e.entry_date === today) || null
        targetCountDraft = goal.target_count
      }
    } catch (e) {
      showToast(e.message, 'error')
      navigate('home')
    } finally {
      loading = false
    }
  }

  onMount(loadGoal)

  // ── Checkliste: abhaken ────────────────────────────────────────────────────

  async function toggleItem(item) {
    try {
      await api.items.update(goal.id, item.id, { completed: !item.completed })
      item.completed = !item.completed
      goal = { ...goal }
      progress = await api.goals.progress(goal.id)
      showToast(item.completed ? '✓ Aufgabe erledigt!' : 'Aufgabe als offen markiert.')
    } catch (e) {
      showToast(e.message, 'error')
    }
  }

  // ── Checkliste: inline bearbeiten ─────────────────────────────────────────

  function startEditItem(item) {
    editingItemId = item.id
    editingItemText = item.text
  }

  async function saveEditItem(item) {
    const trimmed = editingItemText.trim()
    if (!trimmed) { cancelEditItem(); return }
    if (trimmed === item.text) { cancelEditItem(); return }
    try {
      await api.items.update(goal.id, item.id, { text: trimmed })
      item.text = trimmed
      goal = { ...goal }
      showToast('Aufgabe aktualisiert.')
    } catch (e) {
      showToast(e.message, 'error')
    } finally {
      cancelEditItem()
    }
  }

  function cancelEditItem() {
    editingItemId = null
    editingItemText = ''
  }

  function handleItemKeydown(e, item) {
    if (e.key === 'Enter') saveEditItem(item)
    if (e.key === 'Escape') cancelEditItem()
  }

  // ── Checkliste: löschen ───────────────────────────────────────────────────

  async function deleteItem(item) {
    try {
      await api.items.delete(goal.id, item.id)
      goal.checklist_items = goal.checklist_items.filter(i => i.id !== item.id)
      goal = { ...goal }
      progress = await api.goals.progress(goal.id)
      showToast('Aufgabe gelöscht.')
    } catch (e) {
      showToast(e.message, 'error')
    }
  }

  // ── Checkliste: neues Item ────────────────────────────────────────────────

  async function addItem() {
    const trimmed = newItemText.trim()
    if (!trimmed) return
    addingItem = true
    try {
      const maxIndex = goal.checklist_items.reduce((m, i) => Math.max(m, i.order_index), -1)
      const item = await api.items.add(goal.id, { text: trimmed, order_index: maxIndex + 1 })
      goal.checklist_items = [...goal.checklist_items, item]
      goal = { ...goal }
      progress = await api.goals.progress(goal.id)
      newItemText = ''
      showToast('Aufgabe hinzugefügt.')
    } catch (e) {
      showToast(e.message, 'error')
    } finally {
      addingItem = false
    }
  }

  function handleNewItemKeydown(e) {
    if (e.key === 'Enter') addItem()
  }

  // ── Counter: Zielanzahl bearbeiten ────────────────────────────────────────

  async function saveTargetCount() {
    const val = parseInt(targetCountDraft)
    if (!val || val < 1) { editingTargetCount = false; return }
    if (val === goal.target_count) { editingTargetCount = false; return }
    try {
      await api.goals.update(goal.id, { target_count: val })
      goal.target_count = val
      goal = { ...goal }
      progress = await api.goals.progress(goal.id)
      showToast('Zielanzahl aktualisiert.')
    } catch (e) {
      showToast(e.message, 'error')
    } finally {
      editingTargetCount = false
    }
  }

  function handleTargetKeydown(e) {
    if (e.key === 'Enter') saveTargetCount()
    if (e.key === 'Escape') { editingTargetCount = false }
  }

  // ── Counter: Tagesziel buchen ─────────────────────────────────────────────

  async function bookToday() {
    try {
      const entry = await api.entries.add(goal.id, { entry_date: today, note: newEntryNote || null })
      goal.counter_entries = [...goal.counter_entries, entry]
      todayEntry = entry
      newEntryNote = ''
      progress = await api.goals.progress(goal.id)
      showToast('Tagesziel erfasst! 🎉')
    } catch (e) {
      showToast(e.message, 'error')
    }
  }

  async function removeToday() {
    if (!todayEntry) return
    try {
      await api.entries.delete(goal.id, todayEntry.id)
      goal.counter_entries = goal.counter_entries.filter(e => e.id !== todayEntry.id)
      todayEntry = null
      progress = await api.goals.progress(goal.id)
      showToast('Eintrag entfernt.')
    } catch (e) {
      showToast(e.message, 'error')
    }
  }

  // ── Ziel löschen ──────────────────────────────────────────────────────────

  async function deleteGoal() {
    if (!confirm(`Ziel "${goal.title}" wirklich löschen?`)) return
    deleting = true
    try {
      await api.goals.delete(goal.id)
      goals.update(g => g.filter(x => x.id !== goal.id))
      showToast('Ziel gelöscht.')
      navigate('home')
    } catch (e) {
      showToast(e.message, 'error')
      deleting = false
    }
  }

  function fmtDate(d) {
    return new Date(d).toLocaleDateString('de-DE', { day: '2-digit', month: 'long', year: 'numeric' })
  }

  $: daysRemaining = goal ? Math.max(0, Math.ceil((new Date(goal.end_date) - new Date()) / (1000 * 60 * 60 * 24))) : 0
  $: isExpired = goal ? new Date(goal.end_date) < new Date(new Date().toDateString()) : false
  $: sortedEntries = goal?.counter_entries
    ? [...goal.counter_entries].sort((a, b) => b.entry_date.localeCompare(a.entry_date))
    : []
  $: sortedItems = goal?.checklist_items
    ? [...goal.checklist_items].sort((a, b) => a.order_index - b.order_index)
    : []
</script>

<div class="detail-page">
  {#if loading}
    <div class="loading"><div class="spinner"></div></div>
  {:else if goal}

    <div class="page-header">
      <button class="btn btn-ghost btn-sm" on:click={() => navigate('home')}>← Zurück</button>
      <button class="btn btn-danger btn-sm" on:click={deleteGoal} disabled={deleting}>🗑 Löschen</button>
    </div>

    <!-- Ziel-Info -->
    <div class="goal-header card fade-in">
      <div class="goal-meta">
        <span class="badge badge-{goal.goal_type === 'checklist' ? 'checklist' : 'counter'}">
          {goal.goal_type === 'checklist' ? '☑ Checkliste' : '🔢 Anzahl-Tracker'}
        </span>
        <span class="date-range">{fmtDate(goal.start_date)} – {fmtDate(goal.end_date)}</span>
        {#if isExpired}
          <span class="badge" style="background:var(--danger-light);color:var(--danger);">Abgelaufen</span>
        {:else}
          <span class="days-left">{daysRemaining} {daysRemaining === 1 ? 'Tag' : 'Tage'} verbleibend</span>
        {/if}
      </div>

      <h1 class="goal-title">{goal.title}</h1>
      {#if goal.description}
        <p class="goal-desc">{goal.description}</p>
      {/if}

      {#if progress}
        <div class="progress-section">
          <div class="progress-numbers">
            {#if goal.goal_type === 'checklist'}
              <span class="progress-big">{progress.checklist_done}<small>/{progress.checklist_total}</small></span>
              <span class="progress-label">Aufgaben erledigt</span>
            {:else}
              <span class="progress-big">{progress.counter_current}<small>/{progress.counter_target}</small></span>
              <span class="progress-label">Tage erreicht</span>
            {/if}
            <span class="progress-percent" class:complete={progress.percent >= 100}>{progress.percent}%</span>
          </div>
          <ProgressBar percent={progress.percent} showLabel={false} />
        </div>
      {/if}
    </div>

    <!-- ── Checkliste ──────────────────────────────────────────────────────── -->
    {#if goal.goal_type === 'checklist'}
      <div class="card fade-in" style="margin-top:16px;">
        <h2 class="section-title">Aufgaben</h2>

        <ul class="checklist">
          {#each sortedItems as item (item.id)}
            <li class="checklist-item" class:done={item.completed}>
              <!-- Abhak-Button -->
              <button
                class="check-btn"
                class:checked={item.completed}
                on:click={() => toggleItem(item)}
                aria-label={item.completed ? 'Als offen markieren' : 'Als erledigt markieren'}
              >
                {#if item.completed}✓{/if}
              </button>

              <!-- Text: normal oder im Bearbeitungsmodus -->
              {#if editingItemId === item.id}
                <input
                  class="input item-edit-input"
                  bind:value={editingItemText}
                  on:keydown={(e) => handleItemKeydown(e, item)}
                  on:blur={() => saveEditItem(item)}
                  autofocus
                />
              {:else}
                <span
                  class="item-text"
                  title="Klicken zum Bearbeiten"
                  on:click={() => startEditItem(item)}
                  role="button"
                  tabindex="0"
                  on:keydown={(e) => e.key === 'Enter' && startEditItem(item)}
                >
                  {item.text}
                </span>
              {/if}

              <!-- Löschen-Button -->
              {#if editingItemId !== item.id}
                <button
                  class="item-delete-btn"
                  on:click={() => deleteItem(item)}
                  title="Aufgabe löschen"
                  aria-label="Aufgabe löschen"
                >✕</button>
              {/if}
            </li>
          {/each}
        </ul>

        <!-- Neue Aufgabe hinzufügen -->
        <div class="add-item-row">
          <input
            type="text"
            class="input"
            placeholder="Neue Aufgabe hinzufügen…"
            bind:value={newItemText}
            on:keydown={handleNewItemKeydown}
            disabled={addingItem}
          />
          <button
            class="btn btn-primary btn-sm"
            on:click={addItem}
            disabled={addingItem || !newItemText.trim()}
          >
            + Hinzufügen
          </button>
        </div>
      </div>
    {/if}

    <!-- ── Anzahl-Tracker ──────────────────────────────────────────────────── -->
    {#if goal.goal_type === 'counter'}
      <div class="card fade-in" style="margin-top:16px;">

        <!-- Zielanzahl anzeigen / bearbeiten -->
        <div class="counter-target-row">
          <h2 class="section-title" style="margin-bottom:0;">Zielanzahl</h2>
          {#if editingTargetCount}
            <div class="target-edit">
              <input
                type="number"
                class="input"
                style="width:80px;"
                min="1"
                bind:value={targetCountDraft}
                on:keydown={handleTargetKeydown}
                autofocus
              />
              <button class="btn btn-primary btn-sm" on:click={saveTargetCount}>✓</button>
              <button class="btn btn-ghost btn-sm" on:click={() => editingTargetCount = false}>✕</button>
            </div>
          {:else}
            <div class="target-display">
              <span class="target-value">{goal.target_count} Tage</span>
              <button class="btn btn-ghost btn-sm" on:click={() => { editingTargetCount = true; targetCountDraft = goal.target_count }}>
                ✏ Bearbeiten
              </button>
            </div>
          {/if}
        </div>

        <div style="margin-top:20px;">
          <h2 class="section-title">Tagesziel erfassen</h2>

          {#if todayEntry}
            <div class="today-done">
              <span>✅ Heute bereits erfasst</span>
              <button class="btn btn-ghost btn-sm" on:click={removeToday}>Rückgängig</button>
            </div>
          {:else if !isExpired}
            <div class="today-form">
              <input
                type="text"
                class="input"
                placeholder="Notiz (optional)"
                bind:value={newEntryNote}
              />
              <button class="btn btn-success" on:click={bookToday}>✓ Heute erfasst</button>
            </div>
          {/if}
        </div>

        <!-- Verlauf -->
        {#if sortedEntries.length > 0}
          <div class="entries-list">
            <h3 class="entries-title">Verlauf</h3>
            {#each sortedEntries as entry (entry.id)}
              <div class="entry-row">
                <span class="entry-date">{new Date(entry.entry_date).toLocaleDateString('de-DE')}</span>
                {#if entry.note}<span class="entry-note">{entry.note}</span>{/if}
              </div>
            {/each}
          </div>
        {/if}
      </div>
    {/if}
  {/if}
</div>

<style>
  .detail-page { max-width: 680px; margin: 0 auto; padding: 32px 20px; }

  .page-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:20px; }

  .loading { display:flex; justify-content:center; padding:80px; }
  .spinner {
    width:40px; height:40px;
    border:3px solid var(--border); border-top-color:var(--primary);
    border-radius:50%; animation:spin 0.8s linear infinite;
  }
  @keyframes spin { to { transform:rotate(360deg); } }

  .goal-meta { display:flex; flex-wrap:wrap; align-items:center; gap:10px; margin-bottom:12px; }
  .date-range { font-size:13px; color:var(--text-muted); }
  .days-left { font-size:13px; font-weight:600; color:var(--primary); }
  .goal-title { font-size:26px; font-weight:800; margin-bottom:8px; line-height:1.3; }
  .goal-desc { color:var(--text-muted); font-size:15px; margin-bottom:20px; }

  .progress-section { margin-top:20px; }
  .progress-numbers { display:flex; align-items:baseline; gap:12px; margin-bottom:10px; }
  .progress-big { font-size:36px; font-weight:800; color:var(--primary); line-height:1; }
  .progress-big small { font-size:20px; font-weight:600; color:var(--text-muted); }
  .progress-label { font-size:14px; color:var(--text-muted); flex:1; }
  .progress-percent { font-size:20px; font-weight:700; color:var(--primary); }
  .progress-percent.complete { color:var(--success); }

  .section-title {
    font-size:14px; font-weight:700; color:var(--text-muted);
    margin-bottom:16px; text-transform:uppercase; letter-spacing:0.05em;
  }

  /* Checkliste */
  .checklist { list-style:none; display:flex; flex-direction:column; gap:8px; }

  .checklist-item {
    display:flex; align-items:center; gap:10px;
    padding:10px 12px;
    background:var(--surface-2); border-radius:var(--radius-sm);
    transition:background 0.15s;
  }
  .checklist-item.done { opacity:0.6; }
  .checklist-item:hover .item-delete-btn { opacity:1; }

  .check-btn {
    width:24px; height:24px; border-radius:6px;
    border:2px solid var(--border); background:white;
    cursor:pointer; font-size:14px; font-weight:700; color:white;
    display:flex; align-items:center; justify-content:center;
    flex-shrink:0; transition:all 0.15s;
  }
  .check-btn.checked { background:var(--success); border-color:var(--success); }
  .check-btn:hover { border-color:var(--primary); }

  .item-text {
    flex:1; font-size:15px; color:var(--text);
    cursor:pointer; border-radius:4px; padding:2px 4px;
    transition:background 0.1s;
  }
  .item-text:hover { background:rgba(99,102,241,0.08); }
  .checklist-item.done .item-text { text-decoration:line-through; color:var(--text-muted); }

  .item-edit-input { flex:1; padding:4px 8px; font-size:15px; }

  .item-delete-btn {
    opacity:0; background:none; border:none; cursor:pointer;
    color:var(--text-muted); font-size:14px; padding:4px 6px;
    border-radius:4px; transition:all 0.15s; flex-shrink:0;
  }
  .item-delete-btn:hover { background:var(--danger-light); color:var(--danger); opacity:1; }

  .add-item-row {
    display:flex; gap:8px; align-items:center;
    margin-top:16px; padding-top:16px;
    border-top:1px solid var(--border);
  }
  .add-item-row .input { flex:1; }

  /* Counter */
  .counter-target-row {
    display:flex; align-items:center; justify-content:space-between; gap:16px;
    padding-bottom:16px; border-bottom:1px solid var(--border);
  }
  .target-display { display:flex; align-items:center; gap:10px; }
  .target-value { font-size:18px; font-weight:700; color:var(--text); }
  .target-edit { display:flex; align-items:center; gap:8px; }

  .today-done {
    display:flex; align-items:center; justify-content:space-between;
    background:var(--success-light); padding:14px 16px;
    border-radius:var(--radius-sm); color:#166534; font-weight:600;
  }
  .today-form { display:flex; gap:10px; align-items:center; }
  .today-form .input { flex:1; }

  .entries-list { margin-top:24px; }
  .entries-title {
    font-size:13px; font-weight:700; color:var(--text-muted);
    margin-bottom:12px; text-transform:uppercase; letter-spacing:0.05em;
  }
  .entry-row {
    display:flex; align-items:center; gap:12px;
    padding:10px 0; border-bottom:1px solid var(--border);
  }
  .entry-row:last-child { border-bottom:none; }
  .entry-date { font-size:14px; font-weight:600; color:var(--text); min-width:100px; }
  .entry-note { font-size:14px; color:var(--text-muted); }

  @media (max-width: 480px) {
    .today-form { flex-direction:column; }
    .today-form .btn { width:100%; justify-content:center; }
    .counter-target-row { flex-direction:column; align-items:flex-start; }
    .add-item-row { flex-direction:column; }
    .add-item-row .btn { width:100%; justify-content:center; }
  }
</style>
