<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount, nextTick } from "vue";
import { api } from "@/api";
import { isAuthenticated } from "@/auth";
import { relativeTime } from "@/lib/ui";

const props = defineProps({
  // Which edge of the button the panel lines up with
  dropdownPosition: {
    type: String,
    default: "right-0",
    validator: (value) => ["left-0", "right-0", "left-1/2", "right-1/2"].includes(value),
  },
});

const notifications = ref([]);
const expandedId = ref(null);

// Panel opens on click / Enter only (not on focus), closes on Escape or outside click
const open = ref(false);
const root = ref(null);
const trigger = ref(null);

function togglePanel() {
  open.value = !open.value;
}

function closePanel(returnFocus = false) {
  if (!open.value) return;
  open.value = false;
  if (returnFocus) nextTick(() => trigger.value?.focus());
}

function onDocumentPointer(e) {
  if (open.value && root.value && !root.value.contains(e.target)) closePanel();
}

onMounted(() => document.addEventListener("pointerdown", onDocumentPointer));

const unreadCount = computed(() => notifications.value.filter((n) => !n.read).length);
const buttonLabel = computed(() =>
  unreadCount.value ? `Notifications, ${unreadCount.value} unread` : "Notifications"
);

let socket;

function connect() {
  socket = new WebSocket("ws://localhost:8000/ws/notifications/");

  socket.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.type == "initial_notifications") {
      notifications.value = [...data.notifications];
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
    socket = null;
  };
}

// Connect once auth has loaded — the button usually mounts before it has.
watch(
  isAuthenticated,
  (authenticated) => {
    if (authenticated && !socket) connect();
  },
  { immediate: true }
);

function openNotification(notification) {
  expandedId.value = expandedId.value === notification.id ? null : notification.id;

  if (!notification.read) {
    notification.read = true;
    api.post("notification/", {
      action: "mark_as_read",
      notification_id: notification.id,
    });
  }
}

function markAllAsRead() {
  notifications.value.forEach((n) => (n.read = true));
  api.post("notification/", {
    action: "mark_all_as_read",
  });
}

function clearAllNotifications() {
  const notificationIds = notifications.value.map((n) => n.id);

  notificationIds.forEach((id) => {
    deleteNotification(id);
  });
}

function deleteNotification(notification_id) {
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

onBeforeUnmount(() => {
  document.removeEventListener("pointerdown", onDocumentPointer);
  if (socket) {
    socket.close();
  }
});
</script>

<template>
  <div v-if="isAuthenticated" ref="root" class="relative" @keydown.esc="closePanel(true)">
    <button
      ref="trigger"
      class="gt-icon-btn"
      data-shot="bell"
      :aria-label="buttonLabel"
      :aria-expanded="open"
      aria-controls="notification-panel"
      @click="togglePanel"
    >
      <i class="material-icons" aria-hidden="true">
        {{ unreadCount ? "notifications" : "notifications_none" }}
      </i>
      <span
        v-if="unreadCount"
        aria-hidden="true"
        class="absolute top-0.5 right-0.5 min-w-[1.125rem] h-[1.125rem] px-1 rounded-full bg-gt-accent text-gt-on-accent text-[0.6875rem] font-bold leading-[1.125rem] text-center tabular-nums"
      >
        {{ unreadCount > 99 ? "99+" : unreadCount }}
      </span>
    </button>

    <div
      v-if="open"
      id="notification-panel"
      class="absolute top-full gt-popover z-50 mt-2 w-[22rem] max-w-[calc(100vw-1.5rem)] overflow-hidden"
      :class="props.dropdownPosition === 'left-0' ? 'left-0' : 'right-0'"
      role="region"
      aria-label="Notifications"
    >
      <div class="flex items-center justify-between gap-2 px-4 pt-3 pb-2">
        <h2 class="gt-headline">Notifications</h2>
        <div v-if="notifications.length" class="flex gap-1">
          <button
            class="gt-btn gt-btn-plain !min-h-8 !px-2 gt-footnote"
            :disabled="!unreadCount"
            @click="markAllAsRead"
          >
            Mark All Read
          </button>
          <button
            class="gt-btn gt-btn-plain gt-btn-destructive !min-h-8 !px-2 gt-footnote"
            @click="clearAllNotifications"
          >
            Clear All
          </button>
        </div>
      </div>

      <ul v-if="notifications.length" class="max-h-[22rem] overflow-y-auto pb-1">
        <li
          v-for="notification in notifications"
          :key="notification.id"
          class="gt-row !min-h-0 !py-2.5 !pl-4 !pr-2 items-start gt-row-button"
          style="--gt-row-inset: 2rem"
        >
          <span
            class="mt-2 w-2 h-2 rounded-full shrink-0"
            :class="notification.read ? 'bg-transparent' : 'bg-gt-accent'"
            aria-hidden="true"
          ></span>
          <button
            class="gt-row-hit flex-1 min-w-0"
            :aria-expanded="expandedId === notification.id"
            @click="openNotification(notification)"
          >
            <span class="gt-sr-only">{{ notification.read ? "" : "Unread: " }}</span>
            <span
              class="block gt-subhead"
              :class="[
                notification.read ? 'text-gt-label-2' : 'font-semibold',
                expandedId === notification.id ? '' : 'gt-clamp-2',
              ]"
            >
              {{ notification.message }}
            </span>
            <span class="block gt-footnote text-gt-label-2 mt-0.5">
              {{ relativeTime(notification.timestamp) }}
            </span>
          </button>
          <button
            class="gt-icon-btn gt-row-above !w-8 !h-8"
            aria-label="Delete notification"
            @click="deleteNotification(notification.id)"
          >
            <i class="material-icons !text-lg" aria-hidden="true">close</i>
          </button>
        </li>
      </ul>

      <div v-else class="gt-empty !py-10">
        <i class="material-icons" aria-hidden="true">notifications_none</i>
        <p class="gt-headline text-gt-label">No Notifications</p>
        <p class="gt-subhead">Slip updates and return reminders show up here.</p>
      </div>
    </div>
  </div>
</template>
