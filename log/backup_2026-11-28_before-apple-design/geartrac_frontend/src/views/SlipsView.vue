<script setup>
import { ref, reactive, onMounted, watch } from "vue";
import { api } from "@/api";
import { userPermissionLevel, userDetails } from "@/auth";
import Notify from "@/components/Notify.vue";
import Pagination from "@/components/Pagination.vue";

const isVisible = ref(false);
const currentSlip = reactive({});
const conditionAfter = ref();

const paginator = reactive({
  slips: [],
  archived: false,
  active: true,
  approvals: false,
  search: null,
  date: "",
  month: "",
  year: "",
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
  () => [paginator.archived, paginator.active, paginator.approvals],
  () => {
    isVisible.value = false;
    setTimeout(() => {
      isVisible.value = true;
    }, 200);

    paginator.currentPage = 1; // Reset to page 1 when filters change
    getSlips();
  }
);

watch(
  () => paginator.search,
  () => {
    paginator.currentPage = 1; // Reset to page 1 when searching
    getSlips();
  }
);

watch(
  () => paginator.date,
  () => {
    paginator.currentPage = 1; // Reset to page 1 when date changes
    getSlips();
  }
);

watch(
  () => paginator.month,
  () => {
    paginator.currentPage = 1; // Reset to page 1 when month changes
    getSlips();
  }
);

watch(
  () => paginator.year,
  () => {
    clearTimeout(yearDebounceTimer);
    yearDebounceTimer = setTimeout(() => {
      paginator.currentPage = 1;
      getSlips();
    }, 500);
  }
);

async function getSlips() {
  try {
    let params = {
      page: paginator.currentPage,
      archived: paginator.archived,
      active: paginator.active,
      approvals: paginator.approvals,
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

    const response = await api.get("slip/", {
      params: params,
    });

    paginator.slips = response.data.results;
    paginator.pagesCount = response.data.count;
    paginator.next = response.data.next;
    paginator.previous = response.data.previous;
  } catch (error) {
    console.log(error);
  }
}

function acceptSlip(slip_id) {
  api
    .put("slip/", {
      action: "accept",
      slip_id: slip_id,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      document.querySelector("#slip-modal").close();
      getSlips();
    })
    .catch((error) => {
      notify.message = error.response.data.error;
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function declineSlip(slip_id) {
  api
    .put("slip/", {
      action: "declined",
      slip_id: slip_id,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      document.querySelector("#slip-modal").close();
      getSlips();
    })
    .catch((error) => {
      notify.message = error.response.data.error;
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function returnSlip(slip_id) {
  api
    .put("slip/", {
      action: "for_return",
      slip_id: slip_id,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      document.querySelector("#slip-modal").close();
      getSlips();
    })
    .catch((error) => {
      notify.message = error.response.data.error;
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function confirmReturn(slip_id) {
  api
    .put("slip/", {
      action: "confirm_return",
      slip_id: slip_id,
      condition_after: conditionAfter.value,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      document.querySelector("#slip-modal").close();
      getSlips();
    })
    .catch((error) => {
      notify.message = error.response.data.error;
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function handleConditionAfter(e) {
  const condition = e.target.innerText.trim();
  conditionAfter.value = condition;
  // Close the popover
  document.getElementById("condition-after-popover").hidePopover();
}

function openSlipModal(slip) {
  Object.assign(currentSlip, slip);
  document.querySelector("#slip-modal").showModal();
}

function cycleSlipStatus() {
  const statuses =
    userPermissionLevel.value < 3
      ? ["archived", "active"]
      : ["active", "archived", "approvals"];
  const currentIndex = statuses.findIndex((status) => paginator[status]);
  const nextIndex = (currentIndex + 1) % statuses.length;

  statuses.forEach((status, index) => {
    paginator[status] = index === nextIndex;
  });
}

onMounted(() => {
  getSlips();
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
                class="h-[1em] opacity-50"
                xmlns="http://www.w3.org/2000/svg"
                viewBox="0 0 24 24"
              >
                <g
                  stroke-linejoin="round"
                  stroke-linecap="round"
                  stroke-width="2.5"
                  fill="none"
                  stroke="currentColor"
                >
                  <circle cx="11" cy="11" r="8"></circle>
                  <path d="m21 21-4.3-4.3"></path>
                </g>
              </svg>
              <input
                type="search"
                placeholder="Search slips by name..."
                class="grow"
                v-model="paginator.search"
                @input="
                  (e) => (paginator.search = e.target.value.replace(/[^0-9\-]/g, ''))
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
              placeholder="Month"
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
          </div>

          <div class="flex gap-3">
            <button
              @click="cycleSlipStatus"
              class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600"
            >
              <i class="material-icons text-sm">
                {{
                  paginator.archived
                    ? "archive"
                    : paginator.approvals
                    ? "pending"
                    : "assignment"
                }}
              </i>
              {{
                paginator.archived
                  ? "Archived"
                  : paginator.approvals
                  ? "Approvals"
                  : "Active"
              }}
            </button>
          </div>
        </div>
      </div>

      <!-- Main Content -->
      <div class="flex-1 overflow-auto theme-bg-primary">
        <div class="max-w-7xl mx-auto p-6">
          <!-- Pagination -->
          <div v-if="paginator.slips.length" class="mb-6">
            <Pagination
              :total-items="paginator.pagesCount"
              :current-page="paginator.currentPage"
              :next="paginator.next"
              :previous="paginator.previous"
              @update:current-page="(n) => (paginator.currentPage = n)"
              @update-page="getSlips()"
            />
          </div>

          <!-- Empty State -->
          <div v-if="!paginator.slips.length" class="text-center py-16">
            <div
              class="w-24 h-24 mx-auto mb-6 bg-gray-100 dark:bg-gray-800 rounded-full flex items-center justify-center"
            >
              <i class="material-icons text-gray-400 text-3xl">description</i>
            </div>
            <h3 class="text-xl font-semibold theme-text-primary mb-2">
              {{ paginator.archived ? "No Archived Slips" : "No Slips Found" }}
            </h3>
            <p class="theme-text-secondary">
              {{
                paginator.archived
                  ? "All slips are currently active"
                  : "Try adjusting your search criteria"
              }}
            </p>
          </div>

          <!-- Slips Grid -->
          <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div
              v-for="slip in paginator.slips"
              :key="slip.custom_id"
              class="theme-bg-secondary rounded-xl border theme-border-secondary hover:shadow-lg transition-all duration-200 overflow-hidden group"
            >
              <div class="p-6">
                <!-- Slip Header -->
                <div class="flex items-start justify-between mb-4">
                  <div>
                    <div class="flex items-center gap-2 mb-2">
                      <h3 class="font-semibold theme-text-primary text-lg">
                        Slip #{{ slip.custom_id }}
                      </h3>
                      <span
                        v-if="slip.for_return"
                        class="px-2 py-1 text-xs font-medium bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300 rounded-full"
                      >
                        For Return
                      </span>
                    </div>
                    <p class="text-sm theme-text-tertiary">{{ slip.slipped_by }}</p>
                  </div>

                  <!-- Status Indicator -->
                  <div
                    class="w-3 h-3 rounded-full"
                    :class="{
                      'bg-emerald-500':
                        !slip.declined && !slip.returned && !slip.for_return,
                      'bg-blue-500': slip.for_return && !slip.returned,
                      'bg-gray-500': slip.returned || slip.declined,
                      'bg-orange-500': !slip.circulations_manager_signature,
                    }"
                  ></div>
                </div>

                <!-- Dates -->
                <div class="space-y-2 mb-4">
                  <div class="flex items-center gap-2 text-sm theme-text-secondary">
                    <i class="material-icons text-xs">schedule</i>
                    <span
                      >Borrowed:
                      {{ new Date(slip.borrowed_date).toLocaleDateString() }}</span
                    >
                  </div>
                  <div class="flex items-center gap-2 text-sm theme-text-secondary">
                    <i class="material-icons text-xs">event</i>
                    <span
                      >Due:
                      {{ new Date(slip.expected_return_date).toLocaleDateString() }}</span
                    >
                  </div>
                  <div
                    v-if="slip.return_date"
                    class="flex items-center gap-2 text-sm theme-text-secondary"
                  >
                    <i class="material-icons text-xs">check_circle</i>
                    <span
                      >Returned:
                      {{ new Date(slip.return_date).toLocaleDateString() }}</span
                    >
                  </div>
                </div>

                <!-- Gear Count -->
                <div class="flex items-center gap-2 text-sm theme-text-secondary mb-4">
                  <i class="material-icons text-xs">inventory_2</i>
                  <span>{{ slip.gear_borrowed?.length || 0 }} gear(s)</span>
                </div>

                <!-- Action Button -->
                <button
                  @click="openSlipModal(slip)"
                  class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600 btn-sm w-full"
                >
                  <i class="material-icons text-sm">visibility</i>
                  View Details
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Slip Details Modal -->
      <dialog id="slip-modal" class="modal modal-bottom sm:modal-middle">
        <div class="modal-box max-w-4xl">
          <form method="dialog">
            <button class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">
              <i class="material-icons">close</i>
            </button>
          </form>

          <div class="flex items-start mb-6 gap-10">
            <div>
              <h3 class="text-2xl font-bold mb-2">Slip #{{ currentSlip.custom_id }}</h3>
              <p class="text-sm opacity-70">Slipped by {{ currentSlip.slipped_by }}</p>
            </div>

            <!-- Approval Actions (Top Right) -->
            <div
              v-if="
                !paginator.archived &&
                (paginator.active || paginator.approvals) &&
                !currentSlip[`${userDetails.designation}_signature`]
              "
              class="flex gap-3"
            >
              <button
                v-if="userPermissionLevel >= 2 && !currentSlip.for_return"
                @click="acceptSlip(currentSlip.custom_id)"
                class="btn text-white btn-success"
              >
                <i class="material-icons text-sm">check</i>
                Accept
              </button>
              <button
                v-if="userPermissionLevel >= 2 && !currentSlip.for_return"
                @click="declineSlip(currentSlip.custom_id)"
                class="btn text-white btn-error"
              >
                <i class="material-icons text-sm">close</i>
                Decline
              </button>
            </div>

            <!-- Action Buttons -->
            <div class="flex flex-wrap gap-3">
              <!-- Return Action -->
              <button
                v-if="
                  currentSlip.editor_in_chief_signature &&
                  currentSlip.slipped_by ===
                    `${userDetails.first_name} ${userDetails.last_name}` &&
                  !(currentSlip.returned || currentSlip.declined)
                "
                @click="returnSlip(currentSlip.custom_id)"
                class="btn btn-info text-white"
              >
                <i class="material-icons text-sm mr-2">assignment_return</i>
                Return
              </button>

              <!-- Condition After Selection & Confirm Return -->
              <div
                v-if="
                  userPermissionLevel >= 2 &&
                  currentSlip.for_return &&
                  userDetails.designation === 'circulations_manager'
                "
                class="flex gap-3"
              >
                <button
                  class="btn btn-bordered justify-start w-full"
                  popovertarget="condition-after-popover"
                  style="anchor-name: --condition-after-anchor"
                  type="button"
                >
                  <span class="flex-1 text-left">{{
                    conditionAfter || "Select condition after..."
                  }}</span>
                  <i class="material-icons">expand_more</i>
                </button>
                <ul
                  class="dropdown menu w-52 rounded-box bg-base-100 shadow-sm"
                  popover
                  id="condition-after-popover"
                  style="position-anchor: --condition-after-anchor"
                >
                  <li>
                    <a @click="(e) => handleConditionAfter(e)"> Great </a>
                  </li>
                  <li>
                    <a @click="(e) => handleConditionAfter(e)"> Good </a>
                  </li>
                  <li>
                    <a @click="(e) => handleConditionAfter(e)"> Bad </a>
                  </li>
                  <li>
                    <a @click="(e) => handleConditionAfter(e)"> Broken </a>
                  </li>
                </ul>

                <button
                  @click="confirmReturn(currentSlip.custom_id)"
                  class="btn btn-success text-white"
                >
                  Accept Return
                </button>
              </div>
            </div>
          </div>

          <div class="grid grid-cols-1 lg:grid-cols-3 gap-6">
            <!-- Main Content -->
            <div class="lg:col-span-2 space-y-4">
              <!-- Gear List -->
              <div class="card bg-base-200">
                <div class="card-body p-4">
                  <h4 class="card-title text-base flex items-center gap-2">
                    <i class="material-icons text-sm">inventory_2</i>
                    Borrowed Gears
                  </h4>
                  <div class="space-y-2">
                    <div
                      v-for="gear in currentSlip.gear_borrowed"
                      :key="gear"
                      class="badge badge-lg badge-outline w-full justify-start"
                    >
                      {{ gear }}
                    </div>
                  </div>
                </div>
              </div>

              <!-- Condition Information -->
              <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div class="card bg-base-200">
                  <div class="card-body p-4">
                    <div class="flex items-center gap-2 mb-2">
                      <i class="material-icons text-sm opacity-70">assessment</i>
                      <span class="font-semibold text-sm">Condition Before</span>
                    </div>
                    <span class="badge badge-info capitalize p-2">
                      {{ currentSlip.condition_before }}
                    </span>
                  </div>
                </div>

                <div v-if="paginator.archived" class="card bg-base-200">
                  <div class="card-body p-4">
                    <div class="flex items-center gap-2 mb-2">
                      <i class="material-icons text-sm opacity-70">assessment</i>
                      <span class="font-semibold text-sm">Condition After</span>
                    </div>
                    <span class="badge badge-info capitalize p-2">
                      {{ currentSlip.condition_after }}
                    </span>
                  </div>
                </div>
              </div>

              <!-- Purpose Information -->
              <div v-if="currentSlip.purpose" class="card bg-base-200">
                <div class="card-body p-4">
                  <h4 class="card-title text-base flex items-center gap-2 mb-2">
                    <i class="material-icons text-sm">description</i>
                    Purpose
                  </h4>
                  <p class="text-sm whitespace-pre-wrap">{{ currentSlip.purpose }}</p>
                </div>
              </div>

              <!-- Date Information -->
              <div class="card bg-base-200">
                <div class="card-body p-4">
                  <h4 class="card-title text-base flex items-center gap-2 mb-3">
                    <i class="material-icons text-sm">schedule</i>
                    Important Dates
                  </h4>
                  <div class="space-y-2 text-sm">
                    <div class="flex justify-between">
                      <span class="opacity-70">Borrowed Date:</span>
                      <span class="font-medium">{{
                        new Date(currentSlip.borrowed_date).toLocaleString()
                      }}</span>
                    </div>
                    <div class="flex justify-between">
                      <span class="opacity-70">Expected Return:</span>
                      <span class="font-medium">{{
                        new Date(currentSlip.expected_return_date).toLocaleString()
                      }}</span>
                    </div>
                    <div v-if="paginator.archived" class="flex justify-between">
                      <span class="opacity-70">Actual Return:</span>
                      <span class="font-medium">{{
                        new Date(currentSlip.return_date).toLocaleString()
                      }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>

            <!-- Approval Timeline -->
            <div class="card bg-base-200">
              <div class="card-body p-4">
                <h4 class="card-title text-base flex items-center gap-2 mb-4">
                  <i class="material-icons text-sm">timeline</i>
                  Approval Progress
                </h4>

                <div class="space-y-4">
                  <!-- Circulations Manager -->
                  <div class="flex items-center gap-3">
                    <div
                      :class="[
                        'w-8 h-8 rounded-full flex items-center justify-center',
                        currentSlip.circulations_manager_signature
                          ? 'bg-success/20'
                          : 'bg-base-300',
                      ]"
                    >
                      <i
                        :class="[
                          'material-icons text-sm',
                          currentSlip.circulations_manager_signature
                            ? 'text-success'
                            : 'text-base-content/40',
                        ]"
                      >
                        {{
                          currentSlip.circulations_manager_signature
                            ? "check"
                            : "schedule"
                        }}
                      </i>
                    </div>
                    <div>
                      <p class="font-medium text-sm">Circulations Manager</p>
                      <p class="text-xs opacity-70">
                        {{
                          currentSlip.circulations_manager_signature
                            ? "Approved"
                            : "Pending"
                        }}
                      </p>
                    </div>
                  </div>

                  <!-- Managing Editor -->
                  <div class="flex items-center gap-3">
                    <div
                      :class="[
                        'w-8 h-8 rounded-full flex items-center justify-center',
                        currentSlip.managing_editor_signature
                          ? 'bg-success/20'
                          : 'bg-base-300',
                      ]"
                    >
                      <i
                        :class="[
                          'material-icons text-sm',
                          currentSlip.managing_editor_signature
                            ? 'text-success'
                            : 'text-base-content/40',
                        ]"
                      >
                        {{ currentSlip.managing_editor_signature ? "check" : "schedule" }}
                      </i>
                    </div>
                    <div>
                      <p class="font-medium text-sm">Managing Editor</p>
                      <p class="text-xs opacity-70">
                        {{
                          currentSlip.managing_editor_signature ? "Approved" : "Pending"
                        }}
                      </p>
                    </div>
                  </div>

                  <!-- Editor-in-Chief -->
                  <div class="flex items-center gap-3">
                    <div
                      :class="[
                        'w-8 h-8 rounded-full flex items-center justify-center',
                        currentSlip.editor_in_chief_signature
                          ? 'bg-success/20'
                          : 'bg-base-300',
                      ]"
                    >
                      <i
                        :class="[
                          'material-icons text-sm',
                          currentSlip.editor_in_chief_signature
                            ? 'text-success'
                            : 'text-base-content/40',
                        ]"
                      >
                        {{ currentSlip.editor_in_chief_signature ? "check" : "schedule" }}
                      </i>
                    </div>
                    <div>
                      <p class="font-medium text-sm">Editor-in-Chief</p>
                      <p class="text-xs opacity-70">
                        {{
                          currentSlip.editor_in_chief_signature ? "Approved" : "Pending"
                        }}
                      </p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <form method="dialog" class="modal-backdrop">
          <button>close</button>
        </form>
      </dialog>
    </div>
  </Transition>
</template>
