# Wildnis-Spielesammlung – Projektanleitung für Claude

Browser-Spiele von Richard, gehostet über **GitHub Pages**: https://rbezolt-hash.github.io/Wildnis/
Gespielt wird **im Vollbild als Home-Bildschirm-App auf iPhone und iPad**. Alles muss auf
Touch, kleinen Bildschirmen (ab 375 px Breite) und im Querformat funktionieren.

## Kommunikation
- Immer **auf Deutsch** antworten: direkt, sachlich, Aufzählungspunkte, **fette Schlüsselbegriffe**.
- Ehrliche, strenge Bewertung von Ideen und Entwürfen – keine Schönfärberei.
- Ergebnisse vor der Ausgabe prüfen (Tests laufen lassen, Screenshots ansehen).

## Aufbau des Repositorys
| Pfad | Inhalt |
|---|---|
| `index.html` | Startseite mit Links zu allen Spielen |
| `sw.js` | **Gemeinsamer Service Worker** für alle Spiele (Offline + Updates) |
| `wildnis1/`, `wildnis2/`, `wildnis3/` | Ältere Survival-Spiele, je eine einzelne `index.html` |
| `revier/` | **Gebaute** Version des Kartenspiels Revier – nicht direkt bearbeiten |
| `revier/img/` | Kartenbilder (webp), werden direkt hier gepflegt |
| `revier/music/` | 12 Musikstücke (mp3), werden direkt hier gepflegt |
| `revier-dev/src/index.html` | **Quelle von Revier – hier wird programmiert** |
| `revier-dev/build.py` | Baut `revier/index.html` aus der Quelle |
| `revier-dev/tests/` | Test- und Simulations-Skripte |

## Revier – Arbeitsablauf
1. Änderungen **nur in `revier-dev/src/index.html`** machen.
2. Bauen (aus dem Repo-Root): `python3 revier-dev/build.py`
   - fügt Manifest-Links und die Service-Worker-Registrierung ein,
   - schreibt `revier/index.html` und `revier/manifest.webmanifest`,
   - aktualisiert in `sw.js` die Dateiliste und die Version `V` (Hash über alle Dateien).
3. Testen (siehe unten).
4. Committen und pushen – GitHub Pages veröffentlicht automatisch (1–2 Minuten).
   Kontrolle: Die Version `V` in https://rbezolt-hash.github.io/Wildnis/sw.js muss der Build-Ausgabe entsprechen.

Neue Bilder: nach `revier/img/` legen (webp, Tiere freigestellt, Ereignisse 340×340) und in der
Quelle im Objekt `ART` eintragen. Neue Musik: nach `revier/music/` und in `MTR` eintragen.

### Updates auf dem Gerät (wichtig, nicht kaputt machen)
- `sw.js` lädt **Seiten (HTML, Manifest) network-first**, Bilder cache-first, **mp3 gar nicht über den Cache**.
- Neue Service-Worker-Versionen aktivieren sich sofort (`skipWaiting`); die Seite lädt dann neu,
  **aber nie mitten im Kampf** (`body.ingame`) – dann erst beim Verlassen (`leaveGame` → `__swApply`).
- Die Registrierung läuft nur über `https:` und wird vom Build eingefügt, nicht in der Quelle.

### Spielstand
- `localStorage` Schlüssel `revier_save_v1` (Spielstand), `revier_match_v1` (laufender Kampf).
- Neue Felder immer mit Standardwert in `DEF` ergänzen, damit alte Spielstände weiter laden.
- **Spielstand nie zurücksetzen oder das Format brechen.** Auf iOS hängt er an der Home-Bildschirm-App.

## Revier – Spielinhalt
Natur-Kartenspiel ähnlich Hearthstone/Yu-Gi-Oh, **ohne Magie**: Tiere, Pflanzen, Naturereignisse.
- **Biome:** Wald, Savanne, Ozean, Arktis, Gebirge, Wüste (+ Natur). Je Biom ein Startdeck (`DECKS`), ein Anführer (`LEAD`) und eine Anführer-Kraft (`POW`).
- **Stufen:** 1 Gewöhnlich, 2 Selten, 3 Episch, 4 Legendär. Karten-IDs mit Stufe: `w_wolf@3`.
- **Bernstein** ist die Währung (Pakete, Karten kaufen). Doppelte bzw. schlechtere Ziehungen werden zu Bernstein.
- **Story:** ein durchgehender Handlungsstrang „Die Reise zur Quelle“, 18 Kapitel in `CH`,
  Schwierigkeit steigt gleichmäßig. Biome werden über `LOCKCH` freigeschaltet. Finale gegen den Feuer-Boss.
- **Wilder Honig:** Ausgleichskarte für den Spieler, der als Zweiter beginnt (für beide Seiten gleich).
- **Auto-Decks:** Stile `AUTOSTY` (Ausgewogen, Angriff, Verteidigung, Schwarm) + Biom-Filter, Logik in `autoFill`.
- **Weitere Modi:** Freies Spiel, Arena, Herausforderungen, Tutorial, Online-Duell (PeerJS, `NET`).
- **Effekte:** Ausspiel-Effekte je Stufe (`entrance`, `legendIntro`), Ereignis-Szenen (`eventScene`),
  Kampfanimationen (`lunge`, `impactAt`, `shatter`), Sieg-/Niederlagen-Bildschirm.
- **Musik:** `battleTrack()` wählt Biom-Musik, Boss-Musik (Kapitel mit Belohnung) bzw. Finale.

### Code-Überblick (`revier-dev/src/index.html`, eine Datei)
- Daten: `C` (Karten), `KW` (Schlüsselwörter), `LEAD`, `POW`, `DECKS`, `CH`, `ART`, `RULES`, `SAVE`.
- Bildschirme: `#s-title` (Hauptmenü, `renderTitle`), `#s-story`, `#s-deck`, `#s-game`, `#s-modes`, `#s-arena`, `#s-net`, `#s-opts` …
- Test-Schnittstelle: `window.REVIER` (u. a. `startBattle`, `expand`, `setSpeed`, `autoFill`, `rollPack`, `_t`-Hooks).
- CSS-Klassennamen prüfen, bevor neue vergeben werden – viele kurze Namen (`.tile`, `.hero`, `.bar`, `.go`) sind schon belegt.

## Tests
Einmalig: `cd revier-dev && npm install` (jsdom). Playwright für die Python-Skripte: `pip install playwright && playwright install chromium`.

| Befehl (in `revier-dev/tests/`) | Zweck |
|---|---|
| `node cardtest.js` | Spielt **alle Karten in allen Stufen** aus – `nbad` muss 0 sein |
| `node rr.js wald:wueste,ozean:arktis 20 /tmp/rr.json` | Deck gegen Deck simulieren (Balance der Startdecks, Ziel ≈ 50 %) |
| `node campaign.js 2 18 10 /tmp/c.json` | Story-Kampagne simulieren – Siegquote soll von ~100 % auf ~45 % fallen |
| `node stylesim.js …`, `node styletest.js` | Auto-Deck-Stile prüfen |
| `python3 mptest.py` | Online-Duell-Synchronisation (`mism` muss 0 sein) |
| `python3 menushot.py`, `python3 fxtest2.py` | Screenshots von Menü bzw. Effekten nach `/tmp` |

Für Playwright-Tests vorher bauen und `revier/` lokal ausliefern:
`cd revier && python3 -m http.server 8765`

Nach jeder sichtbaren Änderung: Screenshots auf **iPhone (390×844), iPhone SE (375×667), Querformat (844×390) und iPad (1024×768)** prüfen.
