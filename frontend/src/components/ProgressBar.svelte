<script>
  /** Fortschrittsbalken-Komponente */
  export let percent = 0
  export let showLabel = true

  $: complete = percent >= 100
</script>

<div>
  <div class="progress-bar">
    <div
      class="progress-fill"
      class:complete
      style="width: {Math.min(percent, 100)}%"
    ></div>
  </div>
  {#if showLabel}
    <div style="display:flex; justify-content:flex-end; margin-top:4px;">
      <span style="font-size:13px; font-weight:600; color: {complete ? 'var(--success)' : 'var(--primary)'}">
        {percent}%
      </span>
    </div>
  {/if}
</div>
