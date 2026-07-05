import { useState } from "react"
import { LINK_TYPES } from "../constants.js"

const EMPTY_FORM = {
  client_name: "",
  target_url: "",
  link_type: LINK_TYPES[0],
  price: "",
}

function OrderForm({ onCreate }) {
  const [form, setForm] = useState(EMPTY_FORM)
  const [error, setError] = useState("")

  function handleChange(event) {
    const { name, value } = event.target
    setForm((prev) => ({ ...prev, [name]: value }))
  }

  async function handleSubmit(event) {
    event.preventDefault()
    const result = await onCreate({ ...form, price: Number(form.price) })
    if (result.ok) {
      setForm(EMPTY_FORM)
      setError("")
    } else {
      setError(result.error)
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <h2>New Order</h2>
      <div className="form-row">
        <input
          name="client_name"
          value={form.client_name}
          onChange={handleChange}
          placeholder="Client name"
          required
        />
        <input
          name="target_url"
          value={form.target_url}
          onChange={handleChange}
          placeholder="Target URL"
          required
        />
        <select name="link_type" value={form.link_type} onChange={handleChange}>
          {LINK_TYPES.map((type) => (
            <option key={type} value={type}>
              {type}
            </option>
          ))}
        </select>
        <input
          name="price"
          type="number"
          value={form.price}
          onChange={handleChange}
          placeholder="Price"
          step="0.01"
          min="0.01"
          required
        />
        <button type="submit">Create Order</button>
      </div>
      {error && <p className="error-message">{error}</p>}
    </form>
  )
}

export default OrderForm
