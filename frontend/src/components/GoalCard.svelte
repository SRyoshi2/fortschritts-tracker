<script>
  /** Ziel-Card für die Startseite */
  import { onMount } from 'svelte'
  import { navigate } from '../lib/store.js'
  import { api } from '../lib/api.js'
  import ProgressBar from './ProgressBar.svelte'

  export let goal

  let progress = null

  onMount(async () => {
    try {
      progress = await api.goals.progress(goal.id)
    } catch (e) {
      console.error('Fortschritt laden fehlgeschlagen', e)
    }
  })

  // Verbleibende Tage berechnen
  $: daysRemaining = Math.max(0, Math.ceil((new Date(goal.end_date) - new Date()) / (1000 * 60 * 60 * 24)))
  $: isExpired = daysRemaining === 0 && new Date(goal.end_date) < new Date()

  // Fortschritts-Label
  $: progressLabel = progress
    ? goal.goal_type === 'checklist'
      ? `${progress.checklist_done}/${progress.checklist_total} Aufgaben`
      : `${progress.counter_current}/${progress.counter_target} Tage`
    : '…'
</script>

<button
  class="goal-card card fade-in"
  on:click={() => navigate('detail', goal.id)}
>
  <div class="card-header">
    <div>
      <span class="badge badge-{goal.goal_type === 'checklist' ? 'checklist' : 'counter'}">
        {goal.goal_type === 'checklist' ? '☑ Checkliste' : '🔢 Anzahl-Tracker'}
      </span>
      {#if progress?.percent >= 100}
        <span class="badge badge-done" style="margin-left:6px;">✓ Erledigt</span>
      {/if}
    </div>
    <span class="days-badge" class:expired={isExpired}>
      {#if isExpired}
        Abgelaufen
      {:else}
        {daysRemaining} {daysRemaining === 1 ? 'Tag' : 'Tage'} verbleibend
      {/if}
    </span>
  </div>

  <h3 class="card-title">{goal.title}</h3>
  {#if goal.description}
    <p class="card-desc">{goal.description}</p>
  {/if}

  <div class="card-footer">
    <ProgressBar percent={progress?.percent ?? 0} />
    <div class="progress-meta">
      <span>{progressLabel}</span>
      <span>{new Date(goal.start_date).toLocaleDateString('de-DE')} – {new Date(goal.end_date).toLocaleDateString('de-DE')}</span>
    </div>
  </div>
</button>

<style>
  .goal-card {
    width: 100%;
    text-align: left;
    cursor: pointer;
    transition: transform 0.15s ease, box-shadow 0.15s ease;
    border: 1px solid var(--border);
  }
  .goal-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
    border-color: var(--primary);
  }
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 12px;
  }
  .days-badge {
    font-size: 12px;
    font-weight: 600;
    color: var(--text-muted);
    white-space: nowrap;
  }
  .days-badge.expired {
    color: var(--danger);
  }
  .card-title {
    font-size: 18px;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 6px;
    line-height: 1.3;
  }
  .card-desc {
    font-size: 14px;
    color: var(--text-muted);
    margin-bottom: 16px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .card-footer {
    margin-top: 16px;
  }
  .progress-meta {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: var(--text-muted);
    margin-top: 4px;
  }
</style>
