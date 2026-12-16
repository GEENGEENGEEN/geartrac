<script setup>
import { ref, computed, onMounted, onBeforeUnmount } from "vue";
import { isAuthenticated, userDetails, userPermissionLevel } from "@/auth";
import { roleName, initials } from "@/lib/ui";
import NotificationButton from "@/components/NotificationButton.vue";

// Import your existing view components
import GearsView from "./GearsView.vue";
import SlipsView from "./SlipsView.vue";
import LogsView from "./LogsView.vue";


const activeTab = ref("gears");
const sidebarExpanded = ref(true);
// Available tabs based on user permission level
const availableTabs = computed(() => {
  const tabs = [
    { id: "gears", name: "Gears", icon: "inventory_2", component: GearsView },
    // { id: "borrow", name: "Borrow", icon: "assignment", component: BorrowView },
  ];

  // Add Slips tab for all authenticated users
  if (isAuthenticated.value) {
    tabs.push({ id: "slips", name: "Slips", icon: "receipt_long", component: SlipsView });
  }

  // Add Logs tab for users with permission level 2 and above
  if (userPermissionLevel.value >= 2) {
    tabs.push({ id: "logs", name: "Logs", icon: "history", component: LogsView });
  }

  return tabs;
});

const currentComponent = computed(() => {
  const tab = availableTabs.value.find((tab) => tab.id === activeTab.value);
  return tab ? tab.component : GearsView;
});

const userDesignation = computed(() => roleName(userDetails.value.designation) || "Member");
const userInitials = computed(() =>
  initials(userDetails.value.first_name, userDetails.value.last_name)
);

// Sidebar on regular widths; top bar + tab bar on compact widths (one of each mounted)
const compactQuery = window.matchMedia("(max-width: 767px)");
const isCompact = ref(compactQuery.matches);
const onCompactChange = (e) => (isCompact.value = e.matches);
compactQuery.addEventListener("change", onCompactChange);
onBeforeUnmount(() => compactQuery.removeEventListener("change", onCompactChange));

const setActiveTab = (tabId) => {
  activeTab.value = tabId;
};

const toggleSidebar = () => {
  sidebarExpanded.value = !sidebarExpanded.value;
};

onMounted(() => {
  // Check if user is authenticated
  // if (!isAuthenticated.value) {
  //   router.push('/login')
  //   return
  // }

  // Set default tab to first available tab
  if (availableTabs.value.length > 0) {
    activeTab.value = availableTabs.value[0].id;
  }
});
</script>

<template>
  <div class="min-h-screen md:flex">
    <!-- Sidebar (regular widths): functional layer, glass -->
    <aside
      v-if="!isCompact"
      class="flex flex-col shrink-0 sticky top-0 h-screen gt-glass border-r border-gt-separator transition-[width] duration-200 z-30"
      :class="sidebarExpanded ? 'w-64' : 'w-[4.5rem]'"
    >
      <div
        class="flex items-center gap-1 px-3 pt-4 pb-3"
        :class="sidebarExpanded ? '' : 'flex-col'"
      >
        <RouterLink
          to="/"
          class="flex items-center gap-2 min-w-0 rounded-lg p-1"
          :aria-label="sidebarExpanded ? undefined : 'GearTRAC home'"
        >
          <img src="/geartrac_logo.png" alt="" class="gt-mark" />
          <span v-if="sidebarExpanded" class="gt-headline">GearTRAC</span>
        </RouterLink>
        <div class="flex items-center" :class="sidebarExpanded ? 'ml-auto' : 'flex-col'">
          <NotificationButton dropdown-position="left-0" />
          <button
            class="gt-icon-btn"
            :aria-label="sidebarExpanded ? 'Collapse sidebar' : 'Expand sidebar'"
            :aria-expanded="sidebarExpanded"
            @click="toggleSidebar"
          >
            <i class="material-icons" aria-hidden="true">{{ sidebarExpanded ? "menu_open" : "menu" }}</i>
          </button>
        </div>
      </div>

      <nav class="flex-1 px-3 py-2 flex flex-col gap-0.5" aria-label="Sections">
        <button
          v-for="tab in availableTabs"
          :key="tab.id"
          class="gt-nav-item"
          :class="{ 'is-active': activeTab === tab.id, 'justify-center !px-0': !sidebarExpanded }"
          :aria-current="activeTab === tab.id ? 'page' : undefined"
          :aria-label="sidebarExpanded ? undefined : tab.name"
          :title="sidebarExpanded ? undefined : tab.name"
          @click="setActiveTab(tab.id)"
        >
          <i class="material-icons" aria-hidden="true">{{ tab.icon }}</i>
          <span v-if="sidebarExpanded">{{ tab.name }}</span>
        </button>
      </nav>

      <RouterLink
        to="/login"
        class="gt-nav-item !min-h-14 mx-3 mb-3 !w-auto"
        :class="{ 'justify-center !px-0': !sidebarExpanded }"
        :aria-label="sidebarExpanded ? undefined : 'Account'"
      >
        <span
          class="grid place-items-center w-8 h-8 rounded-full bg-gt-accent-tint text-gt-accent-ink text-xs font-bold shrink-0"
          aria-hidden="true"
        >
          {{ userInitials }}
        </span>
        <span v-if="sidebarExpanded" class="min-w-0">
          <span class="block gt-subhead font-semibold truncate">
            {{ userDetails.first_name }} {{ userDetails.last_name }}
          </span>
          <span class="block gt-footnote text-gt-label-2 truncate">{{ userDesignation }}</span>
        </span>
      </RouterLink>
    </aside>

    <div class="flex-1 min-w-0 flex flex-col">
      <!-- Top bar (compact widths) -->
      <div
        v-if="isCompact"
        class="sticky top-0 z-30 gt-glass border-b border-gt-separator flex items-center gap-2 px-3 h-12"
      >
        <RouterLink to="/" class="flex items-center gap-2 rounded-lg p-1">
          <img src="/geartrac_logo.png" alt="" class="w-7 h-7 object-contain" />
          <span class="gt-headline">GearTRAC</span>
        </RouterLink>
        <div class="ml-auto flex items-center">
          <NotificationButton dropdown-position="right-0" />
          <RouterLink to="/login" class="gt-icon-btn" aria-label="Account">
            <span
              class="grid place-items-center w-7 h-7 rounded-full bg-gt-accent-tint text-gt-accent-ink text-[0.6875rem] font-bold"
              aria-hidden="true"
            >
              {{ userInitials }}
            </span>
          </RouterLink>
        </div>
      </div>

      <div class="flex-1">
        <component :is="currentComponent" :key="activeTab" />
      </div>

      <!-- Tab bar (compact widths): functional layer, glass -->
      <nav v-if="isCompact" class="gt-tabbar gt-glass" aria-label="Sections">
        <button
          v-for="tab in availableTabs"
          :key="tab.id"
          class="gt-tab"
          :class="{ 'is-active': activeTab === tab.id }"
          :aria-current="activeTab === tab.id ? 'page' : undefined"
          @click="setActiveTab(tab.id)"
        >
          <i class="material-icons" aria-hidden="true">{{ tab.icon }}</i>
          {{ tab.name }}
        </button>
      </nav>
    </div>
  </div>
</template>
