<script setup>
import { ref, reactive, onMounted, watch } from "vue";
import { api } from "@/api";
import { userDetails } from "@/auth";
import Pagination from "@/components/Pagination.vue";
import Notify from "@/components/Notify.vue";
import "cally";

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
    isVisible.value = false;
    setTimeout(() => {
      isVisible.value = true;
    }, 200);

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

function cycleAvailability() {
  if (paginator.available === null) {
    paginator.available = true;
  } else if (paginator.available === true) {
    paginator.available = false;
  } else {
    paginator.available = null;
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
      notify.message = error.response.data.error;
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
      notify.message = error.response.data.error;
      notify.messageTitle = error.response.status === 200 ? "Success" : "Error";
      notify.error = true;
    });
}

function handleConditionBefore(e) {
  const condition = e.target.innerText.trim();
  conditionBefore.value = condition;
  // Close the popover
  document.getElementById("condition-popover").hidePopover();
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
      useToggle.value = false;

      getGears();
    })
    .catch((error) => {
      notify.message = error.response.data.error;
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

function handleConditionChange(e) {
  const condition = e.target.innerText.trim().toLowerCase();
  gearCondition.value = condition;
  document.getElementById("gear-condition-popover").hidePopover();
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
      notify.message = error.response?.data?.error || "Failed to update condition";
      notify.messageTitle = "Error";
      notify.error = true;
    });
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
                placeholder="Search gears by name..."
                class="grow"
                v-model="paginator.search"
                @input="
                  (e) =>
                    (paginator.search = e.target.value.replace(/[^a-zA-Z0-9\s]/g, ''))
                "
              />
            </label>
          </div>

          <div class="flex gap-3">
            <button
              @click="paginator.request_user_owner = !paginator.request_user_owner"
              class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600"
            >
              <i class="material-icons text-sm">{{
                paginator.request_user_owner ? "person" : "group"
              }}</i>
              {{ paginator.request_user_owner ? "Your Gears" : "All Users" }}
            </button>
            <button
              @click="cycleAvailability"
              class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600"
            >
              <i class="material-icons text-sm">
                {{
                  paginator.available === null
                    ? "apps"
                    : paginator.available
                    ? "check_circle"
                    : "cancel"
                }}
              </i>
              {{
                paginator.available === null
                  ? "All Status"
                  : paginator.available
                  ? "Available"
                  : "Unavailable"
              }}
            </button>
          </div>
        </div>
      </div>

      <!-- Main Content -->
      <div class="flex-1 overflow-auto theme-bg-primary">
        <div class="max-w-7xl mx-auto p-6">
          <!-- Action Bar -->
          <div
            v-if="paginator.gearIds.length"
            class="mb-6 p-4 theme-bg-secondary rounded-xl border theme-border-secondary"
          >
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-3">
                <div
                  class="w-8 h-8 bg-blue-100 dark:bg-blue-900 rounded-full flex items-center justify-center"
                >
                  <i class="material-icons text-blue-600 dark:text-blue-400 text-sm"
                    >check_circle</i
                  >
                </div>
                <span class="theme-text-primary font-medium"
                  >{{ paginator.gearIds.length }} gear(s) selected</span
                >
              </div>
              <div class="flex gap-3">
                <button v-if="useToggle" @click="useGear" class="btn btn-success">
                  <i class="material-icons text-sm">play_circle</i>
                  Use
                </button>
                <button v-if="unuseToggle" @click="unuseGear" class="btn btn-warning">
                  <i class="material-icons text-sm">pause_circle</i>
                  Unuse
                </button>
                <button
                  @click="handleBorrow"
                  class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600"
                >
                  <i class="material-icons text-sm">assignment</i>
                  Borrow
                </button>
              </div>
            </div>
          </div>

          <!-- Pagination -->
          <div v-if="paginator.gears.length" class="mb-6">
            <Pagination
              :total-items="paginator.pagesCount"
              :current-page="paginator.currentPage"
              :next="paginator.next"
              :previous="paginator.previous"
              @update:current-page="(n) => (paginator.currentPage = n)"
              @update-page="getGears()"
            />
          </div>

          <!-- Empty State -->
          <div v-if="!paginator.gears.length" class="text-center py-16">
            <div
              class="w-24 h-24 mx-auto mb-6 bg-gray-100 dark:bg-gray-800 rounded-full flex items-center justify-center"
            >
              <i class="material-icons text-gray-400 text-3xl">inventory_2</i>
            </div>
            <h3 class="text-xl font-semibold theme-text-primary mb-2">No gears found</h3>
            <p class="theme-text-secondary">
              Try adjusting your search criteria or filters
            </p>
          </div>

          <!-- Gears List -->
          <div
            v-if="paginator.gears.length"
            class="theme-bg-secondary rounded-lg border theme-border-secondary overflow-hidden"
          >
            <!-- List Header -->
            <div class="theme-bg-primary border-b theme-border-secondary p-4">
              <div
                class="grid grid-cols-12 gap-4 items-center text-sm font-medium theme-text-secondary"
              >
                <div class="col-span-1 text-center">Select</div>
                <div class="col-span-3">Gear Info</div>
                <div class="col-span-2">Owner</div>
                <div class="col-span-2">Current User</div>
                <div class="col-span-2">Status</div>
                <div class="col-span-2 text-center">Actions</div>
              </div>
            </div>

            <!-- List Items -->
            <div class="divide-y theme-border-secondary">
              <div
                v-for="gear in paginator.gears"
                :key="gear.property_number"
                class="p-4 hover:theme-bg-hover transition-all duration-200"
              >
                <div class="grid grid-cols-12 gap-4 items-center">
                  <!-- Checkbox -->
                  <div class="col-span-1 flex justify-center">
                    <input
                      type="checkbox"
                      :value="gear"
                      @change="handleCheckboxChange(gear, $event)"
                      :disabled="gearCheckbox(gear)"
                      :checked="paginator.gearIds.includes(gear.id)"
                      class="checkbox checkbox-info border-2 border-base-content/20"
                    />
                  </div>

                  <!-- Gear Info -->
                  <div class="col-span-3">
                    <div class="flex gap-2 items-center">
                      <h3 class="font-semibold theme-text-primary text-sm">
                        {{ gear.name }}
                      </h3>
                      <span
                        class="badge badge-xs capitalize mt-1 p-2"
                        :class="{
                          'badge-success': gear.condition === 'great',
                          'badge-info': gear.condition === 'good',
                          'badge-warning': gear.condition === 'bad',
                          'badge-error': gear.condition === 'broken',
                        }"
                      >
                        {{ gear.condition }}
                      </span>
                    </div>
                    <p class="text-xs theme-text-tertiary">
                      {{ gear.property_number }}
                    </p>
                  </div>

                  <!-- Owner -->
                  <div class="col-span-2">
                    <p class="text-sm theme-text-secondary">{{ gear.owner }}</p>
                  </div>

                  <!-- Current User -->
                  <div class="col-span-2">
                    <p class="text-sm theme-text-secondary">
                      {{ gear.used_by || gear.borrowed_by || "None" }}
                    </p>
                  </div>

                  <!-- Status Badge -->
                  <div class="col-span-2">
                    <span
                      :class="[
                        'px-3 py-1 text-xs font-medium rounded-full inline-block',
                        gearStatus(gear) === 'Available'
                          ? 'bg-emerald-100 dark:bg-emerald-900 text-emerald-700 dark:text-emerald-300'
                          : gearStatus(gear).includes('You')
                          ? 'bg-blue-100 dark:bg-blue-900 text-blue-700 dark:text-blue-300'
                          : 'bg-red-100 dark:bg-red-900 text-red-700 dark:text-red-300',
                      ]"
                    >
                      {{ gearStatus(gear) }}
                    </span>
                  </div>

                  <!-- Action Buttons -->
                  <div class="col-span-2 flex justify-center">
                    <button
                      @click="openGearModal(gear)"
                      class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600 btn-sm"
                    >
                      <i class="material-icons text-sm">visibility</i>
                      View
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Gear Details Modal -->
      <dialog id="gear-modal" class="modal modal-bottom sm:modal-middle">
        <div class="modal-box">
          <form method="dialog">
            <button class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">
              <i class="material-icons">close</i>
            </button>
          </form>

          <h3 class="font-bold text-xl mb-1 pr-10">{{ currentGear.name }}</h3>
          <p class="text-sm opacity-70 mb-4">
            Property #{{ currentGear.property_number }}
          </p>

          <div class="space-y-4">
            <!-- Status -->
            <div
              v-if="
                !currentGear.used &&
                !currentGear.borrowed &&
                currentGear.condition !== 'broken'
              "
              class="alert alert-success"
            >
              <i class="material-icons">check_circle</i>
              <span>This gear is available</span>
            </div>
            <div v-if="currentGear.condition === 'broken'" class="alert alert-error">
              <i class="material-icons">check_circle</i>
              <span>This gear is under maintenance</span>
            </div>

            <!-- Description -->
            <div class="card bg-base-200">
              <div class="card-body p-4">
                <h4 class="card-title text-base">Description</h4>
                <p class="text-sm">
                  {{ currentGear.unit_description || "No description available" }}
                </p>
              </div>
            </div>

            <!-- Details Grid -->
            <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
              <div class="card bg-base-200">
                <div class="card-body p-4">
                  <div class="flex items-center gap-2 mb-1">
                    <i class="material-icons text-sm opacity-70">person</i>
                    <span class="font-semibold text-sm">Owner</span>
                  </div>
                  <p class="text-sm">{{ currentGear.owner }}</p>
                </div>
              </div>

              <!-- Condition Display -->
              <div class="card bg-base-200">
                <div class="card-body p-4">
                  <div class="flex items-center gap-2 mb-1">
                    <i class="material-icons text-sm opacity-70">build_circle</i>
                    <span class="font-semibold text-sm">Condition</span>
                  </div>
                  <span
                    class="badge capitalize p-2"
                    :class="{
                      'badge-success': currentGear.condition === 'great',
                      'badge-info': currentGear.condition === 'good',
                      'badge-warning': currentGear.condition === 'bad',
                      'badge-error': currentGear.condition === 'broken',
                    }"
                  >
                    {{ currentGear.condition }}
                  </span>
                </div>
              </div>

              <div v-if="currentGear.used_by" class="card bg-base-200">
                <div class="card-body p-4">
                  <div class="flex items-center gap-2 mb-1">
                    <i class="material-icons text-sm opacity-70">play_circle</i>
                    <span class="font-semibold text-sm">Currently Used By</span>
                  </div>
                  <p class="text-sm">{{ currentGear.used_by }}</p>
                </div>
              </div>

              <div v-if="currentGear.borrowed_by" class="card bg-base-200">
                <div class="card-body p-4">
                  <div class="flex items-center gap-2 mb-1">
                    <i class="material-icons text-sm opacity-70">assignment</i>
                    <span class="font-semibold text-sm">Currently Borrowed By</span>
                  </div>
                  <p class="text-sm">{{ currentGear.borrowed_by }}</p>
                </div>
              </div>
            </div>

            <!-- Update Condition (For Authorized Users) -->
            <div v-if="canUpdateCondition()" class="card bg-base-200">
              <div class="card-body p-4">
                <h4 class="card-title text-base mb-3">Update Condition</h4>
                <div class="flex gap-3">
                  <button
                    class="btn btn-bordered flex-1 justify-start btn-info"
                    popovertarget="gear-condition-popover"
                    style="anchor-name: --gear-condition-anchor"
                    type="button"
                  >
                    <span class="flex-1 text-left capitalize">{{
                      gearCondition || "Select condition..."
                    }}</span>
                    <i class="material-icons">expand_more</i>
                  </button>
                  <ul
                    class="dropdown menu w-52 rounded-box bg-base-100 shadow-sm"
                    popover
                    id="gear-condition-popover"
                    style="position-anchor: --gear-condition-anchor"
                  >
                    <li><a @click="(e) => handleConditionChange(e)">Great</a></li>
                    <li><a @click="(e) => handleConditionChange(e)">Good</a></li>
                    <li><a @click="(e) => handleConditionChange(e)">Bad</a></li>
                    <li><a @click="(e) => handleConditionChange(e)">Broken</a></li>
                  </ul>
                  <button @click="updateGearCondition" class="btn btn-info">
                    Update
                  </button>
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

      <!-- Borrow Modal -->
      <dialog id="borrow-modal" class="modal modal-bottom sm:modal-middle">
        <div class="modal-box max-w-md">
          <form method="dialog">
            <button class="btn btn-sm btn-circle btn-ghost absolute right-2 top-2">
              <i class="material-icons">close</i>
            </button>
          </form>

          <h3 class="font-bold text-lg mb-6 flex items-center gap-2">
            <i class="material-icons text-blue-600">assignment</i>
            Create Borrower's Slip
          </h3>

          <div class="space-y-4">
            <!-- Return Date -->
            <div class="form-control">
              <label class="label">
                <span class="label-text flex items-center gap-1">
                  <i class="material-icons text-sm">event</i>
                  Expected Return Date
                </span>
              </label>
              <input
                type="date"
                class="input input-bordered w-full focus:input-primary"
                v-model="paginator.returnDatePicked"
                :min="
                  new Date(new Date().setDate(new Date().getDate() + 1))
                    .toISOString()
                    .split('T')[0]
                "
                @change="(e) => returnDateHandler(e.target.value)"
              />
            </div>

            <!-- Purpose (Optional) -->
            <div class="form-control">
              <label class="label">
                <span class="label-text flex items-center gap-1">
                  <i class="material-icons text-sm">description</i>
                  Purpose <span class="text-gray-500 text-xs ml-1">(Optional)</span>
                </span>
              </label>
              <textarea
                class="textarea textarea-bordered w-full focus:textarea-primary bg-gray-700 x"
                placeholder="Enter the purpose of borrowing this gear..."
                v-model="purposeText"
                rows="3"
              ></textarea>
            </div>

            <!-- Condition Before -->
            <div class="form-control">
              <label class="label">
                <span class="label-text flex items-center gap-1">
                  <i class="material-icons text-sm">assessment</i>
                  Condition Before
                </span>
              </label>
              <button
                class="btn btn-bordered justify-start w-full"
                popovertarget="condition-popover"
                style="anchor-name: --anchor-1"
                type="button"
              >
                <span class="flex-1 text-left">{{
                  conditionBefore || "Select condition..."
                }}</span>
                <i class="material-icons">expand_more</i>
              </button>
              <ul
                class="dropdown menu w-52 rounded-box bg-base-100 shadow-sm"
                popover
                id="condition-popover"
                style="position-anchor: --anchor-1"
              >
                <li>
                  <a @click="(e) => handleConditionBefore(e)"> Great </a>
                </li>
                <li>
                  <a @click="(e) => handleConditionBefore(e)"> Good </a>
                </li>
                <li>
                  <a @click="(e) => handleConditionBefore(e)"> Bad </a>
                </li>
                <li>
                  <a @click="(e) => handleConditionBefore(e)"> Broken </a>
                </li>
              </ul>
            </div>
          </div>

          <div class="modal-action">
            <form method="dialog">
              <button class="btn">Cancel</button>
            </form>
            <button
              @click="borrowGear"
              class="btn bg-blue-600 hover:bg-blue-700 text-white border-blue-600"
            >
              <i class="material-icons text-sm">assignment</i>
              Submit Slip
            </button>
          </div>
        </div>
        <form method="dialog" class="modal-backdrop">
          <button>close</button>
        </form>
      </dialog>
    </div>
  </Transition>
</template>
