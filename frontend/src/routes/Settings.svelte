<script>
  /** Einstellungsseite: SMTP-Konfiguration */
  import { onMount } from 'svelte'
  import { navigate } from '../lib/store.js'
  import { api } from '../lib/api.js'
  import { showToast } from '../lib/toast.js'

  let config = {
    host: '',
    port: 587,
    username: '',
    password: '',
    sender_email: '',
    recipient_email: '',
    use_tls: true,
    enabled: false,
  }

  let loading = true
  let saving = false

  onMount(async () => {
    try {
      const data = await api.settings.getSmtp()
      config = { ...config, ...data, password: '' } // Passwort nie vom Server übernehmen
    } catch (e) {
      showToast(e.message, 'error')
    } finally {
      loading = false
    }
  })

  async function handleSave() {
    saving = true
    try {
      // Leeres Passwort nicht überschreiben wenn nicht geändert
      const payload = { ...config }
      if (!payload.password) delete payload.password
      await api.settings.updateSmtp(payload)
      showToast('Einstellungen gespeichert.')
    } catch (e) {
      showToast(e.message, 'error')
    } finally {
      saving = false
    }
  }
</script>

<div class="settings-page">
  <div class="page-header">
    <button class="btn btn-ghost btn-sm" on:click={() => navigate('home')}>← Zurück</button>
    <h1>Einstellungen</h1>
  </div>

  {#if loading}
    <div class="loading"><div class="spinner"></div></div>
  {:else}
    <form class="card form fade-in" on:submit|preventDefault={handleSave}>
      <div class="section-header">
        <h2>E-Mail-Erinnerungen (SMTP)</h2>
        <label class="toggle">
          <input type="checkbox" bind:checked={config.enabled} />
          <span class="toggle-slider"></span>
          <span class="toggle-label">{config.enabled ? 'Aktiviert' : 'Deaktiviert'}</span>
        </label>
      </div>
      <p class="section-desc">
        Richte einen SMTP-Server ein, um automatische Erinnerungsmails zu erhalten, bevor ein Ziel abläuft.
        Die Mails werden täglich um 08:00 Uhr geprüft.
      </p>

      <div class="form-row two-col">
        <div class="form-group">
          <label class="label" for="host">SMTP-Server (Host)</label>
          <input id="host" type="text" class="input" placeholder="smtp.gmail.com" bind:value={config.host} />
        </div>
        <div class="form-group">
          <label class="label" for="port">Port</label>
          <input id="port" type="number" class="input" bind:value={config.port} min="1" max="65535" />
        </div>
      </div>

      <div class="form-row two-col">
        <div class="form-group">
          <label class="label" for="username">Benutzername</label>
          <input id="username" type="text" class="input" placeholder="user@example.com" bind:value={config.username} />
        </div>
        <div class="form-group">
          <label class="label" for="password">Passwort</label>
          <input id="password" type="password" class="input" placeholder="••••••••" bind:value={config.password} />
        </div>
      </div>

      <div class="form-row two-col">
        <div class="form-group">
          <label class="label" for="sender">Absender-E-Mail</label>
          <input id="sender" type="email" class="input" placeholder="tracker@example.com" bind:value={config.sender_email} />
        </div>
        <div class="form-group">
          <label class="label" for="recipient">Empfänger-E-Mail</label>
          <input id="recipient" type="email" class="input" placeholder="ich@example.com" bind:value={config.recipient_email} />
        </div>
      </div>

      <div class="form-group">
        <label class="checkbox-label">
          <input type="checkbox" bind:checked={config.use_tls} />
          STARTTLS verwenden (empfohlen, Port 587)
        </label>
        <p class="hint">Deaktivieren für SSL/TLS direkt (Port 465).</p>
      </div>

      <div class="form-actions">
        <button type="submit" class="btn btn-primary" disabled={saving}>
          {saving ? 'Wird gespeichert…' : '💾 Speichern'}
        </button>
      </div>
    </form>
  {/if}
</div>

<style>
  .settings-page {
    max-width: 680px;
    margin: 0 auto;
    padding: 32px 20px;
  }
  .page-header { margin-bottom: 24px; }
  .page-header h1 { font-size: 26px; font-weight: 800; margin-top: 12px; }
  .loading { display:flex; justify-content:center; padding:60px; }
  .spinner {
    width:40px; height:40px;
    border:3px solid var(--border); border-top-color:var(--primary);
    border-radius:50%; animation:spin 0.8s linear infinite;
  }
  @keyframes spin { to { transform: rotate(360deg); } }

  .form { display:flex; flex-direction:column; gap:20px; }
  .section-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }
  .section-header h2 { font-size: 18px; font-weight: 700; }
  .section-desc { font-size: 14px; color: var(--text-muted); margin-top: -8px; }
  .form-group { display: flex; flex-direction: column; gap: 6px; }
  .form-row.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
  .hint { font-size: 13px; color: var(--text-muted); }

  .checkbox-label {
    display: flex;
    align-items: center;
    gap: 10px;
    font-size: 14px;
    cursor: pointer;
  }

  /* Toggle-Switch */
  .toggle {
    display: flex;
    align-items: center;
    gap: 10px;
    cursor: pointer;
    user-select: none;
  }
  .toggle input { display: none; }
  .toggle-slider {
    width: 44px; height: 24px;
    background: var(--border);
    border-radius: 99px;
    position: relative;
    transition: background 0.2s;
  }
  .toggle-slider::after {
    content: '';
    position: absolute;
    top: 3px; left: 3px;
    width: 18px; height: 18px;
    background: white;
    border-radius: 50%;
    transition: transform 0.2s;
    box-shadow: var(--shadow);
  }
  .toggle input:checked + .toggle-slider { background: var(--primary); }
  .toggle input:checked + .toggle-slider::after { transform: translateX(20px); }
  .toggle-label { font-size: 14px; font-weight: 600; }

  .form-actions {
    display: flex;
    justify-content: flex-end;
    padding-top: 8px;
    border-top: 1px solid var(--border);
  }

  @media (max-width: 480px) {
    .form-row.two-col { grid-template-columns: 1fr; }
    .section-header { flex-direction: column; align-items: flex-start; }
  }
</style>
