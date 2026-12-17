<script setup>
import { computed, ref } from "vue";
import {
  authLogIn,
  authLogOut,
  demoLogIn,
  demoLoginEnabled,
  isAuthenticated,
  isGuest,
  userDetails,
  authNotify,
} from "@/auth";
import { roleName, initials } from "@/lib/ui";
import Notify from "@/components/Notify.vue";
import BrandMark from "@/components/BrandMark.vue";

const showDemoForm = ref(false);
const demoEmail = ref("");
const submitting = ref(false);

function onContinueWithGoogle() {
  if (demoLoginEnabled) {
    showDemoForm.value = true;
  } else {
    authLogIn();
  }
}

async function submitDemo() {
  submitting.value = true;
  await demoLogIn(demoEmail.value.trim());
  submitting.value = false;
}

const signedIn = computed(() => isAuthenticated.value || isGuest.value);
const userInitials = computed(() =>
  initials(userDetails.value?.first_name, userDetails.value?.last_name)
);
</script>

<template>
  <Notify :notify="authNotify" />

  <main class="min-h-[calc(100vh-3.5rem)] grid place-items-center px-4 py-12">
    <div class="w-full max-w-sm">
      <!-- Signed out -->
      <section v-if="!signedIn" class="gt-list p-8 text-center" aria-labelledby="signin-title">
        <BrandMark :size="64" class="mx-auto" />
        <h1 id="signin-title" class="mt-4 gt-title">Sign In to GearTRAC</h1>
        <p class="mt-2 gt-callout text-gt-label-2">
          Use your <span class="font-semibold text-gt-label">@carsu.edu.ph</span> Google account.
          Other accounts can’t sign in.
        </p>
        <button
          v-if="!showDemoForm"
          class="mt-6 gt-btn gt-btn-prominent gt-btn-lg gt-btn-block"
          @click="onContinueWithGoogle"
        >
          Continue with Google
        </button>

        <!-- Demo sign-in: email only, no password -->
        <form v-else class="mt-6 text-left" @submit.prevent="submitDemo">
          <label for="demo-email" class="gt-footnote font-semibold text-gt-label-2">Email</label>
          <input
            id="demo-email"
            v-model="demoEmail"
            type="email"
            autocomplete="email"
            placeholder="name@gmail.com"
            required
            autofocus
            class="gt-field mt-1.5 w-full"
          />
          <button
            type="submit"
            class="mt-4 gt-btn gt-btn-prominent gt-btn-lg gt-btn-block"
            :disabled="submitting"
          >
            Continue
          </button>
          <p class="mt-3 gt-footnote text-gt-label-2 text-center">
            Demo sign-in. Enter your demo account email, no password needed.
          </p>
        </form>
      </section>

      <!-- Signed in -->
      <section v-else class="gt-list overflow-hidden" aria-labelledby="account-title">
        <div class="p-6 flex items-center gap-4">
          <span
            class="grid place-items-center w-14 h-14 rounded-full bg-gt-accent-tint text-gt-accent-ink text-lg font-bold shrink-0"
            aria-hidden="true"
          >
            {{ userInitials }}
          </span>
          <div class="min-w-0">
            <h1 id="account-title" class="gt-headline truncate">
              {{ userDetails?.first_name }} {{ userDetails?.last_name }}
            </h1>
            <p class="gt-subhead text-gt-label-2 truncate">{{ userDetails?.email }}</p>
            <p v-if="!isGuest" class="gt-subhead font-semibold text-gt-accent-ink">
              {{ roleName(userDetails?.designation) }}
            </p>
          </div>
        </div>

        <p v-if="isGuest" class="mx-6 mb-6 p-4 rounded-xl bg-gt-fill gt-callout">
          Your account doesn’t have a role yet. Ask the Circulations Manager to add you before you
          borrow gear.
        </p>

        <div class="gt-sheet-footer !justify-stretch flex-col">
          <button
            v-if="!isGuest"
            class="gt-btn gt-btn-prominent gt-btn-lg gt-btn-block"
            @click="$router.push('/dashboard')"
          >
            Open Dashboard
          </button>
          <button class="gt-btn gt-btn-lg gt-btn-block" @click="authLogOut">Sign Out</button>
        </div>
      </section>
    </div>
  </main>
</template>
