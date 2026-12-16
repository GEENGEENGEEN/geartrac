<script setup>
import { ref, reactive, watch, computed } from "vue";
import { useRoute } from "vue-router";
import { api } from "./api";
import { isAuthenticated, isGuest, userPermissionLevel } from "@/auth";
import NotificationButton from "@/components/NotificationButton.vue";

const route = useRoute();
const isMenuOpen = ref(false);

// Hide navigation on dashboard route
const shouldShowNavigation = computed(() => {
  return route.name !== "dashboard";
});

const toggleMenu = () => {
  isMenuOpen.value = !isMenuOpen.value;
};

const show = ref(false);

setTimeout(() => {
  show.value = true;
}, 500);
</script>

<template>
  <nav
    v-if="shouldShowNavigation"
    class="theme-header sticky top-0 z-50 backdrop-blur-md bg-opacity-95 dark:bg-opacity-95 border-b theme-border"
  >
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between py-4">
        <!-- Enhanced Logo -->
        <RouterLink
          to="/"
          class="flex items-center space-x-3 group hover:scale-105 transition-all duration-200"
        >
          <div class="relative">
            <div
              class="w-11 h-11 bg-gradient-to-br from-blue-600 to-blue-800 rounded-xl flex items-center justify-center shadow-lg group-hover:shadow-xl transition-all duration-200"
            >
              <i class="material-icons text-white text-xl">inventory</i>
            </div>
            <div
              class="absolute -inset-0.5 bg-gradient-to-br from-blue-600 to-blue-800 rounded-xl opacity-0 group-hover:opacity-20 transition-opacity duration-200"
            ></div>
          </div>
          <div class="hidden sm:block">
            <h1 class="theme-text-primary text-xl font-bold tracking-tight">GearTRAC</h1>
            <p class="theme-text-tertiary text-xs font-medium">Equipment Management</p>
          </div>
        </RouterLink>

        <!-- Enhanced Navigation Links (Desktop) -->
        <div class="hidden md:flex items-center space-x-1">
          <RouterLink
            to="/"
            class="nav-link px-4 py-2 rounded-lg theme-text-secondary hover:text-blue-600 hover:bg-gray-700/50 transition-all duration-200 font-medium text-sm flex items-center gap-2"
          >
            <i class="material-icons text-lg">home</i>
            <span>Home</span>
          </RouterLink>

          <RouterLink
            v-if="isAuthenticated && !isGuest"
            to="/dashboard"
            class="nav-link px-4 py-2 rounded-lg theme-text-secondary hover:bg-gray-700/50 transition-all duration-200 font-medium text-sm flex items-center gap-2"
          >
            <i class="material-icons text-lg">dashboard</i>
            <span>Dashboard</span>
          </RouterLink>
        </div>

        <!-- Enhanced Navigation Actions -->
        <div class="flex items-center space-x-3">
          <!-- Notifications Component -->
          <NotificationButton dropdown-position="right-0" />

          <!-- Enhanced Login/Profile Button -->
          <RouterLink
            v-if="!isAuthenticated && !isGuest"
            to="/login"
            class="theme-button-primary hidden md:flex items-center gap-2 px-4 py-2.5"
          >
            <i class="material-icons text-lg">login</i>
            <span>Log In</span>
          </RouterLink>

          <RouterLink
            v-if="isAuthenticated || isGuest"
            to="/login"
            class="hidden md:flex items-center gap-2 px-4 py-2.5 theme-bg-secondary hover:bg-gray-700/50 theme-text-primary rounded-xl font-medium transition-all duration-200 shadow-sm border theme-border"
          >
            <i class="material-icons text-lg">account_circle</i>
            <span>Profile</span>
          </RouterLink>

          <!-- Enhanced Mobile Menu Button -->
          <button
            @click="toggleMenu"
            class="md:hidden p-2.5 rounded-xl theme-bg-secondary hover:bg-gray-700/50 transition-all duration-200 shadow-sm border theme-border"
          >
            <i class="material-icons text-lg theme-text-primary">
              {{ isMenuOpen ? "close" : "menu" }}
            </i>
          </button>
        </div>
      </div>
    </div>
  </nav>

  <RouterView />
</template>

<style scoped>
/* Enhanced menu animations */
.menu-slide-enter-active,
.menu-slide-leave-active {
  transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
}
.menu-slide-enter-from,
.menu-slide-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

/* Active navigation states */
.nav-link.router-link-active {
  color: #2563eb;
  background-color: #dbeafe;
}

.dark .nav-link.router-link-active {
  color: #60a5fa;
  background-color: rgba(37, 99, 235, 0.3);
}

.mobile-nav-link.router-link-active {
  color: #2563eb;
  background-color: #dbeafe;
}

.dark .mobile-nav-link.router-link-active {
  color: #60a5fa;
  background-color: rgba(37, 99, 235, 0.3);
}
</style>

<style>
.swipe-down-enter-active {
  transition: opacity 1s ease-in-out, transform 1s ease-in-out;
}
.swipe-down-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}
.swipe-down-enter-to {
  opacity: 1;
  transform: translateY(0);
}

.swipe-down-leave-active {
  transition: opacity 1s ease-in-out, transform 1s ease-in-out;
}
.swipe-down-leave-from {
  opacity: 1;
  transform: translateY(0);
}
.swipe-down-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

.fade-in-enter-active {
  transition: opacity 1s ease-in-out;
}
.fade-in-enter-from {
  opacity: 0;
}
.fade-in-enter-to {
  opacity: 1;
}
.fade-in-leave-active {
  transition: opacity 1s ease-in-out;
}
.fade-in-leave-from {
  opacity: 1;
}
.fade-in-leave-to {
  opacity: 0;
}

.swipe-right-enter-active {
  transition: opacity 1s ease-in-out, transform 1s ease-in-out;
}
.swipe-right-enter-from {
  opacity: 0;
  transform: translateX(-10px);
}
.swipe-right-enter-to {
  opacity: 1;
  transform: translateX(0);
}
.swipe-right-leave-active {
  transition: opacity 1s ease-in-out, transform 1s ease-in-out;
}
.swipe-right-leave-from {
  opacity: 1;
  transform: translateX(0);
}
.swipe-right-leave-to {
  opacity: 0;
  transform: translateX(-10px);
}

.swipe-left-enter-active {
  transition: opacity 1s ease-in-out, transform 1s ease-in-out;
}
.swipe-left-enter-from {
  opacity: 0;
  transform: translateX(10px);
}
.swipe-left-enter-to {
  opacity: 1;
  transform: translateX(0);
}
.swipe-left-leave-active {
  transition: opacity 1s ease-in-out, transform 1s ease-in-out;
}
.swipe-left-leave-from {
  opacity: 1;
  transform: translateX(0);
}
.swipe-left-leave-to {
  opacity: 0;
  transform: translateX(10px);
}

/* Material Icons Support */
.material-icons {
  font-family: "Material Icons";
  font-weight: normal;
  font-style: normal;
  font-size: 24px;
  line-height: 1;
  letter-spacing: normal;
  text-transform: none;
  display: inline-block;
  white-space: nowrap;
  word-wrap: normal;
  direction: ltr;
  -webkit-font-feature-settings: "liga";
  font-feature-settings: "liga";
  -webkit-font-smoothing: antialiased;
}

/* Enhanced button styles */
.theme-button-primary {
  position: relative;
  overflow: hidden;
}

.theme-button-primary::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.theme-button-primary:hover::before {
  left: 100%;
}

.theme-button-danger {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #dc2626, #b91c1c);
  color: white;
  border: none;
  border-radius: 0.75rem;
  padding: 0.625rem 1rem;
  font-weight: 500;
  transition: all 0.2s ease;
}

.theme-button-danger::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.theme-button-danger:hover::before {
  left: 100%;
}

.theme-button-success {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #059669, #047857);
  color: white;
  border: none;
  border-radius: 0.75rem;
  padding: 0.625rem 1rem;
  font-weight: 500;
  transition: all 0.2s ease;
}

.theme-button-success::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.theme-button-success:hover::before {
  left: 100%;
}

.theme-button-warning {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #d97706, #b45309);
  color: white;
  border: none;
  border-radius: 0.75rem;
  padding: 0.625rem 1rem;
  font-weight: 500;
  transition: all 0.2s ease;
}

.theme-button-warning::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.theme-button-warning:hover::before {
  left: 100%;
}

.theme-button-secondary {
  position: relative;
  overflow: hidden;
  background: linear-gradient(135deg, #6b7280, #4b5563);
  color: white;
  border: none;
  border-radius: 0.75rem;
  padding: 0.625rem 1rem;
  font-weight: 500;
  transition: all 0.2s ease;
}

.theme-button-secondary::before {
  content: "";
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
  transition: left 0.5s ease;
}

.theme-button-secondary:hover::before {
  left: 100%;
}
</style>
