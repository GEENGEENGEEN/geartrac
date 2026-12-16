<script setup>
import { ref, reactive, computed, watch, onMounted } from "vue";
import { api } from "@/api";
import Pagination from "@/components/Pagination.vue";
import Notify from "@/components/Notify.vue";
import {
  actionMeta,
  LOG_ACTIONS,
  dayHeading,
  formatTime,
  formatDateTime,
  gearSummary,
} from "@/lib/ui";

const isVisible = ref(false);
const currentLog = reactive({});

const paginator = reactive({
  logs: [],
  action: null,
  date: "",
  month: "",
  year: "",
  search: null,

  pagesCount: 0,
  currentPage: 1,
  next: null,
  previous: null,
});

const notify = reactive({
  messageTitle: "",
  message: "",
});

let yearDebounceTimer = null;

watch(
  () => [paginator.action, paginator.date, paginator.month],
  () => {
    paginator.currentPage = 1;
    getLogs();
  }
);

watch(
  () => paginator.year,
  () => {
    clearTimeout(yearDebounceTimer);
    yearDebounceTimer = setTimeout(() => {
      paginator.currentPage = 1;
      getLogs();
    }, 500);
  }
);

watch(
  () => paginator.search,
  () => {
    paginator.currentPage = 1;
    getLogs();
  }
);

async function getLogs() {
  try {
    let action = null;
    if (paginator.action) action = paginator.action.toLowerCase().replace(/ /g, "_");

    let params = {
      action: action,
      page: paginator.currentPage,
      search: paginator.search,
    };

    if (paginator.date) {
      params.date = paginator.date;
    }
    if (paginator.month) {
      params.month = paginator.month;
    }
    if (paginator.year) {
      params.year = paginator.year;
    }

    const response = await api.get("log/", {
      params: params,
    });

    paginator.logs = response.data.results;
    paginator.pagesCount = response.data.count;
    paginator.next = response.data.next;
    paginator.previous = response.data.previous;
  } catch (error) {
    console.log(error);
  }
}

// Page of logs grouped under "Today", "Yesterday", "Wed, Nov 24", …
const groupedLogs = computed(() => {
  const groups = [];
  for (const log of paginator.logs) {
    const heading = dayHeading(log.timestamp);
    const last = groups[groups.length - 1];
    if (last && last.heading === heading) last.logs.push(log);
    else groups.push({ heading, logs: [log] });
  }
  return groups;
});

function openLogModal(log) {
  Object.assign(currentLog, log);
  document.querySelector("#log-modal").showModal();
}

async function downloadCSV() {
  if (paginator.pagesCount === 0) {
    notify.message = "No logs to download";
    notify.messageTitle = "Error";
    notify.error = true;
    return;
  }

  try {
    // Fetch all logs without pagination
    let action = null;
    if (paginator.action) action = paginator.action.toLowerCase().replace(/ /g, "_");

    let params = {
      action: action,
      search: paginator.search,
      no_pagination: true, // Request all logs without pagination
    };

    if (paginator.date) {
      params.date = paginator.date;
    }
    if (paginator.month) {
      params.month = paginator.month;
    }
    if (paginator.year) {
      params.year = paginator.year;
    }

    const response = await api.get("log/", {
      params: params,
    });

    const allLogs = response.data.results;

    if (!allLogs.length) {
      notify.message = "No logs to download";
      notify.messageTitle = "Error";
      notify.error = true;
      return;
    }

    // Create CSV header
    const headers = [
      "Action",
      "User",
      "Timestamp",
      "Gear Count",
      "Gears",
      "Slip ID",
      "Slipped By",
    ];

    // Create CSV rows
    const rows = allLogs.map((log) => [
      log.action,
      log.user,
      new Date(log.timestamp).toLocaleString(),
      log.gear?.length || 0,
      log.gear?.join("; ") || "",
      log.slip_id || "",
      log.slipped_by || "",
    ]);

    // Combine headers and rows
    const csvContent = [
      headers.join(","),
      ...rows.map((row) =>
        row
          .map((cell) => {
            // Escape quotes; stop spreadsheets from running cells that start with = + - @
            const text = String(cell ?? "").replace(/"/g, '""');
            return `"${/^[=+\-@]/.test(text) ? `'${text}` : text}"`;
          })
          .join(",")
      ),
    ].join("\n");

    // Create blob and download
    const blob = new Blob([csvContent], { type: "text/csv;charset=utf-8;" });
    const link = document.createElement("a");
    const url = URL.createObjectURL(blob);

    const timestamp = new Date().toISOString().split("T")[0];
    link.setAttribute("href", url);
    link.setAttribute("download", `logs_${timestamp}.csv`);
    link.style.visibility = "hidden";

    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);

    notify.message = `Successfully downloaded ${allLogs.length} log(s)`;
    notify.messageTitle = "Success";
    notify.success = true;
  } catch (error) {
    notify.message = "Failed to download logs";
    notify.messageTitle = "Error";
    notify.error = true;
    console.error(error);
  }
}

onMounted(() => {
  getLogs();
  setTimeout(() => {
    isVisible.value = true;
  }, 200);
});
</script>

<template>
  <Notify :notify="notify" />

  <Transition name="fade-in">
    <div v-if="isVisible" class="min-h-full pb-28 md:pb-10">
      <!-- Toolbar -->
      <header class="px-4 md:px-8 pt-6 pb-4 flex flex-col gap-4 max-w-6xl mx-auto">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <h1 class="gt-large-title">Logs</h1>
          <div class="flex items-center gap-2 w-full sm:w-auto">
            <label class="gt-search flex-1 sm:w-72">
              <i class="material-icons !text-lg" aria-hidden="true">search</i>
              <span class="gt-sr-only">Search logs</span>
              <input
                type="search"
                placeholder="Gear or person"
                v-model="paginator.search"
                @input="
                  (e) =>
                    (paginator.search = e.target.value.replace(/[^a-zA-Z0-9\s]/g, ''))
                "
              />
            </label>
            <button class="gt-btn" :disabled="paginator.pagesCount === 0" @click="downloadCSV">
              <i class="material-icons" aria-hidden="true">download</i>
              <span>Export CSV</span>
            </button>
          </div>
        </div>

        <div class="flex flex-wrap items-center gap-2" role="group" aria-label="Filters">
          <select class="gt-field !w-auto !min-h-9 !py-1" aria-label="Action" v-model="paginator.action">
            <option :value="null">All actions</option>
            <option v-for="action in LOG_ACTIONS" :key="action" :value="action">{{ action }}</option>
          </select>
          <input
            type="date"
            class="gt-field !w-auto !min-h-9 !py-1"
            aria-label="Date"
            v-model="paginator.date"
            :disabled="!!(paginator.month || paginator.year)"
            @change="
              (e) => {
                if (e.target.value) {
                  paginator.month = '';
                  paginator.year = '';
                }
              }
            "
          />
          <select
            class="gt-field !w-auto !min-h-9 !py-1"
            aria-label="Month"
            v-model="paginator.month"
            :disabled="!!paginator.date"
            @change="
              () => {
                if (paginator.month) paginator.date = '';
              }
            "
          >
            <option value="">Any month</option>
            <option value="01">January</option>
            <option value="02">February</option>
            <option value="03">March</option>
            <option value="04">April</option>
            <option value="05">May</option>
            <option value="06">June</option>
            <option value="07">July</option>
            <option value="08">August</option>
            <option value="09">September</option>
            <option value="10">October</option>
            <option value="11">November</option>
            <option value="12">December</option>
          </select>
          <input
            type="number"
            placeholder="Year"
            aria-label="Year"
            class="gt-field !w-24 !min-h-9 !py-1"
            v-model="paginator.year"
            :disabled="!!paginator.date"
            min="2000"
            max="2100"
            @keypress="
              (e) => {
                if (!/[0-9]/.test(e.key)) e.preventDefault();
              }
            "
            @input="
              (e) => {
                paginator.year = e.target.value.replace(/[^0-9]/g, '');
                if (paginator.year) paginator.date = '';
              }
            "
          />
          <button
            v-if="paginator.action || paginator.date || paginator.month || paginator.year"
            class="gt-btn gt-btn-plain !min-h-9"
            @click="
              paginator.action = null;
              paginator.date = '';
              paginator.month = '';
              paginator.year = '';
            "
          >
            Clear Filters
          </button>
        </div>
      </header>

      <main class="px-4 md:px-8 max-w-6xl mx-auto flex flex-col gap-5">
        <!-- Empty state -->
        <div v-if="!paginator.logs.length" class="gt-list gt-empty">
          <i class="material-icons" aria-hidden="true">history</i>
          <p class="gt-headline text-gt-label">No Activity Found</p>
          <p class="gt-subhead">No log entry matches these filters.</p>
        </div>

        <!-- Logs, grouped by day -->
        <section v-for="group in groupedLogs" :key="group.heading">
          <h2 class="gt-section-header">{{ group.heading }}</h2>
          <ul class="gt-list">
            <li
              v-for="(log, i) in group.logs"
              :key="`${log.timestamp}-${i}`"
              class="gt-row gt-row-button"
              style="--gt-row-inset: 3.75rem"
            >
              <span
                class="grid place-items-center w-9 h-9 rounded-full shrink-0 gt-pill"
                :class="`tone-${actionMeta(log.action).tone}`"
                aria-hidden="true"
              >
                <i class="material-icons !text-lg">{{ actionMeta(log.action).icon }}</i>
              </span>
              <button class="gt-row-hit flex-1 min-w-0" @click="openLogModal(log)">
                <span class="block gt-callout">
                  <span class="font-semibold">{{ log.user }}</span>
                  {{ actionMeta(log.action).verb }}
                  <span class="font-semibold">{{ gearSummary(log.gear) }}</span>
                </span>
                <span class="block gt-footnote text-gt-label-2">
                  {{ formatTime(log.timestamp) }}
                  <template v-if="log.slip_id">
                    · Slip <span class="gt-mono">No. {{ log.slip_id }}</span>
                  </template>
                </span>
              </button>
              <i class="material-icons gt-chevron" aria-hidden="true">chevron_right</i>
            </li>
          </ul>
        </section>

        <Pagination
          :total-items="paginator.pagesCount"
          :items-per-page="5"
          :current-page="paginator.currentPage"
          :next="paginator.next"
          :previous="paginator.previous"
          @update:current-page="(n) => (paginator.currentPage = n)"
          @update-page="getLogs()"
        />
      </main>

      <!-- Log entry sheet -->
      <dialog id="log-modal" class="modal modal-bottom sm:modal-middle" aria-labelledby="log-sheet-title">
        <div class="modal-box gt-sheet sm:max-w-lg">
          <header class="gt-sheet-header">
            <div class="flex items-start gap-3 min-w-0">
              <span
                class="grid place-items-center w-10 h-10 rounded-full shrink-0 gt-pill"
                :class="`tone-${actionMeta(currentLog.action).tone}`"
                aria-hidden="true"
              >
                <i class="material-icons">{{ actionMeta(currentLog.action).icon }}</i>
              </span>
              <div class="min-w-0">
                <h2 id="log-sheet-title" class="gt-title">{{ currentLog.action }}</h2>
                <p class="gt-subhead text-gt-label-2">
                  {{ currentLog.user }} · {{ formatDateTime(currentLog.timestamp) }}
                </p>
              </div>
            </div>
            <form method="dialog">
              <button class="gt-btn gt-btn-plain">Done</button>
            </form>
          </header>

          <div class="gt-sheet-body">
            <section>
              <h3 class="gt-section-header">Items ({{ currentLog.gear?.length || 0 }})</h3>
              <ul class="gt-list">
                <li v-for="gear in currentLog.gear" :key="gear" class="gt-row !min-h-11 gt-callout">
                  {{ gear }}
                </li>
                <li v-if="!currentLog.gear?.length" class="gt-row !min-h-11 gt-callout text-gt-label-2">
                  No items recorded
                </li>
              </ul>
            </section>

            <section v-if="currentLog.slip_id">
              <h3 class="gt-section-header">Slip</h3>
              <dl class="gt-list">
                <div class="gt-kv">
                  <dt>Number</dt>
                  <dd class="gt-mono">No. {{ currentLog.slip_id }}</dd>
                </div>
                <div class="gt-kv">
                  <dt>Borrower</dt>
                  <dd>{{ currentLog.slipped_by }}</dd>
                </div>
              </dl>
            </section>
          </div>
        </div>
        <form method="dialog" class="modal-backdrop">
          <button tabindex="-1" aria-label="Close">close</button>
        </form>
      </dialog>
    </div>
  </Transition>
</template>
