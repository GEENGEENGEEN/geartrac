import axios from 'axios'
import { ref, reactive } from 'vue'

import { googleSdkLoaded } from 'vue3-google-login'
/**
 *
 * CSRF AND HTTP-ONLY COOKIE TOKEN AUTHENTICATION
 *
 */

const auth = axios.create({
  baseURL: 'http://localhost:8000/auth/',
  headers: { 'Content-Type': 'application/json' },
  withCredentials: true,
})

export const authNotify = reactive({
  messageTitle: "",
  message: "",
});


export const isAuthenticated = ref(false)
export const isGuest = ref(false)
export const userDetails = ref({})
export const userPermissionLevel = ref(0)

// Create a promise that resolves when auth is initialized
let authInitPromise
let authInitResolve

authInitPromise = new Promise((resolve) => {
  authInitResolve = resolve
})

export const checkGuest = async () => {
  try {
    const response = await auth.get('guest/')
    isGuest.value = response.status === 200
  } catch (error) {
    isGuest.value = false
  }

  return isGuest.value
}

export const checkAuth = async () => {
  try {
    // First try the validate endpoint for staff/admin users
    const response = await auth.get('validate/')
    isAuthenticated.value = response.status === 200
    return isAuthenticated.value
  } catch (error) {
    // If validate fails, try the guest endpoint for regular users
    if (error.response?.status === 403) {
      try {
        const guestResponse = await auth.get('guest/')
        isAuthenticated.value = guestResponse.status === 200
        return isAuthenticated.value
      } catch (guestError) {
        isAuthenticated.value = false
        return isAuthenticated.value
      }
    } else {
      // If it's not a 403, user is not authenticated
      isAuthenticated.value = false
      return isAuthenticated.value
    }
  }
}

const retrieveDetails = async () => {
  try {
    const response = await auth.get('details/')
    userDetails.value = response.data
  } catch (error) {
    userDetails.value = null
  }
}

const retrievePermissionLevel = async () => {
  try {
    const response = await auth.get('permission/')
    userPermissionLevel.value = response.data.level
  } catch (error) {
    userPermissionLevel.value = 0
  }
}

/**
 *
 * DEMO SIGN-IN (school project)
 * Email only, no password. The backend only accepts the demo emails listed in its
 * DEMO_LOGIN_EMAILS setting. Enabled in `npm run dev`, or in a build with
 * VITE_DEMO_LOGIN=true.
 *
 */

export const demoLoginEnabled =
  import.meta.env.DEV || import.meta.env.VITE_DEMO_LOGIN === 'true'

export async function demoLogIn(email) {
  try {
    await auth.post('demo-login/', { email })
    window.location.href = '/dashboard'
  } catch (error) {
    authNotify.messageTitle = 'Error'
    authNotify.message = error.response
      ? error.response.data?.error || 'Demo sign-in is not available.'
      : 'Can’t reach the backend at localhost:8000. Start it with: python manage.py runserver 8000'
    authNotify.error = true
  }
}

checkGuest()
// Initialize authentication state
const initAuth = async () => {
  await checkAuth()
  await retrieveDetails()
  await retrievePermissionLevel()
  authInitResolve() // Resolve the initialization promise
}

// Call initialization but don't block
initAuth()

// Export the promise so router can wait for it
export const waitForAuthInit = () => authInitPromise

/**
 *
 * AUTHENTICATION FUNCTIONS
 *
 */

export async function authLogIn() {
  await auth.get('csrf/')

  googleSdkLoaded((google) => {
    google.accounts.oauth2
      .initCodeClient({
        client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
        scope: 'email profile',
        redirect_uri: 'http://localhost:8000/api/v1/auth/google/callback/',
        callback: (response) => {
          if (response.code) {
            sendCodeToBackend(response.code)
          }
        },
      })
      .requestCode()
  })
}

export async function authLogOut() {
  try {
    const response = await auth.post('logout/')

    window.location.href = 'login'
  } catch (error) {
    authNotify.message = error.response.data.error;
    authNotify.messageTitle = error.response.status === 200 ? "Success" : "Error";
    authNotify.error = true;
  }
}

async function sendCodeToBackend(code) {
  try {
    const response = await auth.post('google/', { code: code })

    window.location.href = '/'
  } catch (error) {
    authNotify.message = error.response.data.error[0];
    authNotify.messageTitle = error.response.status === 200 ? "Success" : "Error";
    authNotify.error = true;
  }
}

export function authTest() {
  try {
    const response = auth.get('validate/')

    console.log(response)
  } catch (error) {
    console.error('Failed to authenticate', error)
  }
}
