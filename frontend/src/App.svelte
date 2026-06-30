<script>
  /** Root-Komponente – Auth-Check, Navigation und Layout */
  import { onMount } from 'svelte'
  import { currentPage, navigate, isAuthenticated, currentUser } from './lib/store.js'
  import { api } from './lib/api.js'
  import { showToast } from './lib/toast.js'
  import Toast from './components/Toast.svelte'
  import Login from './routes/Login.svelte'
  import Home from './routes/Home.svelte'
  import CreateGoal from './routes/CreateGoal.svelte'
  import GoalDetail from './routes/GoalDetail.svelte'
  import Settings from './routes/Settings.svelte'

  let authChecked = false

  // Beim Start prüfen ob bereits eine gültige Session existiert
  onMount(async () => {
    try {
      const data = await api.auth.me()
      currentUser.set(data.username)
      isAuthenticated.set(true)
    } catch {
      isAuthenticated.set(false)
    } finally {
      authChecked = true
    }
  })

  function handleLoggedIn(event) {
    currentUser.set(event.detail.username)
    isAuthenticated.set(true)
  }

  async function handleLogout() {
    try {
      await api.auth.logout()
    } catch { /* ignorieren */ }
    currentUser.set(null)
    isAuthenticated.set(false)
    showToast('Erfolgreich ausgeloggt.')
  }
</script>

{#if !authChecked}
  <!-- Kurzes Laden während Auth-Check -->
  <div class="splash">
    <div class="splash-spinner"></div>
  </div>
{:else if !$isAuthenticated}
  <Login on:loggedin={handleLoggedIn} />
{:else}
  <div class="app-layout">
    <!-- Navigationsleiste -->
    <nav class="navbar">
      <button class="nav-brand" on:click={() => navigate('home')}>
        🎯 Fortschritts-Tracker
      </button>
      <div class="nav-actions">
        <button
          class="btn btn-ghost btn-sm"
          class:active={$currentPage === 'settings'}
          on:click={() => navigate('settings')}
        >
          ⚙ Einstellungen
        </button>
        <button class="btn btn-ghost btn-sm logout-btn" on:click={handleLogout} title="Ausloggen">
          ↩ Ausloggen
        </button>
      </div>
    </nav>

    <!-- Seiteninhalt -->
    <main class="main-content">
      {#if $currentPage === 'home'}
        <Home />
      {:else if $currentPage === 'create'}
        <CreateGoal />
      {:else if $currentPage === 'detail'}
        <GoalDetail />
      {:else if $currentPage === 'settings'}
        <Settings />
      {/if}
    </main>
  </div>
{/if}

<!-- Toast-Benachrichtigungen -->
<Toast />

<style>
  /* Ladeanzeige beim ersten Auth-Check */
  .splash {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
  }
  .splash-spinner {
    width: 40px; height: 40px;
    border: 3px solid var(--border);
    border-top-color: var(--primary);
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  .app-layout {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
  }

  .navbar {
    position: sticky;
    top: 0;
    z-index: 100;
    background: rgba(255, 255, 255, 0.9);
    backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--border);
    padding: 0 20px;
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: space-between;
  }

  .nav-brand {
    font-size: 17px;
    font-weight: 800;
    color: var(--text);
    background: none;
    border: none;
    cursor: pointer;
    letter-spacing: -0.3px;
  }
  .nav-brand:hover { color: var(--primary); }

  .nav-actions {
    display: flex;
    gap: 8px;
    align-items: center;
  }

  .btn.active {
    background: var(--primary-light);
    color: var(--primary-dark);
    border-color: var(--primary-light);
  }

  .logout-btn {
    color: var(--text-muted);
  }

  .main-content { flex: 1; }
</style>
