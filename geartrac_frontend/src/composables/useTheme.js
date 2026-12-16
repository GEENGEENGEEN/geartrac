import { ref, watch } from 'vue'

// Create a reactive reference for dark mode state
const isDarkMode = ref(false)

// Initialize dark mode from localStorage or system preference
const initializeTheme = () => {
  const savedTheme = localStorage.getItem('darkMode')

  if (savedTheme !== null) {
    // Use saved preference
    isDarkMode.value = savedTheme === 'true'
  } else {
    // Use system preference if no saved preference
    isDarkMode.value = window.matchMedia('(prefers-color-scheme: dark)').matches
  }

  // Apply the theme immediately
  applyTheme(isDarkMode.value)
}

// Function to apply theme to document
const applyTheme = (dark) => {
  if (dark) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
}

// Watch for changes and persist to localStorage
watch(isDarkMode, (newValue) => {
  localStorage.setItem('darkMode', newValue.toString())
  applyTheme(newValue)
})

// Initialize theme when composable is first used
initializeTheme()

// Export the composable function
export function useTheme() {
  const toggleDarkMode = () => {
    isDarkMode.value = !isDarkMode.value
  }

  const setDarkMode = (value) => {
    isDarkMode.value = value
  }

  const setLightMode = () => {
    isDarkMode.value = false
  }

  return {
    isDarkMode,
    toggleDarkMode,
    setDarkMode,
    setLightMode
  }
}
