import localforage from "localforage";
import { api } from "../services/api";

const queueStore = localforage.createInstance({ name: "agricoQueue" });
const dataStore = localforage.createInstance({ name: "agricoData" });

export async function saveLocalData(key, value) {
  await dataStore.setItem(key, value);
}

export async function getLocalData(key) {
  return dataStore.getItem(key);
}

export async function enqueueOperation(item) {
  const queue = (await queueStore.getItem("queue")) || [];
  queue.push({ ...item, synced: false });
  await queueStore.setItem("queue", queue);
  return queue.length;
}

export async function getQueue() {
  return (await queueStore.getItem("queue")) || [];
}

export async function clearQueue() {
  await queueStore.setItem("queue", []);
}

export async function syncQueue() {
  const queue = await getQueue();
  if (queue.length === 0) return [];

  const payload = {
    items: queue.map((entry) => ({
      id_local: entry.id_local,
      model: entry.model,
      payload: entry.payload,
      op: entry.op,
      timestamp: entry.timestamp,
    })),
  };

  try {
    const { data } = await api.post("/sync", payload);
    const remaining = queue.filter((entry) => {
      const result = data.find((item) => item.id_local === entry.id_local);
      return result?.conflict;
    });
    await queueStore.setItem("queue", remaining);
    return data;
  } catch (error) {
    console.warn("Synchronization failed", error.message);
    return [];
  }
}

/*
Offline worker pseudo-code:

async function syncWorkerLoop() {
  while (true) {
    if (navigator.onLine) {
      await syncQueue();
    }
    await new Promise((resolve) => setTimeout(resolve, 10000));
  }
}
*/
