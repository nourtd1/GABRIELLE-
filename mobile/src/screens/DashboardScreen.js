import React from "react";
import { View } from "react-native";
import { Button, Text } from "react-native-paper";

export default function DashboardScreen({ navigation }) {
  return (
    <View style={{ flex: 1, padding: 16 }}>
      <Text variant="titleLarge" style={{ marginBottom: 16 }}>
        Tableau de bord AGRICO
      </Text>
      <Button
        mode="contained"
        onPress={() => navigation.navigate("Farms")}
        style={{ marginBottom: 8 }}
      >
        Voir les fermes
      </Button>
      <Button mode="outlined" onPress={() => navigation.navigate("Sync")}>Synchroniser</Button>
    </View>
  );
}
