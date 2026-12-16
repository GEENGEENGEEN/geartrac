<script setup>
import { ref, reactive, watch, onMounted } from "vue";
import { api } from "@/api";
import Pagination from "@/components/Pagination.vue";
import Notify from "@/components/Notify.vue";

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
    isVisible.value = false;
    setTimeout(() => {
      isVisible.value = true;
    }, 200);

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

function getLogColor(logAction) {
  const colors = {
    Use: "bg-emerald-500 text-black hover:bg-emerald-600",
    Unuse: "bg-amber-500 text-black hover:bg-amber-600",
    Borrow: "bg-emerald-500 text-black hover:bg-emerald-600",
    "For Return": "bg-blue-500 text-black hover:bg-blue-600",
    "Slip Confirmed": "bg-teal-500 text-black hover:bg-teal-600",
    "Confirm Return": "bg-cyan-500 text-black hover:bg-cyan-600",
    Declined: "bg-red-500 text-black hover:bg-red-600",
  };

  return colors[logAction] || "";
}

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
      ...rows.map((row) => row.map((cell) => `"${cell}"`).join(",")),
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
    <div v-if="isVisible" class="h-full flex flex-col theme-bg-primary">
      <!-- Header Section -->
      <div class="theme-bg-secondary theme-border-primary border-b p-6">
        <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div class="flex-1">
            <label class="input input-bordered flex items-center gap-2 max-w-md">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 16 16"
                fill="currentColor"
                class="h-[1em] opacity-50"
              >
                <path
                  fill-rule="evenodd"
                  d="M9.965 11.026a5 5 0 1 1 1.06-1.06l2.755 2.754a.75.75 0 1 1-1.06 1.06l-2.755-2.754ZM10.5 7a3.5 3.5 0 1 1-7 0 3.5 3.5 0 0 1 7 0Z"
                  clip-rule="evenodd"
                />
              </svg>
              <input
                type="search"
                class="grow"
                placeholder="Search gear or student name..."
                v-model="paginator.search"
                @input="
                  (e) =>
                    (paginator.search = e.target.value.replace(/[^a-zA-Z0-9\s]/g, ''))
                "
              />
            </label>
          </div>

          <div class="flex gap-3">
            <input
              type="date"
              class="input input-bordered theme-bg-primary theme-text-primary"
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
              class="select select-bordered theme-bg-primary theme-text-primary"
              v-model="paginator.month"
              :disabled="!!paginator.date"
              @change="
                () => {
                  if (paginator.month) paginator.date = '';
                }
              "
            >
              <option value="">Month</option>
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
              class="input input-bordered theme-bg-primary theme-text-primary w-28"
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

            <div class="dropdown dropdown-end">
              <div
                tabindex="0"
                role="button"
                class="btn btn-bordered min-w-40 whitespace-nowrap"
              >
                {{ paginator.action || "All" }}
                <i class="material-icons text-sm">expand_more</i>
              </div>
              <ul
                tabindex="0"
                class="dropdown-content menu bg-base-100 rounded-box z-[1] w-52 p-2 shadow"
              >
                <li><a @click="paginator.action = null">All Actions</a></li>
                <li
                  v-for="action in [
                    'Use',
                    'Unuse',
                    'Borrow',
                    'For Return',
                    'Confirm Return',
                    'Slip Confirmed',
                    'Declined',
                  ]"
                  :key="action"
                >
                  <a @click="paginator.action = action">{{ action }}</a>
                </li>
              </ul>
            </div>
          </div>
        </div>
      </div>

      <!-- Main Content -->
      <div class="flex-1 overflow-auto theme-bg-primary">
        <div class="max-w-7xl mx-auto p-6">
          <!-- Pagination -->
          <div
            v-if="paginator.logs.length"
            class="mb-6 flex items-center justify-between gap-4"
          >
            <Pagination
              :total-items="paginator.pagesCount"
              :current-page="paginator.currentPage"
              :next="paginator.next"
              :previous="paginator.previous"
              @update:current-page="(n) => (paginator.currentPage = n)"
              @update-page="getLogs()"
            />

            <button
              @click="downloadCSV"
              class="btn bg-emerald-600 hover:bg-emerald-700 text-white border-emerald-600"
              :disabled="paginator.pagesCount === 0"
            >
              <i class="material-icons text-sm">download</i>
              Download CSV
            </button>
          </div>

          <!-- Empty State -->
          <div v-if="!paginator.logs.length" class="text-center py-16">
            <div
              class="w-24 h-24 mx-auto mb-6 bg-gray-100 dark:bg-gray-800 rounded-full flex items-center justify-center"
            >
              <i class="material-icons text-gray-400 text-3xl">history</i>
            </div>
            <h3 class="text-xl font-semibold theme-text-primary mb-2">No logs found</h3>
            <p class="theme-text-secondary">
              Try adjusting your search criteria or filters
            </p>
          </div>

          <!-- Logs List -->
          <div
            v-if="paginator.logs.length"
            class="theme-bg-secondary rounded-lg border theme-border-secondary overflow-hidden"
          >
            <!-- List Header -->
            <div class="theme-bg-primary border-b theme-border-secondary p-4">
              <div
                class="grid grid-cols-12 gap-4 items-center text-sm font-medium theme-text-secondary"
              >
                <div class="col-span-2">Action</div>
                <div class="col-span-3">User</div>
                <div class="col-span-4">Timestamp</div>
                <div class="col-span-2">Gear Count</div>
                <div class="col-span-1 text-center">Details</div>
              </div>
            </div>

            <!-- List Items -->
            <div class="divide-y theme-border-secondary">
              <div
                v-for="log in paginator.logs"
                :key="log.id"
                class="p-4 hover:theme-bg-hover transition-all duration-200 cursor-pointer"
                @click="openLogModal(log)"
              >
                <div class="grid grid-cols-12 gap-4 items-center">
                  <!-- Action Badge -->
                  <div class="col-span-2">
                    <span
                      :class="[
                        'px-3 py-1 rounded-full font-medium text-xs inline-block',
                        getLogColor(log.action),
                      ]"
                    >
                      {{ log.action }}
                    </span>
                  </div>

                  <!-- User Info -->
                  <div class="col-span-3">
                    <p class="font-semibold theme-text-primary text-sm">{{ log.user }}</p>
                  </div>

                  <!-- Timestamp -->
                  <div class="col-span-4">
                    <p class="text-sm theme-text-secondary">
                      {{
                        new Date(log.timestamp).toLocaleDateString("en-US", {
                          year: "numeric",
                          month: "short",
                          day: "numeric",
                          hour: "2-digit",
                          minute: "2-digit",
                        })
                      }}
                    </p>
                  </div>

                  <!-- Gear Count -->
                  <div class="col-span-2">
                    <span class="text-sm theme-text-secondary">
                      {{ log.gear?.length || 0 }} gear(s)
                    </span>
                  </div>

                  <!-- View Details Button -->
                  <div class="col-span-1 text-center">
                    <button
                      @click.stop="openLogModal(log)"
                      class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600 btn-sm"
                    >
                      <i class="material-icons text-sm">visibility</i>
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Log Details Modal -->
      <dialog id="log-modal" class="modal modal-bottom sm:modal-middle">
        <div class="modal-box max-w-3xl">
          <form method="dialog">
            <button class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">
              <i class="material-icons">close</i>
            </button>
          </form>

          <!-- Modal Header -->
          <div class="flex items-center gap-3 mb-6 pr-10">
            <span
              class="p-2"
              :class="['badge badge-lg font-medium', getLogColor(currentLog.action)]"
            >
              {{ currentLog.action }}
            </span>
            <div>
              <h3 class="text-lg font-semibold">Action by {{ currentLog.user }}</h3>
              <p class="text-sm opacity-70">
                {{
                  new Date(currentLog.timestamp).toLocaleDateString("en-US", {
                    year: "numeric",
                    month: "long",
                    day: "numeric",
                    hour: "2-digit",
                    minute: "2-digit",
                  })
                }}
              </p>
            </div>
          </div>

          <!-- Modal Content -->
          <div class="grid grid-cols-1 md:grid-cols-2 gap-6">
            <!-- Gear List -->
            <div class="card bg-base-200">
              <div class="card-body p-4">
                <h4 class="card-title text-base flex items-center gap-2">
                  <i class="material-icons text-lg">inventory_2</i>
                  Affected Gears
                  <span class="badge badge-sm ml-auto">
                    {{ currentLog.gear?.length || 0 }}
                  </span>
                </h4>
                <div class="space-y-2 max-h-48 overflow-y-auto">
                  <div
                    v-for="gear in currentLog.gear"
                    :key="gear"
                    class="badge badge-lg badge-outline w-full justify-start"
                  >
                    {{ gear }}
                  </div>
                </div>
              </div>
            </div>

            <!-- Additional Info -->
            <div class="space-y-4">
              <!-- Timestamp Details -->
              <div class="card bg-base-200">
                <div class="card-body p-4">
                  <h4 class="card-title text-base flex items-center gap-2 mb-3">
                    <i class="material-icons text-lg">schedule</i>
                    Timestamp
                  </h4>
                  <div class="text-sm space-y-1">
                    <p>
                      <span class="font-medium">Date:</span>
                      {{
                        new Date(currentLog.timestamp).toLocaleDateString("en-US", {
                          weekday: "long",
                          year: "numeric",
                          month: "long",
                          day: "numeric",
                        })
                      }}
                    </p>
                    <p>
                      <span class="font-medium">Time:</span>
                      {{
                        new Date(currentLog.timestamp).toLocaleTimeString("en-US", {
                          hour: "2-digit",
                          minute: "2-digit",
                          second: "2-digit",
                        })
                      }}
                    </p>
                  </div>
                </div>
              </div>

              <!-- Slip Information -->
              <div v-if="currentLog.slip_id" class="card bg-base-200">
                <div class="card-body p-4">
                  <h4 class="card-title text-base flex items-center gap-2 mb-3">
                    <i class="material-icons text-lg">assignment</i>
                    Slip Information
                  </h4>
                  <div class="text-sm space-y-1">
                    <p>
                      <span class="font-medium">Slip ID:</span> #{{ currentLog.slip_id }}
                    </p>
                    <p>
                      <span class="font-medium">Slipped by:</span>
                      {{ currentLog.slipped_by }}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <div class="modal-action">
            <form method="dialog">
              <button class="btn">Close</button>
            </form>
          </div>
        </div>
        <form method="dialog" class="modal-backdrop">
          <button>close</button>
        </form>
      </dialog>
    </div>
  </Transition>
</template>
