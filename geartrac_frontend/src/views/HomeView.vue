<script setup>
import { useRouter } from "vue-router";
import { isAuthenticated, isGuest } from "@/auth";
import SignatureChain from "@/components/SignatureChain.vue";

const router = useRouter();

// What GearTRAC actually does — nothing the app doesn't ship
const features = [
  {
    icon: "inventory_2",
    title: "Live Availability",
    description: "See what’s on the shelf, what’s in use, what’s out on a slip — and who has it.",
  },
  {
    icon: "draw",
    title: "Three Signatures, No Paper",
    description:
      "A slip goes to the Circulations Manager, the Managing Editor and the Editor-in-Chief in turn, and the borrower sees each signature land.",
  },
  {
    icon: "history",
    title: "Reminders and a Full Log",
    description:
      "Due-date reminders reach the borrower and the Circulations Manager. Every use, slip and return is logged and exportable.",
  },
];

// Illustration only: a slip that has two of its three signatures
const sampleSlip = {
  custom_id: "2026-148",
  circulations_manager_signature: true,
  managing_editor_signature: true,
  editor_in_chief_signature: false,
};

const year = new Date().getFullYear();
</script>

<template>
  <div class="pb-16">
    <!-- Hero -->
    <section class="px-4 md:px-8 pt-14 md:pt-20 pb-14 max-w-6xl mx-auto grid gap-12 md:grid-cols-[1.2fr_1fr] items-center">
      <div>
        <p class="gt-subhead font-semibold text-gt-accent-ink">
          The Gold Panicles · Caraga State University
        </p>
        <h1 class="mt-3 text-[2.5rem] md:text-[3.25rem] leading-[1.08] font-bold tracking-[-0.025em]">
          Know where every piece of gear is.
        </h1>
        <p class="mt-5 gt-body md:text-lg text-gt-label-2 max-w-xl">
          GearTRAC replaces the paper borrower’s slip: check what’s free, file a slip, and collect
          its three signatures in one place.
        </p>

        <div class="mt-8 flex flex-wrap items-center gap-3">
          <button
            v-if="!isAuthenticated && !isGuest"
            class="gt-btn gt-btn-prominent gt-btn-lg"
            @click="router.push('/login')"
          >
            Sign In with Your CARSU Account
          </button>
          <button
            v-else-if="!isGuest"
            class="gt-btn gt-btn-prominent gt-btn-lg"
            @click="router.push('/dashboard')"
          >
            Open Dashboard
          </button>
          <p v-else class="gt-callout text-gt-label-2 max-w-md">
            You’re signed in, but your account doesn’t have a role yet. Ask the Circulations Manager
            to add you to GearTRAC.
          </p>
        </div>

        <p class="mt-8 gt-footnote text-gt-label-2">
          GearTRAC — Gear Tracking in Real-time through Automation and Centralization
        </p>
      </div>

      <!-- The product's defining object: a slip collecting its signatures -->
      <div
        class="gt-list p-5 flex flex-col gap-4 max-w-sm w-full md:justify-self-end"
        role="img"
        aria-label="Example: slip No. 2026-148 for two items, signed by two of its three approvers"
      >
        <div class="flex flex-wrap items-start justify-between gap-x-3 gap-y-2" aria-hidden="true">
          <div>
            <p class="gt-footnote text-gt-label-2">Example borrower’s slip</p>
            <p class="gt-title gt-mono whitespace-nowrap">No. 2026-148</p>
          </div>
          <span class="gt-status gt-pill tone-orange shrink-0">
            <i class="material-icons">hourglass_top</i>
            Awaiting signatures
          </span>
        </div>
        <ul class="gt-callout flex flex-col gap-1" aria-hidden="true">
          <li class="flex justify-between gap-3">
            <span>Sony A7 IV</span><span class="gt-mono gt-footnote text-gt-label-2">TGP-CAM-002</span>
          </li>
          <li class="flex justify-between gap-3">
            <span>Canon RF 24-70mm f/2.8</span><span class="gt-mono gt-footnote text-gt-label-2">TGP-LNS-005</span>
          </li>
        </ul>
        <div class="border-t border-gt-separator pt-4" aria-hidden="true">
          <SignatureChain :slip="sampleSlip" variant="full" />
        </div>
      </div>
    </section>

    <!-- What it does -->
    <section class="px-4 md:px-8 max-w-6xl mx-auto" aria-labelledby="features-title">
      <h2 id="features-title" class="gt-section-header !px-0">What GearTRAC Does</h2>
      <ul class="grid gap-3 md:grid-cols-3">
        <li v-for="feature in features" :key="feature.title" class="gt-list p-5">
          <i class="material-icons !text-[1.75rem] text-gt-accent-ink" aria-hidden="true">{{ feature.icon }}</i>
          <h3 class="mt-3 gt-headline">{{ feature.title }}</h3>
          <p class="mt-1.5 gt-callout text-gt-label-2">{{ feature.description }}</p>
        </li>
      </ul>
    </section>

    <!-- About -->
    <section class="px-4 md:px-8 mt-14 max-w-6xl mx-auto" aria-labelledby="about-title">
      <h2 id="about-title" class="gt-title">About GearTRAC</h2>
      <p class="mt-3 gt-body text-gt-label-2 max-w-3xl">
        The GearTRAC Gear Management System was created for The Gold Panicles, the official student
        publication of Caraga State University, to streamline the management of equipment and
        supplies. Replacing the paper-based processes with features like digital borrower’s slips,
        multi-level approvals, and real-time tracking, the platform supports more organized and
        accountable gear usage across the publication’s activities.
      </p>
    </section>

    <footer class="px-4 md:px-8 mt-16 max-w-6xl mx-auto border-t border-gt-separator pt-6">
      <p class="gt-footnote text-gt-label-2">
        © {{ year }} GearTRAC · Built for The Gold Panicles, Caraga State University
      </p>
    </footer>
  </div>
</template>
