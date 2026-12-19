
const API_URL = 'https://blanketcare-backend.onrender.com'

export async function loginUser(email, password, role) {
  const endpoint = role === 'donor'
    ? '/donor-login'
    : '/ngo-login'

  const response = await fetch(`${API_URL}${endpoint}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ email, password })
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.detail || 'Login failed')
  }

  return data
}

export async function registerUser(formData, role) {
  const endpoint = role === 'donor'
    ? '/donors'
    : '/ngos'

  const response = await fetch(`${API_URL}${endpoint}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(formData)
  })

  const data = await response.json()

  if (!response.ok) {
    throw new Error(data.detail || 'Registration failed')
  }

  return data
}
