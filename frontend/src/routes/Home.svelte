<script>
  /** Startseite – Übersicht aller Ziele */
  import { onMount } from 'svelte'
  import { goals, navigate } from '../lib/store.js'
  import { api } from '../lib/api.js'
  import GoalCard from '../components/GoalCard.svelte'

  let loading = true
  let error = null

  onMount(async () => {
    try {
      const data = await api.goals.list()
      goals.set(data)
    } catch (e) {
      error = e.message
    } finally {
      loading = false
    }
  })

  // Ziele in aktiv und abgelaufen aufteilen
  $: activeGoals = $goals.filter(g => new Date(g.end_date) >= new Date(new Date().toDateString()))
  $: expiredGoals = $goals.filter(g => new Date(g.end_date) < new Date(new Date().toDateString()))
</script>

<div class="home">
  <!-- Hero-Bereich mit "Neues Ziel"-Button -->
  <div class="hero">
    <div class="hero-text">
      <h1>Deine Ziele</h1>
      <p>Verfolge deinen Fortschritt und erreiche deine Ziele Schritt für Schritt.</p>
    </div>
    <button class="btn btn-primary btn-lg" on:click={() => navigate('create')}>
      <span style="font-size:18px">+</span> Neues Ziel
    </button>
  </div>

  {#if loading}
    <div class="loading">
      <div class="spinner"></div>
      <p>Lade Ziele…</p>
    </div>
  {:else if error}
    <div class="error-box card">
      <p>⚠️ {error}</p>
    </div>
  {:else if $goals.length === 0}
    <!-- Leerer Zustand -->
    <div class="empty-state card">
      <div class="empty-icon">🎯</div>
      <h2>Noch keine Ziele</h2>
      <p>Erstelle dein erstes Ziel und beginne, deinen Fortschritt zu tracken.</p>
      <button class="btn btn-primary btn-lg" on:click={() => navigate('create')}>
        Erstes Ziel erstellen
      </button>
    </div>
  {:else}
    <!-- Aktive Ziele -->
    {#if activeGoals.length > 0}
      <section>
        <h2 class="section-title">Aktive Ziele ({activeGoals.length})</h2>
        <div class="goals-grid">
          {#each activeGoals as goal (goal.id)}
            <GoalCard {goal} />
          {/each}
        </div>
      </section>
    {/if}

    <!-- Abgelaufene Ziele -->
    {#if expiredGoals.length > 0}
      <section>
        <h2 class="section-title" style="color: var(--text-muted);">Abgelaufen ({expiredGoals.length})</h2>
        <div class="goals-grid">
          {#each expiredGoals as goal (goal.id)}
            <GoalCard {goal} />
          {/each}
        </div>
      </section>
    {/if}
  {/if}
</div>

<style>
  .home {
    max-width: 900px;
    margin: 0 auto;
    padding: 32px 20px;
  }

  .hero {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    margin-bottom: 40px;
    flex-wrap: wrap;
  }

  .hero-text h1 {
    font-size: 32px;
    font-weight: 800;
    color: var(--text);
    line-height: 1.2;
  }

  .hero-text p {
    font-size: 16px;
    color: var(--text-muted);
    margin-top: 6px;
  }

  .section-title {
    font-size: 16px;
    font-weight: 700;
    color: var(--text);
    margin-bottom: 16px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
  }

  section {
    margin-bottom: 40px;
  }

  .goals-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 16px;
  }

  .loading {
    text-align: center;
    padding: 60px 20px;
    color: var(--text-muted);
  }

  .spinner {
    width: 40px;
    height: 40px;
    border: 3px solid var(--border);
    border-top-color: var(--primary);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin: 0 auto 16px;
  }

  @keyframes spin { to { transform: rotate(360deg); } }

  .error-box { color: var(--danger); }

  .empty-state {
    text-align: center;
    padding: 60px 40px;
    max-width: 400px;
    margin: 0 auto;
  }
  .empty-icon { font-size: 56px; margin-bottom: 16px; }
  .empty-state h2 { font-size: 22px; margin-bottom: 8px; }
  .empty-state p { color: var(--text-muted); margin-bottom: 24px; }

  @media (max-width: 640px) {
    .hero { flex-direction: column; align-items: flex-start; }
    .hero-text h1 { font-size: 26px; }
    .goals-grid { grid-template-columns: 1fr; }
  }
</style>
