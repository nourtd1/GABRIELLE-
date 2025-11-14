# AGRICO Mobile (Expo)

## Pré-requis
- Node.js >= 18
- Expo CLI : `npm install -g expo-cli`

## Installation
```bash
npm install
```

## Lancement
```bash
npm run start
```

Choisir `i` pour iOS, `a` pour Android. Vérifier que le backend est accessible depuis l'émulateur (adapter l'URL API dans `src/lib/sqlite-sync.js`).

## Hors ligne
Les opérations sont stockées dans SQLite. L'écran `Sync` déclenche l'envoi des opérations vers `/api/v1/sync` et signale les conflits.
