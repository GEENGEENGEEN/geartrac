<script setup>
import { ref, reactive, computed, onMounted, watch } from "vue";
import { api } from "@/api";
import { userPermissionLevel, userDetails } from "@/auth";
import Notify from "@/components/Notify.vue";
import Pagination from "@/components/Pagination.vue";
import SignatureChain from "@/components/SignatureChain.vue";
import {
  errorMessage,
  slipState,
  dueLabel,
  gearSummary,
  formatDay,
  formatDateTime,
  conditionMeta,
  CONDITIONS,
  nextSigner,
  roleName,
} from "@/lib/ui";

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
      notify.message = errorMessage(error);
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
      notify.message = errorMessage(error);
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
      notify.message = errorMessage(error);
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
      notify.message = errorMessage(error);
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function openSlipModal(slip) {
  Object.assign(currentSlip, slip);
  confirmingDecline.value = false;
  conditionAfter.value = undefined;
  document.querySelector("#slip-modal").showModal();
}

// One segmented control drives the three scope flags the API expects
const slipScope = computed({
  get: () => (paginator.archived ? "archived" : paginator.approvals ? "approvals" : "active"),
  set: (scope) => {
    paginator.active = scope === "active";
    paginator.archived = scope === "archived";
    paginator.approvals = scope === "approvals";
  },
});

const confirmingDecline = ref(false);
const fullName = computed(() => `${userDetails.value.first_name} ${userDetails.value.last_name}`);
const inOpenScope = computed(
  () => !paginator.archived && (paginator.active || paginator.approvals)
);

// Only the next person in the CM → ME → EIC chain is offered "Sign"
const canSign = computed(
  () => inOpenScope.value && nextSigner(currentSlip) === userDetails.value.designation
);
const canDecline = computed(
  () =>
    inOpenScope.value &&
    userPermissionLevel.value >= 2 &&
    !currentSlip.for_return &&
    !currentSlip.declined &&
    !currentSlip.returned &&
    !currentSlip[`${userDetails.value.designation}_signature`]
);
const canRequestReturn = computed(
  () =>
    currentSlip.editor_in_chief_signature &&
    currentSlip.slipped_by === fullName.value &&
    !(currentSlip.returned || currentSlip.declined || currentSlip.for_return)
);
const canConfirmReturn = computed(
  () =>
    userPermissionLevel.value >= 2 &&
    currentSlip.for_return &&
    userDetails.value.designation === "circulations_manager"
);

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
    <div v-if="isVisible" class="min-h-full pb-28 md:pb-10">
      <!-- Toolbar -->
      <header class="px-4 md:px-8 pt-6 pb-4 flex flex-col gap-4 max-w-6xl mx-auto">
        <div class="flex flex-wrap items-end justify-between gap-3">
          <h1 class="gt-large-title">Slips</h1>
          <label class="gt-search w-full sm:w-72">
            <i class="material-icons !text-lg" aria-hidden="true">search</i>
            <span class="gt-sr-only">Search by slip number</span>
            <input
              type="search"
              inputmode="numeric"
              placeholder="Slip number, e.g. 2026-148"
              v-model="paginator.search"
              @input="
                (e) => (paginator.search = e.target.value.replace(/[^0-9\-]/g, ''))
              "
            />
          </label>
        </div>

        <div class="flex flex-wrap items-center gap-2">
          <fieldset class="gt-segmented" aria-label="Which slips">
            <label>
              <input type="radio" name="slip-scope" value="active" v-model="slipScope" />
              <span>Active</span>
            </label>
            <label v-if="userPermissionLevel >= 3">
              <input type="radio" name="slip-scope" value="approvals" v-model="slipScope" />
              <span>To Sign</span>
            </label>
            <label>
              <input type="radio" name="slip-scope" value="archived" v-model="slipScope" />
              <span>Archived</span>
            </label>
          </fieldset>

          <div class="flex flex-wrap items-center gap-2" role="group" aria-label="Filter by borrow date">
            <input
              type="date"
              class="gt-field !w-auto !min-h-9 !py-1"
              aria-label="Borrowed on"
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
              v-if="paginator.date || paginator.month || paginator.year"
              class="gt-btn gt-btn-plain !min-h-9"
              @click="
                paginator.date = '';
                paginator.month = '';
                paginator.year = '';
              "
            >
              Clear Dates
            </button>
          </div>
        </div>
      </header>

      <main class="px-4 md:px-8 max-w-6xl mx-auto flex flex-col gap-4">
        <!-- Empty state -->
        <div v-if="!paginator.slips.length" class="gt-list gt-empty">
          <i class="material-icons" aria-hidden="true">receipt_long</i>
          <p class="gt-headline text-gt-label">
            {{
              paginator.approvals
                ? "Nothing to Sign"
                : paginator.archived
                ? "No Archived Slips"
                : "No Active Slips"
            }}
          </p>
          <p class="gt-subhead">
            {{
              paginator.search || paginator.date || paginator.month || paginator.year
                ? "No slip matches these filters."
                : paginator.approvals
                ? "Slips waiting for your signature show up here."
                : paginator.archived
                ? "Returned and declined slips show up here."
                : "Select gear in Gears and choose Borrow to file a slip."
            }}
          </p>
        </div>

        <!-- Slips -->
        <ul v-else class="grid gap-3 sm:grid-cols-2 xl:grid-cols-3" aria-label="Slips">
          <li v-for="slip in paginator.slips" :key="slip.custom_id">
            <button class="gt-slip h-full" data-shot="slip-open" @click="openSlipModal(slip)">
              <span class="flex items-start justify-between gap-3 w-full">
                <span class="min-w-0">
                  <span class="block gt-footnote gt-mono text-gt-label-2">No. {{ slip.custom_id }}</span>
                  <span class="block gt-headline truncate">{{ slip.slipped_by }}</span>
                </span>
                <span class="gt-status gt-pill shrink-0" :class="`tone-${slipState(slip).tone}`">
                  <i class="material-icons" aria-hidden="true">{{ slipState(slip).icon }}</i>
                  {{ slipState(slip).label }}
                </span>
              </span>

              <span class="gt-subhead text-gt-label-2 gt-clamp-2">
                {{ gearSummary(slip.gear_borrowed) }}
              </span>

              <span class="mt-auto flex flex-wrap items-center justify-between gap-2 w-full">
                <span
                  v-if="slip.returned"
                  class="gt-status tone-neutral !font-medium"
                >
                  <i class="material-icons" aria-hidden="true">task_alt</i>
                  Returned {{ formatDay(slip.return_date) }}
                </span>
                <span
                  v-else-if="!slip.declined"
                  class="gt-status !font-medium"
                  :class="`tone-${dueLabel(slip.expected_return_date).tone}`"
                >
                  <i class="material-icons" aria-hidden="true">{{ dueLabel(slip.expected_return_date).icon }}</i>
                  {{ dueLabel(slip.expected_return_date).text }}
                </span>
                <span v-else></span>
                <SignatureChain :slip="slip" />
              </span>
            </button>
          </li>
        </ul>

        <Pagination
          :total-items="paginator.pagesCount"
          :items-per-page="6"
          :current-page="paginator.currentPage"
          :next="paginator.next"
          :previous="paginator.previous"
          @update:current-page="(n) => (paginator.currentPage = n)"
          @update-page="getSlips()"
        />
      </main>

      <!-- Slip sheet -->
      <dialog id="slip-modal" class="modal modal-bottom sm:modal-middle" aria-labelledby="slip-sheet-title">
        <div class="modal-box gt-sheet sm:max-w-xl">
          <header class="gt-sheet-header">
            <div class="min-w-0">
              <p class="gt-footnote text-gt-label-2">Borrower’s Slip</p>
              <h2 id="slip-sheet-title" class="gt-title gt-mono">No. {{ currentSlip.custom_id }}</h2>
              <p class="gt-callout mt-1 flex flex-wrap items-center gap-x-2 gap-y-1">
                <span>{{ currentSlip.slipped_by }}</span>
                <span class="gt-status gt-pill" :class="`tone-${slipState(currentSlip).tone}`">
                  <i class="material-icons" aria-hidden="true">{{ slipState(currentSlip).icon }}</i>
                  {{ slipState(currentSlip).label }}
                </span>
              </p>
            </div>
            <form method="dialog">
              <button class="gt-btn gt-btn-plain">Done</button>
            </form>
          </header>

          <div class="gt-sheet-body">
            <section>
              <h3 class="gt-section-header">Signatures</h3>
              <SignatureChain :slip="currentSlip" variant="full" />
            </section>

            <section>
              <h3 class="gt-section-header">Items ({{ currentSlip.gear_borrowed?.length || 0 }})</h3>
              <ul class="gt-list">
                <li v-for="gear in currentSlip.gear_borrowed" :key="gear" class="gt-row !min-h-11 gt-callout">
                  {{ gear }}
                </li>
              </ul>
            </section>

            <section>
              <h3 class="gt-section-header">Details</h3>
              <dl class="gt-list">
                <div class="gt-kv">
                  <dt>Borrowed</dt>
                  <dd>{{ formatDateTime(currentSlip.borrowed_date) }}</dd>
                </div>
                <div class="gt-kv">
                  <dt>Due back</dt>
                  <dd
                    :class="
                      !currentSlip.returned && !currentSlip.declined
                        ? `tone-${dueLabel(currentSlip.expected_return_date).tone}`
                        : ''
                    "
                  >
                    {{ formatDateTime(currentSlip.expected_return_date) }}
                  </dd>
                </div>
                <div v-if="currentSlip.return_date" class="gt-kv">
                  <dt>Returned</dt>
                  <dd>{{ formatDateTime(currentSlip.return_date) }}</dd>
                </div>
                <div class="gt-kv">
                  <dt>Condition at pickup</dt>
                  <dd>{{ conditionMeta(currentSlip.condition_before).label }}</dd>
                </div>
                <div v-if="currentSlip.returned" class="gt-kv">
                  <dt>Condition at return</dt>
                  <dd>{{ conditionMeta(currentSlip.condition_after).label }}</dd>
                </div>
              </dl>
            </section>

            <section v-if="currentSlip.purpose">
              <h3 class="gt-section-header">Purpose</h3>
              <p class="gt-list px-4 py-3 gt-callout whitespace-pre-wrap">{{ currentSlip.purpose }}</p>
            </section>

            <fieldset v-if="canConfirmReturn">
              <legend class="gt-section-header !px-0">Condition at Return</legend>
              <div class="gt-segmented w-full">
                <label v-for="c in CONDITIONS" :key="c.value">
                  <input type="radio" name="condition-after" :value="c.value" v-model="conditionAfter" />
                  <span>{{ c.label }}</span>
                </label>
              </div>
              <p class="gt-field-hint">Inspect every item before you confirm.</p>
            </fieldset>
          </div>

          <footer v-if="confirmingDecline" class="gt-sheet-footer !justify-between items-center" role="alertdialog" aria-labelledby="decline-q">
            <p id="decline-q" class="gt-subhead flex-1 min-w-[12rem]">
              Decline slip No. {{ currentSlip.custom_id }}? The borrower is notified and the gear is
              released.
            </p>
            <div class="flex gap-2">
              <button class="gt-btn gt-btn-plain" @click="confirmingDecline = false">Keep Slip</button>
              <button class="gt-btn gt-btn-destructive-filled" @click="declineSlip(currentSlip.custom_id)">
                Decline Slip
              </button>
            </div>
          </footer>
          <footer
            v-else-if="canSign || canDecline || canRequestReturn || canConfirmReturn"
            class="gt-sheet-footer"
          >
            <button v-if="canDecline" class="gt-btn gt-btn-destructive mr-auto" @click="confirmingDecline = true">
              Decline…
            </button>
            <button v-if="canSign" class="gt-btn gt-btn-prominent" @click="acceptSlip(currentSlip.custom_id)">
              <i class="material-icons" aria-hidden="true">draw</i>
              Sign as {{ roleName(userDetails.designation) }}
            </button>
            <button v-if="canRequestReturn" class="gt-btn gt-btn-prominent" @click="returnSlip(currentSlip.custom_id)">
              <i class="material-icons" aria-hidden="true">assignment_return</i>
              Request Return
            </button>
            <button
              v-if="canConfirmReturn"
              class="gt-btn gt-btn-prominent"
              :disabled="!conditionAfter"
              @click="confirmReturn(currentSlip.custom_id)"
            >
              <i class="material-icons" aria-hidden="true">task_alt</i>
              Confirm Return
            </button>
          </footer>
        </div>
        <form method="dialog" class="modal-backdrop">
          <button tabindex="-1" aria-label="Close">close</button>
        </form>
      </dialog>
    </div>
  </Transition>
</template>
