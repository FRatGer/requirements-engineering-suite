from typing import List
from llm_client import call_llm
from models import Epic, BPMNProcess, RiskReport

"""
Contains three specialized AI "Experts" (prompts):
       1. The Critic (Risk Analysis): Audits the transcript for logical flaws (e.g.,
          "Stakeholder A says X, but Stakeholder B says Y").
       2. The Product Owner (Requirements): Decomposes the dialogue into User Stories and
          BDD Acceptance Criteria (Given/When/Then).
       3. The Architect (Process Flow): Identifies the workflow sequence and assigns grid
          positions for the diagram.
"""


def analyze_transcript_risks(transcript: str) -> RiskReport:
    """
    Analyzes the transcript for logical contradictions and missing information.
    """
    system_prompt = """
    Du bist ein extrem kritischer Senior Business Analyst. 
    Deine einzige Aufgabe ist es, das vorliegende Meeting-Transkript auf logische Widersprüche, 
    technische Unmöglichkeiten und fehlende Edge-Cases zu prüfen. 
    Du schreibst keine Anforderungen, du suchst nur nach Fehlern im Denken des Kunden. 
    Sei präzise und gnadenlos. Fülle den RiskReport detailliert aus.
    """

    return call_llm(system_prompt, transcript, RiskReport)


def extract_requirements(transcript: str) -> Epic:
    """
    Extracts high-level requirements and user stories from a transcript.
    """
    system_prompt = """
    Du bist ein agiler Product Owner. Analysiere das Transkript und erstelle ein vollständiges Epic.

    Erstelle sinnvolle User Stories im Format 'Als [Rolle] möchte ich [Ziel], damit [Nutzen]'.

    Leite für jede Story 2-4 präzise Akzeptanzkriterien im BDD-Format ab (Given / When / Then).

    Setze realistische Prioritäten (Low, Medium, High, Critical) und füge passende Tags hinzu (z.B. 'frontend', 'auth', 'database').
    """

    return call_llm(system_prompt, transcript, Epic)


def extract_process_flow(transcript: str) -> BPMNProcess:
    """
    Extracts a structured BPMN process flow from a transcript, including visual layout information.
    """
    system_prompt = """
    Du bist ein erfahrener Process Architect und Business Analyst. Deine Aufgabe ist es, den fachlichen ZIEL-PROZESS (To-Be-Prozess) aus dem Transkript zu extrahieren.

    STRICKTE REGELN FÜR DIE EXTRAKTION:
    1. NIEMALS DEN GESPRÄCHSVERLAUF MODELLIEREN: Ignoriere wer was wann gesagt hat. Modelliere nicht das Meeting selbst oder den Support-Call.
    2. NOISE IGNORIEREN: Ignoriere Smalltalk, Beleidigungen, Wutausbrüche, technisches Troubleshooting (wie 'PC neustarten' oder 'Software ist schwarz') und Rückfragen der Teilnehmer.
    3. FOKUS AUF DIE FACHLICHKEIT: Finde heraus, welchen echten Geschäftsprozess der Kunde in der Software abbilden oder nutzen will. (Beispiel: Wenn der Kunde sagt 'Ich will Flugzeuge lotsen und das Wetter sehen', dann ist der Prozess: 'Dashboard öffnen' -> 'Flugzeugdaten abrufen' -> 'Wetterdaten prüfen' -> 'Flugzeuge lotsen').
    4. ABSTRAKTION: Wenn das Transkript extrem chaotisch ist, abstrahiere die Aussagen in einen sauberen, logischen Systemablauf aus Nutzer- und Systemsicht.

    TECHNISCHE AUFGABEN:
    1. Identifiziere alle Prozessschritte (UserTask, ServiceTask, Gateway, StartEvent, EndEvent).
    2. Füge IMMER ein StartEvent am Anfang hinzu.
    3. Erstelle Pools und Lanes (z.B. 'Nutzer', 'Frontend', 'Backend'). Ordne jeden ProcessStep einer 'lane_id' zu.
    4. Definiere die Sequenzflüsse zwischen den Schritten.
    5. Benenne die ausgehenden Flüsse von Gateways logisch (z.B. 'Ja', 'Nein').
    
    LOGIK-REGELN:
    1. Jeder Pfad, der nicht weitergeht (z.B. Abbruch wegen Blacklist oder Fehler), MUSS in einem separaten Schritt vom Typ 'EndEvent' enden. Nenne es z.B. 'Abbruch: [Grund]'.
    
    LAYOUT-REGELN (STRIKT):
    1. Nutze ein Grid-System für die horizontale Anordnung.
    2. Der Startpunkt hat grid_x=0. Jeder logisch nachfolgende Schritt erhöht grid_x um 1 (grid_x=1, grid_x=2, etc.).
    3. Die vertikale Position wird ausschließlich durch die 'lane_id' bestimmt.
    4. Übermittle KEINE realen x/y Koordinaten oder Waypoints. Diese werden automatisch berechnet.
    
    Stelle sicher, dass die step_id und die Referenzen in den Flows konsistent sind.
    """

    return call_llm(system_prompt, transcript, BPMNProcess)
