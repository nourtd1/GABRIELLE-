import { useEffect, useState } from "react";

import { api } from "../services/api";
import { enqueueOperation, getLocalData, saveLocalData } from "../lib/offline";

function Farms() {
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: "", location: "", area_size_ha: "", owner_id: 1 });
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function load() {
      try {
        const { data } = await api.get("/farms");
        setFarms(data);
        await saveLocalData("farms", data);
      } catch (error) {
        console.warn("Error loading farms:", error);
        const cached = await getLocalData("farms");
        if (cached) setFarms(cached);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  async function handleCreateOnline(event) {
    event.preventDefault();
    const payload = {
      ...form,
      area_size_ha: form.area_size_ha ? Number(form.area_size_ha) : null,
    };
    try {
      const { data } = await api.post("/farms", payload);
      setFarms((prev) => [...prev, data]);
      setMessage("Farm created successfully!");
      setForm({ name: "", location: "", area_size_ha: "", owner_id: 1 });
      setShowForm(false);
    } catch (error) {
      setMessage(`Error: ${error.response?.data?.detail || error.message}`);
    }
  }

  async function handleCreateOffline() {
    const newFarm = {
      id_local: crypto.randomUUID(),
      name: form.name || "Offline farm",
      location: form.location || "Gicumbi",
      area_size_ha: form.area_size_ha ? Number(form.area_size_ha) : 1.2,
      owner_id: 1,
    };
    setFarms((prev) => [...prev, newFarm]);
    await enqueueOperation({
      id_local: newFarm.id_local,
      model: "farm",
      op: "create",
      payload: { ...newFarm },
      timestamp: new Date().toISOString(),
    });
    setMessage("Farm added to offline queue.");
    setForm({ name: "", location: "", area_size_ha: "", owner_id: 1 });
    setShowForm(false);
  }

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="p-6">
      <div className="flex justify-between mb-4">
        <h2 className="text-lg font-semibold">Farm Management</h2>
        <button
          className="bg-green-700 text-white px-4 py-2 rounded"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? "Cancel" : "+ New farm"}
        </button>
      </div>

      {message && (
        <div className={`mb-4 p-3 rounded ${message.includes("Error") ? "bg-red-100 text-red-700" : "bg-green-100 text-green-700"}`}>
          {message}
        </div>
      )}

      {showForm && (
        <div className="mb-6 bg-white shadow p-4 rounded">
          <h3 className="font-semibold mb-3">Create a new farm</h3>
          <form onSubmit={handleCreateOnline} className="grid gap-3">
            <label>
              Farm name
              <input
                className="border p-2 w-full"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                required
              />
            </label>
            <label>
              Location
              <input
                className="border p-2 w-full"
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
              />
            </label>
            <label>
              Area (hectares)
              <input
                type="number"
                step="0.1"
                className="border p-2 w-full"
                value={form.area_size_ha}
                onChange={(e) => setForm({ ...form, area_size_ha: e.target.value })}
              />
            </label>
            <div className="flex gap-2">
              <button type="submit" className="bg-green-700 text-white px-4 py-2 rounded">
                Create online
              </button>
              <button
                type="button"
                onClick={handleCreateOffline}
                className="bg-gray-500 text-white px-4 py-2 rounded"
              >
                Add offline
              </button>
            </div>
          </form>
        </div>
      )}

      {farms.length === 0 ? (
        <p className="text-gray-500">No farms registered. Create one to get started.</p>
      ) : (
        <ul className="space-y-2">
          {farms.map((farm) => (
            <li key={farm.id || farm.id_local} className="bg-white shadow p-4 rounded">
              <p className="font-semibold text-lg">{farm.name}</p>
              <p className="text-gray-600">Location: {farm.location || "N/A"}</p>
              <p className="text-gray-600">Area: {farm.area_size_ha ?? "-"} ha</p>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default Farms;
