<script setup>
import { ref, computed, onMounted } from "vue";
import { useRouter } from "vue-router";
import { isAuthenticated, isGuest, userDetails } from "@/auth";

const router = useRouter();
const isVisible = ref(false);

// Features data
const features = ref([
  {
    icon: "inventory_2",
    title: "Equipment Management",
    description:
      "Comprehensive tracking and management of all laboratory and educational equipment.",
    color: "bg-blue-500",
  },
  {
    icon: "assignment",
    title: "Borrowing System",
    description: "Streamlined equipment borrowing process with digital slip management.",
    color: "bg-blue-600",
  },
  {
    icon: "analytics",
    title: "Real-time Analytics",
    description: "Monitor equipment usage, availability, and generate detailed reports.",
    color: "bg-blue-700",
  },
  {
    icon: "security",
    title: "Secure Access",
    description: "Role-based access control with CARSU email authentication.",
    color: "bg-blue-500",
  },
  {
    icon: "history",
    title: "Activity Logging",
    description: "Complete audit trail of all equipment transactions and activities.",
    color: "bg-blue-600",
  },
  {
    icon: "notifications",
    title: "Smart Notifications",
    description: "Automated alerts for due dates, low stock, and maintenance reminders.",
    color: "bg-blue-700",
  },
]);

// Quick access items for authenticated users
const quickActions = computed(() => {
  if (!isAuthenticated.value) return [];

  const actions = [
    {
      name: "Create Borrow Slip",
      route: "/slips",
      icon: "add_circle",
      color: "bg-blue-600",
    },
    { name: "View My Activity", route: "/logs", icon: "history", color: "bg-blue-700" },
  ];

  // Only show dashboard for non-guest users
  if (!isGuest.value) {
    actions.push({
      name: "Dashboard",
      route: "/dashboard",
      icon: "dashboard",
      color: "bg-blue-500",
    });
  }

  return actions;
});

// Navigation methods
const navigateToLogin = () => {
  router.push("/login");
};

const navigateToRoute = (route) => {
  router.push(route);
};

onMounted(() => {
  setTimeout(() => {
    isVisible.value = true;
  }, 200);
});
</script>

<template>
  <div class="theme-container">
    <!-- Hero Section -->
    <section class="relative py-20 px-4 sm:px-6 lg:px-8">
      <div class="max-w-7xl mx-auto text-center">
        <!-- Hero Content -->
        <div class="mb-16">
          <h1 class="theme-text-primary text-4xl md:text-6xl font-bold mb-6">
            Gear<span class="text-blue-600">TRAC</span>
          </h1>
          <p class="theme-text-secondary text-xl md:text-2xl mb-8 max-w-3xl mx-auto">
            <span class="text-blue-600">G</span>ear
            <span class="text-blue-600">T</span>racking in
            <span class="text-blue-600">R</span>eal-time through
            <span class="text-blue-600">A</span>utomation and
            <span class="text-blue-600">C</span>entralization
          </p>

          <!-- CTA Buttons -->
          <div class="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <button
              v-if="!isAuthenticated"
              @click="navigateToLogin"
              class="theme-button-primary flex items-center gap-2 text-lg px-8 py-3"
            >
              <i class="material-icons">rocket_launch</i>
              Get Started
            </button>
            <button
              v-else-if="!isGuest"
              @click="navigateToRoute('/dashboard')"
              class="theme-button-primary flex items-center gap-2 text-lg px-8 py-3"
            >
              <i class="material-icons">dashboard</i>
              Go to Dashboard
            </button>
          </div>
        </div>
      </div>
    </section>

    <!-- Features Section -->
    <section class="py-20 px-4 sm:px-6 lg:px-8 theme-bg-tertiary">
      <div class="max-w-7xl mx-auto">
        <div class="text-center mb-16">
          <h2 class="theme-text-primary text-3xl md:text-4xl font-bold mb-4">
            Powerful Features
          </h2>
          <p class="theme-text-secondary text-lg md:text-xl max-w-2xl mx-auto">
            Everything you need to manage equipment efficiently and effectively
          </p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          <div
            v-for="feature in features"
            :key="feature.title"
            class="theme-card p-8 hover:scale-105 transition-transform duration-200"
          >
            <div
              :class="[
                feature.color,
                'w-16 h-16 rounded-lg flex items-center justify-center mb-6',
              ]"
            >
              <i class="material-icons text-white text-2xl">{{ feature.icon }}</i>
            </div>
            <h3 class="theme-text-primary text-xl font-semibold mb-4">
              {{ feature.title }}
            </h3>
            <p class="theme-text-secondary">{{ feature.description }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- About Section -->
    <section class="py-20 px-4 sm:px-6 lg:px-8">
      <div class="max-w-4xl mx-auto text-center">
        <h2 class="theme-text-primary text-3xl md:text-4xl font-bold mb-8">
          About GearTRAC
        </h2>
        <div class="theme-text-secondary text-lg space-y-6">
          <p>
            The GearTRAC Gear Management System was created for The Gold Panicles, the
            official student publication of Caraga State University, to streamline the
            management of equipment and supplies. Replacing the paper-based processes with
            features like digital borrower’s slips, multi-level approvals, and real-time
            tracking, the platform supports more organized and accountable gear usage
            across the publication’s activities
          </p>
        </div>
      </div>
    </section>

    <!-- Footer -->
    <footer class="theme-bg-tertiary py-12 px-4 sm:px-6 lg:px-8">
      <div class="max-w-7xl mx-auto">
        <div class="text-center">
          <p class="theme-text-tertiary text-sm">
            &copy; 2025 GearTRAC. Built for Caraga State University's The Gold Panicles.
          </p>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
/* Custom animations for hero elements */
@keyframes float {
  0%,
  100% {
    transform: translateY(0px);
  }
  50% {
    transform: translateY(-10px);
  }
}

.hero-icon {
  animation: float 3s ease-in-out infinite;
}

/* Hover effects for cards */
.theme-card:hover {
  transform: translateY(-2px);
  transition: transform 0.2s ease;
}
</style>
