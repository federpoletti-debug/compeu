# CLAUDE.md: CompEU

Istruzioni per Claude Code, lette all'inizio di ogni sessione.

## Il progetto

- **CompEU** (fino al 21 ottobre 2026 si chiamava Ceresio Index): broker di compute AI sovrano (offerte dai cloud che l'Europa controlla, commissione pagata dal fornitore) con un indice giornaliero pubblico del prezzo delle GPU come vetrina. Sede a Lugano.
- **Perché adesso** (tesi di fondo, 16 dicembre 2026): le aziende portano l'AI nel lavoro di ogni giorno (Eurostat: 32,5% delle imprese UE nel 2026, 70,8% delle grandi); ogni compito gira su una GPU, ormai soprattutto per l'inferenza; quando i dati sono sensibili il calcolo deve essere sovrano. Va tenuta in ogni pagina e documento. Mai "tutte le aziende": i dati non lo dicono.
- **Difendibilità** (17 dicembre 2026): il valore che non si copia sono i prezzi conclusi degli affari; più affari passano da CompEU, più l'indice diventa difficile da sostituire. L'indice giornaliero resta solo su prezzi pubblici; i prezzi conclusi andranno in un secondo indice separato (aggregato, anonimo, ritardato) e mai in questo repository, che è pubblico. Ogni accordo con un provider chiede una clausola dati. Va tenuta in ogni pagina e documento, come la tesi di fondo. Dettagli in `docs/difendibilita.md`.
- Il sito è progettato in Claude Design: canvas "CompEU" https://claude.ai/artifact/TmU5uVTA8s9GRMcLzgrKA7 (home, telefono, perché la sovranità, indice, metodo, come funziona, partner, calcolo gratuito). Il sito esegue proprio quelle tavole: sono copiate in `site/design/` (vedi "Sito e design").
- Cartella locale: `Desktop/ceresio-index` (nome vecchio, il repository GitHub è `federpoletti-debug/compeu`).
- Fase 1 (questo repository): raccolta prezzi, classificazione sovrano/non sovrano, sito statico che si aggiorna da solo.
- Fase 2 (intermediazione fisica) e fase 3 (derivati cash-settled) sono roadmap: **non costruirle**. I derivati richiedono licenze (FinIA/MiFID) e un amministratore di benchmark autorizzato (BMR). Dati e metodo sono già pensati per non doverli rifare.
- Concorrente diretto: Era Compute (era.dev). Noi ci differenziamo su sovranità = controllo societario, onestà dei dati, ledger verificabile.
- Tesi e sviluppo del business (23 ottobre 2026): documento Claude https://claude.ai/artifact/RbbdVAeQjx8AAAu3fCJ819. In fase 1 solo link dichiarati verso i fornitori e richieste di offerta inoltrate, niente rivendita; passaggio alle fasi 2 e 3 solo superando i "cancelli" scritti nel documento.

## Tre regole non negoziabili

1. **"Sovrano" = sede legale e controllo in UE o Svizzera, fuori dalla portata del CLOUD Act.** Non la posizione dei server. La regola è in `registry/rules/sovereignty-v1.yaml`; lo stato si calcola dai fatti in `registry/providers.yaml`, mai scritto a mano. Cambiare la regola = nuovo file `sovereignty-v2.yaml`.
2. **Mai inventare, interpolare o riportare avanti un prezzo.** Dato mancante = gap dichiarato.
3. **Il ledger (`ledger/`) si scrive solo in coda.** Mai modificare o cancellare una riga. `uv run compeu verify --against <ref>` lo controlla; la CI lo blocca.

## Come lavorare con Massimo

- Rispondi in italiano, frasi brevi e semplici. Il primo termine tecnico va spiegato con un esempio numerico.
- Codice, commenti, nomi e testi del sito in inglese.
- Massimo vuole lavoro autonomo: scegli il default migliore, procedi, e a fine lavoro elenca cosa non hai potuto fare. Chiedi solo per scelte che spettano a lui (legali, commerciali, account, pubblicazione).
- Ogni scelta non ovvia va in `docs/decisioni.md` (data, scelta, motivo).
- A ogni messaggio di Massimo, oltre a ciò che chiede, migliora anche il design del sito (sua richiesta del 20 dicembre 2026), senza rifarlo da zero: stesso stile classico-ologramma. Ordine: prima rispondi alla domanda e fai ciò che chiede, poi il sito come ultima cosa. Nel giro sul sito tocca anche gli ologrammi e il 3D (modificali o aggiungine di nuovi) e la chiarezza: testi più semplici, progetto più chiaro, sito più semplice (sua richiesta del 20 dicembre 2026).
- Prima le risposte (sua richiesta del 21 dicembre 2026): la risposta a ciò che chiede viene prima e conta di più; il giro sul sito resta, ma piccolo e mirato.
- Il sito deve restare professionale, mai giocoso (stessa richiesta): ologrammi sobri e fermi, niente effetti da gadget o da guasto, testi seri e precisi. Nel dubbio, togliere invece di aggiungere.
- Ogni ologramma deve dire Europa e sovranità e spiegare la sua sezione (richiesta del 22 dicembre 2026). Un edificio o un oggetto romano che sia la metafora precisa di ciò che la sezione spiega, legato a confini, difesa, legge o appartenenza all'Europa; niente forme messe lì per bellezza. Anche negli ologrammi i colori dei dati: blu sotto controllo europeo, arancio no, oro il passo o l'elemento scelto. I clienti sono grandi aziende: sobrio, preciso, affidabile. Niente stelle della bandiera UE (sembra un patrocinio, e la Svizzera non è nell'UE), niente aquile né fasci. Una didascalia di una riga dice cosa si vede, con i numeri veri.

## Comandi

```bash
uv sync --system-certs           # ambiente (Avast su questo PC: serve --system-certs)
uv run compeu daily             # cambi BCE + raccolta + fixing del giorno
uv run compeu classify          # stato di sovranità di ogni fornitore
uv run compeu build             # sito in dist/
uv run compeu verify            # controlla le catene di hash e le prove Bitcoin
uv run compeu anchor            # prova Bitcoin del giorno (OpenTimestamps): la fa solo GitHub
uv run pytest; uv run ruff check .; uv run ruff format .
```

Su questo PC Windows: `UV_PYTHON_INSTALL_DIR="$USERPROFILE/.uv/python"` prima dei comandi uv (l'app Claude virtualizza AppData).
Le prove che scaricano dati vanno fatte con `COMPEU_ROOT` che punta a una copia di `registry/` in una cartella temporanea, per non scrivere righe di prova nel ledger vero.

## Regole del codice

- Un collector per fornitore in `src/compeu/collectors/`: `fetch()` fa la rete, `parse()` è puro e testato su risposte reali ridotte.
- Nessun valore indovinato: nome GPU sconosciuto = `unmapped` e nota nel run; prezzo senza valuta = scartato e segnalato.
- Parametri del metodo in `registry/methodology/`, impostazioni del sito in `site/site.yaml`.
- Prima di ogni commit: `uv run pytest`, `uv run ruff check .`, `uv run ruff format .`.
- Nessun push se Massimo non lo chiede.
- Il ledger lo scrive GitHub una volta per giorno UTC (dalle 05:20, con avvii di riserva ogni ora perché GitHub ritarda o salta gli orari; commit di `compeu-bot`): **prima di lavorare, `git pull`**, e non lanciare `compeu daily` né `compeu anchor` in locale sul ramo main (creerebbero righe e prove in conflitto con quelle del bot).
- Ogni giorno, dopo la raccolta, `compeu anchor` scrive in `ledger/anchors/` le teste delle due catene e la loro prova OpenTimestamps; i giri orari successivi completano la prova quando Bitcoin conferma. Il `.txt` non cambia mai; il `.ots` può solo guadagnare attestazioni (`verify` lo controlla). Un calendario che non risponde non blocca mai i dati.
- `gh` (GitHub CLI) è in `C:\Program Files\GitHub CLI\gh.exe` e funziona solo dallo strumento PowerShell (il login è nel keyring di Windows).

## Sito e design

- Ogni pagina è una tavola di Claude Design (`site/design/*.dc.html`, copia esatta del file `project/*.dc.html` del canvas). `src/compeu/dc.py` la legge; `site/static/js/dcrun.js` la disegna nel browser con Preact; `compeu build` mette i dati del ledger al posto di quelli del canvas e i file di `site/static/img` al posto delle immagini caricate (`site/design/assets.yaml`).
- Per cambiare il design: modificare il canvas, rileggere le tavole (Artifact read di `project/<nome>.dc.html`), copiarle in `site/design/`, `uv run compeu build`, test, commit, push: il workflow Site pubblica. Un'immagine nuova nel canvas va aggiunta anche in `assets.yaml` e `site/static/img/`.
- Nelle tavole: niente `{{...}}` dentro `<text>` SVG (non si vede), link tra pagine scritti come `Why.dc.html`, dati solo dentro `const D = ...;` su una riga.
- Il design 3 usa WebGL per statue e architetture (`site/static/3d/*.json` per le scansioni, edifici generati nel codice delle tavole) e un canvas 2D per la mappa; i colori dei dati sono controllati per daltonismo (blu #3987E5 sovrani, arancio #D95926 USA, anello vuoto per "in revisione"). La mappa della home è l'Europa disegnata come un solo chip: un piccolo chip per ogni data centre, con il colore di chi lo controlla. Una statua nuova va caricata nel canvas come asset e aggiunta in `assets.yaml` e `site/static/3d/`.

## Stato al 22 ottobre 2026

- Primo fixing reale il 20 ottobre 2026: CSX-H100 €2,87 (OVHcloud, Scaleway, Verda), CHX-H100 €7,02 (AWS, Azure). Copertura frontier: 3 sovrani su 9.
- 20 collector: Scaleway, OVHcloud, Hetzner, Verda, Exoscale, Nebius, Lyceum, Seeweb, UpCloud, Leafcloud, IONOS, Koyeb, CloudFerro, evroc, STACKIT, Open Telekom Cloud, AWS, Azure, Google Cloud, RunPod (dal 19 dicembre Google Cloud, chiave nel secret `GOOGLE_API_KEY`; dal 24 ottobre CloudFerro ed evroc, riparati il 16 dicembre; dal 16 dicembre STACKIT e Open Telekom Cloud; UpCloud bloccato da Cloudflare sui server di GitHub). 40 fornitori nel registro (30 sovrani, 5 in revisione, 5 non sovrani; 7 aggiunti il 24 ottobre dai siti di confronto: Beyond.pl, Trooper.AI, Hostinger, Hexabyte, SwissGPU, Green AI Cloud, Impossible Cloud); in attesa di prezzi confrontabili: Outscale, cloudscale, Elastx, centron, Gcore, Hikube, Hostinger, Trooper.AI, SwissGPU, Hexabyte, Sesterce. Solo GPU per l'AI, mai cloud generico.
- Metodologia index/2 dal 22 ottobre 2026: Exoscale e Nebius (controllo in revisione) contano nel paniere sovrano per decisione di Massimo.
- Repository pubblico https://github.com/federpoletti-debug/compeu, CI verde, raccolta giornaliera attiva, Pages su https://federpoletti-debug.github.io/compeu/.
- Design 3 (scuro, "Europa classica di notte": mappa 3D con colonne di luce, statue a punti di luce, incisioni oro su nero, niente Svizzera nel marchio) online dal 23 ottobre: le pagine del sito sono le tavole del canvas, con i dati di ogni mattina. Design 1 e 2 archiviati (tag `design-v1`, `design-v2`). Primo fixing con index/2: CSX-H100 €3,42, CHX-H100 €7,00. Dalla sera del 23 ottobre design 3.1: titoli in Cormorant Garamond, logo tempio-grafico, Venere Italica di Canova che diventa i prezzi in apertura, mappa nella sezione I, Rotonda e serliana di Palladio, tempio e trifora nel metodo, Augusto che diventa il mercato, Venere di Thorvaldsen nell'indice. Dal 24 ottobre design 3.2: home più corta (apertura, mappa, come funziona, registro nella biblioteca di Boullée in punti di luce, strada, contatti); i grafici di dettaglio stanno nella pagina Indice. Dal 24 ottobre sera la pagina Indice ha il grafico a linea dei fixing (colonne di luce, scala da zero, "Annals" dei cambi di paniere) e il meccanismo di Anticitera per le quotazioni del giorno.
- Dal 27 ottobre: contatto vero (`poletf@usi.ch`, in `site.yaml`) al posto di [CONTACT EMAIL]; `site.yaml` ha anche `custom_domain` (vuoto), che quando è pieno scrive da solo `dist/CNAME` e cambia ovunque il base URL.
- Dal 15 dicembre: il sito presenta il broker. Pagine nuove How it works (Mercato di Traiano interattivo: GPU, regione, shortlist, email di richiesta), Partners (Stoà di Attalo, una colonna per fornitore) e Free compute (Pantheon; programmi EuroHPC, HEARTS, IT4LIA). Profili con paesi dei data centre e certificazioni dal campo `labels` del registro (vuoto finché non c'è una prova). Dettagli in `docs/decisioni.md`.
- Dal 16 dicembre: la tesi della domanda è in ogni pagina (Home "I · Why now" con il colonnato interattivo dei dati Eurostat, Why "I · Demand", frasi brevi nelle altre pagine e nel piè di pagina). Dettagli in `docs/decisioni.md`.
- Dal 16 dicembre (sera) il sito è di nuovo tutto scuro: le sezioni chiare color travertino sono state tolte. Gli ologrammi usano il motore v2, identico in ogni pagina (da `const SCULPT_VS` a `function sculptProject(`): punti con alone, linee di proiezione, profondità, una base-proiettore (`base: true`, automatica per le statue), parallasse col mouse e un'onda di luce al clic. Si modifica in `Main.dc.html` e si copia nelle altre pagine. Testi brevi: titolo, una riga, numeri. Dal 17 dicembre (sera) le didascalie non nominano opere, artisti, luoghi o date: solo istruzioni brevi ("Drag to turn it. Click it for today's prices."); l'elenco delle immagini sta nel README. Il motore v3 aggiunge, per i punti con gruppo da 20 in su: circuiti blu con una luce che li percorre (20..21), spie che lampeggiano (30..31) e marmo attraversato dalla stessa luce (40..41); la frazione del gruppo è la posizione lungo il percorso. `opts.rise` costruisce la forma dal basso anche senza proiettore. L'ologramma della home è un tempio greco su un chip GPU (`computeTemplePoints` in `Main.dc.html`): piedini, circuiti, il die al centro, colonne a rocchi con una spia ciascuno; il pulsante Prices lo trasforma nelle colonne dei prezzi (`HERO_ZOOM`, con le colonne riscalate di `HZ`). Dal 22 dicembre l'architrave porta EUROPA in oro (gruppo 7, `inscribe` con le capitali romane di `CAPITALS`; spenta in modalità prezzi). Le scritte vanno disegnate con pochi punti per tratto (circa 240 per unità di lunghezza): con la luce additiva i punti fitti diventano bianchi. Tutti gli altri ologrammi sono monumenti romani su una GPU: vedi la voce del 22 dicembre sera.
- Dal 17 dicembre (sera) ogni opera è scelta per la sua sezione. La tabella della home segna con † un cambio di paniere. Dettagli in `docs/decisioni.md`.
- Dal 19 dicembre il sito è pronto per il cliente. Lo **SLA di sovranità** (versione sla/1: cinque promesse, Location, Control, Law, Audit, Exit) è al centro: home «I · The sovereignty SLA» e How it works «II · The sovereignty SLA» (allegato completo), tutte e due con l'acquedotto a cinque arcate. Il blocco `SLA` e `aqueductPoints` sono identici in Main e Service: si cambiano in tutte e due. La richiesta d'offerta è un modulo in How it works «VIII · Request offers» (`#request`): email già scritta o testo da copiare, niente server. Tutti i bottoni «Request offers» portano lì. Menu: How it works · Sovereignty SLA · GPU prices · Why sovereignty.
- Dal 22 dicembre (sera) ogni figura del sito è un **monumento romano famoso su una GPU**: lo stesso incrocio del tempio della home, che è quello che piace a Massimo. Niente più disegni piatti (colonne rosse, ingranaggi, icone), niente quadrante né angoli dorati attorno agli ologrammi. Home: acquedotto su una scheda grafica (cinque arcate, cinque promesse), Colosseo (quattro ordini, quattro passi), mappa-chip, colonna come misura (la luce sale alla quota Eurostat), arco di trionfo (il registro). Why: Augusto su un chip, cupola a cassettoni (le quote di mercato), mappa del controllo, bilancia. How it works: Mercato di Traiano (un circuito dal die a ogni bottega scelta) e acquedotto con «What if it breaks?». Partners: portico (una colonna, un piedino e un circuito per cloud) e ponte a tre arcate. Free compute: Pantheon e anfora delle ore GPU. Index: obelisco-meridiana, arco delle quotazioni (una pietra per cloud, la chiave di volta è il prezzo di oggi), muro di scudi (uno per cloud del paniere). Method: tempio su podio, tre colonne che reggono una trave (tre test), tavole di legge con i piedini di un chip.
- Come sono fatti: `chipKit` e `gpuBase` (la base-GPU con piedini e circuiti) e `mountStage` (monta l'ologramma, lo adatta al riquadro e tiene le etichette `data-pin` sopra i punti a ogni fotogramma) sono copiati in ogni pagina, dopo la regione condivisa del motore. Per un disegno in cui ogni pezzo è di qualcuno (botteghe, colonne, scudi, pietre) si usano `tagged`/`readTags` e, in Service e Partners, `tagKit` e `groupsOf`. Il movimento ridotto (`this.reduce`) si legge nel costruttore, prima che le figure nascano. Punti fitti diventano bianchi: se una figura è molto larga, meno punti per tratto.

## Prossimi passi

1. Dominio: compeu.ch, comprato da Massimo su Infomaniak il 21 dicembre 2026 (con kSuite gratuito per la posta). DNS fatto da Claude via API (token in un modulo sicuro, ambiente «Quaderno and CompEU»): 4 A e 4 AAAA di GitHub Pages su @, CNAME www → federpoletti-debug.github.io; record della posta intatti. Massimo ha messo compeu.ch in Settings → Pages; `custom_domain: "compeu.ch"` è nel sito. Da fare: quando il dominio è visibile in rete (dominio nuovo: da minuti a qualche ora) e GitHub ha il certificato, Massimo spunta «Enforce HTTPS»; poi controllare https://compeu.ch e https://www.compeu.ch. API Infomaniak: GET/POST https://api.infomaniak.com/2/zones/compeu.ch/records (sorgente «.» per la radice); prodotto dominio id 2386751. Non toccare MX, SPF, DKIM, DMARC, SRV, autoconfig. Contatto del sito: contact@compeu.ch (dal 21 dicembre).
2. Hosting europeo di riserva: Scaleway Object Storage è già nel workflow (`daily.yml`), mancano solo le chiavi (account Scaleway di Massimo, poi i secret `SCW_ACCESS_KEY`/`SCW_SECRET_KEY`/`SCW_BUCKET` su GitHub).
3. Exoscale e Nebius contano per decisione (index/2): confermare i fatti sul controllo con un parere.
4. Collector: AWS European Sovereign Cloud; Google Cloud A3 Mega e A4X.
5. Contatti con Infomaniak, Polarise, Safe Swiss Cloud, Hikube per dati di Livello 2.
6. Repository GitHub ancora pubblico, con le note del registro sui fornitori: decisione di Massimo se tenerlo così per gli investitori o renderlo privato.
7. Certificazioni dei fornitori: riempire `labels` in `registry/providers.yaml` solo con il link alla prova (ISO 27001, C5, SecNumCloud, livelli ACN).
8. GPU venduta a parte dalla VM (Hikube, centron, 3DS Outscale): deciso il 19 dicembre di aspettare che il fornitore dichiari una macchina minima. Regola ancora da decidere (Massimo): capacità rivenduta di un operatore sconosciuto (Sesterce). Con le regole, Hikube porta H100 e H200 sovrane in più.
9. Impressum e informativa privacy: servono ragione sociale, indirizzo e numero IDI della società (Massimo). Un modulo che salva le richieste su un server è una scelta di Massimo (oggi: email o testo copiato).
