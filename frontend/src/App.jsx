import { useEffect, useState } from "react"
import OrderForm from "./components/OrderForm.jsx"
import OrdersTable from "./components/OrdersTable.jsx"
import { API_URL, LINK_TYPES, STATUSES } from "./constants.js"

function App() {
  const [orders, setOrders] = useState([])
  const [statusFilter, setStatusFilter] = useState("")
  const [linkTypeFilter, setLinkTypeFilter] = useState("")
  const [actionError, setActionError] = useState("")

  async function fetchOrders() {
    const params = new URLSearchParams()
    if (statusFilter) params.set("status", statusFilter)
    if (linkTypeFilter) params.set("link_type", linkTypeFilter)

    try {
      const res = await fetch(`${API_URL}/orders?${params.toString()}`)
      if (res.ok) {
        setOrders(await res.json())
      }
    } catch {
      setActionError("Could not reach the server")
    }
  }

  useEffect(() => {
    fetchOrders()
  }, [statusFilter, linkTypeFilter])

  async function createOrder(payload) {
    try {
      const res = await fetch(`${API_URL}/orders`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      })
      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        return { ok: false, error: data.detail ?? "Could not create order" }
      }
      await fetchOrders()
      return { ok: true }
    } catch {
      return { ok: false, error: "Could not reach the server" }
    }
  }

  async function handleTransition(orderId, newStatus) {
    try {
      const res = await fetch(`${API_URL}/orders/${orderId}/status`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ new_status: newStatus }),
      })
      if (!res.ok) {
        const data = await res.json().catch(() => ({}))
        setActionError(data.detail ?? "Could not update order")
        return
      }
      setActionError("")
      await fetchOrders()
    } catch {
      setActionError("Could not reach the server")
    }
  }

  return (
    <>
      <h1>Link Order Tracker</h1>

      <OrderForm onCreate={createOrder} />

      <div className="filters">
        <select
          value={statusFilter}
          onChange={(event) => setStatusFilter(event.target.value)}
        >
          <option value="">All statuses</option>
          {STATUSES.map((status) => (
            <option key={status} value={status}>
              {status}
            </option>
          ))}
        </select>
        <select
          value={linkTypeFilter}
          onChange={(event) => setLinkTypeFilter(event.target.value)}
        >
          <option value="">All link types</option>
          {LINK_TYPES.map((type) => (
            <option key={type} value={type}>
              {type}
            </option>
          ))}
        </select>
      </div>

      {actionError && <p className="error-message">{actionError}</p>}

      <OrdersTable orders={orders} onTransition={handleTransition} />
    </>
  )
}

export default App
