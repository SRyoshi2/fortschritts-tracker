<script>
  /** Login-Seite */
  import { createEventDispatcher } from 'svelte'
  import { api } from '../lib/api.js'

  const dispatch = createEventDispatcher()

  let username = ''
  let password = ''
  let error = ''
  let loading = false

  async function handleSubmit() {
    error = ''
    loading = true
    try {
      const data = await api.auth.login(username, password)
      dispatch('loggedin', { username: data.username })
    } catch (e) {
      error = e.message === 'Ungültige Anmeldedaten.' ? e.message : 'Anmeldung fehlgeschlagen.'
      password = ''
    } finally {
      loading = false
    }
  }
</script>

<div class="login-wrapper">
  <div class="login-card card fade-in">
    <div class="login-logo">🎯</div>
    <h1>Fortschritts-Tracker</h1>
    <p class="login-subtitle">Bitte melde dich an, um fortzufahren.</p>

    <form on:submit|preventDefault={handleSubmit}>
      <div class="form-group">
        <label class="label" for="username">Benutzername</label>
        <input
          id="username"
          type="text"
          class="input"
          bind:value={username}
          autocomplete="username"
          disabled={loading}
        />
      </div>

      <div class="form-group">
        <label class="label" for="password">Passwort</label>
        <input
          id="password"
          type="password"
          class="input"
          bind:value={password}
          autocomplete="current-password"
          disabled={loading}
        />
      </div>

      {#if error}
        <div class="error-msg">{error}</div>
      {/if}

      <button type="submit" class="btn btn-primary btn-lg login-btn" disabled={loading || !username || !password}>
        {loading ? 'Wird angemeldet…' : 'Anmelden'}
      </button>
    </form>
  </div>
</div>

<style>
  .login-wrapper {
    min-height: 100vh;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 20px;
    background: linear-gradient(135deg, #e0e7ff 0%, #f8fafc 60%);
  }

  .login-card {
    width: 100%;
    max-width: 380px;
    text-align: center;
    padding: 40px 36px;
  }

  .login-logo {
    font-size: 48px;
    margin-bottom: 12px;
  }

  h1 {
    font-size: 22px;
    font-weight: 800;
    color: var(--text);
    margin-bottom: 6px;
  }

  .login-subtitle {
    font-size: 14px;
    color: var(--text-muted);
    margin-bottom: 28px;
  }

  form {
    display: flex;
    flex-direction: column;
    gap: 16px;
    text-align: left;
  }

  .form-group {
    display: flex;
    flex-direction: column;
    gap: 6px;
  }

  .error-msg {
    background: var(--danger-light);
    color: var(--danger);
    font-size: 13px;
    font-weight: 600;
    padding: 10px 14px;
    border-radius: var(--radius-sm);
    text-align: center;
  }

  .login-btn {
    width: 100%;
    justify-content: center;
    margin-top: 4px;
  }
</style>
