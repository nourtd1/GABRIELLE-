import { useEffect, useState } from "react";

import { api } from "../services/api";
import { enqueueOperation, getLocalData, saveLocalData } from "../lib/offline";

function ExpenseForm() {
  const [expenses, setExpenses] = useState([]);
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    farm_id: "",
    category: "",
    description: "",
    amount: "",
    expense_date: "",
  });
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const farmsRes = await api.get("/farms");
        setFarms(farmsRes.data);
        if (farmsRes.data.length > 0 && !form.farm_id) {
          setForm((prev) => ({ ...prev, farm_id: farmsRes.data[0].id }));
          const expensesRes = await api.get(`/expenses/farm/${farmsRes.data[0].id}`);
          setExpenses(expensesRes.data);
          await saveLocalData("expenses", expensesRes.data);
        }
      } catch (error) {
        console.warn("Error loading:", error);
        const cached = await getLocalData("expenses");
        if (cached) setExpenses(cached);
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
      amount: Number(form.amount) || 0,
      farm_id: Number(form.farm_id),
    };
    try {
      const { data } = await api.post("/expenses", payload);
      setExpenses((prev) => [...prev, data]);
      setMessage("Expense registered online.");
      setForm({ farm_id: form.farm_id, category: "", description: "", amount: "", expense_date: "" });
      setShowForm(false);
    } catch (error) {
      await enqueueOperation({
        id_local: crypto.randomUUID(),
        model: "expense",
        op: "create",
        payload,
        timestamp: new Date().toISOString(),
      });
      setMessage("Expense stored offline.");
      setForm({ farm_id: form.farm_id, category: "", description: "", amount: "", expense_date: "" });
      setShowForm(false);
    }
  }

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  const totalExpenses = expenses.reduce((sum, expense) => sum + (expense.amount || 0), 0);

  return (
    <div className="p-6">
      <div className="flex justify-between mb-4">
        <h2 className="text-lg font-semibold">Expense Management</h2>
        <button
          className="bg-green-700 text-white px-4 py-2 rounded"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? "Cancel" : "+ New expense"}
        </button>
      </div>

      {message && (
        <div className={`mb-4 p-3 rounded ${message.includes("offline") ? "bg-yellow-100 text-yellow-700" : "bg-green-100 text-green-700"}`}>
          {message}
        </div>
      )}

      {showForm && (
        <div className="mb-6 bg-white shadow p-4 rounded">
          <h3 className="font-semibold mb-3">Register an expense</h3>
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
              Category
              <input
                className="border p-2 w-full"
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
                placeholder="e.g. Fertilizer, Labor, Seeds"
                required
              />
            </label>
            <label>
              Description
              <input
                className="border p-2 w-full"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
                placeholder="Expense description"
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
                value={form.expense_date}
                onChange={(e) => setForm({ ...form, expense_date: e.target.value })}
                required
              />
            </label>
            <button type="submit" className="bg-green-700 text-white py-2 rounded">
              Save
            </button>
          </form>
        </div>
      )}

      {expenses.length > 0 && (
        <div className="mb-4 p-3 bg-red-50 rounded">
          <p className="font-semibold">Total expenses: {totalExpenses.toLocaleString()} RWF</p>
        </div>
      )}

      {expenses.length === 0 ? (
        <p className="text-gray-500">No expenses registered. Add one to get started.</p>
      ) : (
        <ul className="space-y-2">
          {expenses.map((expense) => (
            <li key={expense.id || expense.id_local} className="bg-white shadow p-4 rounded">
              <p className="font-semibold text-lg">{expense.category}</p>
              {expense.description && <p className="text-gray-600">{expense.description}</p>}
              <p className="text-gray-600">Amount: {expense.amount?.toLocaleString() || 0} RWF</p>
              {expense.expense_date && <p className="text-gray-600">Date: {expense.expense_date}</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default ExpenseForm;
