/**
 * Presentation helpers shared by the views. No API calls, no side effects
 * (except consumeNotify, which clears the reactive notify object it is given).
 */

/** The message to show for a failed request, whatever key the API used. */
export function errorMessage(error, fallback = "Something went wrong. Try again.") {
  const data = error?.response?.data;
  if (!error?.response) {
    return "Can't reach the GearTRAC server. Check your connection and try again.";
  }
  if (!data || typeof data !== "object") return fallback;
  const value = data.error || data.message || data.detail || data.non_field_errors;
  if (Array.isArray(value)) return value[0] || fallback;
  return value || fallback;
}

/** Read a notify object ({ message, messageTitle, error, success }) and reset it. */
export function consumeNotify(notify) {
  const snapshot = {
    title: notify.messageTitle,
    message: notify.message,
    isError: !!notify.error || notify.messageTitle === "Error",
  };
  notify.message = "";
  notify.messageTitle = "";
  notify.error = false;
  notify.success = false;
  return snapshot;
}

/* ---------- Dates */

const dayFmt = new Intl.DateTimeFormat(undefined, { weekday: "short", month: "short", day: "numeric" });
const dateTimeFmt = new Intl.DateTimeFormat(undefined, {
  weekday: "short",
  month: "short",
  day: "numeric",
  year: "numeric",
  hour: "numeric",
  minute: "2-digit",
});
const timeFmt = new Intl.DateTimeFormat(undefined, { hour: "numeric", minute: "2-digit" });

const toDate = (value) => (value ? new Date(value) : null);

export function formatDay(value) {
  const d = toDate(value);
  return d ? dayFmt.format(d) : "—";
}

export function formatDateTime(value) {
  const d = toDate(value);
  return d ? dateTimeFmt.format(d) : "—";
}

export function formatTime(value) {
  const d = toDate(value);
  return d ? timeFmt.format(d) : "";
}

const startOfDay = (d) => new Date(d.getFullYear(), d.getMonth(), d.getDate());

/** "Today", "Yesterday", or "Wed, Nov 24" — for grouping lists by day. */
export function dayHeading(value) {
  const d = toDate(value);
  if (!d) return "";
  const diff = Math.round((startOfDay(new Date()) - startOfDay(d)) / 86400000);
  if (diff === 0) return "Today";
  if (diff === 1) return "Yesterday";
  return dayFmt.format(d);
}

export function relativeTime(value) {
  const d = toDate(value);
  if (!d) return "";
  const elapsed = Math.floor((Date.now() - d.getTime()) / 1000);
  if (elapsed < 60) return "Now";
  if (elapsed < 3600) return `${Math.floor(elapsed / 60)}m ago`;
  if (elapsed < 86400) return `${Math.floor(elapsed / 3600)}h ago`;
  if (elapsed < 7 * 86400) return `${Math.floor(elapsed / 86400)}d ago`;
  return dayFmt.format(d);
}

/** Due-date wording and tone for an open slip. */
export function dueLabel(value) {
  const d = toDate(value);
  if (!d) return { text: "No due date", tone: "neutral", icon: "event" };
  const hours = (d.getTime() - Date.now()) / 3600000;
  const days = Math.round((startOfDay(d) - startOfDay(new Date())) / 86400000);
  if (hours < 0) return { text: `Overdue since ${formatDay(d)}`, tone: "red", icon: "event_busy" };
  if (days === 0) return { text: `Due today, ${formatTime(d)}`, tone: "orange", icon: "event" };
  if (days === 1) return { text: "Due tomorrow", tone: "orange", icon: "event" };
  return { text: `Due ${formatDay(d)}`, tone: "neutral", icon: "event" };
}

/* ---------- People and roles */

export function roleName(designation) {
  if (!designation) return "";
  if (designation === "editor_in_chief") return "Editor-in-Chief";
  return designation
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}

export function initials(first = "", last = "") {
  return `${first?.charAt(0) || ""}${last?.charAt(0) || ""}`.toUpperCase() || "?";
}

/* ---------- Gear */

export const CONDITIONS = [
  { value: "great", label: "Great" },
  { value: "good", label: "Good" },
  { value: "bad", label: "Bad" },
  { value: "broken", label: "Broken" },
];

export function conditionMeta(value) {
  const v = (value || "").toLowerCase();
  const label = CONDITIONS.find((c) => c.value === v)?.label || value || "—";
  if (v === "bad") return { label, tone: "orange", icon: "warning" };
  if (v === "broken") return { label, tone: "red", icon: "build" };
  return { label, tone: "neutral", icon: null };
}

/** "Sony A7 IV, Canon RF 24-70mm" or "Sony A7 IV and 2 more" */
export function gearSummary(names = [], max = 2) {
  if (!names?.length) return "No items";
  if (names.length <= max) return names.join(", ");
  return `${names.slice(0, max - 1).join(", ")} and ${names.length - (max - 1)} more`;
}

/* ---------- Slips */

export const SIGNERS = [
  { key: "circulations_manager", short: "CM", role: "Circulations Manager" },
  { key: "managing_editor", short: "ME", role: "Managing Editor" },
  { key: "editor_in_chief", short: "EIC", role: "Editor-in-Chief" },
];

/** Signature state per signer: signed | next | waiting | declined */
export function signatureSteps(slip = {}) {
  let foundNext = false;
  return SIGNERS.map((s) => {
    const signed = !!slip[`${s.key}_signature`];
    let state = "waiting";
    if (signed) state = "signed";
    else if (!foundNext) {
      foundNext = true;
      state = slip.declined ? "declined" : "next";
    }
    return { ...s, state };
  });
}

export function signedCount(slip = {}) {
  return SIGNERS.filter((s) => slip[`${s.key}_signature`]).length;
}

/** The designation whose signature the slip is waiting for, or null. */
export function nextSigner(slip = {}) {
  if (slip.declined || slip.returned || slip.for_return) return null;
  return SIGNERS.find((s) => !slip[`${s.key}_signature`])?.key || null;
}

export function slipState(slip = {}) {
  if (slip.declined) return { label: "Declined", tone: "red", icon: "block" };
  if (slip.returned) return { label: "Returned", tone: "neutral", icon: "task_alt" };
  if (slip.for_return) return { label: "Return requested", tone: "orange", icon: "assignment_return" };
  if (signedCount(slip) === SIGNERS.length) {
    const overdue = slip.expected_return_date && new Date(slip.expected_return_date) < new Date();
    return overdue
      ? { label: "Overdue", tone: "red", icon: "event_busy" }
      : { label: "Approved", tone: "green", icon: "check_circle" };
  }
  return { label: "Awaiting signatures", tone: "orange", icon: "hourglass_top" };
}

/* ---------- Activity log */

const ACTIONS = {
  Use: { verb: "started using", icon: "play_circle", tone: "neutral" },
  Unuse: { verb: "stopped using", icon: "stop_circle", tone: "neutral" },
  Borrow: { verb: "filed a slip for", icon: "assignment", tone: "neutral" },
  "Slip Confirmed": { verb: "signed the slip for", icon: "draw", tone: "accent" },
  "For Return": { verb: "asked to return", icon: "assignment_return", tone: "orange" },
  "Confirm Return": { verb: "confirmed the return of", icon: "task_alt", tone: "green" },
  Declined: { verb: "declined the slip for", icon: "block", tone: "red" },
};

export const LOG_ACTIONS = Object.keys(ACTIONS);

export function actionMeta(action) {
  return ACTIONS[action] || { verb: (action || "").toLowerCase(), icon: "history", tone: "neutral" };
}
