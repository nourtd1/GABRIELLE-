import * as SecureStore from "expo-secure-store";
import * as SQLite from "expo-sqlite";
import axios from "axios";

const API_BASE = "http://localhost:8000/api/v1";
const db = SQLite.openDatabase("agrico.db");

db.transaction((tx) => {
  tx.executeSql(
    "CREATE TABLE IF NOT EXISTS sync_queue (id_local TEXT PRIMARY KEY NOT NULL, model TEXT, op TEXT, payload TEXT, timestamp TEXT, synced INTEGER)"
  );
});

export async function saveTokens(tokens) {
  await SecureStore.setItemAsync("agrico_tokens", JSON.stringify(tokens));
}

export async function loadTokens() {
  const data = await SecureStore.getItemAsync("agrico_tokens");
  return data ? JSON.parse(data) : null;
}

async function request(method, url, data, tokens) {
  return axios({
    method,
    url: `${API_BASE}${url}`,
    data,
    headers: { Authorization: `Bearer ${tokens?.access_token}` },
  });
}

export function enqueueOperation(item) {
  db.transaction((tx) => {
    tx.executeSql(
      "INSERT OR REPLACE INTO sync_queue (id_local, model, op, payload, timestamp, synced) VALUES (?, ?, ?, ?, ?, ?)",
      [
        item.id_local,
        item.model,
        item.op,
        JSON.stringify(item.payload),
        item.timestamp,
        0,
      ]
    );
  });
}

export function fetchQueue() {
  return new Promise((resolve, reject) => {
    db.transaction((tx) => {
      tx.executeSql(
        "SELECT * FROM sync_queue WHERE synced = 0",
        [],
        (_, { rows }) => resolve(rows._array),
        (_, error) => {
          reject(error);
          return false;
        }
      );
    });
  });
}

export async function syncQueueMobile() {
  const tokens = await loadTokens();
  const items = await fetchQueue();
  if (!items.length) return [];

  const payload = {
    items: items.map((item) => ({
      id_local: item.id_local,
      model: item.model,
      op: item.op,
      payload: JSON.parse(item.payload),
      timestamp: item.timestamp,
    })),
  };

  try {
    const { data } = await request("post", "/sync", payload, tokens);
    db.transaction((tx) => {
      data.forEach((result) => {
        if (!result.conflict) {
          tx.executeSql("UPDATE sync_queue SET synced = 1 WHERE id_local = ?", [result.id_local]);
        }
      });
    });
    return data;
  } catch (error) {
    console.warn("Sync mobile échouée", error.message);
    return [];
  }
}
