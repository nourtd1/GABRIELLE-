import { useEffect, useState } from "react";

import { api } from "../services/api";
import { enqueueOperation, getLocalData, saveLocalData } from "../lib/offline";

function LivestockForm() {
  const [livestock, setLivestock] = useState([]);
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    farm_id: "",
    animal_type: "",
    health_status: "",
    vaccination_date: "",
    production: "",
  });
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const farmsRes = await api.get("/farms");
        setFarms(farmsRes.data);
        if (farmsRes.data.length > 0 && !form.farm_id) {
          setForm((prev) => ({ ...prev, farm_id: farmsRes.data[0].id }));
        }
        const livestockRes = await api.get("/livestock");
        setLivestock(livestockRes.data);
        await saveLocalData("livestock", livestockRes.data);
      } catch (error) {
        console.warn("Error loading:", error);
        const cached = await getLocalData("livestock");
        if (cached) setLivestock(cached);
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
      production: form.production ? Number(form.production) : null,
      farm_id: Number(form.farm_id),
    };
    try {
      const { data } = await api.post("/livestock", payload);
      setLivestock((prev) => [...prev, data]);
      setMessage("Animal registered online.");
      setForm({ farm_id: form.farm_id, animal_type: "", health_status: "", vaccination_date: "", production: "" });
      setShowForm(false);
    } catch (error) {
      await enqueueOperation({
        id_local: crypto.randomUUID(),
        model: "livestock",
        op: "create",
        payload,
        timestamp: new Date().toISOString(),
      });
      setMessage("Animal stored offline.");
      setForm({ farm_id: form.farm_id, animal_type: "", health_status: "", vaccination_date: "", production: "" });
      setShowForm(false);
    }
  }

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="p-6">
      <div className="flex justify-between mb-4">
        <h2 className="text-lg font-semibold">Livestock Management</h2>
        <button
          className="bg-green-700 text-white px-4 py-2 rounded"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? "Cancel" : "+ New animal"}
        </button>
      </div>

      {message && (
        <div className={`mb-4 p-3 rounded ${message.includes("offline") ? "bg-yellow-100 text-yellow-700" : "bg-green-100 text-green-700"}`}>
          {message}
        </div>
      )}

      {showForm && (
        <div className="mb-6 bg-white shadow p-4 rounded">
          <h3 className="font-semibold mb-3">Register an animal</h3>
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
              Animal type
              <input
                className="border p-2 w-full"
                value={form.animal_type}
                onChange={(e) => setForm({ ...form, animal_type: e.target.value })}
                placeholder="e.g. Cow, Goat, Chicken"
                required
              />
            </label>
            <label>
              Health status
              <select
                className="border p-2 w-full"
                value={form.health_status}
                onChange={(e) => setForm({ ...form, health_status: e.target.value })}
              >
                <option value="">Select</option>
                <option value="Excellent">Excellent</option>
                <option value="Good">Good</option>
                <option value="Fair">Fair</option>
                <option value="Sick">Sick</option>
              </select>
            </label>
            <label>
              Vaccination date
              <input
                type="date"
                className="border p-2 w-full"
                value={form.vaccination_date}
                onChange={(e) => setForm({ ...form, vaccination_date: e.target.value })}
              />
            </label>
            <label>
              Production (L/day for milk, eggs/day for poultry)
              <input
                type="number"
                step="0.1"
                className="border p-2 w-full"
                value={form.production}
                onChange={(e) => setForm({ ...form, production: e.target.value })}
              />
            </label>
            <button type="submit" className="bg-green-700 text-white py-2 rounded">
              Save
            </button>
          </form>
        </div>
      )}

      {livestock.length === 0 ? (
        <p className="text-gray-500">No animals registered. Add one to get started.</p>
      ) : (
        <ul className="space-y-2">
          {livestock.map((animal) => (
            <li key={animal.id || animal.id_local} className="bg-white shadow p-4 rounded">
              <p className="font-semibold text-lg">{animal.animal_type}</p>
              <p className="text-gray-600">Health: {animal.health_status || "N/A"}</p>
              {animal.vaccination_date && (
                <p className="text-gray-600">Vaccination: {animal.vaccination_date}</p>
              )}
              {animal.production && (
                <p className="text-gray-600">Production: {animal.production}</p>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default LivestockForm;
