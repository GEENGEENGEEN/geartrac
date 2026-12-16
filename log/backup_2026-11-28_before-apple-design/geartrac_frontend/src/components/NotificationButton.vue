<script setup>
import { ref, reactive, watch, onMounted, onBeforeUnmount } from "vue";
import { api } from "@/api";
import { isAuthenticated } from "@/auth";

const props = defineProps({
  // Allow customization of positioning
  dropdownPosition: {
    type: String,
    default: "right-0", // Can be 'left-0', 'right-0', etc.
    validator: (value) => ["left-0", "right-0", "left-1/2", "right-1/2"].includes(value),
  },
  // Allow different button styles for different contexts
  buttonClass: {
    type: String,
    default:
      "relative p-2.5 rounded-xl theme-bg-secondary hover:bg-gray-700/50 transition-all duration-200 shadow-sm border theme-border",
  },
  // Allow different sizes
  iconSize: {
    type: String,
    default: "text-lg",
    validator: (value) => ["text-sm", "text-base", "text-lg", "text-xl"].includes(value),
  },
});

const currentNotification = reactive({});
const notificationUpdate = ref(false);
const notifications = ref([]);

// Watch for notification updates
watch(
  () => notifications.value,
  (newNotifications) => {
    notificationUpdate.value = newNotifications.some(
      (notification) => !notification.read
    );
  },
  { deep: true }
);

let socket;

onMounted(() => {
  if (!isAuthenticated.value) return;

  socket = new WebSocket("ws://localhost:8000/ws/notifications/");

  socket.onopen = () => {
    console.log("WebSocket connected");
  };

  socket.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.type == "initial_notifications") {
      data.notifications.forEach((notification) => {
        notifications.value.push(notification);
      });
    } else if (data.type == "notification_update") {
      const existingIndex = notifications.value.findIndex(
        (notification) => notification.id === data.notification.id
      );
      if (existingIndex !== -1) {
        notifications.value[existingIndex] = data.notification;
      } else {
        notifications.value.unshift(data.notification);
      }
    }
  };

  socket.onclose = () => {
    console.log("WebSocket disconnected");
  };
});

function openNotificationModal(notification) {
  Object.assign(currentNotification, notification);
  document.querySelector("#notification-modal").showModal();

  if (!notification.read)
    api.post("notification/", {
      action: "mark_as_read",
      notification_id: notification.id,
    });
}

function markAllAsRead() {
  api.post("notification/", {
    action: "mark_all_as_read",
  });
}

function clearAllNotifications() {
  // Delete all notifications one by one
  const notificationIds = notifications.value.map((n) => n.id);

  notificationIds.forEach((id) => {
    deleteNotification(id);
  });
}

function deleteNotification(notification_id) {
  // Only close modal if it's open
  const modal = document.querySelector("#notification-modal");
  if (modal && modal.open) {
    modal.close();
  }

  const index = notifications.value.findIndex(
    (notification) => notification.id === notification_id
  );
  if (index !== -1) {
    notifications.value.splice(index, 1);
  }

  api.post("notification/", {
    action: "delete_notification",
    notification_id: notification_id,
  });
}

function clearNotificationUpdate() {
  if (notificationUpdate.value) {
    notificationUpdate.value = false;
  }
}

onBeforeUnmount(() => {
  if (socket) {
    socket.close();
  }
});
</script>

<template>
  <!-- Enhanced Notifications -->
  <div
    v-if="isAuthenticated"
    class="relative dropdown dropdown-center"
    @click="clearNotificationUpdate"
  >
    <button tabindex="0" role="button" :class="buttonClass" class="hover:cursor-pointer">
      <i class="material-icons theme-text-primary" :class="iconSize">notifications</i>
      <!-- Enhanced Notification Badge -->
      <span
        v-if="notificationUpdate"
        class="absolute -top-1 -right-1 bg-gradient-to-r from-red-500 to-pink-500 text-white text-xs rounded-full min-w-[1.25rem] h-5 flex items-center justify-center font-bold shadow-lg animate-pulse"
      >
        {{
          notifications.filter((n) => !n.read).length > 99
            ? "99+"
            : notifications.filter((n) => !n.read).length
        }}
      </span>
    </button>

    <!-- Enhanced Notifications Dropdown -->
    <div
      tabindex="0"
      :class="[
        'dropdown-content absolute mt-3 w-80 theme-bg-secondary rounded-2xl shadow-2xl border theme-border z-50 overflow-hidden',
        dropdownPosition,
      ]"
    >
      <!-- Header -->
      <div
        class="p-4 border-b theme-border-secondary bg-gradient-to-r from-gray-800 to-gray-700"
      >
        <div class="flex justify-between items-center mb-2">
          <div>
            <h3 class="theme-text-primary font-bold text-lg">Notifications</h3>
            <p class="theme-text-tertiary text-sm">
              {{ notifications.filter((n) => !n.read).length }} unread of
              {{ notifications.length }} total
            </p>
          </div>
        </div>
        <div v-if="notifications.length" class="flex gap-2">
          <button
            @click="markAllAsRead"
            class="flex-1 px-3 py-1.5 bg-blue-900/50 text-blue-600 rounded-lg hover:bg-blue-900/70 transition-colors text-sm font-medium"
          >
            Mark all as read
          </button>
          <button
            @click="clearAllNotifications"
            class="flex-1 px-3 py-1.5 bg-red-900/50 text-red-600 rounded-lg hover:bg-red-900/70 transition-colors text-sm font-medium"
          >
            Clear all
          </button>
        </div>
      </div>

      <!-- Notification List -->
      <div class="max-h-64 overflow-y-auto custom-scrollbar">
        <div
          v-for="notification in notifications"
          :key="notification.id"
          class="p-3 border-b theme-border-secondary last:border-b-0 hover:bg-gray-700/30 transition-all duration-200 cursor-pointer"
          :class="{
            'bg-blue-900/20 border-l-4 border-l-blue-500': !notification.read,
          }"
          @click="openNotificationModal(notification)"
        >
          <div class="flex items-start space-x-3">
            <!-- Notification Icon -->
            <div class="flex-shrink-0 relative">
              <div
                class="w-10 h-10 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl flex items-center justify-center shadow-sm"
              >
                <i class="material-icons text-white text-sm">info</i>
              </div>
              <div
                v-if="!notification.read"
                class="absolute -top-1 -right-1 w-3 h-3 bg-red-500 rounded-full border-2 border-gray-800"
              ></div>
            </div>

            <!-- Content -->
            <div class="flex-1 min-w-0">
              <p class="theme-text-primary text-sm font-semibold mb-1 line-clamp-2">
                {{
                  notification.message.length > 40
                    ? notification.message.slice(0, 40) + "..."
                    : notification.message
                }}
              </p>
              <p class="theme-text-tertiary text-xs">
                {{
                  (() => {
                    const now = new Date();
                    const notificationTime = new Date(notification.timestamp);
                    const elapsed = Math.floor((now - notificationTime) / 1000);

                    if (elapsed < 60) return "Now";
                    if (elapsed < 3600) return `${Math.floor(elapsed / 60)}m ago`;
                    if (elapsed < 86400) return `${Math.floor(elapsed / 3600)}h ago`;
                    return `${Math.floor(elapsed / 86400)}d ago`;
                  })()
                }}
              </p>
            </div>
          </div>
        </div>

        <!-- Empty State -->
        <div v-if="!notifications.length" class="p-8 text-center">
          <i class="material-icons text-4xl theme-text-tertiary mb-2"
            >notifications_none</i
          >
          <p class="theme-text-secondary text-sm">No notifications</p>
          <p class="theme-text-tertiary text-xs mt-1">You're all caught up!</p>
        </div>
      </div>
    </div>
  </div>

  <!-- Enhanced Notification Modal -->
  <dialog id="notification-modal" class="modal">
    <div
      class="modal-box theme-bg-secondary border-2 theme-border rounded-2xl theme-text-primary max-w-lg shadow-2xl"
    >
      <div class="mb-6">
        <!-- Modal Header -->
        <div class="flex items-start gap-4 mb-4">
          <div
            class="w-12 h-12 bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl flex items-center justify-center shadow-lg"
          >
            <i class="material-icons text-white">info</i>
          </div>
          <div class="flex-1">
            <h3 class="text-lg font-bold theme-text-primary mb-2">
              Notification Details
            </h3>
            <p class="theme-text-secondary text-sm">
              {{
                (() => {
                  const now = new Date();
                  const notificationTime = new Date(currentNotification.timestamp);
                  const elapsed = Math.floor((now - notificationTime) / 1000);

                  if (elapsed < 60) return "Just now";
                  if (elapsed < 3600) return `${Math.floor(elapsed / 60)} minutes ago`;
                  if (elapsed < 86400) return `${Math.floor(elapsed / 3600)} hours ago`;
                  return `${Math.floor(elapsed / 86400)} days ago`;
                })()
              }}
            </p>
          </div>
        </div>

        <!-- Message Content -->
        <div class="bg-gray-800/50 rounded-xl p-4">
          <p
            class="theme-text-primary leading-relaxed"
            style="word-wrap: break-word; white-space: pre-wrap"
          >
            {{ currentNotification.message }}
          </p>
        </div>
      </div>

      <!-- Modal Actions -->
      <div class="flex gap-3 justify-end">
        <button
          @click="deleteNotification(currentNotification.id)"
          class="px-4 py-2 bg-red-500 hover:bg-red-600 text-white rounded-xl font-medium transition-colors duration-200 flex items-center gap-2"
        >
          <i class="material-icons text-sm">delete</i>
          Delete
        </button>

        <form method="dialog">
          <button
            class="px-4 py-2 theme-bg-tertiary hover:bg-gray-600 theme-text-primary rounded-xl font-medium transition-colors duration-200"
          >
            Close
          </button>
        </form>
      </div>
    </div>
  </dialog>
</template>

<style scoped>
/* Custom scrollbar for notifications */
.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}

.custom-scrollbar::-webkit-scrollbar-track {
  background: transparent;
}

.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #cbd5e1;
  border-radius: 3px;
}

.dark .custom-scrollbar::-webkit-scrollbar-thumb {
  background: #475569;
}

/* Text truncation utility */
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
