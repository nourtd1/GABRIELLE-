import React, { useEffect, useState } from "react";
import { ScrollView } from "react-native";
import { Button, Card, Text } from "react-native-paper";
import axios from "axios";
import * as Crypto from "expo-crypto";

import { enqueueOperation, loadTokens } from "../lib/sqlite-sync";

const API_BASE = "http://localhost:8000/api/v1";

export default function FarmScreen() {
  const [farms, setFarms] = useState([]);

  useEffect(() => {
    loadFarms();
  }, []);

  async function loadFarms() {
    try {
      const tokens = await loadTokens();
      const { data } = await axios.get(`${API_BASE}/farms`, {
        headers: { Authorization: `Bearer ${tokens?.access_token}` },
      });
      setFarms(data);
    } catch (error) {
      console.warn("Impossible de charger les fermes", error.message);
    }
  }

  async function addOfflineFarm() {
    const idLocal = await Crypto.randomUUIDAsync();
    const farm = {
      id_local: idLocal,
      model: "farm",
      op: "create",
      payload: {
        name: "Ferme mobile",
        location: "Musanze",
        area_size_ha: 2,
        owner_id: 1,
      },
      timestamp: new Date().toISOString(),
    };
    enqueueOperation(farm);
    setFarms((prev) => [...prev, farm.payload]);
  }

  return (
    <ScrollView contentContainerStyle={{ padding: 16, gap: 12 }}>
      <Button mode="contained" onPress={addOfflineFarm}>
        Ajouter une ferme hors ligne
      </Button>
      {farms.map((farm, idx) => (
        <Card key={idx}>
          <Card.Title title={farm.name} subtitle={farm.location} />
          <Card.Content>
            <Text>Surface : {farm.area_size_ha ?? "-"} ha</Text>
          </Card.Content>
        </Card>
      ))}
    </ScrollView>
  );
}
