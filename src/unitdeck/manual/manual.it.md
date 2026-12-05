# Manuale di UnitDeck

UnitDeck gestisce i servizi di **systemd**: i programmi che il sistema avvia in background, come un server web, un database, un backup che gira di notte. Fa quello che altrimenti faresti con `systemctl`, `journalctl` e un editor aperto con `sudo`, in una sola finestra o in una sola schermata di terminale.

Le interfacce sono due, con le stesse funzioni: l'**applicazione desktop** (`unitdeck`) e l'**interfaccia da terminale** (`unitdeck-tui`). Questo manuale descrive prima l'applicazione desktop; la sezione *Interfaccia da terminale* elenca i tasti che fanno le stesse cose.

UnitDeck non gira mai come amministratore. Gira con il tuo utente e chiede una password solo quando un'azione la richiede. Se lo avvii con `sudo`, si rifiuta di partire.

## L'elenco dei servizi

![La finestra principale: la scheda dei servizi di sistema](gui-main.png)

La finestra ha due schede:

- **Servizi di sistema**: i servizi di tutta la macchina, avviati all'accensione. Per modificarli serve la password di amministratore.
- **Servizi utente**: i servizi del tuo account, avviati quando accedi. Non serve nessuna password.

Ogni riga è un servizio. Le colonne sono:

| Colonna | Significato |
|---|---|
| **Nome** | Il nome della unit, che finisce in `.service` |
| **Descrizione** | La descrizione scritta nel file unit |
| **Caricamento** | `loaded` quando systemd ha letto il file unit; **non caricata** quando il file esiste ma non è in uso |
| **Stato** | `active (running)` in verde, `failed` in rosso, `inactive (dead)` quando è fermo |
| **Avvio automatico** | `enabled` parte all'accensione, `disabled` no, `static` viene avviato solo da altre unit, `masked` non può essere avviato in nessun modo |
| **Azioni** | I pulsanti descritti nella sezione successiva |

L'elenco si aggiorna da solo quando un servizio cambia stato: non c'è niente da ricaricare a mano.

Sopra l'elenco:

- **Cerca per nome o descrizione…** filtra le righe mentre scrivi.
- Il filtro accanto mostra **Tutti** i servizi, gli **Attivi**, gli **Inattivi**, i **Falliti**, oppure solo quelli **Creati da me**.
- **Nuovo servizio** crea un servizio, vedi *Creare un servizio*.
- **Ricarica configurazione** fa rileggere a systemd i file unit modificati su disco (`daemon-reload`). UnitDeck lo fa da solo dopo le proprie modifiche; usalo dopo aver modificato un file con un altro programma.
- **Aggiorna** rilegge l'elenco.

## Azioni su un servizio

Ogni riga termina con cinque pulsanti: **Avvia**, **Ferma**, **Riavvia**, **Modifica** e **Altre azioni**. Un pulsante è grigio quando l'azione non ha senso nello stato attuale, per esempio Avvia su un servizio già in esecuzione.

**Altre azioni**, oppure un clic destro sulla riga, apre il menu completo:

- **Ricarica** chiede al servizio di rileggere la propria configurazione senza fermarsi, quando il servizio lo prevede.
- **Abilita all'avvio** e **Disabilita all'avvio** decidono se il servizio parte insieme al sistema.
- **Maschera** vieta ogni avvio, compresi quelli richiesti da altri servizi; **Smaschera** toglie il divieto.
- **Azzera lo stato fallito** cancella il segno *failed* dopo che hai risolto il problema.
- **Mostra log** apre i messaggi del servizio. Un doppio clic sulla riga fa lo stesso.
- **Ripristina originale** rimuove le tue modifiche a un servizio installato da un pacchetto.
- **Elimina** rimuove un servizio creato da te. Non si può annullare, e UnitDeck chiede conferma.

Sulla riga selezionata funziona anche la tastiera: `Ctrl+S` avvia, `Ctrl+T` ferma, `Ctrl+R` riavvia, `Ctrl+L` apre i log, `Ctrl+E` modifica.

Mentre un'azione è in corso la riga è occupata e i suoi pulsanti sono disattivati. L'esito compare nella barra di stato in basso. Quando un'azione non riesce, il messaggio spiega il motivo in parole semplici, per esempio *il servizio ha fallito, controlla i log*.

## Quando viene chiesta la password

Sui **servizi utente** mai.

Sui **servizi di sistema** compare la consueta finestra del sistema, che chiede la password di amministratore. È la stessa finestra usata dagli altri programmi: UnitDeck non vede quello che scrivi.

- Avviare, fermare, abilitare e le azioni simili vengono autorizzate una alla volta.
- Salvare, ripristinare o eliminare un file unit di sistema è compito di un piccolo programma di supporto; dopo la prima password l'autorizzazione resta valida per qualche minuto, così una serie di modifiche non la richiede ogni volta.

Se annulli la finestra non succede nulla e la barra di stato riporta *autorizzazione negata*.

## Modificare un servizio

Seleziona un servizio e premi **Modifica**. Che cosa viene scritto dipende da chi ha creato il servizio.

![Un servizio creato da te, modificato direttamente, con una direttiva scritta male segnalata](gui-editor.png)

**Un servizio creato da te** si modifica direttamente: la finestra mostra il suo file e lo salva al suo posto.

**Un servizio installato da un pacchetto** non viene toccato. UnitDeck scrive un *drop-in*: un piccolo file di nome `override.conf` accanto all'originale, che contiene solo le direttive che cambi. Il pacchetto può aggiornarsi e le tue modifiche restano. È quello che fa `systemctl edit`.

![Un drop-in per un servizio di un pacchetto: solo le direttive cambiate](gui-dropin.png)

In un drop-in, una direttiva che accetta più valori, come `ExecStart=`, si aggiunge a quelle originali. Per sostituirle, scrivi prima la direttiva vuota e poi il nuovo valore:

```ini
[Service]
ExecStart=
ExecStart=/usr/bin/mio-programma --nuova-opzione
```

La casella **Modifica una copia completa della unit invece di un drop-in** copia invece tutto il file. È sconsigliata: da quel momento gli aggiornamenti del pacchetto non raggiungono più quel servizio.

La finestra ha tre schede sullo stesso file:

- **Costruttore** mostra le sezioni `[Unit]`, `[Service]` e `[Install]` come gruppi di campi, con l'anteprima del file a destra. Scegli una direttiva dall'elenco in fondo a un gruppo e premi **Aggiungi**; **Informazioni** spiega a cosa serve, con un esempio. Ogni riga ha una maniglia per trascinarla in un'altra posizione, un pulsante che descrive la direttiva e uno che la rimuove.
- **Testo** è il file come testo, per scrivere a mano o incollare.
- **Configurazione effettiva** mostra quello che systemd usa alla fine: il file originale più tutti i drop-in.

Le modifiche nel Costruttore compaiono subito nel testo; quelle nel testo arrivano al Costruttore quando ci torni. I commenti e le direttive che UnitDeck non conosce restano come sono.

Mentre scrivi, un segnale di avviso marca i valori che sembrano sbagliati: una durata che non è una durata, un percorso relativo dove serve quello assoluto, un utente che non esiste, il nome di una direttiva con un errore di battitura, con un suggerimento come *Forse intendevi Restart?*. Un avviso non impedisce mai di salvare.

**Verifica** controlla il file con `systemd-analyze verify` e mostra l'esito sotto l'editor. **Salva** verifica prima, e chiede conferma se ci sono errori. Dopo il salvataggio, se il servizio è in esecuzione, UnitDeck propone di riavviarlo perché la nuova configurazione abbia effetto.

Per tornare indietro usa **Ripristina originale** da **Altre azioni**: rimuove tutti i drop-in e le copie locali di quel servizio.

## Creare un servizio

Premi **Nuovo servizio** nella scheda a cui il servizio appartiene: *Servizi di sistema* per qualcosa che deve girare per tutta la macchina, *Servizi utente* per qualcosa di tuo.

![La procedura guidata del nuovo servizio: l'editor precompilato da un template](gui-new-service.png)

1. **Nome e template.** Dai un nome, senza `.service`, e scegli un template: un servizio vuoto, un'attività che gira una volta sola, un servizio sempre in esecuzione riavviato se fallisce, una condivisione di rete montata all'accesso.
2. **Campi guidati**, solo per i template che richiedono dati specifici, come il server e il nome della condivisione.
3. **Servizio.** Lo stesso editor di *Modificare un servizio*, già compilato. Va impostato almeno `ExecStart=`, il comando da eseguire. **Verifica** controlla il risultato.
4. **Opzioni finali.** **Abilita all'avvio** e **Avvia subito**, e il percorso in cui verrà scritto il file.

I servizi utente vengono scritti in `~/.config/systemd/user`, quelli di sistema in `/etc/systemd/system`.

In un servizio di sistema, un programma senza `User=` e `Group=` gira come amministratore. Impostali ogni volta che il programma non ha bisogno di quei privilegi.

## Leggere i log

**Mostra log**, oppure un doppio clic sulla riga, apre il journal di quel servizio.

![Il journal di un servizio fallito, con gli errori in rosso](gui-logs.png)

- **Priorità** mostra solo i messaggi di quella gravità o più gravi. Gli errori sono rossi, gli avvisi gialli.
- **Righe** stabilisce quante delle ultime righe caricare.
- **Segui (live)** tiene aggiornata la finestra mentre il servizio scrive nuovi messaggi.
- **Ricarica** rilegge il journal.

Quando un servizio fallisce, questo è il primo posto dove guardare: le ultime righe di solito dicono perché.

## Servizi utente e linger

I servizi utente di norma girano solo finché hai una sessione aperta, e si fermano quando esci.

La casella **Linger** nella scheda *Servizi utente* cambia questo comportamento: con il linger attivo i tuoi servizi partono all'accensione e restano in esecuzione senza una sessione aperta. È quello che fa `loginctl enable-linger`, ed è l'impostazione da usare per un servizio che deve girare sempre su una macchina a cui nessuno accede.

## Impostazioni e aggiornamenti

Il menu **Impostazioni** contiene:

- **Lingua**: quella del sistema, inglese o italiano. Il cambio è immediato.
- **Controlla aggiornamenti all'avvio**: quando è attivo, UnitDeck chiede a GitHub se esiste una versione più recente qualche secondo dopo l'avvio. Non viene inviato nient'altro.

Il menu **Informazioni** contiene questo manuale (anche con `F1`), **Controlla aggiornamenti…** per cercare una nuova versione in qualsiasi momento, e la versione e la licenza del programma.

Quando esiste una nuova versione, una finestra mostra che cosa è cambiato. **Scarica e installa** scarica i pacchetti, ne controlla l'integrità e li installa; il sistema chiede la password di amministratore. **Riavvia UnitDeck** apre poi la nuova versione.

## Interfaccia da terminale

`unitdeck-tui` offre le stesse funzioni in un terminale, anche su una macchina senza desktop o via SSH. Le due schede e le colonne sono le stesse; le azioni sono singoli tasti, i più comuni elencati nell'ultima riga in basso.

| Tasto | Azione |
|---|---|
| `Tab`, frecce | Spostarsi tra le schede e lungo l'elenco |
| `/` | Cercare per nome o descrizione |
| `f` | Cambiare il filtro: tutti, attivi, inattivi, falliti, creati da me |
| `s`, `x`, `r` | Avviare, fermare, riavviare |
| `e` | Abilitare o disabilitare all'avvio |
| `m` | Mascherare o smascherare |
| `z` | Azzerare lo stato fallito |
| `l` | Log; all'interno, `f` li segue in tempo reale |
| `Ctrl+E` | Modificare il servizio |
| `n` | Nuovo servizio |
| `v` | Ripristinare l'originale |
| `Canc` | Eliminare un servizio creato da te |
| `g` | Linger attivo o spento, nella scheda utente |
| `d` | Ricaricare la configurazione (`daemon-reload`) |
| `F5` | Aggiornare l'elenco |
| `F1` | Questo manuale |
| `q` | Uscire |

Nell'editor:

| Tasto | Azione |
|---|---|
| `F2`, `F3`, `F4` | Costruttore, Testo, Configurazione effettiva |
| `F1` | Spiegare la direttiva selezionata |
| `F8` | Rimuovere la direttiva selezionata |
| `Ctrl+Su`, `Ctrl+Giù` | Spostare la direttiva in alto o in basso |
| `Ctrl+T` | Passare da drop-in a copia completa, per un servizio di un pacchetto |
| `Ctrl+V` | Verificare |
| `Ctrl+S` | Verificare e salvare |
| `Esc` | Annullare |

In una sessione grafica la password viene chiesta dalla consueta finestra del sistema. Su una console di testo o via SSH non c'è nessuna finestra: lo schermo viene liberato per un momento e la password viene chiesta nel terminale, come fa `systemctl`, poi l'interfaccia ritorna.

L'interfaccia da terminale segue la lingua del sistema.

## Se qualcosa non va

**Un servizio non parte.** Apri i suoi log: il motivo è nelle ultime righe. Dopo averlo risolto, **Azzera lo stato fallito** cancella il segno rosso.

**"richieste di avvio troppo ravvicinate".** Il servizio è fallito più volte di seguito e systemd ha smesso di riprovare. Aspetta dieci secondi, oppure usa **Azzera lo stato fallito**, poi avvialo di nuovo.

**Dopo la password non succede nulla.** Guarda la barra di stato: *autorizzazione negata* significa che la finestra è stata annullata o che la password era sbagliata.

**"l'helper privilegiato non è installato".** Manca il pacchetto `unitdeck-common`. Installalo insieme a `unitdeck` o a `unitdeck-tui`.

**Una modifica non viene applicata.** Un servizio in esecuzione mantiene la vecchia configurazione finché non viene riavviato. Riavvialo, oppure usa **Ricarica** se il servizio lo prevede.

**Un servizio che ho modificato si comporta male.** **Ripristina originale** riporta un servizio di un pacchetto alla versione del pacchetto. Per un servizio creato da te, apri **Modifica** e correggilo: **Verifica** indica le righe che systemd non accetta.

Domande e problemi: `https://github.com/n1c0p/UnitDeck/issues`
