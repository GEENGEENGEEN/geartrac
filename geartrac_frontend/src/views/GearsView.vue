<script setup>
import { ref, reactive, computed, onMounted, watch } from "vue";
import { api } from "@/api";
import { userDetails } from "@/auth";
import Pagination from "@/components/Pagination.vue";
import Notify from "@/components/Notify.vue";
import { errorMessage, conditionMeta, CONDITIONS } from "@/lib/ui";

const conditionBefore = ref();
const isVisible = ref();
const currentGear = reactive({});
const unuseToggle = ref(false);
const useToggle = ref(false);
const purposeText = ref("");
const gearCondition = ref();

const paginator = reactive({
  gears: [],
  gearIds: [],
  available: null,
  request_user_owner: false,
  returnDatePicked: null,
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

watch(
  () => [paginator.available, paginator.request_user_owner],
  () => {
    paginator.currentPage = 1; // Reset to page 1 when filters change
    getGears();
  }
);

watch(
  () => paginator.search,
  () => {
    paginator.currentPage = 1; // Reset to page 1 when searching
    getGears();
  }
);

async function getGears() {
  try {
    const response = await api.get("gear/", {
      params: {
        page: paginator.currentPage,
        request_user_owner: paginator.request_user_owner,
        available: paginator.available,

        search: paginator.search,
      },
    });

    paginator.gears = response.data.results;
    paginator.pagesCount = response.data.count;
    paginator.next = response.data.next;
    paginator.previous = response.data.previous;
  } catch (error) {
    console.log(error);
  }
}

function handleCheckboxChange(gear, event) {
  const fullName = `${userDetails.value.first_name} ${userDetails.value.last_name}`;
  const isChecked = event.target.checked;
  const isUsedByUser = gear.used_by === fullName;

  if (isChecked) {
    if (isUsedByUser) unuseToggle.value = true;
    else useToggle.value = true;

    paginator.gearIds.push(gear.id);
  } else {
    paginator.gearIds = paginator.gearIds.filter((gearId) => gearId !== gear.id);

    const noSelectedGears = paginator.gearIds.length === 0;
    if (noSelectedGears) {
      unuseToggle.value = false;
      useToggle.value = false;
    }
  }
}

function useGear() {
  if (!paginator.gearIds.length) {
    notify.message = "Please select a gear.";
    notify.messageTitle = "Error";
    notify.error = true;

    return;
  }

  api
    .post("gear/", {
      action: "use",
      gear_id: paginator.gearIds,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      paginator.gearIds = [];
      useToggle.value = false;

      getGears();
    })
    .catch((error) => {
      notify.message = errorMessage(error);
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function unuseGear() {
  api
    .put("gear/", {
      action: "unuse",
      gear_id: paginator.gearIds,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      paginator.gearIds = [];
      unuseToggle.value = false;

      getGears();
    })
    .catch((error) => {
      notify.message = errorMessage(error);
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function handleBorrow() {
  if (!paginator.gearIds.length) {
    notify.message = "Please select a gear.";
    notify.messageTitle = "Error";
    notify.error = true;

    return;
  }

  if (unuseToggle.value) {
    notify.message = "Cannot borrow gear you are already using. Please unuse it first.";
    notify.messageTitle = "Error";
    notify.error = true;

    return;
  }

  // Set default date to tomorrow
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  paginator.returnDatePicked = tomorrow.toISOString().split("T")[0];

  const modal = document.getElementById("borrow-modal");
  modal.showModal();
}

function borrowGear() {
  if (!paginator.returnDatePicked) {
    notify.message = "Please select an expected return date.";
    notify.messageTitle = "Error";
    notify.error = true;
    return;
  }

  const returnDate = new Date(paginator.returnDatePicked);
  returnDate.setHours(23, 59, 0);

  api
    .post("gear/", {
      action: "borrow",
      gear_id: paginator.gearIds,
      expected_return_date: returnDate,
      condition_before: conditionBefore.value,
      purpose: purposeText.value,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = response.status === 200 ? "Success" : "Error";
      notify.success = true;

      paginator.gearIds = [];
      purposeText.value = "";
      conditionBefore.value = undefined;
      useToggle.value = false;
      document.querySelector("#borrow-modal").close();

      getGears();
    })
    .catch((error) => {
      notify.message = errorMessage(error);
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function returnDateHandler(datetime) {
  const returnDate = new Date(datetime);
  const currentDate = new Date();
  currentDate.setHours(0, 0, 0, 0);

  if (returnDate <= currentDate) {
    notify.message = "Return date must be a future date.";
    notify.messageTitle = "Error";
    notify.error = true;

    document.querySelector("#borrow-modal").close();

    return (paginator.returnDatePicked = null);
  }

  paginator.returnDatePicked = datetime;
}

function gearStatus(gear) {
  const fullName = `${userDetails.value.first_name} ${userDetails.value.last_name}`;
  if (gear.condition === "broken") return "Broken";
  if (gear.used_by === fullName) return "Used by You";
  else if (gear.borrowed_by === fullName) return "Borrowed by You";
  else if (gear.used || gear.borrowed) return "Not available";
  else return "Available";
}

function gearCheckbox(gear) {
  const fullName = `${userDetails.value.first_name} ${userDetails.value.last_name}`;
  const isUsedByUser = gear.used_by === fullName;
  const isChecked = paginator.gearIds.includes(gear.id);

  // Disable broken gears
  if (gear.condition === "broken") return true;

  if (useToggle.value) {
    // Allow unchecking a gear that's already checked
    if (isChecked) return false;
    return gear.used || gear.borrowed || isUsedByUser;
  }

  if (unuseToggle.value) {
    // Allow unchecking a gear that's already checked
    if (isChecked) return false;
    return !isUsedByUser;
  }

  if (isUsedByUser) return false;
  return gear.used || gear.borrowed;
}

function canUpdateCondition() {
  const allowedDesignations = [
    "circulations_manager",
    "managing_editor",
    "editor_in_chief",
  ];
  return allowedDesignations.includes(userDetails.value.designation);
}

function updateGearCondition() {
  if (!gearCondition.value) {
    notify.message = "Please select a condition.";
    notify.messageTitle = "Error";
    notify.error = true;
    return;
  }

  api
    .put("gear/", {
      action: "update_condition",
      gear_id: currentGear.id,
      condition: gearCondition.value,
    })
    .then((response) => {
      notify.message = response.data.message;
      notify.messageTitle = "Success";
      notify.success = true;

      document.querySelector("#gear-modal").close();
      gearCondition.value = null;
      getGears();
    })
    .catch((error) => {
      notify.message = errorMessage(error, "Couldn’t update the condition. Try again.");
      notify.messageTitle = "Error";
      notify.error = true;
    });
}

// Selected gear on the current page, for the borrow sheet
const selectedGears = computed(() =>
  paginator.gears.filter((g) => paginator.gearIds.includes(g.id))
);

function clearSelection() {
  paginator.gearIds = [];
  useToggle.value = false;
  unuseToggle.value = false;
}

// Status wording, icon and tone for a gear row (built on gearStatus)
function gearStatusMeta(gear) {
  const status = gearStatus(gear);
  const holder = gear.used_by || gear.borrowed_by;
  if (status === "Broken") return { label: "Broken", tone: "red", icon: "build" };
  if (status === "Used by You") return { label: "In use by you", tone: "neutral", icon: "person" };
  if (status === "Borrowed by You") return { label: "Borrowed by you", tone: "neutral", icon: "person" };
  if (status === "Not available")
    return {
      label: `${gear.used_by ? "In use" : "Borrowed"} · ${holder}`,
      tone: "orange",
      icon: gear.used_by ? "play_circle" : "assignment",
    };
  return { label: "Available", tone: "green", icon: "check_circle" };
}

function openGearModal(gear) {
  Object.assign(currentGear, gear);
  gearCondition.value = gear.condition;
  document.querySelector("#gear-modal").showModal();
}

onMounted(() => {
  getGears();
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
          <h1 class="gt-large-title">Gears</h1>
          <label class="gt-search w-full sm:w-72">
            <i class="material-icons !text-lg" aria-hidden="true">search</i>
            <span class="gt-sr-only">Search gear</span>
            <input
              type="search"
              placeholder="Search by name"
              v-model="paginator.search"
              @input="
                (e) =>
                  (paginator.search = e.target.value.replace(/[^a-zA-Z0-9\s]/g, ''))
              "
            />
          </label>
        </div>

        <div class="flex flex-wrap gap-2">
          <fieldset class="gt-segmented" aria-label="Whose gear">
            <label>
              <input type="radio" name="gear-owner" :value="false" v-model="paginator.request_user_owner" />
              <span>All Gear</span>
            </label>
            <label>
              <input type="radio" name="gear-owner" :value="true" v-model="paginator.request_user_owner" />
              <span>With Me</span>
            </label>
          </fieldset>
          <fieldset class="gt-segmented" aria-label="Availability">
            <label>
              <input type="radio" name="gear-available" :value="null" v-model="paginator.available" />
              <span>Any Status</span>
            </label>
            <label>
              <input type="radio" name="gear-available" :value="true" v-model="paginator.available" />
              <span>Available</span>
            </label>
            <label>
              <input type="radio" name="gear-available" :value="false" v-model="paginator.available" />
              <span>Unavailable</span>
            </label>
          </fieldset>
        </div>
      </header>

      <main class="px-4 md:px-8 max-w-6xl mx-auto flex flex-col gap-4">
        <!-- Selection bar: inline on wide windows, above the tab bar on phones -->
        <div
          v-if="paginator.gearIds.length"
          class="gt-glass md:bg-gt-raised fixed md:static z-30 left-3 right-3 bottom-[calc(4.75rem+env(safe-area-inset-bottom))] md:bottom-auto rounded-2xl md:rounded-xl px-4 py-3 flex flex-wrap items-center gap-3 shadow-[var(--gt-shadow-pop)] md:shadow-[var(--gt-shadow-card)]"
          role="toolbar"
          aria-label="Selected gear"
        >
          <div class="flex items-center justify-between gap-3 w-full md:w-auto md:flex-1">
            <p class="gt-callout font-semibold">{{ paginator.gearIds.length }} selected</p>
            <button class="gt-btn gt-btn-plain" @click="clearSelection">Deselect</button>
          </div>
          <div class="flex gap-2 w-full md:w-auto">
            <button v-if="useToggle" class="gt-btn flex-1 md:flex-none" @click="useGear">
              <i class="material-icons" aria-hidden="true">play_circle</i>
              Use
            </button>
            <button v-if="unuseToggle" class="gt-btn flex-1 md:flex-none" @click="unuseGear">
              <i class="material-icons" aria-hidden="true">stop_circle</i>
              Stop Using
            </button>
            <button v-if="!unuseToggle" class="gt-btn gt-btn-prominent flex-1 md:flex-none" @click="handleBorrow">
              <i class="material-icons" aria-hidden="true">assignment</i>
              Borrow…
            </button>
          </div>
        </div>

        <!-- Empty state -->
        <div v-if="!paginator.gears.length" class="gt-list gt-empty">
          <i class="material-icons" aria-hidden="true">inventory_2</i>
          <p class="gt-headline text-gt-label">No Gear Found</p>
          <p class="gt-subhead">
            {{
              paginator.search
                ? `Nothing matches “${paginator.search}”. Check the spelling or clear the search.`
                : "Try another filter above."
            }}
          </p>
        </div>

        <!-- Gear list -->
        <div v-else>
          <div
            class="hidden md:grid grid-cols-[2.25rem_minmax(0,1fr)_7rem_14rem_1.25rem] gap-4 px-4 pb-2 gt-footnote font-semibold text-gt-label-2"
            aria-hidden="true"
          >
            <span></span>
            <span>Item</span>
            <span>Condition</span>
            <span>Status</span>
            <span></span>
          </div>
          <ul class="gt-list" aria-label="Gear">
            <li
              v-for="gear in paginator.gears"
              :key="gear.property_number"
              class="gt-row gt-row-button !grid grid-cols-[2.25rem_minmax(0,1fr)_1.25rem] md:grid-cols-[2.25rem_minmax(0,1fr)_7rem_14rem_1.25rem] gap-x-4"
              :class="{ 'is-selected': paginator.gearIds.includes(gear.id) }"
              style="--gt-row-inset: 4.25rem"
            >
              <span class="gt-row-above grid place-items-center w-9 h-9">
                <input
                  type="checkbox"
                  class="gt-check"
                  :aria-label="`Select ${gear.name}`"
                  :value="gear"
                  @change="handleCheckboxChange(gear, $event)"
                  :disabled="gearCheckbox(gear)"
                  :checked="paginator.gearIds.includes(gear.id)"
                />
              </span>

              <button class="gt-row-hit min-w-0" data-shot="gear-row" @click="openGearModal(gear)">
                <span class="block gt-callout font-semibold truncate">{{ gear.name }}</span>
                <span class="block gt-footnote gt-mono text-gt-label-2">
                  {{ gear.property_number }}
                </span>
                <!-- Compact widths: status and condition sit under the name -->
                <span class="md:hidden mt-1 flex flex-wrap gap-x-3 gap-y-1">
                  <span class="gt-status" :class="`tone-${gearStatusMeta(gear).tone}`">
                    <i class="material-icons" aria-hidden="true">{{ gearStatusMeta(gear).icon }}</i>
                    {{ gearStatusMeta(gear).label }}
                  </span>
                  <span
                    v-if="gear.condition !== 'broken'"
                    class="gt-status !font-medium"
                    :class="`tone-${conditionMeta(gear.condition).tone}`"
                  >
                    {{ conditionMeta(gear.condition).label }} condition
                  </span>
                </span>
              </button>

              <span
                class="hidden md:inline-flex gt-status !font-medium"
                :class="`tone-${conditionMeta(gear.condition).tone}`"
              >
                <i
                  v-if="conditionMeta(gear.condition).icon"
                  class="material-icons"
                  aria-hidden="true"
                  >{{ conditionMeta(gear.condition).icon }}</i
                >
                {{ conditionMeta(gear.condition).label }}
              </span>

              <span
                class="hidden md:inline-flex gt-status min-w-0"
                :class="`tone-${gearStatusMeta(gear).tone}`"
              >
                <i class="material-icons" aria-hidden="true">{{ gearStatusMeta(gear).icon }}</i>
                <span class="truncate">{{ gearStatusMeta(gear).label }}</span>
              </span>

              <i class="material-icons gt-chevron" aria-hidden="true">chevron_right</i>
            </li>
          </ul>
        </div>

        <Pagination
          :total-items="paginator.pagesCount"
          :items-per-page="5"
          :current-page="paginator.currentPage"
          :next="paginator.next"
          :previous="paginator.previous"
          @update:current-page="(n) => (paginator.currentPage = n)"
          @update-page="getGears()"
        />
      </main>

      <!-- Gear sheet -->
      <dialog id="gear-modal" class="modal modal-bottom sm:modal-middle" aria-labelledby="gear-sheet-title">
        <div class="modal-box gt-sheet sm:max-w-lg">
          <header class="gt-sheet-header">
            <div class="min-w-0">
              <p class="gt-footnote gt-mono text-gt-label-2">{{ currentGear.property_number }}</p>
              <h2 id="gear-sheet-title" class="gt-title">{{ currentGear.name }}</h2>
            </div>
            <form method="dialog">
              <button class="gt-btn gt-btn-plain">Done</button>
            </form>
          </header>

          <div class="gt-sheet-body">
            <p
              class="gt-status gt-pill self-start !py-1.5 !px-3"
              :class="`tone-${gearStatusMeta(currentGear).tone}`"
            >
              <i class="material-icons" aria-hidden="true">{{ gearStatusMeta(currentGear).icon }}</i>
              {{ gearStatusMeta(currentGear).label }}
            </p>

            <dl class="gt-list">
              <div class="gt-kv">
                <dt>Condition</dt>
                <dd :class="`tone-${conditionMeta(currentGear.condition).tone}`">
                  {{ conditionMeta(currentGear.condition).label }}
                </dd>
              </div>
              <div class="gt-kv">
                <dt>Owner</dt>
                <dd>{{ currentGear.owner || "—" }}</dd>
              </div>
              <div v-if="currentGear.used_by" class="gt-kv">
                <dt>In use by</dt>
                <dd>{{ currentGear.used_by }}</dd>
              </div>
              <div v-if="currentGear.borrowed_by" class="gt-kv">
                <dt>Borrowed by</dt>
                <dd>{{ currentGear.borrowed_by }}</dd>
              </div>
            </dl>

            <section>
              <h3 class="gt-section-header">Description</h3>
              <p class="gt-list px-4 py-3 gt-callout" :class="{ 'text-gt-label-2': !currentGear.unit_description }">
                {{ currentGear.unit_description || "No description yet." }}
              </p>
            </section>

            <section v-if="canUpdateCondition()">
              <h3 class="gt-section-header">Update Condition</h3>
              <div class="gt-list p-4 flex flex-col gap-3">
                <fieldset class="gt-segmented w-full" aria-label="Condition">
                  <label v-for="c in CONDITIONS" :key="c.value">
                    <input type="radio" name="gear-condition" :value="c.value" v-model="gearCondition" />
                    <span>{{ c.label }}</span>
                  </label>
                </fieldset>
                <button
                  class="gt-btn self-end"
                  :disabled="!gearCondition || gearCondition === currentGear.condition"
                  @click="updateGearCondition"
                >
                  Save Condition
                </button>
              </div>
            </section>
          </div>
        </div>
        <form method="dialog" class="modal-backdrop">
          <button tabindex="-1" aria-label="Close">close</button>
        </form>
      </dialog>

      <!-- Borrow sheet -->
      <dialog id="borrow-modal" class="modal modal-bottom sm:modal-middle" aria-labelledby="borrow-sheet-title">
        <div class="modal-box gt-sheet sm:max-w-md">
          <header class="gt-sheet-header">
            <div>
              <h2 id="borrow-sheet-title" class="gt-title">New Borrower’s Slip</h2>
              <p class="gt-subhead text-gt-label-2 mt-1">
                Needs signatures from the Circulations Manager, Managing Editor and Editor-in-Chief.
              </p>
            </div>
          </header>

          <div class="gt-sheet-body">
            <section>
              <h3 class="gt-section-header">Items ({{ paginator.gearIds.length }})</h3>
              <ul class="gt-list">
                <li v-for="g in selectedGears" :key="g.id" class="gt-row !min-h-11">
                  <span class="flex-1 gt-callout">{{ g.name }}</span>
                  <span class="gt-footnote gt-mono text-gt-label-2">{{ g.property_number }}</span>
                </li>
                <li
                  v-if="selectedGears.length < paginator.gearIds.length"
                  class="gt-row !min-h-11 gt-callout text-gt-label-2"
                >
                  And {{ paginator.gearIds.length - selectedGears.length }} more from other pages
                </li>
              </ul>
            </section>

            <div>
              <label class="gt-field-label" for="borrow-return-date">Return By</label>
              <input
                id="borrow-return-date"
                type="date"
                class="gt-field"
                v-model="paginator.returnDatePicked"
                :min="
                  new Date(new Date().setDate(new Date().getDate() + 1))
                    .toISOString()
                    .split('T')[0]
                "
                @change="(e) => returnDateHandler(e.target.value)"
              />
              <p class="gt-field-hint">Due back by 11:59 PM on this date.</p>
            </div>

            <fieldset>
              <legend class="gt-field-label">Condition at Pickup</legend>
              <div class="gt-segmented w-full">
                <label v-for="c in CONDITIONS" :key="c.value">
                  <input type="radio" name="condition-before" :value="c.value" v-model="conditionBefore" />
                  <span>{{ c.label }}</span>
                </label>
              </div>
              <p class="gt-field-hint">Check each item before you take it.</p>
            </fieldset>

            <div>
              <label class="gt-field-label" for="borrow-purpose">
                Purpose <span class="font-normal text-gt-label-2">(optional)</span>
              </label>
              <textarea
                id="borrow-purpose"
                class="gt-field"
                placeholder="For example: University Week coverage"
                v-model="purposeText"
                rows="3"
              ></textarea>
            </div>
          </div>

          <footer class="gt-sheet-footer">
            <form method="dialog">
              <button class="gt-btn gt-btn-plain">Cancel</button>
            </form>
            <button
              class="gt-btn gt-btn-prominent"
              :disabled="!conditionBefore || !paginator.returnDatePicked"
              @click="borrowGear"
            >
              Submit Slip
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
