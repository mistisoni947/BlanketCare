
import { useState } from 'react'
import Auth from './Auth'
import Dashboard from './Dashboard'
import './App.css'

function App() {
  const [page, setPage] = useState('home')
  const [userRole, setUserRole] = useState('')

  function openAuth() {
    setPage('auth')
  }

  if (page === 'auth') {
    return (
      <>
        <button
          onClick={() => setPage('home')}
          style={{
            position: 'fixed',
            top: '20px',
            left: '20px',
            zIndex: 10000,
            padding: '12px 20px',
            background: '#294d3d',
            color: 'white',
            borderRadius: '20px',
            cursor: 'pointer'
          }}
        >
          ← Back to Home
        </button>

        <Auth
          onLogin={(role) => {
            setUserRole(role)
            setPage('dashboard')
          }}
        />
      </>
    )
  }

  if (page === 'dashboard') {
    return (
      <Dashboard role={userRole} />
    )
  }

  return (
    <div className="website">
      <nav className="navbar">
        <div className="brand">
          <span className="brand-icon">❄</span>
          Blanket<span>Care</span>
        </div>

        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#about">About</a>
          <a href="#how">How It Works</a>
          <a href="#impact">Our Impact</a>
        </div>

        <div className="nav-buttons">
          <button className="login-btn" onClick={openAuth}>
            Login
          </button>
          <button className="primary-btn" onClick={openAuth}>
            Donate Now
          </button>
        </div>
      </nav>

      <section className="hero-section" id="home">
        <div className="hero-content">
          <span className="tag">❄ SPREAD WARMTH, SHARE HOPE</span>

          <h1>
            A Little Warmth
            <br />
            Can Change a
            <br />
            <span>Life.</span>
          </h1>

          <p>
            Your unused blankets can become someone's comfort.
            Join our mission to bring warmth, dignity and hope
            to people in need.
          </p>

          <div className="hero-buttons">
            <button className="primary-btn" onClick={openAuth}>
              Donate a Blanket →
            </button>

            <button className="outline-btn" onClick={openAuth}>
              Request Blankets
            </button>
          </div>

          <div className="trust-text">
            ❤️ Together, we can make a difference.
          </div>
        </div>

        <div className="hero-visual">
          <div className="glass-card">
            <div className="winter-icon">❄️</div>
            <div className="warmth-illustration">🧣</div>
            <h3>Warmth is a gift</h3>
            <p>Share yours with someone in need.</p>
            <div className="floating-heart">♥</div>
          </div>
        </div>
      </section>

      <section className="impact-section" id="impact">
        <div className="section-heading">
          <span>OUR IMPACT</span>
          <h2>Every Blanket Makes a Difference</h2>
          <p>Small acts of kindness create a warmer world.</p>
        </div>

        <div className="impact-grid">
          <div className="impact-card">
            <div className="impact-icon">🧣</div>
            <h2>0+</h2>
            <p>Blankets Donated</p>
          </div>

          <div className="impact-card">
            <div className="impact-icon">🏠</div>
            <h2>0+</h2>
            <p>NGOs Connected</p>
          </div>

          <div className="impact-card">
            <div className="impact-icon">💗</div>
            <h2>0+</h2>
            <p>Lives Impacted</p>
          </div>
        </div>
      </section>

      <section className="about-section" id="about">
        <div>
          <span className="tag">OUR MISSION</span>
          <h2>Because Everyone Deserves Warmth.</h2>
        </div>

        <p>
          BlanketCare connects generous donors with NGOs
          that support people in need. We make blanket
          donations easier, more transparent and accessible.
        </p>
      </section>

      <section className="how-section" id="how">
        <div className="section-heading">
          <span>HOW IT WORKS</span>
          <h2>Three Simple Steps</h2>
          <p>Making a difference has never been easier.</p>
        </div>

        <div className="steps-grid">
          <div className="step-card">
            <span>01</span>
            <div>🎁</div>
            <h3>Donate</h3>
            <p>Register your available blankets on our platform.</p>
          </div>

          <div className="step-card">
            <span>02</span>
            <div>🤝</div>
            <h3>Connect</h3>
            <p>Connect donors with NGOs that need blankets.</p>
          </div>

          <div className="step-card">
            <span>03</span>
            <div>❤️</div>
            <h3>Make an Impact</h3>
            <p>Help bring warmth and comfort to those in need.</p>
          </div>
        </div>
      </section>

      <footer className="footer">
        <h2>BlanketCare ❄</h2>
        <p>Spreading warmth, one blanket at a time.</p>
        <p className="copyright">
          © 2026 BlanketCare. All rights reserved.
        </p>
      </footer>
    </div>
  )
}

export default App
