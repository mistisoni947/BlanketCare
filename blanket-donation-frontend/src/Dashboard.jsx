
import { useEffect, useState } from 'react'
import './Dashboard.css'

const API_URL = 'https://blanketcare-backend.onrender.com'

function Dashboard({ role }) {
  const isDonor = role === 'donor'

  const [summary, setSummary] = useState({})
  const [requestSummary, setRequestSummary] = useState({})
  const [allocations, setAllocations] = useState([])
  const [availableItems, setAvailableItems] = useState([])
  const [myDonations, setMyDonations] = useState([])
  const [myRequests, setMyRequests] = useState([])

  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [quantity, setQuantity] = useState('')
  const [message, setMessage] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const [donationId, setDonationId] = useState('')
  const [requestId, setRequestId] = useState('')
  const [allocationQuantity, setAllocationQuantity] = useState('')
  const [allocationMessage, setAllocationMessage] = useState('')
  const [allocating, setAllocating] = useState(false)

  // Logout
  function handleLogout() {
    localStorage.removeItem('token')
    localStorage.removeItem('role')
    localStorage.removeItem('user_id')
    window.location.href = '/'
  }

  // Load Dashboard
  async function loadDashboard() {
    try {
      setLoading(true)
      setError('')

      const token = localStorage.getItem('token')

      const [
        summaryRes,
        requestRes,
        allocationRes,
        itemsRes,
        donationsRes,
        myRequestsRes
      ] = await Promise.all([
        fetch(`${API_URL}/summary`),

        fetch(`${API_URL}/request-summary`),

        fetch(`${API_URL}/allocations`, {
          headers: { Authorization: `Bearer ${token}` }
        }),

        fetch(`${API_URL}${isDonor ? '/requests' : '/available-donations'}`, {
          headers: { Authorization: `Bearer ${token}` }
        }),

        isDonor
          ? fetch(`${API_URL}/my-donations`, {
              headers: { Authorization: `Bearer ${token}` }
            })
          : Promise.resolve(null),

        !isDonor
          ? fetch(`${API_URL}/my-requests`, {
              headers: { Authorization: `Bearer ${token}` }
            })
          : Promise.resolve(null)
      ])

      if (
        !summaryRes.ok ||
        !requestRes.ok ||
        !allocationRes.ok ||
        !itemsRes.ok
      ) {
        throw new Error('Dashboard data load nahi ho paya.')
      }

      if (donationsRes && !donationsRes.ok) {
        throw new Error('My donations load nahi ho paye.')
      }

      if (myRequestsRes && !myRequestsRes.ok) {
        throw new Error('My requests load nahi ho paye.')
      }

      setSummary(await summaryRes.json())
      setRequestSummary(await requestRes.json())
      setAllocations(await allocationRes.json())
      setAvailableItems(await itemsRes.json())

      if (donationsRes) {
        setMyDonations(await donationsRes.json())
      }

      if (myRequestsRes) {
        setMyRequests(await myRequestsRes.json())
      }

    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadDashboard()
  }, [])

  // Donate or Request
  async function handleSubmit(e) {
    e.preventDefault()
    setMessage('')

    const userId = localStorage.getItem('user_id')
    const token = localStorage.getItem('token')
    const amount = Number(quantity)

    if (!userId || !token) {
      setMessage('Please login again.')
      return
    }

    if (!Number.isInteger(amount) || amount <= 0) {
      setMessage('Please enter a valid blanket quantity.')
      return
    }

    try {
      setSubmitting(true)

      const endpoint = isDonor ? '/donations' : '/requests'

      const body = isDonor
        ? { donor_id: Number(userId), blanket_quantity: amount }
        : { ngo_id: Number(userId), blanket_quantity: amount }

      const response = await fetch(`${API_URL}${endpoint}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify(body)
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Submission failed.')
      }

      setMessage(data.message || 'Submitted successfully!')
      setQuantity('')
      await loadDashboard()

    } catch (err) {
      setMessage(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  // Allocate Blankets
  async function handleAllocation(e) {
    e.preventDefault()
    setAllocationMessage('')

    const amount = Number(allocationQuantity)
    const token = localStorage.getItem('token')

    if (!donationId || !requestId) {
      setAllocationMessage('Please select a donation and NGO request.')
      return
    }

    if (!Number.isInteger(amount) || amount <= 0) {
      setAllocationMessage('Enter a valid blanket quantity.')
      return
    }

    try {
      setAllocating(true)

      const response = await fetch(`${API_URL}/allocations`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          donation_id: Number(donationId),
          request_id: Number(requestId),
          blanket_quantity: amount
        })
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Allocation failed.')
      }

      setAllocationMessage(data.message)
      setDonationId('')
      setRequestId('')
      setAllocationQuantity('')
      await loadDashboard()

    } catch (err) {
      setAllocationMessage(err.message)
    } finally {
      setAllocating(false)
    }
  }

  const allocatedBlankets = allocations.reduce(
    (total, item) => total + item.blanket_quantity,
    0
  )

  return (
    <div className="dashboard">

      <nav className="dashboard-nav">
        <h2>❄ BlanketCare</h2>

        <div className="dashboard-nav-right">
          <span>{isDonor ? 'Donor Dashboard' : 'NGO Dashboard'}</span>

          <button onClick={handleLogout} className="logout-btn">
            Logout
          </button>
        </div>
      </nav>

      <div className="dashboard-content">

        <h1>Welcome to BlanketCare!</h1>

        <p>
          {isDonor
            ? 'Thank you for helping people in need.'
            : 'Manage your blanket requests and donations.'}
        </p>

        {loading ? (
          <h3>Loading dashboard data...</h3>
        ) : error ? (
          <p>{error}</p>
        ) : (
          <>

            {/* Dashboard Summary */}
            <div className="dashboard-cards">

              <div className="dashboard-card">
                <h3>
                  {isDonor
                    ? 'Total Platform Donations'
                    : 'Total Platform Requests'}
                </h3>

                <h2>
                  {isDonor
                    ? summary.total_donations || 0
                    : requestSummary.total_requests || 0}
                </h2>
              </div>

              <div className="dashboard-card">
                <h3>
                  {isDonor
                    ? 'Total Blankets Donated'
                    : 'Total Blankets Requested'}
                </h3>

                <h2>
                  {isDonor
                    ? summary.total_blankets || 0
                    : requestSummary.total_requested_blankets || 0}
                </h2>
              </div>

              <div className="dashboard-card">
                <h3>My Allocations</h3>
                <h2>{allocations.length}</h2>
              </div>

            </div>

            {/* Donate or Request Form */}
            <div className="dashboard-action">

              <h2>{isDonor ? 'Donate Blankets' : 'Request Blankets'}</h2>

              <p>
                {isDonor
                  ? 'Share your available blankets with people who need them.'
                  : 'Submit a request for blankets for your organization.'}
              </p>

              <form onSubmit={handleSubmit}>

                <label>Blanket Quantity</label>

                <input
                  type="number"
                  min="1"
                  step="1"
                  value={quantity}
                  onChange={(e) => setQuantity(e.target.value)}
                  placeholder="Enter number of blankets"
                  required
                />

                <button type="submit" disabled={submitting}>
                  {submitting
                    ? 'Please wait...'
                    : isDonor
                      ? 'Donate Now'
                      : 'Request Now'}
                </button>

              </form>

              {message && <p>{message}</p>}

            </div>

            {/* Donor Allocation Form */}
            {isDonor && (
              <div className="dashboard-action">

                <h2>Allocate Blankets to NGO</h2>
                <p>Select your donation and an NGO request.</p>

                <form onSubmit={handleAllocation}>

                  <label>Select Your Donation</label>

                  <select
                    value={donationId}
                    onChange={(e) => setDonationId(e.target.value)}
                    required
                  >
                    <option value="">Choose donation</option>

                    {myDonations.map((item) => (
                      <option key={item.id} value={item.id}>
                        Donation #{item.id} - {item.blanket_quantity} blankets ({item.status})
                      </option>
                    ))}
                  </select>

                  <label>Select NGO Request</label>

                  <select
                    value={requestId}
                    onChange={(e) => setRequestId(e.target.value)}
                    required
                  >
                    <option value="">Choose NGO request</option>

                    {availableItems
                      .filter((item) => item.status !== 'Completed')
                      .map((item) => (
                        <option key={item.id} value={item.id}>
                          {item.ngo_name} - {item.blanket_quantity} blankets
                        </option>
                      ))}
                  </select>

                  <label>Blankets to Allocate</label>

                  <input
                    type="number"
                    min="1"
                    step="1"
                    value={allocationQuantity}
                    onChange={(e) => setAllocationQuantity(e.target.value)}
                    placeholder="Enter quantity"
                    required
                  />

                  <button type="submit" disabled={allocating}>
                    {allocating ? 'Allocating...' : 'Allocate Blankets'}
                  </button>

                </form>

                {allocationMessage && <p>{allocationMessage}</p>}

              </div>
            )}

            {/* Available Donations or NGO Requests */}
            <div className="dashboard-action">

              <h2>
                {isDonor ? 'NGO Requests' : 'Available Donations'}
              </h2>

              {availableItems.length === 0 ? (
                <p>No records available yet.</p>
              ) : (
                availableItems.map((item) => (
                  <div key={item.id}>

                    {isDonor ? (
                      <>
                        <p>NGO Name: {item.ngo_name}</p>
                        <p>Location: {item.location}</p>
                        <p>Phone: {item.ngo_phone}</p>
                      </>
                    ) : (
                      <p>Donor: {item.donor_name}</p>
                    )}

                    <p>Blankets: {item.blanket_quantity}</p>
                    <p>Status: {item.status}</p>

                    <hr />

                  </div>
                ))
              )}

            </div>
            {/* Donor My Donations */}
{isDonor && (
  <div className="dashboard-action">
    <h2>My Donations</h2>

    {myDonations.length === 0 ? (
      <p>You have not made any donations yet.</p>
    ) : (
      myDonations.map((item) => (
        <div key={item.id}>
          <p>Donation ID: {item.id}</p>
          <p>Blankets Donated: {item.blanket_quantity}</p>
          <p>Status: {item.status}</p>
          <hr />
        </div>
      ))
    )}
  </div>
)}

           
{/* NGO My Requests */}
{!isDonor && (
  <div className="dashboard-action">

    <h2>My Requests</h2>

    {myRequests.length === 0 ? (
      <p>You have not created any requests yet.</p>
    ) : (
      myRequests.map((item) => (
        <div key={item.id}>

          <p>Request ID: {item.id}</p>
          <p>Blankets Requested: {item.blanket_quantity}</p>
          <p>Status: {item.status}</p>
          <button onClick={loadDashboard}>
  Refresh Status
</button>

          {item.status !== 'Completed' && (
            <select
              value={item.status}
              onChange={async (e) => {
                const newStatus = e.target.value

                try {
                  const response = await fetch(
                    `${API_URL}/requests/${item.id}/status?status=${newStatus}`,
                    {
                      method: 'PUT',
                      headers: {
                        Authorization: `Bearer ${localStorage.getItem('token')}`
                      }
                    }
                  )

                  const data = await response.json()

                  if (!response.ok) {
                    throw new Error(data.detail || 'Status update failed')
                  }

                  alert(data.message)
                  loadDashboard()

                } catch (error) {
                  alert(error.message)
                }
              }}
            >
              <option value="Pending">Pending</option>
              <option value="Approved">Approved</option>
            </select>
          )}

          <hr />

        </div>
      ))
    )}

  </div>
)}

            {/* Allocation History */}
            <div className="dashboard-action">

              <h2>Allocation History</h2>

              {allocations.length === 0 ? (
                <p>No allocations found yet.</p>
              ) : (
                allocations.map((item) => (
                  <div key={item.id}>

                    <p>Donor: {item.donor_name}</p>
                    <p>NGO: {item.ngo_name}</p>
                    <p>Blankets: {item.blanket_quantity}</p>
                    <p>Status: {item.distribution_status}</p>

                    <hr />

                  </div>
                ))
              )}

              <p>Total blankets allocated: {allocatedBlankets}</p>

            </div>

          </>
        )}

      </div>
    </div>
  )
}

export default Dashboard
