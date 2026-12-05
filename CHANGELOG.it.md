# Changelog

[English](CHANGELOG.md) | **Italiano**

In questo file sono documentate tutte le modifiche rilevanti del progetto.

Il formato segue [Keep a Changelog](https://keepachangelog.com/it-IT/1.1.0/) e il progetto adotta il [Versionamento Semantico](https://semver.org/lang/it/spec/v2.0.0.html).

## [Unreleased]

## [0.6.0] - 2026-12-05

### Aggiunto

- Manuale utente dentro l'applicazione, nella lingua selezionata (#73): *Informazioni → Manuale* (`F1`) nell'applicazione desktop, con screenshot ed elenco delle sezioni; `F1` in `unitdeck-tui`, solo testo con il suo indice. Lo stesso manuale è una pagina del sito del progetto, in inglese e in italiano, collegata dalla home. Un file Markdown per lingua è la sorgente di tutti e tre; gli screenshot del desktop sono generati una volta per lingua.

## [0.5.1] - 2026-12-05

### Corretto

- I pacchetti compilati oggi non partivano su Fedora 41 (`undefined symbol: XML_SetHashSalt16Bytes`): il runtime Python nel bundle segue la `libexpat` della macchina di build e richiede simboli che le distribuzioni più vecchie non hanno. `libexpat` ora fa parte del bundle, come `libbz2`.
- Applicazione desktop in italiano: i pulsanti standard di Qt restavano in inglese (Back, Next e Cancel nella procedura guidata del nuovo servizio, il pulsante dei dettagli nei messaggi di errore). Ora viene caricata la traduzione di Qt per la lingua selezionata.

## [0.5.0] - 2026-11-10

### Aggiunto

- Editor del servizio nell'interfaccia da terminale, lo stesso dell'app desktop: gruppi richiudibili `[Unit]`, `[Service]` e `[Install]`, campi tipizzati, `F1` per la descrizione di una direttiva, `Ctrl+↑`/`Ctrl+↓` per riordinare e `F8` per rimuovere una riga, avvisi nella riga, schede *Costruttore*, *Testo* e configurazione effettiva (`F2`, `F3`, `F4`); il modulo del nuovo servizio lo apre precompilato dal template ([#58](https://github.com/n1c0p/UnitDeck/issues/58)).

### Modificato

- README e pagina del progetto: nuovi screenshot dell'app desktop (finestra principale, editor del servizio, drop-in, nuovo servizio, journal) al posto di quello della 0.1.0, e i primi dell'interfaccia da terminale (elenco dei servizi, editor del servizio, informazioni su una direttiva, journal, nuovo servizio), tutti generati da `docs/screenshots.py`.

### Corretto

- Desktop: chiudere la procedura del nuovo servizio o l'editor mentre `systemd-analyze verify` era ancora in corso faceva terminare l'applicazione (`wrapped C/C++ object of type QProcess has been deleted`) e lasciava la copia temporanea. Ora la verifica gira nel runtime dell'applicazione e il suo risultato viene scartato se il dialogo non c'è più; la copia temporanea viene sempre rimossa ([#63](https://github.com/n1c0p/UnitDeck/issues/63)).

## [0.4.1] - 2026-10-28

### Corretto

- L'interfaccia da terminale impacchettata non partiva (`No module named 'textual.widgets._tab_pane'`): Textual risolve i widget in modo lazy e PyInstaller li lasciava fuori dal bundle. Ora sono inclusi e il test di installazione esegue `unitdeck-tui --check`, che importa l'applicazione.

## [0.4.0] - 2026-10-28

### Aggiunto

- Editor dei servizi nell'applicazione desktop, condiviso da *Modifica* e *Nuovo servizio* (#39). Due schede sullo stesso file: **Builder**, con `[Unit]`, `[Service]` e `[Install]` come gruppi in cui le direttive si scelgono da un catalogo di 95 voci (descrizione, esempio e pagina man per ciascuna), si impostano con un campo adatto al tipo, si riordinano trascinando e si rimuovono sul posto; e **Testo**, il file grezzo. Le modifiche in una scheda arrivano all'altra. I valori sospetti sono segnalati in linea (durata non valida, percorso relativo, valore fuori dall'insieme ammesso, utente o gruppo inesistente, direttiva sconosciuta o scritta male con un suggerimento) senza bloccare il salvataggio: `systemd-analyze verify` resta il controllo finale. Commenti, righe vuote, direttive sconosciute e continuazioni di riga sopravvivono al giro completo. La procedura guidata apre l'editor precompilato dal template; le modalità drop-in e copia completa di *Modifica* sono invariate. L'interfaccia da terminale mantiene il suo editor di testo.
- Pagina del progetto su https://n1c0p.github.io/UnitDeck/, pubblicata da `site/` a ogni modifica su main.

### Modificato

- README: perché helper e policy polkit stanno in un pacchetto `unitdeck-common` separato.

## [0.3.1] - 2026-10-27

### Corretto

- L'aggiornamento dalla 0.2.0 falliva: helper e policy polkit sono passati a `unitdeck-common` e dpkg rifiutava di sovrascrivere file ancora di `unitdeck` 0.2.0. `unitdeck-common` ora dichiara `Replaces` (deb) e `Conflicts` (rpm) sul vecchio pacchetto. La finestra di aggiornamento della 0.2.0 installa solo `unitdeck-common`: dopo installa `unitdeck` 0.3.1 a mano una volta (vedi README), poi l'aggiornamento dall'app gestisce entrambi i pacchetti.

## [0.3.0] - 2026-10-27

L'aggiornamento dalla 0.2.0 fallisce con questa release: usa la 0.3.1.

### Modificato

- Backend separato da Qt: nucleo in Python puro con un'astrazione `Runtime`, runtime Qt per l'applicazione desktop e runtime asyncio/dbus-fast per la futura interfaccia da terminale (#38). Nessun cambiamento visibile.

### Aggiunto

- Tre pacchetti per release: `unitdeck-common` (helper e policy polkit), `unitdeck` (desktop) e `unitdeck-tui` (terminale, senza Qt), installabili separatamente; l'aggiornamento dall'app installa `unitdeck-common` insieme a `unitdeck`. Gli extra Python `gui` e `tui` sostituiscono la dipendenza obbligatoria da PyQt6 (#38, fase T4).
- Interfaccia da terminale `unitdeck-tui` (Textual): tab sistema e utente, ricerca, filtro per stato, avvia/ferma/riavvia, abilita/disabilita, maschera/smaschera, journal con follow, daemon-reload, editor con drop-in, nuovo servizio dai template, ripristino originale, eliminazione, azzeramento dello stato fallito, linger; pkttyagent per polkit senza sessione grafica. Si installa con l'extra `tui` (#38, fasi T2 e T3).
- Pulsante "Riavvia UnitDeck" nella finestra di aggiornamento una volta installata la nuova versione: l'applicazione si riavvia da sola sulla nuova versione.

## [0.2.0] - 2026-10-25

### Aggiunto

- Pacchetto RPM per Fedora 40+ e openSUSE Tumbleweed, compilato dallo stesso bundle del `.deb` e pubblicato a ogni release; l'aggiornamento dall'app sceglie `.deb` o `.rpm` da `/etc/os-release` e installa con `apt-get`, `dnf` o `zypper`.

### Modificato

- README: come compilare e installare dai sorgenti, come pacchetto locale o a mano in un ambiente virtuale.

## [0.1.3] - 2026-10-25

### Modificato

- Release di prova del meccanismo di aggiornamento dall'app (download, checksum, installazione); nessuna modifica funzionale.

## [0.1.2] - 2026-10-25

### Corretto

- Il download dell'aggiornamento faceva andare in crash l'applicazione appena avviato (segnale di avanzamento incompatibile); gli errori non gestiti ora mostrano una finestra invece di terminare UnitDeck.

## [0.1.1] - 2026-10-25

### Corretto

- Template mount SMB: l'avvio è idempotente se la condivisione è già montata, l'arresto smonta la posizione realmente registrata da gvfs e non lascia più la unit in stato failed.

### Aggiunto

- Codice di condotta (Contributor Covenant 2.1), politica di sicurezza, template per issue e pull request.

### Modificato

- La CI gira su ogni pull request, comprese quelle di sola documentazione o senza differenze, così il controllo obbligatorio `ci` riporta sempre.

## [0.1.0] - 2026-10-24

### Aggiunto

- Pacchetto Debian: bundle PyInstaller onedir in `/opt/unitdeck` con `/usr/bin/unitdeck`, helper in `/usr/libexec/unitdeck`, policy polkit, file desktop, icona e pagina man; compilato da `packaging/build-deb.sh`, controllato con `lintian` e con un test di installazione pulita. `unitdeck --version` e `unitdeck --check`.
- CI: pacchetto di anteprima a ogni push su `develop` (artifact, 14 giorni); `release.yml` tagga il merge su `main`, compila il pacchetto, pubblica la GitHub Release con il checksum SHA256 e la sezione del changelog come note, e apre la PR di sincronizzazione `main` → `develop`.
- Wizard Nuovo servizio: nome e template, campi guidati (con `User=`/`Group=` e avviso root per i servizi di sistema, `WantedBy` precompilato per scope), anteprima modificabile controllata con `systemd-analyze verify`, opzioni abilita/avvia; la nuova unit viene selezionata nella tabella. I template sono file in `src/unitdeck/templates/`: vuoto, oneshot, long-running, mount SMB con gio (solo utente).
- Interruttore Linger nella tab utente, tramite `SetUserLinger` di logind con autorizzazione interattiva.
- Elimina ora ferma e disabilita la unit prima di rimuoverne i file; i colori dell'editor si adattano ai temi scuri; dimensione e posizione della finestra vengono ricordate.
- Editor dei servizi: editor con evidenziazione sintattica e numeri di riga accanto alla configurazione effettiva; drop-in `override.conf` per le unit di pacchetto (copia completa come opzione), modifica diretta per le unit create dall'utente; `systemd-analyze verify` prima del salvataggio, backup `.bak`, `daemon-reload` automatico e proposta di riavvio. "Ripristina originale" (`RevertUnitFiles`) ed "Elimina" per le unit create dall'utente.
- Helper privilegiato `unitdeck-helper` (solo libreria standard) con la sua policy polkit `eu.nicop.unitdeck.manage-unit-files` (`auth_admin_keep`): scrive drop-in e unit solo sotto `/etc/systemd/system`, con validazione rigorosa di nomi e percorsi.
- Tab Servizi di sistema: stesse funzioni della tab utente sul bus di sistema; le azioni privilegiate usano l'autorizzazione interattiva D-Bus, così polkit mostra il dialogo di autenticazione del desktop solo quando serve, e un'autenticazione annullata o rifiutata viene riportata nella barra di stato senza alcun crash.
- Azione "Azzera lo stato fallito" e, quando un job fallisce, il risultato di systemd (es. `start-limit-hit`) nel messaggio di errore.
- Tab Servizi utente: tabella ricercabile e filtrabile delle unit `.service` della sessione (comprese quelle installate ma non caricate), avvia/ferma/riavvia/ricarica, abilita/disabilita all'avvio, maschera/smaschera, visualizzatore del journal con follow live e filtro per priorità, aggiornamento live dai segnali D-Bus di systemd, menu contestuale e scorciatoie da tastiera.
- Interfaccia in inglese e in italiano: segue la lingua del desktop, selezionabile dal menu Impostazioni.
- Barra dei menu con Impostazioni e Informazioni, finestre Informazioni su, e meccanismo di aggiornamento: controllo sulle GitHub Releases (all'avvio, disattivabile, e su richiesta), download del `.deb` con verifica SHA256, installazione tramite `pkexec apt-get`.
- Scheletro del progetto: `pyproject.toml` con versione da `setuptools-scm`, pacchetto `unitdeck` avviabile con `python -m unitdeck`, che rifiuta di partire come root.
- Conformità REUSE: `LICENSES/`, `REUSE.toml` e intestazioni SPDX in ogni file sorgente.
- `CONTRIBUTING.md` e `CONTRIBUTING.it.md` con modello dei branch, processo di rilascio e ruleset GitHub.
- Workflow GitHub Actions: `ci` (ruff, `reuse lint`, pytest) e i controlli `branch-origin` e `release-check` per le pull request verso `main`.
- README del progetto, in inglese e in italiano.
- Licenza GPL-3.0-or-later.
- Questo changelog, in inglese e in italiano.

[Unreleased]: https://github.com/n1c0p/UnitDeck/compare/v0.6.0...develop
[0.6.0]: https://github.com/n1c0p/UnitDeck/compare/v0.5.1...v0.6.0
[0.5.1]: https://github.com/n1c0p/UnitDeck/compare/v0.5.0...v0.5.1
[0.5.0]: https://github.com/n1c0p/UnitDeck/compare/v0.4.1...v0.5.0
[0.4.1]: https://github.com/n1c0p/UnitDeck/compare/v0.4.0...v0.4.1
[0.4.0]: https://github.com/n1c0p/UnitDeck/compare/v0.3.1...v0.4.0
[0.3.1]: https://github.com/n1c0p/UnitDeck/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/n1c0p/UnitDeck/compare/v0.2.0...v0.3.0
[0.2.0]: https://github.com/n1c0p/UnitDeck/compare/v0.1.3...v0.2.0
[0.1.3]: https://github.com/n1c0p/UnitDeck/compare/v0.1.2...v0.1.3
[0.1.2]: https://github.com/n1c0p/UnitDeck/compare/v0.1.1...v0.1.2
[0.1.1]: https://github.com/n1c0p/UnitDeck/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/n1c0p/UnitDeck/releases/tag/v0.1.0
