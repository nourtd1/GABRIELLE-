import React, { useState } from "react";
import { ScrollView } from "react-native";
import { Button, Text } from "react-native-paper";

import { fetchQueue, syncQueueMobile } from "../lib/sqlite-sync";

export default function SyncScreen() {
  const [status, setStatus] = useState("");

  async function handleSync() {
    const queue = await fetchQueue();
    setStatus(`En file : ${queue.length}`);
    const result = await syncQueueMobile();
    setStatus(`Résultats : ${JSON.stringify(result)}`);
  }

  return (
    <ScrollView contentContainerStyle={{ flexGrow: 1, padding: 16 }}>
      <Button mode="contained" onPress={handleSync}>
        Synchroniser maintenant
      </Button>
      <Text style={{ marginTop: 16 }}>{status}</Text>
    </ScrollView>
  );
}
