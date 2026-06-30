<script>
  import { toasts } from '../lib/toast.js'
</script>

<div class="toast-container">
  {#each $toasts as toast (toast.id)}
    <div class="toast toast-{toast.type}">{toast.message}</div>
  {/each}
</div>
