<script setup>
import { computed } from "vue";

const props = defineProps({
  totalItems: {
    type: Number,
    required: true,
  },
  itemsPerPage: {
    type: Number,
    default: 10,
  },
  currentPage: {
    type: Number,
    default: 1,
  },
  next: {
    type: String,
    default: null,
  },
  previous: {
    type: String,
    default: null,
  },
});

const emit = defineEmits(["update:currentPage", "updatePage"]);

const pageCount = computed(() => Math.max(1, Math.ceil(props.totalItems / props.itemsPerPage)));

function changePage(n) {
  emit("update:currentPage", n);
  emit("updatePage");
}
</script>

<template>
  <nav
    v-if="next || previous || pageCount > 1"
    aria-label="Pages"
    class="flex items-center justify-center gap-2"
  >
    <button class="gt-btn gt-btn-plain" :disabled="!previous" @click="changePage(currentPage - 1)">
      <i class="material-icons" aria-hidden="true">chevron_left</i>
      Previous
    </button>
    <span class="gt-subhead text-gt-label-2 tabular-nums px-2" aria-current="page">
      Page {{ currentPage }} of {{ pageCount }}
    </span>
    <button class="gt-btn gt-btn-plain" :disabled="!next" @click="changePage(currentPage + 1)">
      Next
      <i class="material-icons" aria-hidden="true">chevron_right</i>
    </button>
  </nav>
</template>
