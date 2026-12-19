
import { useState } from 'react'
import { loginUser, registerUser } from './api'
import './Auth.css'

function Auth({ onLogin }) {
  const [role, setRole] = useState('donor')
  const [mode, setMode] = useState('login')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [phone, setPhone] = useState('')
  const [location, setLocation] = useState('')
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)

  async function handleSubmit(e) {
    e.preventDefault()
    setMessage('')

    try {
      setLoading(true)

      if (mode === 'register') {
        const formData = role === 'donor'
          ? { name, email, phone, password }
          : { name, email, location, phone, password }

        await registerUser(formData, role)

        setMessage('Registration successful! Ab login karo.')
        setMode('login')
        return
      }

      const data = await loginUser(email, password, role)
      const token = data.access_token || data.token

      if (token) {
        localStorage.setItem('token', token)
        localStorage.setItem('role', role)
        localStorage.setItem('user_id', data.user_id)
      }

      onLogin?.(role)
    } catch (error) {
      setMessage(error.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card">
        <div className="auth-heading">
          <span>❄ BlanketCare</span>
          <h1>
            {mode === 'login' ? 'Welcome Back!' : 'Create Account'}
          </h1>
          <p>Login to continue your journey of kindness.</p>
        </div>

        <div className="role-selection">
          <button
            type="button"
            className={role === 'donor' ? 'selected' : ''}
            onClick={() => setRole('donor')}
          >
            🎁 Donor
          </button>

          <button
            type="button"
            className={role === 'ngo' ? 'selected' : ''}
            onClick={() => setRole('ngo')}
          >
            🏠 NGO
          </button>
        </div>

        <form onSubmit={handleSubmit}>
          {mode === 'register' && (
            <>
              <div className="form-group">
                <label>Full Name</label>
                <input
                  type="text"
                  placeholder="Enter your name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  required
                />
              </div>

              {role === 'donor' ? (
                <div className="form-group">
                  <label>Phone Number</label>
                  <input
                    type="tel"
                    placeholder="Enter phone number"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    required
                  />
                </div>
              ) : (
                <div className="form-group">
                  <label>NGO Location</label>
                  <input
                    type="text"
                    placeholder="Enter NGO location"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                    required
                  />
                </div>

              )}
            </>
          )}
          <div className="form-group">
  <label>NGO Phone Number</label>
  <input
    type="tel"
    placeholder="Enter 10-digit phone number"
    value={phone}
    onChange={(e) => setPhone(e.target.value)}
    pattern="[0-9]{10}"
    maxLength="10"
    required
  />
</div>

          <div className="form-group">
            <label>Email Address</label>
            <input
              type="email"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </div>

          <div className="form-group">
            <label>Password</label>
            <input
              type="password"
              placeholder="Enter password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
            />
          </div>

          <button
            type="submit"
            className="auth-submit"
            disabled={loading}
          >
            {loading
              ? 'Please wait...'
              : mode === 'login'
                ? 'Login Now →'
                : 'Create Account →'}
          </button>
        </form>

        {message && <p>{message}</p>}

        <div className="auth-switch">
          {mode === 'login'
            ? "Don't have an account? "
            : 'Already have an account? '}

          <button
            type="button"
            onClick={() => {
              setMode(mode === 'login' ? 'register' : 'login')
              setMessage('')
            }}
          >
            {mode === 'login' ? 'Register' : 'Login'}
          </button>
        </div>
      </div>
    </div>
  )
}

export default Auth
