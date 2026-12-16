<script setup>
import { computed } from "vue";
import { useRoute } from "vue-router";
import { isAuthenticated, isGuest } from "@/auth";
import NotificationButton from "@/components/NotificationButton.vue";
import BrandMark from "@/components/BrandMark.vue";

const route = useRoute();

// The dashboard has its own sidebar / tab bar
const shouldShowNavigation = computed(() => route.name !== "dashboard");
</script>

<template>
  <header
    v-if="shouldShowNavigation"
    class="sticky top-0 z-40 gt-glass border-b border-gt-separator"
  >
    <div class="max-w-6xl mx-auto h-14 px-4 md:px-8 flex items-center gap-2">
      <RouterLink to="/" class="flex items-center gap-2 rounded-lg p-1 mr-1">
        <BrandMark :size="30" />
        <span class="gt-headline">GearTRAC</span>
      </RouterLink>

      <nav v-if="isAuthenticated && !isGuest" aria-label="Main">
        <RouterLink to="/dashboard" class="gt-btn gt-btn-plain !font-medium">Dashboard</RouterLink>
      </nav>

      <div class="ml-auto flex items-center gap-1">
        <NotificationButton dropdown-position="right-0" />
        <template v-if="route.name !== 'login'">
          <RouterLink v-if="!isAuthenticated && !isGuest" to="/login" class="gt-btn">Sign In</RouterLink>
          <RouterLink v-else to="/login" class="gt-btn gt-btn-plain !px-2 sm:!px-3.5" aria-label="Account">
            <i class="material-icons" aria-hidden="true">account_circle</i>
            <span class="hidden sm:inline">Account</span>
          </RouterLink>
        </template>
      </div>
    </div>
  </header>

  <RouterView />
</template>
