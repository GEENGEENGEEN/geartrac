<script setup>
import { ref, watch } from "vue";
import { consumeNotify } from "@/lib/ui";

// Same interface as before: views set notify.message / messageTitle / error / success.
const props = defineProps({
  notify: { type: Object, required: true },
});

const toasts = ref([]);
let seq = 0;

function dismiss(id) {
  toasts.value = toasts.value.filter((t) => t.id !== id);
}

watch(
  () => [props.notify.message, props.notify.messageTitle],
  ([message, title]) => {
    if (!message || !title) return;
    const toast = { id: ++seq, ...consumeNotify(props.notify) };
    toasts.value = [...toasts.value.slice(-2), toast];
    // Confirmations leave on their own; errors stay until dismissed.
    if (!toast.isError) setTimeout(() => dismiss(toast.id), 5000);
  },
  { immediate: true }
);
</script>

<template>
  <div class="gt-toast-region" aria-live="polite">
    <TransitionGroup name="toast">
      <div
        v-for="toast in toasts"
        :key="toast.id"
        class="gt-toast"
        :role="toast.isError ? 'alert' : 'status'"
      >
        <i
          class="material-icons"
          aria-hidden="true"
          :class="toast.isError ? 'tone-red' : 'tone-green'"
        >
          {{ toast.isError ? "error" : "check_circle" }}
        </i>
        <div class="flex-1 min-w-0">
          <p class="gt-subhead font-semibold">{{ toast.title }}</p>
          <p class="gt-subhead text-gt-label-2">{{ toast.message }}</p>
        </div>
        <button class="gt-icon-btn" aria-label="Dismiss" @click="dismiss(toast.id)">
          <i class="material-icons" aria-hidden="true">close</i>
        </button>
      </div>
    </TransitionGroup>
  </div>
</template>
