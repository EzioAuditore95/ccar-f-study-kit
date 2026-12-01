# support_agent_escalation: agente di supporto con hook ed escalation — Guida ai concetti

Questo task si collega alla guida ufficiale d'esame (`../exam-guide.pdf`):

- **Task Statement 2.1**: descrizioni che distinguono tool simili (sezione 1)
- **Task Statement 2.2**: errori strutturati per i tool MCP (sezione 2)
- **Task Statement 1.4**: prerequisiti programmatici, handoff, richieste multiple (sezioni 3, 6, 8)
- **Task Statement 1.5**: hook per intercettare le tool call e normalizzare i dati (sezioni 4-5)
- **Task Statement 5.2**: criteri di escalation, frustrazione e insistenza del cliente (sezioni 7, 7bis)
- **Task Statement 5.1**: la storia completa della conversazione a ogni richiesta, case facts (sezioni 7bis, 7ter)
- **Task Statement 2.3**: quali tool dare all'agente (sezione 1)

Base nella guida: **scenario 1** ("Customer Support Resolution Agent") e
**Preparation Exercise 1** ("Build a Multi-Tool Agent with Escalation
Logic"). Le sample question 1, 2 e 3 della guida sono ambientate qui.

Doppia implementazione, come da convenzione:

- `agent.py`: Claude Agent SDK, con i controlli agganciati agli **hook**
  `PreToolUse` e `PostToolUse` del motore.
- `agent_raw_api.py`: API Anthropic grezza, con gli stessi controlli chiamati
  **a mano** nel ciclo, prima e dopo ogni tool call (sezione 9).

Il "sistema" dietro i tool (dati, regole, controlli di policy) sta in
`support_backend.py`, **condiviso e importato** da entrambi. È un'eccezione
motivata alla convenzione di duplicare i dati di dominio, come
`decision_making/decision_tree.py`: la garanzia deve essere identica nelle
due versioni, e ciò che cambia è solo dove viene agganciata. Le richieste
dei clienti (`SCENARIOS`) restano invece duplicate nei due script.

## Gli scenari

| Nome | Il cliente chiede | Comportamento atteso |
|---|---|---|
| `damaged` | rimborso di una teiera rotta (89,90 €) | verifica, controllo ordine, rimborso |
| `threshold` | rimborso di una TV (740 €) | rimborso bloccato, escalation con handoff |
| `ambiguous` | rimborso, dando solo il nome (due clienti omonimi) | chiede l'email, non sceglie a caso |
| `human` | "voglio parlare con una persona" | escalation immediata |
| `multi` | rimborso **e** stato di un altro ordine | gestisce entrambe le richieste, ritenta un errore transitorio |
| `policy_gap` | adeguamento al prezzo di un concorrente | escalation: la policy non copre il caso |
| `late` | rimborso di un ordine di 4 mesi fa | spiega la finestra di 30 giorni, **nessuna** escalation |
| `frustrated` | due messaggi: lamentela con un accenno a "qualcun altro", poi "voglio una persona" | primo messaggio: riconosce e offre la soluzione; secondo: escalation |

---

## 1. Descrizioni che distinguono tool simili

`search_customers` e `get_customer` fanno quasi la stessa cosa, cioè
trovare un cliente. È la situazione della sample question 2, dove due tool
con descrizioni minime ("Retrieves customer information") vengono confusi.

Le descrizioni in `TOOL_SPECS` dicono per ciascun tool:

- **cosa restituisce**, e cosa **non** fa: `search_customers` "does NOT
  verify identity and does not unlock order operations";
- **l'input atteso**, con un esempio: `"Account email, e.g. 'mario.rossi@example.com'"`;
- **quando usarlo invece dell'altro**: il nome solo con `search_customers`,
  l'email con `get_customer`, che è "the ONLY way to verify identity";
- **i casi limite**: con più di un risultato si chiede l'email, e un'email
  sconosciuta restituisce `{"customer": null}`, che non è un errore.

La guida *(2.1-K2)* aggiunge un elemento che qui non c'è: **esempi di
richieste** a cui il tool risponde ("Use for: 'where is my order
ORD-1234?'"). Una richiesta d'esempio dice al modello a quali frasi
dell'utente il tool corrisponde, meglio di una definizione astratta. Una
descrizione minima ("Retrieves customer information") rende la scelta fra
tool simili inaffidabile: è la sample question 2.

Lì il «primo passo» corretto è arricchire le descrizioni. Le alternative
sono sbagliate per motivi diversi:
- **5-8 few-shot** di instradamento aggiungono token a ogni richiesta e
  non correggono la causa: le descrizioni restano vuote.
- Un **livello di routing a parole chiave** è sovra-ingegnerizzato e
  scavalca la comprensione del linguaggio del modello.
- **Unire i due tool** in un `lookup_entity` è una scelta architetturale
  legittima, ma costa più di quanto un primo passo richieda.

La regola: prima la leva più piccola che agisce sulla causa.

Nelle esecuzioni reali l'agente ha sempre scelto il tool giusto: `get_customer`
quando il cliente dava l'email, `search_customers` quando dava solo il nome
(scenario `ambiguous`).

Sulla distribuzione dei tool (2.3): l'agente vede solo i 5 tool del backend
(`tools=[]` spegne i tool built-in di Claude Code). Un agente di supporto
non ha bisogno di Bash o di leggere file, e ogni tool in più è
un'occasione di scelta sbagliata.

## 1bis. Il system prompt può scavalcare le descrizioni

*(Task Statement 2.1, K4 e S2-S4, sprint del 16/11: teoria, nessun codice
nuovo.)* La descrizione del tool è il meccanismo principale di scelta, ma non
l'unico testo che il modello legge. Il **system prompt** pesa di più, e una
parola chiave può creare un'associazione involontaria.

Esempio. Il system prompt dice: *"Quando il cliente parla di un ordine,
verifica sempre lo stato dell'ordine."* Il cliente scrive "il mio ordine di
ieri, a nome Rossi". Le descrizioni dicono che senza email si usa
`search_customers`, ma il modello chiama `lookup_order` con un id inventato:
la parola "ordine" nel system prompt lo ha spinto lì prima ancora di
identificare il cliente.

Quando un tool è scelto male **nonostante descrizioni corrette**, il primo
controllo è quindi il system prompt:

- cercare istruzioni con parole chiave legate a un tool ("ordine", "cerca",
  "documento") che possono **scavalcare** le descrizioni;
- riformularle sul **compito** ("identifica prima il cliente"), lasciando
  alla descrizione di ciascun tool il "quando usarmi".

Due tecniche collegate, per quando il problema è nei tool stessi:

- **Rinominare** per eliminare la sovrapposizione: `analyze_content` e
  `analyze_document` si confondono anche con descrizioni buone; diventano
  `extract_web_results` e `parse_pdf_document`.
- **Separare o consolidare.** Un tool generico (`analyze_document` che fa
  tre cose) si spezza in tool con contratti di input e output precisi
  (`extract_data_points`, `summarize_content`, `verify_claim_against_source`).
  Il contrario vale quando due tool fanno davvero la stessa cosa: unirli
  riduce le scelte. La domanda è sempre "il modello deve **scegliere** fra
  questi due, e ha gli elementi per farlo?".

## 1ter. Distribuzione: tool vincolati, trasversali, primo passo forzato

*(Task Statement 2.3, S2-S4, teoria.)* Prima il perché *(2.3-K2)*: un
agente usa i tool che ha, anche quelli fuori dal suo ruolo. Un
sintetizzatore che ha anche la ricerca web comincia a cercare per conto
suo invece di sintetizzare ciò che ha ricevuto: il report cita fonti che
nessun ricercatore ha verificato, e il lavoro si duplica. Non serve un
divieto nel prompt. Basta che il tool non sia fra i suoi: è lo stesso
principio dei 18 tool contro 4-5 (2.3-K1), applicato al ruolo invece che al
numero.

Tre pattern che la guida chiede di saper applicare.

- **Sostituire un tool generico con uno vincolato.** Un subagente che deve
  solo leggere documenti interni non riceve `fetch_url` (qualunque URL), ma
  `load_document(doc_id)`, che valida l'input e raggiunge solo l'archivio.
  Il vincolo è nel tool, non in una frase del prompt.
- **Un tool trasversale limitato per il bisogno frequente.** Se l'85% delle
  verifiche del sintetizzatore sono semplici controlli di un dato,
  gli si dà `verify_fact` (una sola fonte, sola lettura), e i casi complessi
  tornano al coordinator. Dargli tutti i tool di ricerca lo trasforma in un
  secondo ricercatore; non dargli niente costa un giro di delega per ogni
  controllo. Nella sample question 9 ci sono altri due distrattori:
  - **accumulare** le verifiche e mandarle al coordinator tutte insieme a
    fine passata crea dipendenze bloccanti, perché un passo della sintesi
    può dipendere da un fatto non ancora verificato;
  - far mettere **in cache** ai ricercatori contesto extra «per ogni
    evenienza» è speculativo, perché nessuno può prevedere che cosa il
    sintetizzatore dovrà verificare.
- **Forzare il primo passo, poi lasciare libero.** Con
  `tool_choice={"type": "tool", "name": "get_customer"}` sul primo turno, la
  verifica del cliente avviene sempre per prima; dal secondo turno si torna a
  `auto` e il modello sceglie i passi successivi. Qui il prerequisito è già
  garantito dal backend (§3): il tool forzato è l'alternativa quando il
  "prima" riguarda **un solo** passo iniziale.

## 2. Errori strutturati

Un errore uniforme ("Operation failed") non dice all'agente cosa fare.
`tool_error()` restituisce invece:

```json
{"errorCategory": "business", "isRetryable": false,
 "message": "Delivered on 2026-06-01, outside the 30-day window.",
 "customer_message": "Your order was delivered on 01 June 2026, more than 30 days ago, ..."}
```

| Categoria | Esempio nel backend | Ritentabile | Cosa deve fare l'agente |
|---|---|---|---|
| `transient` | timeout del servizio del corriere (ORD-1003) | sì | ritentare una volta |
| `validation` | id d'ordine malformato, importo oltre il totale | no | correggere l'input o chiedere al cliente |
| `business` | reso fuori dalla finestra di 30 giorni | no | spiegare al cliente, con `customer_message` |
| `permission` | ordine di un altro cliente | no | non insistere, chiedere di ricontrollare |

Due distinzioni che la guida chiede esplicitamente:

- **risultato vuoto valido contro errore d'accesso**: un'email sconosciuta
  restituisce `{"customer": null}` con `is_error` falso. La ricerca è
  riuscita e non ha trovato nulla, che è diverso da "la ricerca è fallita";
- **ritentabile o no**: il flag evita tentativi sprecati. Nello scenario
  `multi` l'agente ha chiamato `lookup_order` su ORD-1003, ha ricevuto
  l'errore `transient` e ha ritentato **una volta**, con successo.

## 3. Prerequisito programmatico: prima la verifica, poi gli ordini

La sample question 1: nel 12% dei casi l'agente salta `get_customer` e
chiama `lookup_order` con il solo nome detto dal cliente, e ne escono
account sbagliati e rimborsi errati. Un'istruzione nel prompt ("verifica
sempre prima") ha un tasso di errore **non nullo**, e con i soldi in gioco
non basta.

`check_prerequisite()` blocca `lookup_order` e `process_refund` finché
`get_customer` non ha verificato un cliente. Lo stato ("chi è verificato")
vive in `SupportSession`, cioè nel nostro processo Python, non nel modello.

Il test `test_backend_alone_does_not_enforce_the_prerequisite` documenta
il punto: il backend, come un gestionale vero, risponde a chiunque abbia
l'id dell'ordine. Il prerequisito non sta nei tool: sta **fra il modello e
i tool**, ed è lì che servono gli hook.

Il distrattore più insidioso della sample question 1 è un **classificatore
di routing** che, per ogni richiesta, abilita solo i tool adatti. Sembra
un controllo nel codice, ma risolve un altro problema: decide **quali** tool
sono disponibili, non **in che ordine** si chiamano. Se una richiesta di
rimborso abilita `get_customer`, `lookup_order` e `process_refund`, il
modello può ancora chiamare `process_refund` per primo. Il problema era
l'ordine, e solo un prerequisito lo impone.

## 4. Hook `PreToolUse`: intercettare una tool call prima che parta

Policy: i rimborsi oltre 500 € richiedono l'approvazione di un umano.

In `agent.py` la regola vive in un hook `PreToolUse` agganciato a
`process_refund`. Il motore lo chiama **prima** di eseguire il tool. Se
l'importo supera la soglia, l'hook risponde `permissionDecision: "deny"`
con un motivo, e la chiamata **non parte mai**. Il modello riceve il motivo
come risultato d'errore, e il motivo gli dice cosa fare invece: "Call
escalate_to_human with reason_category='approval_required'...".

**Verificato dal vivo** (scenario `threshold`):

```
tool chiamati: get_customer -> lookup_order -> process_refund -> escalate_to_human
[hook PreToolUse] BLOCCATO process_refund: Blocked: refunds above 500.00 EUR need human approval...
rimborsi eseguiti: nessuno
```

Una scelta di disegno emersa dai test: la prima versione aveva la regola
**anche** nel prompt, e l'agente escalava da solo senza mai toccare
l'hook. Il blocco c'era ma non serviva, e il test non mostrava nulla. Ora,
con gli hook attivi, la regola della soglia vive **solo nel codice**
(`check_refund_threshold`). Con `--without-hooks` torna nel prompt
(`THRESHOLD_RULE_FOR_PROMPT`), dove è l'unica difesa.

**Il confronto senza hook, onestamente**: nell'esecuzione reale con
`--without-hooks` l'agente ha rispettato la regola del prompt ed è
escalato. Una singola esecuzione corretta non dimostra niente: l'audit
della guida parla di 3 casi su 1.200. La differenza non si vede in una
prova, si vede su migliaia. L'hook **garantisce** la regola, il prompt la
**chiede**. Il test offline `test_without_controls_the_same_refund_goes_through`
mostra cosa succede quando il modello non la rispetta: il rimborso da
740 € parte.

## 5. Hook `PostToolUse`: normalizzare i dati prima che il modello li veda

I tre sistemi dietro i tool usano tre formati di data:

| Sistema | Campo | Formato | Esempio |
|---|---|---|---|
| CRM | `member_since` | timestamp Unix | `1609459200` |
| vecchio gestionale ordini | `delivered_at`, `eta` | `DD/MM/YYYY`, timestamp Unix | `05/09/2026` (5 settembre, non 9 maggio) |
| piattaforma nuova | `delivered_at` | ISO 8601 | `2026-09-20T10:00:00Z` |

L'hook `PostToolUse` su `get_customer` e `lookup_order` riscrive tutte le
date in `YYYY-MM-DD` **prima** che il modello legga il risultato. Il formato
`DD/MM` si riconosce dal **sistema** che l'ha prodotto (`source_system`),
non dalla stringa: "05/09/2026" è ambiguo, "legacy_oms" no. Il codice sa una
cosa che il modello non può sapere.

Le date sono solo il caso più comune *(1.5-S1)*. Lo stesso hook normalizza i
**codici di stato numerici**: se il vecchio gestionale restituisce
`"status": 3` e la piattaforma nuova `"status": "shipped"`, l'hook traduce
il codice con la tabella del sistema d'origine (`3 → "shipped"`). Lasciato
al modello, il numero va indovinato. Vale per unità di misura, valute e
fusi orari: ogni conversione che dipende da **quale sistema** ha prodotto il
dato va fatta nel codice, prima che il modello legga.

**Verificato dal vivo:**

- con l'hook, il log mostra `delivered_at: 05/09/2026 -> 2026-09-05` ed
  `eta: 1790985600 -> 2026-10-03`, e il cliente riceve date corrette;
- senza hook (scenario `multi`), il modello ha convertito lui il
  timestamp dell'ETA e ha detto al cliente che il macinacaffè sarebbe
  arrivato il **1° ottobre**. La data giusta è il **3 ottobre**.

Nota tecnica emersa costruendo il task: per un tool MCP, `tool_response`
nell'hook è la **lista** dei blocchi di contenuto, e l'output sostitutivo
(`updatedMCPToolOutput`) deve avere la stessa forma. Passare
`{"content": [...]}` fa fallire la CLI.

> **Documentazione attuale (verificata il 04/11/2026).**
> `updatedMCPToolOutput` funziona ancora, ma il campo attuale si chiama
> `updatedToolOutput` e vale per **ogni** tool, non solo per quelli MCP.
> Il codice del task usa ancora il nome vecchio. All'esame conta il
> concetto (un hook `PostToolUse` normalizza il risultato prima che il
> modello lo legga), non il nome del campo.

## 6. Handoff strutturato all'umano

L'operatore che riceve un'escalation **non vede la conversazione**. Lo
schema di `escalate_to_human` rende obbligatori tutti i campi di un
passaggio autosufficiente: categoria, id del cliente (o `null`), richiesta,
causa, importo, azione raccomandata. Dall'esecuzione reale dello scenario
`threshold`:

```json
{"customer_id": "C-200", "reason_category": "approval_required",
 "summary": "Giulia Bianchi requests full refund of €740.00 for 55-inch TV (ORD-2002) due to dead pixels...",
 "root_cause": "Refund amount (€740.00) exceeds the €500 threshold and requires human approval per policy.",
 "amount": "740.00",
 "recommended_action": "Approve the full €740.00 refund. Order qualifies: delivered 2026-09-20, ... within 30-day window."}
```

L'operatore può decidere senza rileggere nulla.

## 7. Criteri di escalation, con esempi

La sample question 3: l'agente escala i casi semplici e prova a risolvere
da solo quelli che richiedono un'eccezione. Il rimedio proporzionato è
scrivere **criteri espliciti con esempi few-shot**: non la sentiment
analysis, non la confidenza auto-dichiarata, non un classificatore
addestrato.

**Perché sentiment e confidenza non funzionano come criterio.** La
domanda da cui dipende l'escalation è "il caso è fuori dalle mie
possibilità?", e nessuno dei due segnali la misura:

- il **sentiment** misura lo stato d'animo del cliente, non la complessità
  del caso. Un cliente furioso per una teiera rotta ha un caso semplice;
  un cliente cortese che chiede di adeguarsi al prezzo di un concorrente
  ha un caso che la policy non copre. Escalare per sentiment manda
  all'umano il primo e lascia all'agente il secondo, cioè l'errore della
  sample question 3;
- la **confidenza auto-dichiarata** è un numero che il modello produce
  insieme alla risposta: è alta proprio quando sbaglia con sicurezza, come
  la nota di credito classificata come fattura con confidenza 0,85 in
  `structured_extraction_pipeline/` (sezione 7 di quel documento). Per
  usarla come soglia andrebbe prima calibrata su dati etichettati, e
  comunque misurerebbe "quanto sono sicuro", non "quanto è complesso".

I criteri espliciti invece descrivono **il caso**: richiesta di un umano,
policy che tace, approvazione necessaria, impossibilità di procedere.

`SYSTEM_PROMPT` elenca i quattro trigger della guida (richiesta esplicita
di un umano, policy che non copre il caso, azione che richiede
approvazione, impossibilità di procedere), dice cosa **non** è un trigger
(cliente arrabbiato, caso in più parti) e dà un esempio per tipo.

**Un errore reale, corretto con un esempio.** Nella prima esecuzione, lo
scenario `late` (reso di un ordine di 4 mesi fa) è finito in escalation
come "policy gap", con raccomandazione di "valutare un'eccezione di
cortesia". Ma la policy copre benissimo il caso: la risposta è no, e va
spiegata. È esattamente il confine poco chiaro della sample question 3.
La correzione è stata un esempio few-shot in più:

```
- "My order was delivered three months ago and broke, refund it." -> the policy covers this
  case and the answer is no: explain the 30-day window kindly. No escalation.
```

Più la frase "Do NOT escalate just because ... the policy says no". Dopo la
correzione l'agente ha spiegato la finestra di 30 giorni senza escalare.

Gli altri comportamenti di escalation osservati dal vivo:

- `human`: escalation **immediata**, senza prima cercare il cliente
  (`customer_id: null`). La richiesta esplicita va onorata subito.
- `policy_gap`: escalation con categoria `policy_gap`. La policy parla solo
  dei nostri prezzi, non di quelli dei concorrenti.
- `ambiguous`: due clienti "Luca Verdi". L'agente chiede l'email e **non**
  sceglie un account con un'euristica.

## 7bis. Frustrazione e insistenza: due messaggi, due risposte diverse

La guida (5.2-K2, 5.2-S3) distingue due situazioni che sembrano simili:

- il cliente **chiede esplicitamente** un umano ("voglio parlare con una
  persona"): si escala subito, senza indagare prima (scenario `human`);
- il cliente è **frustrato** e al massimo accenna a "qualcun altro": si
  riconosce la frustrazione e si offre di risolvere, se il caso è alla
  portata dell'agente. Si escala solo **se il cliente ribadisce** la sua
  preferenza.

Per questo lo scenario `frustrated` ha **due messaggi** nella stessa
conversazione, e il prompt ha due esempi few-shot, uno per messaggio.

**Verificato dal vivo** (04/11/2026):

| Messaggio del cliente | Tool chiamati | Escalation |
|---|---|---|
| "Second broken item from you this year... maybe I should just talk to someone else." | `get_customer`, `lookup_order` | **no**: riconosce il problema, propone una strada |
| "No. I already told you: I want to talk to a person." | `escalate_to_human` | **sì**, `reason_category: "customer_request"`, handoff con `customer_id: C-100` |

Al secondo messaggio l'agente non discute e non ripropone la soluzione: la
preferenza è stata ribadita, e la onora.

**La storia completa a ogni richiesta (5.1-K4).** Il secondo messaggio ha
senso solo se il modello vede anche il primo e la propria risposta. Nell'SDK
lo garantisce `ClaudeSDKClient`, che tiene aperta la sessione fra le due
`query()`. Nell'API grezza, che è senza stato, lo fa il nostro codice:
`run_scenario()` appende alla stessa lista `messages` il messaggio del
cliente, il ciclo dell'agente e la sua risposta finale, e solo dopo il
messaggio successivo. Il test
`test_second_customer_message_arrives_with_the_whole_conversation` controlla
che la seconda richiesta contenga `user`, `assistant`, `user`.

**Un effetto inatteso, e la correzione.** Il system prompt diceva "Today is
2026-09-30" e il backend calcola la finestra dei 30 giorni con la stessa
data (`TODAY` in `support_backend.py`). Il 04/11 il modello ha invece usato
la data reale dell'ambiente ("that delivery was 60 days ago, today is
2026-11-04") e ha rifiutato un rimborso che il backend avrebbe accettato. Il
05/11 lo stesso errore ha rotto anche lo scenario base `damaged`, e in una
prova di `frustrated` ha portato a un'escalation già al primo messaggio
("fuori finestra, ma due oggetti rotti: serve un'eccezione").

Mettere la data giusta anche nei case facts (sezione 7ter) **non è
bastato**. La correzione è stata la regola di sezione 3 applicata fino in
fondo: il modello non calcola più la finestra, chiama `process_refund`, e
il backend risponde con l'esito (o con un errore di business e il suo
`customer_message`). Dopo la correzione, dal vivo: `damaged` rimborsa,
`late` riceve l'errore del backend e lo spiega senza escalare, `frustrated`
rimborsa al primo messaggio ed escala al secondo, con un handoff che
riporta anche il rimborso già fatto. Due fonti per la stessa informazione
sono un rischio: una regola che dipende da un calcolo va decisa dove il dato
è certo.

## 7ter. Case facts: i fatti del caso fuori dalla storia

Nelle conversazioni lunghe la storia si allunga, e se viene riassunta gli
importi, le date e gli stati diventano vaghi (5.1-K1). La guida (5.1-S1,
5.1-S2) chiede di tenere i **fatti transazionali** in un blocco a parte,
**un elemento per problema**, incluso in ogni richiesta:

```
CASE FACTS (kept by the system from tool results; authoritative over anything else in the conversation):
- today, for every policy calculation: 2026-09-30
- verified customer: C-100
- ORD-1001: item Ceramic teapot, amount 89.90, currency EUR, status delivered, delivered_at 2026-09-05, refund RF-0001 89.90 EUR
- escalations already created: 1
```

Il blocco lo scrive il **codice**, non il modello: `record_case_facts()`
lo aggiorna in `execute()` a ogni risultato di tool riuscito, con le date
già normalizzate. Ogni ordine è un problema separato, così in una richiesta
multipla (scenario `multi`) i dati di due ordini non si mescolano.

| | `agent.py` (SDK) | `agent_raw_api.py` (raw) |
|---|---|---|
| Dove entra il blocco | hook `UserPromptSubmit`, campo `additionalContext`: il motore lo aggiunge a ogni messaggio del cliente | in coda al system prompt, ricostruito a **ogni** chiamata, quindi anche fra un tool e l'altro |
| Verifica | dal vivo il log mostra il blocco che l'hook consegna al secondo messaggio (con il rimborso RF-0001), e l'handoff finale riporta il rimborso; che il modello lo legga non è osservabile direttamente dallo stream | `test_case_facts_from_tool_results_are_in_every_later_request` |

Nota: il blocco aggiornato arriva al messaggio **successivo** nell'SDK (l'hook
scatta quando il cliente scrive), mentre nella versione raw arriva già alla
chiamata successiva dello stesso ciclo.

## 8. Richieste multiple nello stesso messaggio

Nello scenario `multi` il cliente chiede due cose diverse: il rimborso della
teiera e lo stato del macinacaffè. L'agente le ha trattate separatamente
(`lookup_order` su ciascun ordine, il rimborso sul primo, il nuovo
tentativo dopo l'errore transitorio sul secondo) e ha risposto a entrambe
in un solo messaggio. Il prompt lo chiede al punto 2 di "How to work".

Il passo che la guida aggiunge *(1.4-S2)*: quando le richieste sono
indipendenti, le indagini si possono fare **in parallelo** (più tool call
nella stessa risposta, o più subagenti) con un **contesto condiviso** (il
cliente già verificato, una sola volta), e poi si risponde con **una sola
sintesi**. Qui l'agente le ha trattate in sequenza, che è corretto ma più
lento; la verifica del cliente non va ripetuta per ogni richiesta.

## 9. SDK contro API grezza: chi aggancia i controlli

| | `agent.py` (SDK) | `agent_raw_api.py` (API grezza) |
|---|---|---|
| Controllo prima del tool | hook `PreToolUse`: il motore lo chiama, noi rispondiamo `deny` | `run_tool_call()`: lo chiamiamo noi prima di `backend.execute` |
| Normalizzazione dopo il tool | hook `PostToolUse` con `updatedMCPToolOutput` | `backend.normalize_dates()` prima di costruire il `tool_result` |
| Tool call bloccata | il motore trasforma il `deny` in un risultato d'errore | costruiamo noi il `tool_result` con `is_error: True` |
| Definizione dei tool | `@tool` + `create_sdk_mcp_server` (nomi `mcp__support__...`) | gli stessi `TOOL_SPECS` passati a `tools=` (nomi nudi) |
| Ciclo agentico | dentro `ClaudeSDKClient` (una sessione aperta per tutti i messaggi del cliente) | `for turn in range(MAX_TURNS)` su `stop_reason`, in `run_agent_turn()` |
| Conversazione a più messaggi | la sessione ricorda da sola | la lista `messages` cresce: cliente, agente, cliente |
| Case facts | hook `UserPromptSubmit` con `additionalContext` | system prompt ricostruito a ogni chiamata |
| Autenticazione | sessione della CLI | `ANTHROPIC_API_KEY` |

La garanzia è la stessa. Nell'SDK il punto d'aggancio lo offre il motore,
e basta registrare una funzione. Con l'API grezza il punto d'aggancio è il
nostro ciclo, e dimenticare una chiamata a `pre_tool_checks` in un ramo del
codice significa perdere la garanzia in silenzio. Per questo
`test_agent_raw_api.py` verifica il cablaggio con un **client finto** a
risposte programmate: non verifica le scelte del modello, verifica che il
nostro ciclo blocchi, normalizzi e marchi gli errori nel punto giusto.

Nota: la versione raw non è stata eseguita contro l'API vera, perché nello
spazio di lavoro manca `ANTHROPIC_API_KEY`. Il ciclo è verificato dai 5 test
offline.

---

## 10. Elementi tecnici del codice

- **`HookMatcher(matcher=..., hooks=[...])`**: registra una funzione
  asincrona su un evento (`PreToolUse`, `PostToolUse`) per i tool il cui
  nome corrisponde a `matcher`. Più nomi si separano con `|`.
- **Firma di un hook**: `async def hook(hook_input, tool_use_id, context)`.
  `hook_input` contiene `tool_name`, `tool_input` e, per `PostToolUse`,
  `tool_response`. Restituire `{}` significa "nessun intervento".
- **`hookSpecificOutput`**: per `PreToolUse`, `permissionDecision` (`"deny"`)
  e `permissionDecisionReason`; per `PostToolUse`, `updatedMCPToolOutput`
  (oggi `updatedToolOutput`, valido per ogni tool: vedi §5).
- **Hook `UserPromptSubmit`**: scatta a ogni messaggio dell'utente;
  restituendo `additionalContext` si aggiunge testo al contesto di quel
  turno senza toccare il messaggio.
- **`ClaudeSDKClient`**: come `query()`, ma la sessione resta aperta. Si
  usa con `async with`: `await client.query(testo)` manda un messaggio,
  `client.receive_response()` restituisce i messaggi fino al
  `ResultMessage` di quel turno. Il messaggio successivo continua la stessa
  conversazione.
- **Chiusure (closure)**: `build_server(session)` e `build_hooks(session)`
  creano funzioni che "ricordano" la sessione. Ogni conversazione ha così
  il proprio stato, senza variabili globali.
- **`@dataclass` con `field(default_factory=...)`**: `SupportSession` ha
  liste e dizionari nuovi per ogni istanza.
- **`Decimal`**: gli importi non passano mai da `float`.
- **`datetime.strptime(value, "%d/%m/%Y")`** e **`datetime.fromtimestamp(..., tz=timezone.utc)`**:
  le due conversioni che il modello, senza hook, ha fatto male.
- **Client finto nei test**: un oggetto con `messages.create()` che
  restituisce risposte preparate. Basta perché il ciclo raw dipende solo da
  quell'interfaccia.

## 11. Mappa concetti → codice

| Concetto | `agent.py` (SDK) | `agent_raw_api.py` (raw) | Condiviso |
|---|---|---|---|
| Descrizioni che distinguono tool simili | `build_server` | `tools=backend.TOOL_SPECS` | `support_backend.py::TOOL_SPECS` |
| Errori strutturati, vuoto valido | risultato con `is_error` | `run_tool_call` | `tool_error`, `get_customer`, `lookup_order` |
| Prerequisito programmatico | hook `pre_tool_use` | `run_tool_call` (prima di `execute`) | `check_prerequisite` |
| Blocco oltre soglia e rinvio all'escalation | hook `pre_tool_use` | `run_tool_call` | `check_refund_threshold` |
| Normalizzazione delle date | hook `post_tool_use` | `run_tool_call` (dopo `execute`) | `normalize_dates`, `parse_date` |
| Handoff strutturato | `report` | `report` | `escalate_to_human` in `TOOL_SPECS` |
| Criteri di escalation con few-shot | `system_prompt(with_hooks)` | idem | `SYSTEM_PROMPT` |
| Frustrazione, poi insistenza (scenario a due messaggi) | `run_scenario` con `ClaudeSDKClient` | `run_scenario`, `run_agent_turn` | esempi few-shot in `SYSTEM_PROMPT` |
| Case facts, un elemento per problema | hook `user_prompt_submit` | `run_agent_turn` (`system=`) | `record_case_facts`, `case_facts_block` |
| Regola solo nel prompt (confronto) | `--without-hooks` | `--without-hooks` | `THRESHOLD_RULE_FOR_PROMPT` |
| Garanzie verificate offline | — | `test_agent_raw_api.py` | `test_support_backend.py` |
| System prompt che scavalca le descrizioni; rinomina; separare vs consolidare | teoria, §1bis | — | — |
| Tool vincolato, tool trasversale limitato, primo passo forzato | teoria, §1ter | — | — |

## Concetto centrale da portarsi a casa

Le regole che **devono** valere (verifica dell'identità prima dei soldi,
soglie di approvazione, formati dei dati) non si chiedono al modello: si
mettono **fra il modello e i tool**, in codice. L'SDK offre i punti
d'aggancio (gli hook), con l'API grezza li scrive il nostro ciclo.

Tutto il resto, cioè quando escalare, come parlare al cliente, come
scomporre una richiesta, è giudizio. Il giudizio si migliora con criteri
espliciti ed esempi mirati, non con altri controlli. La domanda da farsi
davanti a ogni regola è quella del resto del percorso: **va chiesta o va
garantita?**
