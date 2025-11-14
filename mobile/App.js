import React, { useEffect, useState } from "react";
import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { Provider as PaperProvider } from "react-native-paper";

import DashboardScreen from "./src/screens/DashboardScreen";
import FarmScreen from "./src/screens/FarmScreen";
import LoginScreen from "./src/screens/LoginScreen";
import SyncScreen from "./src/screens/SyncScreen";
import { loadTokens } from "./src/lib/sqlite-sync";

const Stack = createNativeStackNavigator();

export default function App() {
  const [authenticated, setAuthenticated] = useState(false);

  useEffect(() => {
    loadTokens().then((tokens) => {
      if (tokens?.access_token) {
        setAuthenticated(true);
      }
    });
  }, []);

  return (
    <PaperProvider>
      <NavigationContainer>
        <Stack.Navigator>
          {!authenticated ? (
            <Stack.Screen name="Login" options={{ headerShown: false }}>
              {(props) => <LoginScreen {...props} onLogin={() => setAuthenticated(true)} />}
            </Stack.Screen>
          ) : (
            <>
              <Stack.Screen name="Dashboard" component={DashboardScreen} options={{ title: "AGRICO Mobile" }} />
              <Stack.Screen name="Farms" component={FarmScreen} options={{ title: "Fermes" }} />
              <Stack.Screen name="Sync" component={SyncScreen} options={{ title: "Synchronisation" }} />
            </>
          )}
        </Stack.Navigator>
      </NavigationContainer>
    </PaperProvider>
  );
}
