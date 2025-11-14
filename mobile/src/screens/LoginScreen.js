import React, { useState } from "react";
import { View } from "react-native";
import { Button, Text, TextInput } from "react-native-paper";
import axios from "axios";

import { saveTokens } from "../lib/sqlite-sync";

const API_BASE = "http://localhost:8000/api/v1";

export default function LoginScreen({ onLogin }) {
  const [email, setEmail] = useState("farmer@agrico.rw");
  const [password, setPassword] = useState("password123");
  const [error, setError] = useState("");

  async function handleLogin() {
    try {
      const { data } = await axios.post(`${API_BASE}/auth/login`, { email, password });
      await saveTokens(data);
      onLogin();
    } catch {
      setError("Connexion impossible");
    }
  }

  return (
    <View style={{ flex: 1, justifyContent: "center", padding: 16 }}>
      <Text variant="titleLarge" style={{ marginBottom: 12 }}>
        AGRICO Mobile
      </Text>
      {error ? <Text style={{ color: "red", marginBottom: 8 }}>{error}</Text> : null}
      <TextInput label="Email" value={email} onChangeText={setEmail} style={{ marginBottom: 8 }} />
      <TextInput
        label="Mot de passe"
        value={password}
        onChangeText={setPassword}
        secureTextEntry
        style={{ marginBottom: 8 }}
      />
      <Button mode="contained" onPress={handleLogin}>
        Se connecter
      </Button>
    </View>
  );
}
