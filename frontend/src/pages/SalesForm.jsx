import { useEffect, useState } from "react";

import { api } from "../services/api";
import { enqueueOperation, getLocalData, saveLocalData } from "../lib/offline";

function SalesForm() {
  const [sales, setSales] = useState([]);
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    farm_id: "",
    item: "",
    quantity: "",
    amount: "",
    sale_date: "",
  });
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const farmsRes = await api.get("/farms");
        setFarms(farmsRes.data);
        if (farmsRes.data.length > 0 && !form.farm_id) {
          setForm((prev) => ({ ...prev, farm_id: farmsRes.data[0].id }));
          const salesRes = await api.get(`/sales/farm/${farmsRes.data[0].id}`);
          setSales(salesRes.data);
          await saveLocalData("sales", salesRes.data);
        }
      } catch (error) {
        console.warn("Error loading:", error);
        const cached = await getLocalData("sales");
        if (cached) setSales(cached);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    const payload = {
      ...form,
      quantity: form.quantity ? Number(form.quantity) : null,
      amount: Number(form.amount) || 0,
      farm_id: Number(form.farm_id),
    };
    try {
      const { data } = await api.post("/sales", payload);
      setSales((prev) => [...prev, data]);
      setMessage("Sale registered online.");
      setForm({ farm_id: form.farm_id, item: "", quantity: "", amount: "", sale_date: "" });
      setShowForm(false);
    } catch (error) {
      await enqueueOperation({
        id_local: crypto.randomUUID(),
        model: "sale",
        op: "create",
        payload,
        timestamp: new Date().toISOString(),
      });
      setMessage("Sale stored offline.");
      setForm({ farm_id: form.farm_id, item: "", quantity: "", amount: "", sale_date: "" });
      setShowForm(false);
    }
  }

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  const totalSales = sales.reduce((sum, sale) => sum + (sale.amount || 0), 0);

  return (
    <div className="p-6">
      <div className="flex justify-between mb-4">
        <h2 className="text-lg font-semibold">Sales Management</h2>
        <button
          className="bg-green-700 text-white px-4 py-2 rounded"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? "Cancel" : "+ New sale"}
        </button>
      </div>

      {message && (
        <div className={`mb-4 p-3 rounded ${message.includes("offline") ? "bg-yellow-100 text-yellow-700" : "bg-green-100 text-green-700"}`}>
          {message}
        </div>
      )}

      {showForm && (
        <div className="mb-6 bg-white shadow p-4 rounded">
          <h3 className="font-semibold mb-3">Register a sale</h3>
          <form onSubmit={handleSubmit} className="grid gap-3">
            {farms.length > 0 && (
              <label>
                Farm
                <select
                  className="border p-2 w-full"
                  value={form.farm_id}
                  onChange={(e) => setForm({ ...form, farm_id: e.target.value })}
                  required
                >
                  {farms.map((farm) => (
                    <option key={farm.id} value={farm.id}>
                      {farm.name}
                    </option>
                  ))}
                </select>
              </label>
            )}
            <label>
              Product
              <input
                className="border p-2 w-full"
                value={form.item}
                onChange={(e) => setForm({ ...form, item: e.target.value })}
                placeholder="e.g. Corn, Milk, Eggs"
                required
              />
            </label>
            <label>
              Quantity
              <input
                type="number"
                step="0.1"
                className="border p-2 w-full"
                value={form.quantity}
                onChange={(e) => setForm({ ...form, quantity: e.target.value })}
              />
            </label>
            <label>
              Amount (RWF)
              <input
                type="number"
                className="border p-2 w-full"
                value={form.amount}
                onChange={(e) => setForm({ ...form, amount: e.target.value })}
                required
              />
            </label>
            <label>
              Date
              <input
                type="date"
                className="border p-2 w-full"
                value={form.sale_date}
                onChange={(e) => setForm({ ...form, sale_date: e.target.value })}
                required
              />
            </label>
            <button type="submit" className="bg-green-700 text-white py-2 rounded">
              Save
            </button>
          </form>
        </div>
      )}

      {sales.length > 0 && (
        <div className="mb-4 p-3 bg-green-50 rounded">
          <p className="font-semibold">Total sales: {totalSales.toLocaleString()} RWF</p>
        </div>
      )}

      {sales.length === 0 ? (
        <p className="text-gray-500">No sales registered. Add one to get started.</p>
      ) : (
        <ul className="space-y-2">
          {sales.map((sale) => (
            <li key={sale.id || sale.id_local} className="bg-white shadow p-4 rounded">
              <p className="font-semibold text-lg">{sale.item}</p>
              {sale.quantity && <p className="text-gray-600">Quantity: {sale.quantity}</p>}
              <p className="text-gray-600">Amount: {sale.amount?.toLocaleString() || 0} RWF</p>
              {sale.sale_date && <p className="text-gray-600">Date: {sale.sale_date}</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default SalesForm;
