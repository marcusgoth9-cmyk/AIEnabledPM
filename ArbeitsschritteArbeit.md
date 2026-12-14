Die Aufgabenstellung verlangt einen **Geschäftsprozess mit KI-Komponente**. Der Akku-Lader allein ist dafür kein Thema, er wird zum Testobjekt im Demonstrator. Der Prozess, den du analysierst, ist der **Testprozess in der Embedded-Entwicklung**: von der Anforderung (User Story) zum geprüften, abgesicherten Test. Die KI ist ein LLM, das aus den Stories Testfälle ableitet. Die Mutanten messen, wie gut diese Tests sind.

Das passt zu allen Auswahlkriterien der Aufgabe: wiederholbarer, produktionsnaher Prozess, erkennbare Schwachstellen und ein Einsatz von KI, der sich sachlich begründen lässt.

## Themendefinition (Entwurf)

**Titel:** KI-gestützte Testfallableitung im Embedded-Entwicklungsprozess: Prozessanalyse, Soll-Konzept und Demonstrator am Beispiel eines Akku-Ladezustandsautomaten

**Gewählter Prozess:** Ableitung, Implementierung und Qualitätsbewertung von Testfällen aus Anforderungen (User Stories mit Akzeptanzkriterien) bei der Entwicklung von Embedded-Software.

**Begründung der Auswahl:**
- Der Prozess ist in jedem Entwicklungsprojekt wiederholbar und produktionsnah.
- Die Testableitung ist manuell und aufwendig. Grenzwerte, Zustandsübergänge und Zeitverhalten werden leicht übersehen.
- Die Qualität der Tests ist oft nicht messbar. Ein grüner Testlauf sagt nichts darüber, ob Fehler gefunden würden.

**Schwachstellen im Ist-Prozess (Hypothesen, die du in 3.1 bis 3.3 belegst):**
- Hoher manueller Aufwand bei der Testfallerstellung
- Medienbruch zwischen Anforderungsdokument und Testcode
- Lücken an Grenzwerten, weil sie von der Sorgfalt der Person abhängen
- Keine objektive Messgröße für Testqualität

**KI-gestütztes Soll-Konzept:**
- Ein LLM erhält die Stories samt Akzeptanzkriterien (nicht den Code) und erzeugt pytest-Testfälle, inklusive Grenzwertvarianten.
- Ein Mensch prüft und gibt die Tests frei (Kontrollpunkt).
- Die Mutationsanalyse dient als automatisches Qualitätstor: Überlebende Mutanten gehen als Rückmeldung an das LLM oder den Menschen, der Tests ergänzt.

**Demonstrator:**
- Testobjekt: `BatteryCharger` in C (Shared Library), 8 Stories, 3 bis 5 Mutanten
- Test-Framework: pytest mit ctypes-Wrapper
- KI-Komponente: LLM erzeugt Tests aus den Stories
- Auswertung: Vergleich manuell erstellter und KI-erstellter Tests nach Mutation Score, Story-Abdeckung und Zeitaufwand

**Zielgrößen (Aufgabe 3.3):** Durchlaufzeit (Zeit bis zur vollständigen Testsuite), Qualität (Mutation Score), Transparenz (Traceability Story → Test → Mutante), Automatisierungsgrad.

**Kritische Reflexion (Aufgabe 5), schon jetzt absehbar:**
- Das LLM kann Tests halluzinieren oder Akzeptanzkriterien falsch deuten.
- Bekommt es den Code zu sehen, bestätigt es Fehler im Code statt sie zu finden (Bestätigungsfehler). Deshalb sieht es nur die Stories.
- Mutation Score ist nur so aussagekräftig wie die gewählten Mutanten, und 5 sind eine kleine Stichprobe.
- Datenschutz: Bei proprietärem Code wäre eine Cloud-API problematisch, hier gibt es nur Beispielcode.
- Der Mensch bleibt als Freigabe nötig.

## Was sich an der Planung ändert

Die bisherige Roadmap bleibt, wird aber ergänzt:

1. **Ist-Prozess** als BPMN modellieren (Anforderung → manuelle Testableitung → Implementierung → Review → Testlauf), mit markierten Medienbrüchen und Fehlerquellen.
2. **Soll-Prozess** als BPMN mit KI-Schritt, Review-Freigabe und Mutations-Qualitätstor.
3. **Demonstrator** wie geplant, plus ein zusätzlicher Schritt: Das LLM erzeugt Tests aus den Stories. Du dokumentierst den Prompt, den Input und den Output.
4. **Experiment:** Du schreibst eine manuelle Testsuite (oder einen Teil davon) und lässt die KI-Suite gegen dieselben Mutanten laufen. Der Vergleich liefert dir konkrete Zahlen für die Auswertung.
5. **Nachweis der KI-Nutzung:** Die Aufgabe verlangt, KI-Einsatz transparent zu dokumentieren. Das gilt auch für deine Arbeit selbst, also auch für unsere Gespräche.

Die Stories und Mutanten bleiben unverändert. Die Mutanten werden aufgewertet, weil sie nun die Messlatte für die KI-Tests sind.

## Wortbudget (ca. 3.000 Wörter)

Grobe Orientierung: Einleitung mit Prozessbegründung 250, Ausgangsprozess 350, Ist-Modell 200, Schwachstellen 350, KI-Konzept 500, Soll-Modell 250, Demonstrator 400, Reflexion 500, Fazit 200. Stories, Code, Tabellen, Prompts und BPMN-Abbildungen gehören in den Anhang.

## Zwei Entscheidungen für dich

- **Welches LLM?** Das kann Claude oder ein anderes Modell sein, per Chat oder API. Für den Demonstrator reicht der Chat, wenn du Prompt und Antwort sauber dokumentierst. Eine kleine API-Anbindung wäre aufwendiger, aber automatisierbar.
- **Vergleich mit manuellen Tests:** Das würde ich beibehalten. Ohne Vergleichswert lässt sich der Nutzen der KI nicht belegen.

Passt dir diese Rahmung des Prozesses? Dann überarbeite ich im nächsten Schritt Roadmap und Story-Entwurf, inklusive eines Vorschlags für den Prompt an das LLM.