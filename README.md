# The Rotten Tales

Avventura grafica punta-e-clicca in stile stoffa cucita, di SMGAME. Il gioco è una pagina web (`www/`)
impacchettata come app con [Capacitor](https://capacitorjs.com).

## Compilazione

La cartella `android/` non è nel repository: la GitHub Action la crea con `npx cap add android`
e la sistema con `tools/android.py`:

- solo orizzontale (`sensorLandscape`), schermo intero, schermo sempre acceso;
- audio che parte senza aspettare un tocco;
- icona da `res/icona.png` e fondo blu SMGAME all'avvio.

A ogni push su `main` l'APK finisce nella release **ultima** (`TheRottenTales.apk`).
È un APK di prova firmato con la chiave di debug: per il Play Store servirà una chiave di firma.
