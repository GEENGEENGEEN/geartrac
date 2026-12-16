<script setup>
import { ref } from "vue";
import {
  authLogIn,
  authLogOut,
  isAuthenticated,
  isGuest,
  userDetails,
  authNotify,
} from "@/auth";
import Notify from "@/components/Notify.vue";

const isVisible = ref(false);

setTimeout(() => {
  isVisible.value = true;
}, 200);
</script>

<template>
  <Notify :notify="authNotify" />

  <div class="theme-bg-primary min-h-[calc(100vh-5rem)] flex items-center justify-center">
    <div class="max-w-md w-full space-y-5">
      <!-- Login Card -->
      <div class="theme-card rounded-lg p-8">
        <!-- Not Authenticated State -->
        <div v-if="!isAuthenticated && !isGuest" class="space-y-6">
          <div class="text-center">
            <h3 class="theme-text-primary text-2xl font-bold theme-transition">
              Login to GearTRAC
            </h3>
            <p class="theme-text-secondary mt-2 text-sm theme-transition">
              You must login via carsu.edu.ph emails!
            </p>
          </div>

          <button
            @click="authLogIn"
            class="theme-button-ghost group relative w-full flex justify-center items-center gap-3 py-3 px-4 border text-sm font-medium rounded-md focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500"
          >
            <i class="material-icons text-xl">domain</i>
            Login with @carsu.edu.ph
          </button>
        </div>

        <!-- Authenticated State -->
        <div v-else class="space-y-6">
          <div class="text-center">
            <h3
              v-if="isGuest"
              class="theme-text-primary text-xl font-semibold mb-2 theme-transition"
            >
              Guest
            </h3>

            <!-- Welcome Message -->
            <h4 class="theme-text-primary text-2xl font-bold mb-2 theme-transition">
              Welcome,

              {{ userDetails.first_name }}!
            </h4>
            <p class="theme-text-secondary text-sm theme-transition" v-if="!isGuest"></p>
          </div>

          <!-- User Info Card -->
          <div v-if="!isGuest" class="theme-bg-tertiary rounded-lg p-3 theme-transition">
            <div class="flex items-center justify-center space-x-6">
              <div
                class="w-15 h-15 bg-blue-600/20 rounded-full flex items-center justify-center"
              >
                <i class="material-icons text-blue-600">person</i>
              </div>
              <div class="text-left">
                <p class="theme-text-primary font-medium theme-transition">
                  {{ userDetails.first_name }} {{ userDetails.last_name }}
                </p>
                <p class="theme-text-tertiary text-sm theme-transition">
                  {{ userDetails.email }}
                </p>
                <span
                  class="inline-block text-xs theme-text-tertiary theme-bg-accent px-2 py-1 rounded-full mt-1 theme-transition"
                >
                  {{
                    userDetails.designation
                      .replace(/_/g, " ")
                      .split(" ")
                      .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
                      .join(" ")
                  }}
                </span>
              </div>
            </div>
          </div>

          <!-- Action Buttons -->
          <div class="space-y-3">
            <button
              v-if="!isGuest"
              @click="$router.push('/dashboard')"
              class="theme-button-primary w-full flex justify-center items-center gap-2 py-3 px-4"
            >
              <i class="material-icons">dashboard</i>
              Go to Dashboard
            </button>

            <button
              @click="authLogOut"
              class="theme-button-danger w-full flex justify-center items-center gap-2 py-3 px-4"
            >
              <i class="material-icons">logout</i>
              Logout
            </button>
          </div>
        </div>
      </div>

      <!-- Footer -->
      <div class="text-center text-xs">
        <p class="theme-text-tertiary theme-transition">
          &copy; 2025 GearTRAC. All rights reserved.
        </p>
      </div>
    </div>
  </div>
</template>
