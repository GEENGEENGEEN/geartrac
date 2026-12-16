<script setup>
import { computed } from "vue";
import { signatureSteps, signedCount } from "@/lib/ui";

const props = defineProps({
  slip: { type: Object, required: true },
  // "compact": three marks on one line (cards); "full": a labelled list (slip sheet)
  variant: { type: String, default: "compact" },
});

const steps = computed(() => signatureSteps(props.slip));
const count = computed(() => signedCount(props.slip));

const stateText = {
  signed: "Signed",
  next: "Waiting for signature",
  waiting: "Not yet",
  declined: "Declined",
};

const summary = computed(
  () =>
    `Signatures: ${steps.value.map((s) => `${s.role} ${stateText[s.state].toLowerCase()}`).join(", ")}`
);
</script>

<template>
  <div v-if="variant === 'compact'" class="flex items-center gap-2" role="img" :aria-label="summary">
    <div class="gt-sig" aria-hidden="true">
      <div v-for="(step, i) in steps" :key="step.key" class="gt-sig-step">
        <span v-if="i > 0" class="gt-sig-line" :class="{ 'is-signed': step.state === 'signed' }"></span>
        <span
          class="gt-sig-dot"
          :class="{
            'is-signed': step.state === 'signed',
            'is-next': step.state === 'next',
            'is-declined': step.state === 'declined',
          }"
          :title="`${step.role}: ${stateText[step.state]}`"
        >
          <i v-if="step.state === 'signed'" class="material-icons">check</i>
          <i v-else-if="step.state === 'declined'" class="material-icons">close</i>
          <template v-else>{{ step.short }}</template>
        </span>
      </div>
    </div>
    <span class="gt-footnote text-gt-label-2" aria-hidden="true">{{ count }} of 3</span>
  </div>

  <ol v-else class="gt-list" :aria-label="summary">
    <li v-for="step in steps" :key="step.key" class="gt-row" style="--gt-row-inset: 3.5rem">
      <span
        class="gt-sig-dot"
        aria-hidden="true"
        :class="{
          'is-signed': step.state === 'signed',
          'is-next': step.state === 'next',
          'is-declined': step.state === 'declined',
        }"
      >
        <i v-if="step.state === 'signed'" class="material-icons">check</i>
        <i v-else-if="step.state === 'declined'" class="material-icons">close</i>
        <template v-else>{{ step.short }}</template>
      </span>
      <span class="flex-1 gt-callout font-medium">{{ step.role }}</span>
      <span
        class="gt-footnote font-semibold"
        :class="{
          'tone-accent': step.state === 'signed' || step.state === 'next',
          'tone-red': step.state === 'declined',
          'tone-neutral': step.state === 'waiting',
        }"
      >
        {{ stateText[step.state] }}
      </span>
    </li>
  </ol>
</template>
