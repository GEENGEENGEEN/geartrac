<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { isAuthenticated, userDetails, userPermissionLevel } from "@/auth";
import { useTheme } from "@/composables/useTheme";
import NotificationButton from "@/components/NotificationButton.vue";

// Import your existing view components
import GearsView from "./GearsView.vue";
import SlipsView from "./SlipsView.vue";
import LogsView from "./LogsView.vue";

const { isDarkMode, toggleDarkMode } = useTheme();
const router = useRouter();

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
    tabs.push({ id: "slips", name: "Slips", icon: "description", component: SlipsView });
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

const userDesignation = computed(() => {
  if (!userDetails.value.designation) return "User";

  return userDetails.value.designation
    .replace(/_/g, " ")
    .split(" ")
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
});

const setActiveTab = (tabId) => {
  activeTab.value = tabId;
};

const toggleSidebar = () => {
  sidebarExpanded.value = !sidebarExpanded.value;
};

const goHome = () => {
  router.push("/");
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
  <div class="min-h-screen theme-bg-primary flex">
    <!-- Sidebar -->
    <div
      :class="[
        'theme-bg-secondary theme-border-primary border-r transition-all duration-300 flex flex-col theme-shadow-sm',
        sidebarExpanded ? 'w-80' : 'w-16',
      ]"
    >
      <!-- Sidebar Header -->
      <div class="p-4 theme-border-secondary border-b">
        <div class="flex items-center justify-between">
          <div
            class="flex items-center gap-3"
            :class="{ 'justify-center': !sidebarExpanded }"
          >
            <div
              class="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center shadow-lg"
            >
              <i class="material-icons text-white text-sm">inventory</i>
            </div>
            <div v-if="sidebarExpanded">
              <h1 class="text-lg font-bold theme-text-primary">GearTRAC</h1>
              <p class="text-xs theme-text-tertiary">Dashboard</p>
            </div>
          </div>

          <button
            @click="toggleSidebar"
            class="p-2 theme-bg-hover hover:theme-bg-hover rounded-lg transition-all duration-200"
          >
            <i class="material-icons theme-text-secondary">
              {{ sidebarExpanded ? "chevron_left" : "chevron_right" }}
            </i>
          </button>
        </div>
      </div>

      <!-- Go To Home Button -->
      <div class="p-4 theme-border-secondary border-b">
        <button
          @click="goHome"
          class="w-full flex items-center gap-2 p-3 theme-bg-hover hover:theme-bg-hover rounded-lg transition-all duration-200 theme-text-secondary hover:theme-text-primary"
          :class="{ 'justify-center': !sidebarExpanded }"
        >
          <i class="material-icons text-lg">home</i>
          <span v-if="sidebarExpanded" class="text-sm font-medium">Back to Home</span>
        </button>
      </div>

      <!-- User Details -->
      <div class="p-4 theme-border-secondary border-b">
        <div
          class="flex items-center gap-3"
          :class="{ 'justify-center': !sidebarExpanded }"
        >
          <div
            class="w-12 h-12 bg-gradient-to-br from-blue-500 to-blue-600 rounded-full flex items-center justify-center text-white font-bold shadow-lg user-avatar"
          >
            {{ userDetails.first_name?.charAt(0) }}{{ userDetails.last_name?.charAt(0) }}
          </div>

          <div v-if="sidebarExpanded" class="flex-1 min-w-0">
            <h3 class="font-semibold theme-text-primary truncate">
              {{ userDetails.first_name }} {{ userDetails.last_name }}
            </h3>
            <p class="text-sm theme-text-secondary truncate">{{ userDetails.email }}</p>
            <span
              class="inline-block text-xs theme-text-tertiary theme-bg-accent px-2 py-1 rounded-full mt-1 theme-transition"
            >
              {{ userDesignation }}
            </span>
          </div>
        </div>
      </div>

      <!-- Navigation Tabs -->
      <div class="flex-1 p-4">
        <nav class="space-y-2">
          <button
            v-for="tab in availableTabs"
            :key="tab.id"
            @click="setActiveTab(tab.id)"
            :class="[
              'w-full flex items-center gap-3 p-3 rounded-lg transition-all duration-200',
              'hover:theme-bg-hover theme-transition',
              activeTab === tab.id
                ? 'bg-blue-100 dark:bg-blue-900/50 text-blue-600 dark:text-blue-400 border border-blue-200 dark:border-blue-800 theme-shadow-sm'
                : 'theme-text-secondary hover:theme-text-primary',
              !sidebarExpanded && 'justify-center',
            ]"
          >
            <i class="material-icons text-xl">{{ tab.icon }}</i>
            <span v-if="sidebarExpanded" class="font-medium">{{ tab.name }}</span>

            <!-- Active indicator -->
            <div
              v-if="activeTab === tab.id && sidebarExpanded"
              class="ml-auto w-2 h-2 bg-blue-600 dark:bg-blue-400 rounded-full"
            ></div>
          </button>
        </nav>
      </div>

      <!-- Sidebar Footer -->
      <div class="p-4 theme-border-secondary border-t">
        <div class="text-center" :class="{ 'px-2': !sidebarExpanded }">
          <p v-if="sidebarExpanded" class="text-xs theme-text-tertiary">
            &copy; 2025 GearTRAC
          </p>
          <p
            v-else
            class="text-xs theme-text-tertiary transform rotate-90 whitespace-nowrap"
          >
            &copy;
          </p>
        </div>
      </div>
    </div>

    <!-- Main Content Area -->
    <div class="flex-1 flex flex-col min-h-screen">
      <!-- Top Bar -->
      <div class="theme-bg-secondary theme-border-primary border-b p-4 theme-shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-xl font-semibold theme-text-primary">
              {{ availableTabs.find((tab) => tab.id === activeTab)?.name || "Dashboard" }}
            </h2>
            <p class="text-sm theme-text-secondary">
              Manage your
              {{
                activeTab === "gears"
                  ? "equipment and inventory"
                  : activeTab === "slips"
                  ? "borrowing requests and slips"
                  : activeTab === "logs"
                  ? "system activity logs"
                  : activeTab === "borrow"
                  ? "equipment borrowing"
                  : "dashboard content"
              }}
            </p>
          </div>

          <!-- Quick Stats -->
          <div class="flex items-center gap-4">
            <!-- Notifications -->
            <NotificationButton
              dropdown-position="right-0"
              :button-class="
                sidebarExpanded
                  ? 'relative p-2.5 rounded-xl theme-bg-hover hover:theme-bg-hover transition-all duration-200 shadow-sm border theme-border w-full justify-center'
                  : 'relative p-2.5 rounded-xl theme-bg-hover hover:theme-bg-hover transition-all duration-200 shadow-sm border theme-border'
              "
              icon-size="text-lg"
            />
            <div class="text-right">
              <div class="text-sm font-medium theme-text-primary">Permission Level</div>
              <div class="text-xs theme-text-secondary">
                Level {{ userPermissionLevel }}
              </div>
            </div>

            <div class="w-px h-8 theme-border-secondary bg-current"></div>

            <div class="text-right">
              <div class="text-sm font-medium theme-text-primary">Status</div>
              <div
                class="text-xs text-green-600 dark:text-green-400 flex items-center gap-1"
              >
                <div
                  class="w-2 h-2 bg-green-500 rounded-full animate-pulse status-indicator"
                ></div>
                Online
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- Dynamic Content Area -->
      <div class="flex-1 overflow-hidden theme-bg-primary">
        <Transition name="tab-fade" mode="out-in">
          <div class="h-full w-full">
            <component :is="currentComponent" :key="activeTab" />
          </div>
        </Transition>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Tab transition animations */
.tab-fade-enter-active,
.tab-fade-leave-active {
  transition: opacity 0.3s ease;
}

.tab-fade-enter-from,
.tab-fade-leave-to {
  opacity: 0;
}

/* Custom scrollbar for content areas */
.overflow-y-auto::-webkit-scrollbar {
  width: 6px;
}

.overflow-y-auto::-webkit-scrollbar-track {
  background: var(--bg-tertiary);
}

.overflow-y-auto::-webkit-scrollbar-thumb {
  background: var(--border-primary);
  border-radius: 3px;
}

.overflow-y-auto::-webkit-scrollbar-thumb:hover {
  background: var(--text-tertiary);
}

/* Active tab styling enhancement */
.nav-tab-active {
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.1), rgba(139, 92, 246, 0.1));
  border: 1px solid rgba(37, 99, 235, 0.3);
  color: #2563eb;
  box-shadow: var(--shadow-sm);
}

.dark .nav-tab-active {
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.2), rgba(139, 92, 246, 0.2));
  border-color: rgba(37, 99, 235, 0.4);
  color: #93c5fd;
}

/* Hover effects for interactive elements */
.theme-bg-hover:hover {
  background-color: var(--bg-hover);
  transform: translateY(-1px);
  box-shadow: var(--shadow-sm);
}

/* Enhanced transitions */
.theme-transition {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}

/* User avatar hover effect */
.user-avatar {
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.user-avatar:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.dark .user-avatar:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
}

/* Enhanced button animations */
button {
  transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1);
}

button:active {
  transform: scale(0.98);
}

/* Status indicator animation */
@keyframes pulse-gentle {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.6;
  }
}

.status-indicator {
  animation: pulse-gentle 2s infinite;
}

/* Loading states */
.loading {
  opacity: 0.6;
  pointer-events: none;
}

/* Focus states for accessibility */
button:focus-visible,
.nav-tab:focus-visible {
  outline: 2px solid #2563eb;
  outline-offset: 2px;
}

.dark button:focus-visible,
.dark .nav-tab:focus-visible {
  outline-color: #93c5fd;
}
</style>
