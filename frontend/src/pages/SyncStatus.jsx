import { useState } from "react";

import { getQueue, syncQueue } from "../lib/offline";

function SyncStatus() {
  const [status, setStatus] = useState("");
  const [queueLength, setQueueLength] = useState(0);

  async function handleSync() {
    const queued = await getQueue();
    setQueueLength(queued.length);
    setStatus("Synchronization in progress...");
    const result = await syncQueue();
    setStatus(`Synchronization completed. Results: ${JSON.stringify(result)}`);
  }

  return (
    <div className="p-6">
      <h2 className="text-lg font-semibold mb-4">Sync Status</h2>
      <p>Pending operations: {queueLength}</p>
      <button className="bg-green-700 text-white px-4 py-2 rounded" onClick={handleSync}>
        Sync now
      </button>
      <p className="mt-4 whitespace-pre-wrap text-sm">{status}</p>
    </div>
  );
}

export default SyncStatus;
