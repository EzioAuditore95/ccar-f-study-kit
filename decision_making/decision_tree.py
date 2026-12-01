"""L'albero decisionale di questo task: nessuna dipendenza da
claude_agent_sdk o anthropic, nessuna chiamata di rete. Pura logica Python.

Guida ai concetti: vedi CONCETTI.md nella stessa cartella, sezioni 4 e 5.

Sia code_driven_example.py (Claude Agent SDK) sia
code_driven_example_raw_api.py (API Anthropic raw) chiamano Claude solo per
CLASSIFICARE un messaggio di supporto clienti (categoria, urgenza,
sentiment). Nessuno dei due script lascia che sia Claude a decidere
l'azione: quella decisione è qui, in questo modulo, sotto forma di albero
if/elif pre-configurato e hardcoded — lo stesso, identico codice,
indipendentemente da quale dei due script ha prodotto la classificazione
(vedi CONCETTO 5).
"""

VALID_CATEGORIES = {"billing", "technical", "account", "general"}
VALID_URGENCIES = {"low", "medium", "high"}
VALID_SENTIMENTS = {"positive", "neutral", "negative"}


# CONCETTO 4 (CONCETTI.md): l'albero di decisione vero e proprio.
# Claude ha già fatto il suo lavoro (classificare) prima che questa funzione
# venga chiamata. Da qui in poi non c'è più alcuna chiamata al modello: è
# codice deterministico, pre-configurato, che branch-a su valori noti in
# anticipo (category/urgency/sentiment) — non su "ragionamento" del modello.
def route(classification: dict) -> dict:
    category = classification["category"]
    urgency = classification["urgency"]
    sentiment = classification["sentiment"]

    # Difesa esplicita: anche se lo schema JSON lato Claude garantisce questi
    # valori, questo modulo non si fida ciecamente di un input arrivato da
    # "fuori" (principio generale, non specifico di Claude).
    if category not in VALID_CATEGORIES:
        raise ValueError(f"Categoria sconosciuta: {category!r}")
    if urgency not in VALID_URGENCIES:
        raise ValueError(f"Urgenza sconosciuta: {urgency!r}")
    if sentiment not in VALID_SENTIMENTS:
        raise ValueError(f"Sentiment sconosciuto: {sentiment!r}")

    if category == "billing":
        if urgency == "high" and sentiment == "negative":
            return {
                "action": "escalate_to_billing_lead",
                "reason": "Problema di fatturazione urgente e cliente insoddisfatto: richiede attenzione umana immediata.",
            }
        return {
            "action": "standard_billing_queue",
            "reason": "Problema di fatturazione senza segnali di urgenza critica: gestibile dalla coda standard.",
        }

    if category == "technical":
        if urgency == "high":
            return {
                "action": "escalate_to_engineering",
                "reason": "Problema tecnico ad alta urgenza: serve competenza specialistica, non solo supporto di primo livello.",
            }
        return {
            "action": "standard_support_queue",
            "reason": "Problema tecnico senza urgenza elevata: gestibile dal supporto standard.",
        }

    if category == "account":
        if urgency == "low":
            return {
                "action": "self_service_kb_link",
                "reason": "Richiesta account a bassa urgenza: risolvibile con un link alla knowledge base, senza intervento umano.",
            }
        if sentiment == "negative":
            return {
                "action": "flag_for_retention_team",
                "reason": "Problema account con cliente insoddisfatto: segnalato al team di retention per evitare l'abbandono.",
            }
        return {
            "action": "standard_support_queue",
            "reason": "Richiesta account senza segnali particolari: gestibile dal supporto standard.",
        }

    # category == "general"
    if sentiment == "positive":
        return {
            "action": "auto_thank_you_reply",
            "reason": "Messaggio generico con sentiment positivo: basta una risposta automatica di ringraziamento.",
        }
    return {
        "action": "standard_queue",
        "reason": "Messaggio generico senza segnali particolari: gestibile dalla coda standard.",
    }


if __name__ == "__main__":
    # Nessuna chiamata a Claude qui sotto: l'albero è testabile in totale
    # isolamento dal modello, con classificazioni scritte a mano.
    sample_classifications = [
        {"category": "billing", "urgency": "high", "sentiment": "negative"},
        {"category": "technical", "urgency": "high", "sentiment": "neutral"},
        {"category": "account", "urgency": "low", "sentiment": "neutral"},
        {"category": "general", "urgency": "low", "sentiment": "positive"},
    ]
    for classification in sample_classifications:
        decision = route(classification)
        print(f"{classification} -> {decision['action']} ({decision['reason']})")
