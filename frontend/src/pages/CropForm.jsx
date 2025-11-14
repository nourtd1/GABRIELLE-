import { useEffect, useState } from "react";

import { api } from "../services/api";
import { enqueueOperation, getLocalData, saveLocalData } from "../lib/offline";

function CropForm() {
  const [crops, setCrops] = useState([]);
  const [farms, setFarms] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    farm_id: "",
    crop_name: "",
    planting_date: "",
    harvest_date: "",
    yield_kg: "",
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
        const cropsRes = await api.get("/crops");
        setCrops(cropsRes.data);
        await saveLocalData("crops", cropsRes.data);
      } catch (error) {
        console.warn("Error loading:", error);
        const cached = await getLocalData("crops");
        if (cached) setCrops(cached);
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  async function handleSubmit(event) {
    event.preventDefault();
    const payload = { ...form, yield_kg: form.yield_kg ? Number(form.yield_kg) : null, farm_id: Number(form.farm_id) };
    try {
      const { data } = await api.post("/crops", payload);
      setCrops((prev) => [...prev, data]);
      setMessage("Crop registered online.");
      setForm({ farm_id: form.farm_id, crop_name: "", planting_date: "", harvest_date: "", yield_kg: "" });
      setShowForm(false);
    } catch (error) {
      await enqueueOperation({
        id_local: crypto.randomUUID(),
        model: "crop",
        op: "create",
        payload,
        timestamp: new Date().toISOString(),
      });
      setMessage("Crop stored offline.");
      setForm({ farm_id: form.farm_id, crop_name: "", planting_date: "", harvest_date: "", yield_kg: "" });
      setShowForm(false);
    }
  }

  if (loading) {
    return <div className="p-6">Loading...</div>;
  }

  return (
    <div className="p-6">
      <div className="flex justify-between mb-4">
        <h2 className="text-lg font-semibold">Crop Management</h2>
        <button
          className="bg-green-700 text-white px-4 py-2 rounded"
          onClick={() => setShowForm(!showForm)}
        >
          {showForm ? "Cancel" : "+ New crop"}
        </button>
      </div>

      {message && (
        <div className={`mb-4 p-3 rounded ${message.includes("offline") ? "bg-yellow-100 text-yellow-700" : "bg-green-100 text-green-700"}`}>
          {message}
        </div>
      )}

      {showForm && (
        <div className="mb-6 bg-white shadow p-4 rounded">
          <h3 className="font-semibold mb-3">Register a crop</h3>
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
              Crop name
              <input
                className="border p-2 w-full"
                value={form.crop_name}
                onChange={(e) => setForm({ ...form, crop_name: e.target.value })}
                placeholder="e.g. Corn, Beans, Potatoes"
                required
              />
            </label>
            <label>
              Planting date
              <input
                type="date"
                className="border p-2 w-full"
                value={form.planting_date}
                onChange={(e) => setForm({ ...form, planting_date: e.target.value })}
              />
            </label>
            <label>
              Harvest date
              <input
                type="date"
                className="border p-2 w-full"
                value={form.harvest_date}
                onChange={(e) => setForm({ ...form, harvest_date: e.target.value })}
              />
            </label>
            <label>
              Yield (kg)
              <input
                type="number"
                step="0.1"
                className="border p-2 w-full"
                value={form.yield_kg}
                onChange={(e) => setForm({ ...form, yield_kg: e.target.value })}
              />
            </label>
            <button type="submit" className="bg-green-700 text-white py-2 rounded">
              Save
            </button>
          </form>
        </div>
      )}

      {crops.length === 0 ? (
        <p className="text-gray-500">No crops registered. Add one to get started.</p>
      ) : (
        <ul className="space-y-2">
          {crops.map((crop) => (
            <li key={crop.id || crop.id_local} className="bg-white shadow p-4 rounded">
              <p className="font-semibold text-lg">{crop.crop_name}</p>
              <p className="text-gray-600">Planting: {crop.planting_date || "N/A"}</p>
              <p className="text-gray-600">Harvest: {crop.harvest_date || "N/A"}</p>
              {crop.yield_kg && <p className="text-gray-600">Yield: {crop.yield_kg} kg</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

export default CropForm;
