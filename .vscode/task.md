# Laderegler in VS Code bauen und debuggen

Mit `tasks.json` und `launch.json` kannst du den Laderegler in VS Code bauen, starten und debuggen.

> **Hinweis:** Die Build-Flags wurden mit dem Code geprüft; er kompiliert ohne Warnungen. Die Konfiguration selbst wurde nicht unter Windows getestet.

## Einrichten

1. Lege einen Projektordner an und kopiere `charger.h`, `charger.c` und `main.c` hinein.
2. Erstelle darin den Unterordner `.vscode` und lege `tasks.json` sowie `launch.json` dort ab. Der Punkt am Anfang gehört zum Ordnernamen. Da `.vscode` ein versteckter Ordner sein kann, wird er im Explorer möglicherweise nicht angezeigt.
3. Öffne den Projektordner in VS Code über **Datei → Ordner öffnen**.
4. Installiere die Microsoft-Erweiterung **C/C++** über **Strg+Umschalt+X**. Sie stellt unter anderem den Debugger-Typ `cppdbg` und die Codevervollständigung bereit.

## Verwenden

| Aktion | Tastenkürzel oder Befehl |
|---|---|
| Bauen | **Strg+Umschalt+B** |
| Bauen und starten | **Strg+Umschalt+P** → `Tasks: Run Task` → `run` |
| Debuggen | **F5** |

### Debuggen

Setze zum Beispiel in `charger.c` einen Haltepunkt in der Nähe von `switch (c->state) {`. Klicke dazu links neben die entsprechende Zeilennummer und drücke **F5**. VS Code baut das Programm zuerst (`preLaunchTask`) und hält dann am Haltepunkt an.

- **F10** geht die Anweisungen der Reihe nach durch.
- **F11** steigt in eine Funktion hinein.
- Im linken Debug-Bereich kannst du die Werte von `c`, `in` und `cfg` ansehen.

So lässt sich beobachten, wie der Zustand von `PRECHARGE` über `CC` nach `CV` wechselt.

## Anpassungen und Fehlerbehebung

- **Ausgabedatei:** Die Konfiguration verwendet unter Windows `sim.exe`. Unter Linux oder WSL musst du in beiden Dateien stattdessen `sim` eintragen.
- **Weitere Quelldateien:** Wenn du später beispielsweise `ring.c` hinzufügst, trage die Datei im `args`-Block der Build-Task ein.
- **Rote Wellenlinien trotz erfolgreichem Build:** IntelliSense findet möglicherweise den Compiler nicht. Öffne über **Strg+Umschalt+P** den Befehl **C/C++: Edit Configurations (UI)** und setze den Compiler-Pfad auf `C:/msys64/ucrt64/bin/gcc.exe`.
- **Debugger startet nicht:** Ergänze in `launch.json` neben `"MIMode": "gdb"` den Eintrag `"miDebuggerPath": "C:/msys64/ucrt64/bin/gdb.exe"`.

## Warum kein Makefile?

Ein Makefile wurde bewusst weggelassen. Unter Windows heißt das Programm `mingw32-make`; Befehle wie `rm` benötigen zusätzlich eine Unix-Shell. Für den Einstieg kann das mehr Aufwand als Nutzen bedeuten. Wenn das Projekt wächst, sind CMake und Ninja eine mögliche Alternative.

## Möglicher nächster Schritt

Der Ringpuffer könnte als eigenes Modul (`ring.h` und `ring.c`) ergänzt, in `main.c` eingebunden und mit einem kleinen Test geprüft werden.