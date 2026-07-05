import { STATUS_ACTIONS } from "../constants.js"

function OrdersTable({ orders, onTransition }) {
  if (orders.length === 0) {
    return <p>No orders yet</p>
  }

  return (
    <table>
      <thead>
        <tr>
          <th>ID</th>
          <th>Client</th>
          <th>Target URL</th>
          <th>Type</th>
          <th>Price</th>
          <th>Status</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        {orders.map((order) => {
          const actions = STATUS_ACTIONS[order.status] ?? []
          return (
            <tr key={order.id}>
              <td>{order.id}</td>
              <td>{order.client_name}</td>
              <td>{order.target_url}</td>
              <td>{order.link_type}</td>
              <td>{order.price}</td>
              <td>
                <span className={`badge badge-${order.status}`}>
                  {order.status}
                </span>
              </td>
              <td>
                {actions.length === 0 ? (
                  "—"
                ) : (
                  actions.map((action) => (
                    <button
                      key={action.next}
                      onClick={() => onTransition(order.id, action.next)}
                    >
                      {action.label}
                    </button>
                  ))
                )}
              </td>
            </tr>
          )
        })}
      </tbody>
    </table>
  )
}

export default OrdersTable
