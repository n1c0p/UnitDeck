# UnitDeck

[English](https://github.com/n1c0p/UnitDeck/blob/main/README.md) | **Italiano**

[![Licenza: GPL v3+](https://img.shields.io/badge/License-GPLv3%2B-blue.svg)](https://github.com/n1c0p/UnitDeck/blob/main/LICENSE)
[![Ultima release](https://img.shields.io/github/v/release/n1c0p/UnitDeck?include_prereleases&sort=semver)](https://github.com/n1c0p/UnitDeck/releases)
[![Download](https://img.shields.io/github/downloads/n1c0p/UnitDeck/total?color=success)](https://github.com/n1c0p/UnitDeck/releases)
[![CI](https://github.com/n1c0p/UnitDeck/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/n1c0p/UnitDeck/actions/workflows/ci.yml)
[![Stato REUSE](https://api.reuse.software/badge/github.com/n1c0p/UnitDeck)](https://api.reuse.software/info/github.com/n1c0p/UnitDeck)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![PyQt6](https://img.shields.io/badge/GUI-PyQt6-41CD52?logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Linux · systemd](https://img.shields.io/badge/Platform-Linux%20%C2%B7%20systemd-FCC624?logo=linux&logoColor=black)](https://systemd.io/)

**UnitDeck** è un'applicazione desktop per Linux che permette di gestire i **servizi systemd**, sia **di sistema** sia **utente**, da un'interfaccia grafica semplice e ordinata.

![Finestra principale di UnitDeck: la tab dei servizi di sistema](src/unitdeck/manual/img/it/gui-main.png)

> **Stato: prime release (0.x).** La prima versione è pubblicata e utilizzabile; aspettati qualche spigolo e segnalalo nelle [issue](https://github.com/n1c0p/UnitDeck/issues).

## Perché UnitDeck

Gestire i servizi di solito significa destreggiarsi tra `systemctl`, `systemctl --user`, `journalctl` e un editor aperto con `sudo`. UnitDeck riunisce tutto in un'unica finestra, senza mai eseguire l'interfaccia come root.

## Funzionalità

- **Due schede:** servizi di sistema e servizi utente, ciascuna con una tabella ricercabile e filtrabile che mostra stato di caricamento, stato di esecuzione e avvio automatico.
- **Azioni rapide su ogni riga:** avvia, ferma, riavvia, modifica, più ricarica, abilita/disabilita all'avvio, log, maschera/smaschera, ripristina originale ed elimina.
- **Modifica sicura con i drop-in:** per i servizi installati dai pacchetti, le modifiche vengono salvate come drop-in `override.conf` (come fa `systemctl edit`), così sopravvivono agli aggiornamenti. L'azione "Ripristina originale" le annulla. Ogni modifica viene validata con `systemd-analyze verify` prima del salvataggio.
- **Creazione guidata di nuovi servizi:** crea servizi di sistema o utente partendo da template, con validazione e l'opzione "abilita e avvia subito".
- **Log in tempo reale:** l'output del journal per il servizio selezionato, con aggiornamento live e filtro per priorità.
- **Stato sempre aggiornato:** gli aggiornamenti arrivano direttamente da systemd via D-Bus, senza polling.
- **Interruttore per il linger:** permette ai servizi utente di funzionare anche senza login grafico.

## Modello di sicurezza

UnitDeck è progettato per **non girare mai come root** e si rifiuta di partire se viene avviato con privilegi di root.

- I **servizi utente** sono gestiti tramite il bus di sessione: non viene mai chiesta nessuna password.
- I **servizi di sistema** sono gestiti tramite il bus di sistema con l'autorizzazione interattiva di polkit: la finestra di autenticazione nativa del desktop compare **solo** quando esegui un'azione privilegiata (avvio, arresto, modifica, …). Consultare servizi, stato e log non richiede mai la password.
- La **scrittura dei file di sistema** passa da un piccolo helper verificabile, avviato tramite `pkexec`, che accetta solo un insieme fisso di operazioni e solo percorsi sotto `/etc/systemd/system`. La sua action polkit usa `auth_admin_keep`, così il salvataggio di un file e il `daemon-reload` successivo chiedono la password una volta sola; per farsela chiedere ogni volta, sostituisci `auth_admin_keep` con `auth_admin` in `/usr/share/polkit-1/actions/eu.nicop.unitdeck.policy`.
- UnitDeck non legge, non salva e non gestisce mai la tua password: l'autenticazione è interamente delegata a polkit.

## Requisiti

- Una distribuzione Linux con **systemd** e **polkit** (obiettivo principale: versioni recenti di Ubuntu con GNOME, su X11 o Wayland). Il pacchetto `.deb` è compilato su **Ubuntu 24.04 LTS**, la versione più vecchia supportata.
- Un agente di autenticazione polkit (incluso in tutti i principali ambienti desktop).

## Installazione

Scarica il pacchetto per la tua distribuzione dalla [pagina Releases](https://github.com/n1c0p/UnitDeck/releases) e installalo:

Tre pacchetti per release, installa quello che usi: `unitdeck-common` (helper privilegiato e policy polkit, necessario a entrambe le interfacce), `unitdeck` (applicazione desktop) e `unitdeck-tui` (interfaccia da terminale, senza Qt). Esempio con l'applicazione desktop:

```bash
sudo apt install ./unitdeck-common_<versione>_amd64.deb ./unitdeck_<versione>_amd64.deb        # Ubuntu 24.04+, Debian 13+
sudo dnf install ./unitdeck-common-<versione>-1.x86_64.rpm ./unitdeck-<versione>-1.x86_64.rpm  # Fedora 40+
sudo zypper install --allow-unsigned-rpm ./unitdeck-common-<versione>-1.x86_64.rpm ./unitdeck-<versione>-1.x86_64.rpm   # openSUSE Tumbleweed
```

Per l'interfaccia da terminale prendi `unitdeck-tui` al posto di (o insieme a) `unitdeck`.

Perché un terzo pacchetto: dpkg e rpm non ammettono lo stesso file in due pacchetti, quindi helper e policy non possono stare sia in `unitdeck` sia in `unitdeck-tui`; tenerli solo in `unitdeck` costringerebbe l'interfaccia da terminale a tirarsi dietro Qt. `unitdeck-common` pesa pochi kilobyte e l'aggiornamento dall'app lo scarica da solo.

I bundle sono compilati su Ubuntu 24.04 (glibc 2.39): funziona qualunque distribuzione con una glibc più recente, openSUSE Leap 15 no.

### Compilare e installare dai sorgenti

UnitDeck è scritto in **Python 3.12+** con **PyQt6**. Due strade, entrambe a partire da un clone:

```bash
git clone https://github.com/n1c0p/UnitDeck.git
cd UnitDeck
```

**Pacchetto compilato in locale (consigliato).** Stesso risultato del pacchetto pubblicato, rimovibile con il gestore dei pacchetti. Compila su Ubuntu 24.04 o successiva:

```bash
sudo apt install git python3 python3-venv libpython3.12 binutils lintian
python3 -m venv .venv
.venv/bin/pip install ".[gui,tui]" pyinstaller
PYTHON=.venv/bin/python packaging/build-deb.sh
sudo apt install ./dist/unitdeck-common_*.deb ./dist/unitdeck_*.deb   # aggiungi ./dist/unitdeck-tui_*.deb per il terminale
```

Su Fedora installa invece `python3 rpm-build binutils` ed esegui `packaging/build-rpm.sh`, poi `sudo dnf install ./dist/unitdeck*.rpm`.

`packaging/stage.sh` impacchetta le due applicazioni con PyInstaller (`unitdeck.spec` e `unitdeck-tui.spec`, modalità onedir) in `/opt/unitdeck` e `/opt/unitdeck-tui` e prepara tre alberi (common: helper e policy polkit; desktop: bundle, file desktop, icona, pagina man; terminale: bundle, pagina man); `build-deb.sh` li trasforma nei tre `.deb` con `dpkg-deb`, controllato da `lintian` (i pochi tag accettati per scelta sono in `packaging/lintian-suppress`), `build-rpm.sh` nei tre `.rpm` con `rpmbuild` (`packaging/unitdeck.rpm.spec`, dipendenze per soname delle librerie). `packaging/test-install.sh` installa il risultato in un container Ubuntu 24.04 o Fedora 41 pulito ed esegue `unitdeck --check`. Si disinstalla con `sudo apt remove unitdeck`.

**Manuale, senza PyInstaller.** Un ambiente virtuale esegue l'applicazione; helper e policy polkit, necessari solo per modificare i file unit di sistema, si installano una volta con uno script:

```bash
python3 -m venv .venv
.venv/bin/pip install ".[gui]"        # oppure ".[tui]", o entrambi
packaging/install-dev-helper.sh      # chiede sudo; "uninstall" li rimuove
.venv/bin/unitdeck                   # .venv/bin/unitdeck-tui per il terminale
```

Per una voce nel menu delle applicazioni, crea `~/.local/share/applications/eu.nicop.unitdeck.desktop` partendo da `packaging/eu.nicop.unitdeck.desktop` con `Exec=` che punta a `.venv/bin/unitdeck` e `Icon=` a `packaging/icons/eu.nicop.unitdeck.svg` (percorsi assoluti). Il numero di versione deriva dai tag git tramite `setuptools-scm`: un checkout tra una release e l'altra riporta una versione di sviluppo.

In entrambi i casi la macchina ha bisogno di systemd, polkit con un agente di autenticazione del desktop, `pkexec`, `systemd-analyze` e `journalctl`, tutti presenti su un desktop Ubuntu standard. Ogni push su `develop` compila un pacchetto di anteprima, conservato 14 giorni come artifact del workflow; ogni merge su `main` pubblica una release (vedi CONTRIBUTING).

## Uso

Il manuale completo è dentro l'applicazione, nella lingua selezionata: *Informazioni → Manuale* (`F1`) nell'applicazione desktop, con gli screenshot, e `F1` in `unitdeck-tui`. Lo stesso testo è sulla [pagina del progetto](https://n1c0p.github.io/UnitDeck/manual.html). Quello che segue è un riassunto.

Le tab **Servizi di sistema** e **Servizi utente** elencano tutte le unit `.service` del manager di sistema e della sessione utente, comprese quelle installate ma non caricate. Elenco, stati e log non chiedono mai la password; la prima azione privilegiata su un servizio di sistema (avvio, arresto, abilitazione, …) apre il dialogo polkit del desktop, e annullarlo lascia il servizio com'era. Ogni riga ha i pulsanti avvia, ferma e riavvia più un menu "⋯" con ricarica, abilita/disabilita all'avvio, maschera/smaschera e log. Le stesse azioni sono disponibili dal menu del tasto destro e, sulla riga selezionata, da tastiera:

| Scorciatoia | Azione |
|-------------|--------|
| `Ctrl+S` | Avvia |
| `Ctrl+T` | Ferma |
| `Ctrl+R` | Riavvia |
| `Ctrl+L` | Mostra log (anche doppio clic) |

![Journal di un'unità fallita, errori in rosso](src/unitdeck/manual/img/it/gui-logs.png)

### Modificare un servizio

*Modifica* (`Ctrl+E`) apre l'editor del servizio, con tre schede. *Costruttore* mostra le sezioni `[Unit]`, `[Service]` e `[Install]` come gruppi richiudibili accanto a un'anteprima del file aggiornata in tempo reale: scegli una direttiva dall'elenco (*Informazioni* la spiega con un esempio) e premi *Aggiungi*, poi imposta il valore con un campo adatto al suo tipo, riordina le righe trascinando la maniglia `≡`, leggi a cosa serve una riga con `ⓘ` e rimuovila con `✕`. I valori sospetti (una durata sbagliata, un percorso relativo, una direttiva scritta male) vengono segnalati nella riga. *Testo* è il file grezzo con evidenziazione sintattica e numeri di riga; le modifiche fatte lì arrivano al costruttore quando torni alla prima scheda, e commenti e direttive che il costruttore non conosce vengono conservati. *Configurazione effettiva* mostra il file unit più tutti i drop-in, con i rispettivi percorsi. Per una unit fornita da un pacchetto l'editor scrive un drop-in `override.conf` in `/etc/systemd/system/<unit>.d/` (o `~/.config/systemd/user/<unit>.d/` per i servizi utente): lì vanno solo le direttive che cambi, e gli aggiornamenti del pacchetto continuano a funzionare. Una casella permette invece di creare una copia completa della unit, che nasconde il file del pacchetto. Le unit create da te si modificano direttamente. Prima del salvataggio il file viene controllato con `systemd-analyze verify` e gli avvisi vengono mostrati; il file precedente resta come `.bak`; dopo il salvataggio UnitDeck esegue `daemon-reload` e propone di riavviare il servizio. *Ripristina originale* rimuove drop-in e copie locali di una unit di pacchetto (come `systemctl revert`), *Elimina* ferma, disabilita e rimuove una unit creata da te.

![Editor del servizio su un'unità tua: scheda Costruttore con una direttiva scritta male segnalata e l'anteprima del file](src/unitdeck/manual/img/it/gui-editor.png)

![Drop-in per un'unità di pacchetto: solo le direttive cambiate, salvate come override.conf](src/unitdeck/manual/img/it/gui-dropin.png)

### Creare un servizio

*Nuovo servizio* apre un wizard: nome e template, i campi propri del template quando ne ha (server e condivisione per il template SMB), l'editor del servizio precompilato dal template e controllato con `systemd-analyze verify` (per i servizi di sistema, senza `User=`/`Group=` il servizio gira come root), e le opzioni finali "abilita all'avvio" / "avvia subito". La unit viene scritta in `~/.config/systemd/user/` dalla tab utente o in `/etc/systemd/system/` dalla tab di sistema (tramite l'helper, quindi polkit chiede la password). I nomi già usati da una unit in qualunque percorso di ricerca di systemd vengono rifiutati.

![Procedura del nuovo servizio: l'editor precompilato dal template, verificato con systemd-analyze](src/unitdeck/manual/img/it/gui-new-service.png)

I template sono semplici file in `src/unitdeck/templates/`: un servizio vuoto, un'attività oneshot con `RemainAfterExit`, un servizio long-running con `Restart=on-failure` e, solo per i servizi utente, una condivisione SMB montata con `gio` (richiede una sessione utente con D-Bus). Aggiungerne uno è una piccola pull request, vedi CONTRIBUTING.

### Linger

La tab utente ha un interruttore *Linger*: quando è attivo, i tuoi servizi utente restano in esecuzione anche senza una sessione aperta (quello che fa `loginctl enable-linger`). Il cambio passa da logind e chiede l'autorizzazione.

I log di sistema sono leggibili senza password solo se il tuo utente appartiene al gruppo `adm` o `systemd-journal` (impostazione predefinita per il primo utente su Ubuntu); altrimenti la finestra dei log mostra il suggerimento di journalctl.

La tabella segue i segnali D-Bus di systemd, quindi gli stati si aggiornano da soli. "Ricarica configurazione" esegue un `daemon-reload` dopo che hai modificato i file unit su disco.

L'interfaccia è disponibile in inglese e in italiano: segue la lingua del desktop per impostazione predefinita e si cambia da *Impostazioni → Lingua*.

### Aggiornamenti

All'avvio UnitDeck chiede all'API delle GitHub Releases (`api.github.com`) se esiste una versione più recente; non viene inviato nient'altro. Si disattiva da *Impostazioni → Controlla aggiornamenti all'avvio*, oppure si controlla a mano da *Informazioni → Controlla aggiornamenti…*. Quando c'è un aggiornamento puoi leggere le note di rilascio, scaricare `unitdeck-common` e `unitdeck` per la tua distribuzione (`.deb` o `.rpm`, scelti da `/etc/os-release`; ogni SHA256 viene verificato con il checksum pubblicato nella release) e installarli: l'installazione esegue `apt-get`, `dnf` o `zypper` tramite `pkexec`, quindi il desktop chiede la password. Il controllo è saltato quando si esegue una versione di sviluppo dai sorgenti.

## Interfaccia da terminale

`unitdeck-tui` è lo stesso strumento per terminale, sessione SSH o TTY, nello spirito di `htop`: due tab (servizi di sistema e utente), ricerca con `/`, filtro per stato con `f`, e tasti singoli per le azioni mostrate nel piè di pagina (`s` avvia, `x` ferma, `r` riavvia, `e` abilita/disabilita, `m` maschera/smaschera, `l` log con `f` per seguire, `Ctrl+E` modifica, `n` nuovo servizio, `v` ripristina originale, `Canc` elimina, `z` azzera lo stato fallito, `g` linger nella tab utente, `d` daemon-reload, `F5` aggiorna, `q` esci). L'editor funziona come quello desktop: una scheda *Costruttore* con `[Unit]`, `[Service]` e `[Install]` come gruppi richiudibili (scegli una direttiva e premi *Aggiungi*, `Ctrl+↑`/`Ctrl+↓` spostano una riga, `F1` la spiega, `F8` la rimuove, gli avvisi compaiono nella riga), una scheda *Testo* sincronizzata con il costruttore, e la configurazione effettiva (`F2`, `F3`, `F4` cambiano scheda); drop-in per le unit di pacchetto (`Ctrl+T` passa alla copia completa), modifica diretta per le unit tue, `Ctrl+V` verifica, `Ctrl+S` verifica e salva. Il modulo del nuovo servizio usa gli stessi template e apre lo stesso editor, precompilato. Anche questo non gira mai come root: in una sessione grafica polkit mostra il solito dialogo; su TTY o via SSH lo schermo passa a `pkttyagent`, che chiede la password nel terminale come fa `systemctl`. Da un checkout dei sorgenti:

```bash
.venv/bin/pip install ".[tui]"
.venv/bin/unitdeck-tui
```

Impacchettata, è `unitdeck-tui` accanto a `unitdeck-common` nella pagina Releases, senza Qt dentro.

![unitdeck-tui: la tab dei servizi di sistema, con un'unità fallita selezionata](docs/screenshots/tui-units.svg)

![L'editor del servizio nel terminale: scheda Costruttore con una direttiva scritta male segnalata, anteprima del file unit a destra](docs/screenshots/tui-editor.svg)

![Journal dell'unità fallita, errori in rosso](docs/screenshots/tui-logs.svg)

<details>
<summary>Altri screenshot</summary>

![F1 su una direttiva: descrizione, esempio, valori ammessi e pagina man](docs/screenshots/tui-info.svg)

![Nuovo servizio da un template, aperto nell'editor del servizio](docs/screenshots/tui-new-service.svg)

</details>


Tutte le dipendenze sono compatibili con la licenza GPL-3.0-or-later del progetto.

| Pacchetto | Ruolo | Licenza |
|-----------|-------|---------|
| [PyQt6](https://www.riverbankcomputing.com/software/pyqt/) | Toolkit grafico e binding D-Bus (QtDBus) | GPL-3.0-only |
| [setuptools-scm](https://github.com/pypa/setuptools-scm) | Versione dai tag git (solo in fase di build) | MIT |
| [pytest](https://pytest.org/) | Test (solo sviluppo) | MIT |
| [ruff](https://docs.astral.sh/ruff/) | Lint e formattazione (solo sviluppo) | MIT |
| [reuse](https://reuse.software/) | Controllo di conformità delle licenze (solo sviluppo) | Apache-2.0 / GPL-3.0-or-later |
| [PyInstaller](https://pyinstaller.org/) | Impacchetta l'applicazione per il `.deb` (solo build) | GPL-2.0-or-later con eccezione per il bootloader |
| [Textual](https://textual.textualize.io/) | Interfaccia da terminale | MIT |
| [dbus-fast](https://github.com/Bluetooth-Devices/dbus-fast) | D-Bus per l'interfaccia da terminale | MIT |

## Contribuire

I contributi sono benvenuti. Il repository usa due branch permanenti:

- `main`: corrisponde sempre all'ultima release;
- `develop`: sviluppo in corso, destinazione di tutte le pull request.

Parti da `develop` creando un branch `feature/*` o `fix/*` e apri una pull request verso `develop`. [CONTRIBUTING.it.md](https://github.com/n1c0p/UnitDeck/blob/main/CONTRIBUTING.it.md) descrive il flusso completo: branch, pull request, intestazioni SPDX, come si prepara una release e quali ruleset GitHub proteggono `main`, `develop` e i tag `v*`.

Leggi [CODE_OF_CONDUCT.md](https://github.com/n1c0p/UnitDeck/blob/main/CODE_OF_CONDUCT.md); i problemi di sicurezza passano da [SECURITY.it.md](https://github.com/n1c0p/UnitDeck/blob/main/SECURITY.it.md), non da issue pubbliche.

La documentazione è mantenuta in inglese e in italiano: quando modifichi `README.md` o `CHANGELOG.md`, aggiorna anche `README.it.md` e `CHANGELOG.it.md`. Se non ti trovi a tuo agio con una delle due lingue, segnalalo nella pull request e la traduzione verrà completata dal maintainer.

Le release sono automatiche: una pull request da `develop` a `main` imposta la versione in entrambi i changelog e, al merge, il commit viene taggato, il `.deb` compilato e la GitHub Release pubblicata.

I template dei servizi sono semplici file nel repository: aggiungerne uno nuovo con una pull request è un ottimo primo contributo.

## Changelog

Tutte le modifiche rilevanti sono elencate in [CHANGELOG.it.md](https://github.com/n1c0p/UnitDeck/blob/main/CHANGELOG.it.md).

## Licenza

Copyright (C) 2026 Nicola Palmieri ([n1c0p](https://github.com/n1c0p))

UnitDeck è software libero: puoi redistribuirlo e/o modificarlo secondo i termini della GNU General Public License, pubblicata dalla Free Software Foundation, nella versione 3 della licenza o (a tua scelta) in una qualsiasi versione successiva.

UnitDeck è distribuito nella speranza che sia utile, ma SENZA ALCUNA GARANZIA, nemmeno la garanzia implicita di COMMERCIABILITÀ o di IDONEITÀ PER UNO SCOPO PARTICOLARE. Per i dettagli consulta la [GNU General Public License](https://github.com/n1c0p/UnitDeck/blob/main/LICENSE). Il testo della licenza in `LICENSE` è quello ufficiale in inglese, l'unico con valore legale.
