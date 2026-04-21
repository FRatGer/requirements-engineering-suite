import os
import json
import time
from dotenv import load_dotenv, find_dotenv
from extractor import extract_requirements, extract_process_flow, analyze_transcript_risks
from bpmn_builder import generate_bpmn_xml
from jira_exporter import export_epic_to_jira_csv

# Load environment variables (API Keys)
load_dotenv(find_dotenv())

SAMPLE_TRANSCRIPT = """
Meeting Notes: Neues B2B-Bestellportal

    PM: Okay Leute, wir müssen den Checkout-Prozess für unsere B2B-Kunden definieren. Der Prozess startet, wenn ein Mitarbeiter des Kunden Artikel in den Warenkorb legt und auf 'Bestellung anfragen' klickt.

    Kunde: Genau. Ganz wichtig: Mitarbeiter dürfen Bestellungen bis 500 Euro komplett eigenständig durchführen. Da muss niemand drüberschauen, das geht direkt ans Backend zur Bestellabwicklung und das System verschickt die Rechnung.

    PM: Verstanden. Und was ist, wenn der Warenkorb über 500 Euro liegt?

    Kunde: Dann greift unser Freigabeprozess. Die Bestellung geht in den Status 'Wartet auf Freigabe' und der Abteilungsleiter bekommt eine E-Mail. Der Leiter loggt sich ein und prüft die Bestellung. Wenn er sie freigibt, geht sie ans Backend zur Abwicklung.

    PM: Und wenn er ablehnt?

    Kunde: Hmm, gute Frage. Darüber haben wir noch gar nicht nachgedacht. Lassen wir das erstmal weg, das passiert eh nie.

    Tech-Lead: Moment, aus Compliance-Gründen hat unsere Rechtsabteilung gestern eine neue Regel erlassen: JEDE Bestellung, egal wie klein, MUSS zwingend von einem Manager freigegeben werden. Wir dürfen keine automatischen Durchwinke-Prozesse mehr haben.

    Kunde: Okay, das ist nervig, aber dann machen wir das so. Ach, noch was zur Bezahlung: Da wir reines B2B machen, bieten wir im gesamten Portal ausschließlich 'Kauf auf Rechnung' an. Keine Ausnahmen.

    PM: Alles klar.

    Kunde: Oh, bevor ich es vergesse: Auf der finalen Bestätigungsseite müssen wir zwingend das Formular für die Kreditkartendaten prominent platzieren, falls jemand doch mit Karte zahlen will. Das ist für die Conversion extrem wichtig.
"""

def main():
    try:
        # 0. Pre-Flight Check (Risk Analysis)
        print("🔍 Starte Pre-Flight Check (Sherlock Sherlock)...")
        risk_report = analyze_transcript_risks(SAMPLE_TRANSCRIPT)

        print("\n" + "!" * 40)
        print("⚠️  RISIKO-ANALYSE GEFUNDEN ⚠️")
        print("!" * 40)

        if risk_report.identified_conflicts:
            print("\n❌ LOGISCHE WIDERSPRÜCHE:")
            for conflict in risk_report.identified_conflicts:
                print(f"  - {conflict}")

        if risk_report.missing_information:
            print("\n❓ FEHLENDE INFORMATIONEN / EDGE-CASES:")
            for info in risk_report.missing_information:
                print(f"  - {info}")
        print("!" * 40 + "\n")

        print("Warte 5 Sekunden (Rate Limiting)...")
        time.sleep(5)

        # 1. BPMN Pipeline
        print("Starte BPMN Prozess-Extraktion...")
        bpmn_process = extract_process_flow(SAMPLE_TRANSCRIPT)
        bpmn_xml = generate_bpmn_xml(bpmn_process)
        with open("data/onboarding_lanes.bpmn", "w", encoding="utf-8") as f:
            f.write(bpmn_xml)

        print("Warte 5 Sekunden (Rate Limiting)...")
        time.sleep(5)

        # 2. User Story Pipeline
        print("Starte User Story Extraktion...")
        epic_result = extract_requirements(SAMPLE_TRANSCRIPT)

        # Speichere als JSON
        with open("data/user_stories.json", "w", encoding="utf-8") as f:
            f.write(epic_result.model_dump_json(indent=4))

        # 3. Jira CSV Export
        export_epic_to_jira_csv(epic_result, project_key="SWAG", project_name="Swag", project_type="software")

        # Erfolgsmeldung
        print("\nErfolgreich generiert: BPMN, JSON und jira_import.csv")

    except Exception as e:
        print(f"Ein Fehler ist aufgetreten: {e}")


if __name__ == "__main__":
    main()

