# Decisioni

Scelte fatte, con data e motivo. Le più recenti in fondo.

## 20 ottobre 2026: impostazione della fase 1

| Scelta | Motivo |
|---|---|
| Indice = **mediana** di un prezzo per fornitore (il suo on-demand più economico per GPU-ora in Europa), non media di tutti gli SKU. | Un fornitore con 40 SKU non deve pesare 40 volte; la mediana non si sposta per un valore anomalo. Esempio: €2,60, €2,83, €2,87 e un €9 anomalo: media €4,33, mediana €2,85. |
| Numero minimo di fornitori (3 sovrani, 2 iperscaler) e dati vecchi esclusi dopo 3 giorni. | Con meno fornitori l'indice non viene pubblicato: si mostra un vuoto, mai una stima. |
| Fixing definitivi: una riga per indice al giorno, mai ricalcolata. | Regola dei benchmark (IOSCO): lo storico deve restare valido anche se il metodo cambia. Serve per la fase 3. |
| Ledger in file di testo nel repository, solo in coda, con catena di hash. | Nessun database da mantenere; chiunque può verificare la storia con `git clone` e `compeu verify`. |
| Cambi BCE (tassi di riferimento giornalieri) invece del cambio fisso 1,15. | Fonte primaria e europea; il cambio usato è quello del giorno della rilevazione. |
| Stato "**under review**" oltre a sovrano/non sovrano. | Quando il controllo è conteso la regola non può decidere. Il fornitore resta visibile ma fuori da entrambi i panieri. |
| **Exoscale under review.** | Exoscale è di A1 (Vienna), ma A1 è controllata da América Móvil (Messico) con un patto con lo Stato austriaco (ÖBAG). Con la regola "proprietà in Europa" non passa in modo pulito. Va deciso da Massimo, con un parere legale. |
| **Nebius under review.** | Holding olandese, ma quotata al Nasdaq e con controllate e data center negli USA: la portata del CLOUD Act è da verificare. |
| RunPod solo come riferimento globale, mai nei panieri. | Prezzi non legati a una sede europea. Prezzi a 0,50 esatti con l'altro prezzo almeno doppio: marcati "sospetti" ed esclusi dai confronti. Le fette di GPU (MIG) sono escluse. |
| Hetzner letto dalla pagina prodotto, non dall'API Cloud. | Le GPU di Hetzner sono server dedicati (GEX), non esistono nell'API Cloud indicata nel brief. |
| Verda letto dalla sua API pubblica. | Il brief la dava come incerta: l'API `instance-types` pubblica i prezzi senza autenticazione. |
| AWS: API bulk ufficiale, file per regione scaricato solo quando AWS pubblica una nuova versione. | I file sono da circa 180 MB; la versione resta tracciata nel run. |
| Sito statico generato in Python (Jinja), JS senza framework, three.js per la mappa 3D. | Un solo linguaggio per tutto, nessun server, costo quasi zero, leggibile da chi viene dopo. |
| Font ospitati in casa, nessuna risorsa da Google. | Caricare font da Google invia dati dei visitatori a un'azienda USA (sentenza LG München, 2022): incoerente per un sito sulla sovranità. |
| Sito in inglese. | Il pubblico (provider, compratori, investitori) è europeo e internazionale. Struttura pronta per altre lingue. |
| Nome **Ceresio** mantenuto, firma "Published from Lugano". | Il lago di Lugano dà un marchio svizzero e neutrale; il contenuto resta europeo. Nessuna croce svizzera nel logo: il suo uso commerciale è regolato dalla legge svizzera sugli stemmi. (Superata il 21 ottobre: vedi sotto.) |
| GitHub Actions + GitHub Pages per partire, specchio europeo su Scaleway già nel workflow. | Costo zero subito; un indice di sovranità servito da un'azienda USA è un punto debole, da chiudere appena c'è un dominio. |

## 21 ottobre 2026: CompEU e design in Claude Design

| Scelta | Motivo |
|---|---|
| La startup si chiama **CompEU**: nome cambiato ovunque (sito, pacchetto Python `compeu`, comando `uv run compeu`, documenti). | Decisione di Massimo. |
| I codici degli indici restano CSX (sovrano) e CHX (iperscaler); cambiano solo i nomi visibili ("CompEU Sovereign H100"). | I fixing già pubblicati nel ledger usano quei codici e non si possono riscrivere. Il calcolo non cambia, quindi resta la metodologia index/1. |
| Sito progettato in Claude Design, poi portato nel codice. | Richiesta di Massimo. Il canvas ha la home interattiva (mappa 3D, laboratorio dell'indice, esploratore prezzi, copertura, test di sovranità, simulazione del ledger), la versione telefono e la metodologia. Il codice resta la fonte dell'aggiornamento giornaliero. |
| Nuova identità: logo a chip con 12 contatti in cerchio, titoli in Bricolage Grotesque, testo in Schibsted Grotesk, dati in JetBrains Mono, fondo blu notte. | Un marchio nuovo per un nome nuovo; il chip richiama il compute, il cerchio di 12 l'Europa senza copiare l'emblema UE. |
| Bug corretto: nei file YAML `NO` (Norvegia) veniva letto come `false`. Ora è tra virgolette, e un test controlla che ogni codice paese sia una stringa. | Le osservazioni del 20 ottobre per le regioni norvegesi hanno `country: false` nel ledger. Non si correggono (il ledger non si riscrive). Effetto: le regioni norvegesi erano escluse dal perimetro, che invece le prevede; nessun fixing del 20 ottobre cambia (nessuna offerta norvegese sarebbe stata la più economica). Dal run successivo il paese è giusto e la Norvegia conta, come scritto nel metodo. |
| Hetzner, collector versione 2: nomi e GPU dalla pagina (pulsante d'ordine, codici prodotto, riga delle specifiche), prezzi in euro dal file `live_data_prices.json` per data centre. | Il 21 ottobre Hetzner ha rifatto la pagina e il primo run da GitHub ha segnalato "nessun prezzo letto" (corretto: nessun dato inventato). La pagina mostra anche prezzi in dollari ai visitatori USA. Ora il risultato non dipende né dalla grafica né dal paese, e ogni data centre (Falkenstein, Norimberga, Helsinki) ha il suo prezzo. Il nuovo GEX430 ha 4 GPU: il prezzo si divide per 4 (€1,44 per GPU-ora). |
| Quando una fonte fallisce, il run conserva anche le note del parser. | Così si capisce subito che cosa è cambiato alla fonte. |

## 22 ottobre 2026: fornitori nuovi e metodologia index/2

| Scelta | Motivo |
|---|---|
| **Exoscale e Nebius contano nel paniere sovrano** (metodologia index/2, in vigore dal 22 ottobre). La regola sovereignty/1 non cambia: restano "controllo in revisione" e sono etichettati così ovunque. | Decisione di Massimo ("metti quelli in dubbio"). Registrata con data e motivo in `registry/methodology/index-v2.yaml`. Effetto: Nebius entra negli indici H100, H200, B200, L40S. Rischio da conoscere: un investitore o un regolatore può obiettare che Nebius è quotata al Nasdaq e ha controllate USA. |
| I fixing usano la metodologia in vigore quel giorno (index/1 fino al 21 ottobre, index/2 dal 22). | Regola dei benchmark: un cambio di metodo vale dal giorno in cui entra in vigore e non tocca la storia. |
| Nuovi collector: **Nebius** (pagina prezzi), **Lyceum** (Berlino/Zurigo, pagina prezzi), **Seeweb** (Italia, listino nello script della pagina, prezzo per GPU). | Hanno prezzi pubblici leggibili. Seeweb ha l'H100 a €1,89 per GPU-ora: verificato nel codice della pagina che il prezzo è per GPU (prezzo × numero di GPU). |
| Nuovi fornitori nel registro, senza collector per ora: STACKIT, Open Telekom Cloud, Swisscom, Phoenix Technologies (kvant), Gcore (in revisione: azionisti non pubblici), Sesterce. | STACKIT e Open Telekom Cloud pubblicano prezzi ma i loro siti non rispondono da questo PC: collector nel prossimo sprint (da GitHub probabilmente funzionano). Swisscom, kvant e Sesterce non hanno listino pubblico. |
| Fatti non verificati su un registro delle imprese marcati "provisional" (Seeweb, Lyceum, Phoenix, Sesterce, Gcore). | Onestà: il sito mostra il badge. |
| Effetto sui numeri (prova del 21 ottobre sera): CSX-H100 da €2,87 (3 fornitori) a €3,40 (6); CSX-H200 e CSX-B200 diventano pubblicabili; copertura frontier 6 su 18. | Paniere più rappresentativo. |

## 22 ottobre 2026 (sera): design 2 e sito che esegue il design

| Scelta | Motivo |
|---|---|
| Nuovo stile "neoclassico alpino": fondo chiaro color marmo, blu lapislazzuli per i sovrani, rosso porfido per gli iperscaler, oro per i dettagli. Titoli in Bodoni Moda (il carattere di Bodoni, Parma 1790), iscrizioni in Cinzel, testo in Geist. | Richiesta di Massimo: chiaro, meno testo, neoclassicismo unito ai data center, Alpi svizzere, orgoglio europeo, capibile da un investitore. Il design 1 (scuro) è in `design/archive/` (tag `design-v1`). |
| Immagini di pubblico dominio da Wikimedia Commons: Boullée (Biblioteca del Re, 1785, BnF; Cenotafio di Newton, 1784), Piranesi (Paestum, 1778), Caspar Wolf (1776), Hodler (1908, 1911), Turner (Rigi blu, 1842, Tate). Le incisioni sono ritinte in blu. | Arte europea libera da diritti, con autore e anno in didascalia e nel piè di pagina. |
| Nella home la biblioteca di Boullée "si accende": luci di rack disegnate nella prospettiva dell'incisione, con l'interruttore 1785 / 2026. | Il messaggio del progetto in un'immagine: la sala del sapere del Settecento è il data center di oggi. |
| Cinque tavole nel canvas: home, telefono, "Perché la sovranità", indice, metodo. Ogni sezione: un titolo, una frase, una visualizzazione; i numeri vengono dal ledger. | "Troppe scritte", "non si capisce niente": una idea per sezione, nell'ordine di una presentazione a investitori (problema, soluzione, prova, fiducia, piano). |
| Fatti della pagina "Perché" solo con fonte: Synergy (luglio 2025: 70% ai tre USA, 15% agli europei, 29% nel 2017), Stanford AI Index 2025 (modelli 2024: USA 40, Cina 15, Europa 3), CLOUD Act (18 U.S.C. § 2713), AWS European Sovereign Cloud (gennaio 2026, oltre €7,8 miliardi in Germania, capogruppo Amazon), NIS2, DORA, Cloud and AI Development Act (COM(2026) 502, 3 giugno 2026), EuroHPC (19 AI Factories, ottobre 2025), 76 proposte di AI Gigafactory (giugno 2025). | Un investitore deve poter controllare ogni numero. |
| **Il sito esegue gli stessi file del canvas.** Le tavole sono copiate in `site/design/`; `src/compeu/dc.py` le legge; `site/static/js/dcrun.js` (nostro) le disegna con Preact (libreria MIT da 11 KB); a ogni build i dati del canvas sono sostituiti con quelli del ledger e le immagini caricate nel canvas con i file in `site/static/img`. | Una sola fonte del design: il sito non può divergere dal canvas, e cambiare il design vuol dire copiare quattro file. Scartato: riscrivere le pagine a mano (doppio lavoro, differenze); usare il motore di Claude Design (non è nostro da distribuire). |
| Indirizzi: `/`, `/why/`, `/fixings/` (al posto di `/data/`, che ora rimanda lì; i file di dati restano in `/data/`), `/methodology/`. Aggiunti sitemap, robots, immagine di anteprima per i social, favicon. | Indirizzi chiari; i link vecchi continuano a funzionare. |
| Font e librerie ospitati sul sito, nessuna richiesta a Google. Il canvas usa Google Fonts (è l'unico modo in Claude Design). | Coerenza con la scelta del 20 ottobre sulla privacy dei visitatori. |
| Telefono: lista dei fixing a schede, grafico più stretto e alto, 9 fornitori con "mostra tutti". | Su 390 px le tabelle larghe costringevano a scorrere di lato. |
| Nuovo workflow "Site": pubblica il sito a ogni modifica del design o del codice del sito, senza raccogliere prezzi. | Prima il sito cambiava solo con la raccolta delle 05:20. |
| Rimossi il sito vecchio (CSS, JS, three.js, font) e l'opzione `compeu build --single`. | Sostituiti dal canvas, che fa da anteprima. |
| Il pulsante di contatto resta il segnaposto [CONTACT EMAIL]. | Nessun indirizzo reale ancora: va scelto da Massimo. |

## 22 ottobre 2026 (sera): nuova ricerca dei fornitori

| Scelta | Motivo |
|---|---|
| L'indice considera solo il calcolo per l'AI: GPU affittate a ore (H100, H200, B200, A100, L40S…). Dai cloud generalisti si prendono solo le offerte GPU. | Precisazione di Massimo: il sito è sul compute per l'AI, non sul cloud in generale. |
| Nuovi collector: **UpCloud** (Finlandia, Helsinki: H100 €2,17/ora, B200 €5,26/ora, spot a parte), **Leafcloud** (Olanda, Amsterdam: H100 €3,15, A100 €1,61), **IONOS** (Germania: H200 €3,00/ora per GPU, ora pubblico), **Koyeb** (Francia, di Mistral AI da febbraio 2026). | Prezzi pubblici leggibili, sede e controllo europei (fatti di UpCloud, Leafcloud e Koyeb "provvisori" finché non confermati su un registro). |
| Koyeb è sovrano ma le sue GPU grandi (H100, H200, A100) sono in Nord America: restano fuori dall'indice, che conta solo macchine in UE, SEE o Svizzera. Entra solo ciò che gira a Francoforte o Parigi. | Le due condizioni (proprietario europeo e macchina in Europa) valgono insieme. |
| "RTX 6000 (96 GB)" riconosciuta come RTX PRO 6000 Blackwell. | Nessun'altra RTX 6000 ha 96 GB: è un fatto, non una stima. |
| Senza collector, con il motivo scritto: STACKIT (il listino non dice quale GPU ha ogni server), T Cloud Public, ex Open Telekom (l'API dei prezzi non elenca le GPU H100), Gcore (la pagina non dice se i prezzi sono a consumo o con impegno), CloudFerro (il listino non dice quante GPU ha il server gpu.a100). | Regola: mai indovinare un modello di GPU o un numero di GPU. |
| Esclusi: fornitori britannici (Nscale, Fluidstack, Hyperstack, CUDO, Civo), fuori da UE e Svizzera; Northern Data/Taiga (controllata da Tether); Genesis Cloud (sito irraggiungibile, notizie di liquidazione da verificare). | Regola di sovranità; dati non verificabili. |
| Effetto previsto dal prossimo fixing (prova del 22 ottobre sera): CSX-H100 da €3,42 a €3,01 (8 fornitori); CSX-H200 €5,00 (6); CSX-B200 €7,46 (4); CSX-A100 €1,61; CSX-L40S €1,40; copertura frontier 9 su 22. | Paniere più ampio e più rappresentativo. |

## 23 ottobre 2026: design 3, Europa classica di notte

| Scelta | Motivo |
|---|---|
| Fondo scuro (#07080B), testo color marmo, oro per filetti e iscrizioni; blu #3987E5 per i sovrani e arancio #D95926 per gli iperscaler USA, coppia controllata per daltonismo e contrasto. "In revisione" è un anello vuoto blu (forma, non un terzo colore). | Richiesta di Massimo: unire Europa classica e rivoluzione dell'AI, sito "incredibilmente bello", colori a mia scelta. Il design 2 (chiaro, Alpi) è archiviato: canvas https://claude.ai/artifact/D1B6agCzC5HU8Zpp5WekYc e tag `design-v2`. |
| Niente più Svizzera nel marchio: tolte le Alpi (Hodler, Wolf, Turner), "Lugano" dalla mappa e dal piè di pagina, "Built in Switzerland". La Svizzera resta solo dove la regola la nomina (sede o controllo in UE o Svizzera); sulla mappa ha lo stesso colore dell'UE. | "Limitante e confusionario" (Massimo). La regola non cambia. |
| La home comincia dai dati: numero dell'indice per la GPU scelta (H100, H200, B200, A100, L40S), confronto con gli iperscaler USA, mappa 3D a tutta larghezza. Le spiegazioni sono in fondo (come funziona, registro, roadmap, contatto). | Richiesta esplicita: "all'inizio meglio mettere i dati dell'indice", "la mappa della versione scura era bellissima". |
| Mappa ripresa dalla versione 1 e resa "classica": colonne di luce con capitello e base, reticolo di meridiani e paralleli, nomi latini (EVROPA, MARE ATLANTICVM…) distesi sul terreno. Prezzo o controllo, trascinamento, scheda al passaggio, profilo al clic. Il terreno è disegnato in una cache e ridisegnato solo quando la vista cambia. | Interattività della v1; prestazioni su telefoni e PC lenti. |
| Grafici dell'indice ridisegnati: tabellone per GPU con ogni quotazione visibile (punto per fornitore, fascia dei prezzi sovrani, fixing sovrano e USA collegati, rapporto "2,05×"), su una scala comune per livello (frontier, data centre); storico con mirino e tabella; barre di tutti i fornitori con le due linee dei fixing. Una sola scelta di GPU guida tutta la pagina. | "La parte grafica dell'indice è importantissima": si vede da cosa nasce ogni numero, non solo il numero. |
| Statue come nuvole di 52.000 punti di luce (WebGL, senza librerie): Venere di Milo (calco dell'SMK di Copenaghen, scansione 3D di pubblico dominio) nella home, Augusto (Musée Saint-Raymond, Tolosa, scansione CC0) nella pagina "Perché". File in `site/static/3d/`. Con "riduci movimento" restano ferme. | L'unione tra scultura classica e dati, in tre dimensioni e interattiva ("il sito era troppo 2D"). |
| Incisioni ritinte oro su nero: Biblioteca del Re di Boullée (registro), Paestum di Piranesi (metodo); Cenotafio di Newton di Boullée in cornice dorata ("Perché"). Pagina "Perché" con Bodin (1576) e la pace di Vestfalia (1648) nella cronologia. | Identità europea classica senza riferimenti nazionali. |
| `_sites` del sito ora ha anche A100 e L40S per sito; il preload dell'immagine di testa vale per la pagina che la usa (metodo), non sempre per la home. Nuove anteprima social e favicon scure. | Il selettore GPU muove anche la mappa; niente download inutili. |

## 23 ottobre 2026 (sera): design 3.1, Canova e Palladio

| Scelta | Motivo |
|---|---|
| Home: in apertura titolo, una tabellina compatta dei prezzi (una riga per GPU: indice sovrano, variazione del giorno, prezzo USA) e la Venere Italica di Canova in una nicchia d'oro. Un clic sulla statua (o "Prices") la trasforma nelle colonne dei prezzi della GPU scelta: una colonna per fornitore, blu i sovrani e arancio gli iperscaler USA, con le linee dei due fixing; al passaggio del mouse nome e prezzo. Cambiando GPU i punti scorrono verso le nuove colonne. | "I prezzi devono esserci perché sono il prodotto", ma più piccoli ed eleganti, con un elemento classico interattivo; unione di neoclassico (Canova) e dati. |
| La mappa passa alla sezione I, a tutta larghezza. Altezza delle colonne = prezzo: stessi pixel per euro per ogni colonna, vicina o lontana (prima c'erano un rialzo fisso e la prospettiva), con un righello in euro e il livello della colonna indicata. | Richiesta di Massimo: "le colonne della mappa non sono alte quanto i prezzi". |
| Architetture di luce disegnate nel codice (`architecture.js`): Villa La Rotonda di Palladio per "Come funziona" (quattro portici = quattro passi, la villa gira verso il passo scelto), una serliana per "La strada" (tre aperture = tre fasi, si accendono al passaggio), un tempio dorico in apertura del metodo, una trifora per i tre test di sovranità (scelto un fornitore, le luci dei test superati si accendono d'oro, quelle falliti restano buie con la cornice arancio). | "Architetture interattive che si muovono come le statue", diversificate (trifora, serliana, templi). |
| Pagina "Perché": Augusto diventa il mercato cloud europeo in 20 colonne da 5% (14 arancio USA, 3 blu europei, 3 grigie altri; Synergy Research, luglio 2025). Pagina indice: la Venere con la mela di Thorvaldsen (1809) diventa i fixing di oggi. La Venere di Milo esce dal sito. | Stessa idea su ogni pagina: la scultura classica che diventa dato. |
| Carattere dei titoli: Cormorant Garamond al posto di Bodoni Moda (Cinzel per le iscrizioni, Geist per il testo). Nuovo logo: un frontone su tre colonne che salgono come un grafico, la prima blu (sovrana); "Comp" e "EU" in corsivo. Nuove favicon e anteprima social. | "Un font esteticamente migliore"; il logo vecchio era "inguardabile": il nuovo unisce tempio classico e grafico moderno, semplice e riconoscibile. |
| Testi accorciati in tutta la home (meno spiegazioni, numeri romani per le sezioni). | "Troppe scritte". |

## 24 ottobre 2026: ricerca dei fornitori europei, CloudFerro ed evroc

| Scelta | Motivo |
|---|---|
| Nuovo collector CloudFerro: legge le tabelle prezzi ufficiali di quattro cloud (WAW3-1, WAW3-2, WAW4-1 a Varsavia, LCJ1-1 a Łódź), euro senza IVA, prezzo pay-per-use all'ora. Conta solo GPU intere: flavour passthrough il cui nome dà il numero di GPU (h100.2, gpu.h200x4) e flavour condivisi segnati "full" (una L40S o una RTX PRO 6000 intera). Le frazioni (1/2, 1/4, 1/8 di scheda) restano fuori. | Prezzi pubblici di H100 (€6,29), H200 (€7,23), L40S e RTX PRO 6000 da un fornitore sovrano. Mai indovinare quante GPU ha una macchina. |
| La tabella di Francoforte (FRA1-3) di CloudFerro non si legge: elenca gpu.a100 con 40 GB ma non dice se la VM ha una scheda intera. | Si aspetta una conferma di CloudFerro invece di supporre. |
| Nuovo collector evroc (Svezia): "On-demand GPU VM From €8 / hour / GPU" per le NVIDIA B200. "Da €8" è il prezzo on-demand più basso, cioè l'unica quotazione che l'indice prende per fornitore. Il modello si legge dal titolo della pagina (il testo cita la H100 solo per confronto). Prezzo di catalogo valido in Europa perché evroc dichiara che nessun dato esce dall'UE. | Primo prezzo pubblico di B200 da un cloud sovrano oltre ai tre già nel paniere. |
| Nuovi nel registro, senza raccolta per ora: 3DS Outscale (Francia, Dassault Systèmes; sito in manutenzione il 23 ottobre), cloudscale.ch (Svizzera; i prezzi delle RTX PRO 6000 sono calcolati dallo script della pagina, non scritti), Elastx (Svezia; solo prezzi mensili in corone), centron (Germania; prezzo della sola GPU, CPU e memoria a parte senza una VM minima). | Il registro deve elencare tutti i cloud GPU europei con prezzi pubblici, anche quando i prezzi non sono ancora confrontabili. Ognuno ha scritto perché aspetta. Il denominatore della copertura cresce: è voluto (conta tutti i sovrani). |
| Non entrano nel registro: SwissGPU (elettricità fatturata a parte), Hivenet e altri con sole GPU consumer, Cherry Servers (A100 in lista d'attesa), Cleura, flow.swiss (niente GPU a prezzo pubblico), Leaseweb (prezzi orari non trovati), Genesis Cloud (in liquidazione secondo il registro tedesco), i fornitori britannici (fuori dalla regola) e Northern Data. | Solo GPU per l'AI con un prezzo orario on-demand pubblico e comparabile. |
| UpCloud: la pagina prezzi risponde dal PC di Massimo ma dai server di GitHub riceve 403 (Cloudflare). Nessun aggiramento: il buco resta dichiarato e l'allarme parte dopo due giorni. | Da chiedere a UpCloud (lista di accesso o accordo sui dati). |

## 24 ottobre 2026: design 3.2, una home più ordinata

| Scelta | Motivo |
|---|---|
| La home racconta una storia breve: apertura con i prezzi e la Venere di Canova, poi I · dove noleggiare (la mappa, invariata), un riquadro verso l'indice completo, II · come funziona (Rotonda), III · il registro, IV · la strada (serliana), V · contatti. Tabellone, storico e barre dei fornitori restano solo nella pagina Indice, che ora apre con "I · Today". | Massimo: l'apertura è abbastanza intuitiva, "il resto è incasinato"; la mappa andava bene, il problema era l'organizzazione. |
| Il registro è la Biblioteca del Re di Boullée disegnata nel codice come ologramma di punti (navata, volta a cassettoni con lucernario, terrazze di libri, colonnato, grande arco in fondo). Sei libri sono gli ultimi sei fixing: diventano blu quando i sigilli tornano, arancioni quando un numero viene cambiato e la catena si rompe. | Massimo ama gli ologrammi di punti e la biblioteca: la verifica dei sigilli diventa visibile. |
| Una riga in apertura dice cos'è il prodotto: "A daily index for AI compute". | Si deve capire subito che cosa offre il sito. |

## 24 ottobre 2026 (sera): pagina del mercato e sfera armillare

| Scelta | Motivo |
|---|---|
| La pagina Indice diventa "The market", in stile trading: a sinistra la lista degli indici (valore, variazione, mini-grafico), a destra il grafico a candele del giorno con mirino, intervalli 5D/1M/3M/All, confronto sovrano/USA e le quotazioni come "volumi". Una candela: corpo dal fixing del giorno prima a quello del giorno, stoppino dalla quotazione più bassa alla più alta del paniere (`site.daily_bars`, dai fixing sigillati). | Massimo: una parte del sito dedicata ai grafici del prezzo nel tempo, tipo trading, unita alla pagina dell'indice. |
| Tolti dal sito la tabella "Sources", le note "come leggiamo i prezzi", il link alla fonte nei profili, la matrice dei prezzi per fornitore e la sezione dei download. Il registro e i dati restano nel repository. | Massimo: i dati sui fornitori e sul modo di raccoglierli sono proprietari, il sito non deve renderli espliciti. |
| La copertura dei fornitori sovrani è una sfera armillare olografica: ogni fornitore è una stella posta nel cielo secondo la sua sede; accesa se pubblica un prezzo di GPU frontier, pallida se pubblica prezzi senza GPU frontier, anello vuoto se non pubblica prezzi. Passando sopra una stella se ne legge il nome, cliccando si apre il profilo. | Mostrare dati simili in modo meno esplicito, più interattivo e classico-moderno. |
| Il meandro greco del piè di pagina diventa un circuito su cui corre una luce; le colonne del logo "respirano" al passaggio del mouse. | Piccole interazioni classico-moderno. |

## 24 ottobre 2026 (sera): fornitori trovati sui siti di confronto

| Scelta | Motivo |
|---|---|
| Cercati nuovi fornitori sovrani sui siti di confronto dei prezzi GPU che usano i concorrenti (getdeploying.com, gpus.io, computeprices.com, flopper.io, vpsbenchmarks.com) e verificati sulle pagine dei fornitori stessi. Nel registro 7 nuovi: Beyond.pl (Polonia, gruppo Kulczyk), Trooper.AI (Germania), Hostinger (sede a Cipro, controllo lituano), Hexabyte (Svezia), SwissGPU (Lugano), Green AI Cloud (Svezia) e Impossible Cloud (Amburgo). Totale 40: 30 sovrani, 5 in revisione, 5 non sovrani. | I concorrenti leggono le stesse fonti pubbliche (pagine prezzi e API dei fornitori); i loro elenchi servono a scoprire nomi, mai come fonte di un prezzo. |
| Nessuno dei nuovi ha un prezzo che l'indice può già leggere: Beyond.pl, Green AI Cloud e Impossible Cloud pubblicano solo prezzi con contratto (riservati); Hostinger non dice in che paese sono le GPU; Trooper.AI non dice se l'IVA è inclusa né il paese di ogni server; SwissGPU fa pagare l'elettricità a parte (CHF 0,30/kWh); Hexabyte ha le L4 in lista d'attesa. Ognuno ha la sua nota nel registro. | Regola 2: niente prezzi indovinati o resi confrontabili con ipotesi. |
| Green AI Cloud è "in revisione": l'8 ottobre 2026 ha firmato la fusione con Pioneer Acquisition I Corp, che si trasferisce nel Delaware; dopo la chiusura (prevista nel secondo trimestre 2027) sarebbe controllata da una società americana. Impossible Cloud è "in revisione" perché le quote dei soci (tra cui Protocol Labs, americana) non sono pubbliche. | Fatti sul controllo contestati o sconosciuti = in revisione (regola sovereignty/1). |
| Hikube ora pubblica i prezzi delle GPU (CHF al mese per scheda, ad ore = mese ÷ 730), ma la GPU si aggiunge a una VM pagata a parte, come centron. Sesterce ora pubblica prezzi a richiesta, ma di capacità rivenduta da altri cloud con nome nascosto (le immagini citano Shadeform, un marketplace americano). Entrambi restano "planned". | Servono due regole che spettano a Massimo: come contare GPU + VM minima (Hikube, centron), e se la capacità rivenduta di un operatore sconosciuto può essere sovrana (Sesterce). |
| Genesis Cloud (Germania) non è nel registro: il sito non risponde (errore 522) e un concorrente scrive che la società è in liquidazione. | Da ricontrollare più avanti. |

## 24 ottobre 2026 (sera): grafico a linea e meccanismo di Anticitera

| Scelta | Motivo |
|---|---|
| Il grafico della pagina "The market" diventa una linea: un punto per fixing, scala da zero, sotto ogni punto una colonna di luce alta quanto il prezzo (un colonnato sotto il suo architrave). Tratteggiata la linea dell'altro paniere; un giorno senza fixing resta vuoto. Passando sopra un giorno: valore, variazione, quotazioni, rapporto con l'altro paniere e cosa è cambiato nel paniere (losanga d'oro); sotto il grafico gli "Annals" elencano questi cambiamenti. Il dato è `days` in `site.py` (`index_days`), al posto delle candele (`ohlc`). | Massimo: le candele non sono intuitive. La scala da zero rende onesta l'altezza delle colonne e mostra subito quanto costano di più gli iperscaler USA. |
| "Behind today's price" apre con il meccanismo di Anticitera (il più antico computer conosciuto, greco) disegnato in punti di luce: ogni ruota è la quotazione di un cloud, con area proporzionale al prezzo, le ruote di ogni paniere ordinate dalla più economica; la ruota d'oro in mezzo è la mediana; un filo di luce porta ogni ruota al suo prezzo sulla scala in euro. Trascinando si girano le ruote. Le liste delle quotazioni restano, chiuse sotto "All N quotes". | Nuova idea classico-moderno chiesta da Massimo: Europa, calcolo e AI in un solo oggetto, meno tabelle in vista. |

## 27 ottobre 2026: pronti per un dominio proprio

| Scelta | Motivo |
|---|---|
| `site/site.yaml` ha un nuovo campo `custom_domain` (vuoto). Quando è pieno, `compeu build` scrive `dist/CNAME` e ogni link del sito (canonical, sitemap, robots.txt, og:image) usa quel dominio al posto di `federpoletti-debug.github.io`. Un solo campo da riempire quando il dominio è pronto. | Massimo: "il sito deve essere pubblicato al dominio giusto". Comprare il dominio e puntare il DNS a GitHub Pages resta suo (account, pagamento); il codice ora è pronto appena lo è lui. |

## 27 ottobre 2026: indirizzo di contatto vero

| Scelta | Motivo |
|---|---|
| `site.yaml` ha ora `contact: "poletf@usi.ch"`. Il bottone "Contact" della pagina iniziale legge quell'indirizzo (`D.site.contact`) e diventa un vero `mailto:`, invece del segnaposto `[CONTACT EMAIL]`. | Massimo: "il sito deve essere pronto per gli investitori". Era l'ultimo segnaposto visibile sul sito. |

## 15 dicembre 2026: il sito presenta il broker

| Scelta | Motivo |
|---|---|
| Il sito ora presenta CompEU come broker: in apertura "GPUs your compliance can say yes to", da tre a cinque offerte in 48 ore lavorative da cloud che l'Europa controlla, gratis per il cliente perché la commissione la paga il fornitore. L'indice e il registro restano, come vetrina del servizio ("Every offer we bring is priced against this record"). | Massimo: "il sito è molto diverso da quello che è il progetto". Il progetto è un broker pagato dai fornitori; l'indice è lo strumento che lo rende credibile. Il design resta lo stesso (Europa classica di notte, ologrammi). |
| Tre pagine nuove: How it works (`Service.dc.html`, `/how-it-works/`), Partners (`/partners/`), Free compute (`/free-compute/`). Nella testata entra solo "How it works"; Partners e Free compute stanno nel piè di pagina e nei link delle pagine. | Testata corta; le pagine secondarie si trovano dove servono. |
| How it works: il Mercato di Traiano in punti di luce. Ogni bottega è un cloud sovrano del registro. Il lettore sceglie GPU, regione, numero di GPU e mesi; le botteghe si accendono con i prezzi pubblici dell'ultimo fixing; le cinque più economiche formano la shortlist (numeri romani I–V), il lettore ne aggiunge o toglie cliccando, e "Request these offers" apre un'email già compilata. Il costo è stimato al prezzo pubblico più basso della shortlist × GPU × mesi × 730 ore, accanto allo stesso calcolo all'indice USA. | Massimo: "inventa qualcosa di creativo, nuovo stile ologrammi, interattivo". Mostra il servizio al lavoro con soli prezzi pubblici: chi non pubblica un prezzo appare "on request", mai un prezzo stimato (regola 2). |
| Partners: la Stoà di Attalo, una colonna per ogni fornitore del registro nei colori dello stato; passando sopra se ne legge il nome, cliccando si apre il profilo. Free compute: il Pantheon con il fascio di luce che entra dall'oculo. | Stessa idea: i dati diventano architettura classica in punti di luce. |
| Attorno agli ologrammi un "HUD": angoli d'oro, coordinate e date in carattere mono, e sotto un quadrante di proiezione con gli otto venti di Vitruvio (De architectura I.6) e una luce che gira. Niente numeri romani sul quadrante, per non confonderli con quelli della shortlist. | Mix classico-futuristico chiesto da Massimo. |
| Free compute elenca dove chiedere GPU gratis: le tre modalità delle AI Factories EuroHPC (Playground, Fast Lane, Large Scale), HEARTS (antenna svizzera, CSCS Lugano) e IT4LIA (Bologna), con il link alla fonte e la data del controllo (15 dicembre 2026); ricorda che la Svizzera è di nuovo in EuroHPC dall'11 novembre 2025. | Una start-up che ha diritto al calcolo gratuito deve cominciare da lì; CompEU serve per il contratto quando le ore gratuite finiscono. Onestà prima della vendita. |
| La pagina How it works pubblica le fee: commissione del fornitore 3–5% sui contratti grandi e 10–15% sui piccoli, dossier di sovranità CHF 3.000–5.000, monitoraggio CHF 3.000–8.000 l'anno, success fee 1–3% solo per capacità scarsa. Non pubblica la quota dei partner, le soglie di clienti né il programma IGNITE. | "One fee, written in every offer" è la promessa di neutralità; i numeri sono quelli del documento di progetto. Quota partner e soglie sono scelte commerciali di Massimo: le decide lui se renderle pubbliche. |
| Nei profili dei fornitori due righe nuove: "Data centres" (i paesi dei siti del registro) e "Certified". Le certificazioni vengono da un campo facoltativo `labels` in `registry/providers.yaml` (schema, servizio, link alla prova) e si pubblicano solo con il link. Oggi nessuna è verificata, quindi il profilo dice "Checked with every offer". | Nessuna certificazione senza una prova pubblica. |
| La strada in tre aperture: I il broker (adesso), II contratti legati all'indice (quando abbastanza contratti passano dal broker), III dati e finanza con un partner autorizzato (FinIA, MiFID II, BMR). La nota del piè di pagina dice che l'indice non è un benchmark per strumenti finanziari. | Le fasi 2 e 3 restano roadmap da non costruire (vedi CLAUDE.md). |

## 16 dicembre 2026: la domanda nasce dall'AI di tutti i giorni

| Scelta | Motivo |
|---|---|
| La tesi di fondo entra in ogni pagina: le aziende portano l'AI nel lavoro di ogni giorno; ogni compito gira su una GPU, ormai soprattutto per l'inferenza (modelli al lavoro, non in addestramento); quando i dati sono sensibili, la GPU deve rispondere alla legge europea o svizzera. È la domanda che CompEU serve. | Massimo: "aggiungilo ovunque come cosa fondamentale". I dati la confermano: Eurostat (15 dicembre 2026) dice che nel 2026 il 32,5% delle imprese UE con almeno 10 addetti ha usato l'AI (20,0% nel 2025, 13,5% nel 2024), il 70,8% delle grandi. |
| Frase scelta: "AI is now part of daily work", mai "every company". | Il dato dice una impresa su tre, sette su dieci tra le grandi. In Svizzera sei su dieci (sondaggio UBS su 2.500 aziende, maggio 2026), ma quasi un terzo non usa l'AI e non pensa di farlo. "Tutte" sarebbe falso. |
| Home: nuova sezione "I · Why now" subito dopo l'apertura. A destra un colonnato interattivo: 20 colonne, ognuna il 5% delle imprese UE, accese quelle che usano l'AI; bottoni 2024, 2025, 2026 e grandi imprese 2026; la prima volta che entra nello schermo si accende da solo anno dopo anno (fermo con "riduci movimento"). A sinistra la catena Companies → Compute → Sovereignty: 1 su 3; 2/3 del calcolo AI in inferenza nel 2026 (previsione Deloitte, scritto "a forecast"); 55% di chi ha rinunciato all'AI cita la protezione dei dati (Eurostat 2026). Le altre sezioni scalano a II–VI. | Stesso linguaggio del tempio della pagina Why (ogni colonna un 5%), qui con i dati della domanda. Fonti linkate sotto la sezione. |
| Why: nuova sezione "I · Demand" prima di "Dependence": 32,5% UE; 6 su 10 in Svizzera (UBS); 55% protezione dati; 61% dei responsabili IT dell'Europa occidentale si affiderà di più a cloud locali per la geopolitica (Gartner, novembre 2025). I numeri sul controllo dei dati sono in blu. Le altre sezioni scalano a II–VIII. | La pagina parte dal perché servono GPU e arriva a di chi sono. |
| Frasi brevi nelle altre pagine: How it works (chi è il cliente), Partners (apertura e sezione fornitori), Index ("compute a daily cost"), Method ("who controls the cloud?"), Free compute (quando l'AI entra nel lavoro di qualcuno serve calcolo stabile), piè di pagina di tutte le pagine, descrizioni di Home e Why, README. | "Ovunque", senza allungare le pagine. |
| Sfumatura da tenere a mente: la maggior parte delle aziende compra AI già pronta (Eurostat 2026: il 64,1% di chi usa l'AI usa software chiuso, gratis o a pagamento; per il 30,8% lo sviluppa un fornitore esterno). La loro domanda di GPU passa quindi dai fornitori di software e dai modelli in cloud. I clienti diretti di CompEU restano chi fa girare i modelli: software house AI, aziende regolate, settore pubblico. | La tesi è vera alla radice, ma chi firma il contratto GPU è spesso il fornitore dell'azienda. How it works lo dice già: "AI vendors" è il primo tipo di cliente. |

## 16 dicembre 2026: giorno e notte

| Scelta | Motivo |
|---|---|
| Il sito alterna sezioni scure e sezioni chiare color travertino (`#F1ECE3`, con una grana di pietra appena visibile). Gli ologrammi restano tutti sul buio; le sezioni di testo, numeri e tabelle passano al chiaro. | Massimo: "migliora design sito, non mi piace". Tutto nero, pagina dopo pagina, stancava e rendeva il testo piccolo difficile da leggere. Un museo: sale illuminate per leggere, vetrine al buio per gli ologrammi. Il chiaro parla anche a banche e assicurazioni, che comprano fiducia. |
| Sezioni chiare: Home "Why now" e "Request offers"; Why la citazione di Bodin con "Demand", "Control" con "From Bodin to the first fixing", "Our answer"; How it works "What you get" con "Dossier", "Who it is for" con "Request offers"; Partners integratori con studi legali, "Partner with us"; Free compute le due sezioni dopo l'apertura; Index l'invito finale; Method le tre sezioni dopo "Who is sovereign". | Sezioni vicine dello stesso colore formano una fascia unica, così il ritmo resta largo e non a righe. Ogni pagina finisce sul chiaro, poi il piè di pagina scuro. |
| Una palette `DAY` accanto a `C` in ogni pagina, con gli stessi nomi: inchiostro `#17181D`, testo `#3A3934`, bronzo `#7A5B23` al posto dell'oro, lapislazzuli `#1F4E96` al posto dell'azzurro, arancio `#B8461A`. Nelle sezioni chiare i colori in linea sono tradotti uno a uno; i bottoni e le parti calcolate (catena di controllo, tappe, i sette passi del metodo, versioni, servizi, colonnato della domanda) usano `DAY`. | Contrasto almeno AA anche per i testi piccoli; nessun testo chiaro resta su fondo chiaro (controllato con Playwright su tutte le pagine, a 1440 e 390 px). |
| Il colonnato della domanda diventa marmo su travertino: colonne accese in marmo con capitelli dorati, spente come colonne fantasma. | Sul chiaro le colonne sembrano costruite e non barre di un grafico. |
| Barra in alto più opaca (95%), spazio sopra il meandro del piè di pagina, didascalia della Biblioteca di Boullée che va a capo dentro lo schermo su telefono. | Sopra le sezioni chiare la barra trasparente diventava grigia; il meandro toccava il bordo della sezione chiara; su telefono la didascalia usciva a sinistra. |

## 16 dicembre 2026: raccolta affidabile

| Decisione | Perché |
|---|---|
| Il lavoro quotidiano parte ogni 3 ore dalle 05:20 UTC; un primo passo guarda il ledger e si ferma se la raccolta di oggi c'è già. | GitHub ha avviato le raccolte da 5 a 20 ore in ritardo (ottobre-dicembre 2026). Il 2 e il 15 dicembre sono rimasti senza dati, il 16 ne ha avuti due. |
| Il lavoro legge sempre la punta di `main` e fa `git pull --rebase` prima del push. | Un avvio in coda vedeva il ledger vecchio e avrebbe raccolto due volte; un nostro commit durante la raccolta faceva fallire il push. |
| Se la BCE non risponde, la giornata continua con l'ultimo tasso salvato (come nel weekend; la data del tasso resta su ogni conversione, oltre 6 giorni si rifiuta). | Il 15 novembre un 503 della BCE ha fermato tutta la raccolta. |
| Una sola issue "Sources failing", riscritta ogni giorno e chiusa quando tutto torna a funzionare. | Il bot apriva una issue nuova al giorno: 40 issue uguali in sei settimane. |

## 16 dicembre 2026 (sera): tutto scuro, ologrammi su proiettore, testi corti

| Decisione | Perché |
|---|---|
| Tolte le sezioni chiare color travertino: il sito torna tutto scuro. | A Massimo il design non piaceva; gli ologrammi rendono solo sul buio. |
| Motore degli ologrammi v2, uguale in tutte le pagine: punti con alone, linee di proiezione, lato lontano più scuro e blu, base-proiettore con anelli e particelle che salgono, la forma "stampata" dal basso, parallasse col mouse, onda di luce al clic. | Richiesta: ologrammi 3D, interattivi, classici, "esteticamente incredibili". Le pagine chiamano le stesse funzioni con le stesse opzioni: nulla si rompe. |
| Testi tagliati su tutte le pagine (titolo, una riga, numeri). Tolta dalla home la sezione sulla roadmap. | "Troppe scritte esplicite del progetto", "scritte troppo lunghe". La roadmap è un piano interno, non serve al cliente. |
| Riferimenti classici resi leggibili: didascalie in stile museo; venti latini della bussola diventati N, NE, E...; anni romani in cifre; Bodin tradotto in una frase. | "Il riferimento classico all'Europa non si capisce". |
| Nuova sezione "IV · Sources" nella pagina Index: una tessera per ogni fonte di prezzo con lo stato dell'ultima lettura, quanti prezzi, quando, API o pagina, e da quando è ferma se fallisce ("the page changed", "the site blocks our robot", "no answer"). Nell'eroe della home: "15 of 17 sources read", con il link. | "Controlla ogni fonte, rendi tutto chiaro sul sito". Prima un guasto (CloudFerro dal 2 novembre, evroc dal 30 ottobre) era visibile solo nel ledger. |
| I dati di anteprima (`const D`) delle tavole sono stati aggiornati ai dati del 16 dicembre. | Il canvas mostrava ancora il 27 ottobre; il sito pubblicato invece li riceve freschi a ogni build. |
| Scaleway: "RTX6000-Blackwell" (96 GB) è la RTX PRO 6000 e "RTX4500-Blackwell" (32 GB) la RTX PRO 4500; le espressioni di `registry/gpus.yaml` ora accettano il trattino. | Scartate ogni giorno come "GPU name not in registry": la memoria nel catalogo Scaleway conferma il modello, non è un'ipotesi. Azure (taglie RTXPRO6000BSE_v6) e AWS (g7e, gr6) restano fuori finché non si legge nei documenti quante GPU ha ogni taglia. |
| CloudFerro (dal 2 novembre) ed evroc (dal 30 ottobre) restano non letti: le pagine sono cambiate e da questa sessione i loro siti non si raggiungono. Il sito lo dice nella sezione Sources. | Riparare un parser senza vedere la pagina vorrebbe dire indovinare. |

| La copertura "9 of 32" conta il paniere sovrano, cioè i 30 cloud sovrani più i 2 under review ammessi con una decisione scritta. Il sito ora dice "clouds in the sovereign basket" (indice) e "clouds in our sovereign index" (Why), non "sovereign clouds". | Altrimenti la home (30 sovrani su 40) e la pagina Why (32) sembravano contraddirsi. |

## 16 dicembre 2026 (notte): fonti riparate e nuove

| Decisione | Perché |
|---|---|
| CloudFerro: una sola pagina, https://www.cloudferro.com/pricing/, con una scheda per cloud (`data-tab-label`). Si leggono solo le tabelle della sezione "Virtual Machines with GPU" di WAW3-1, WAW3-2, WAW4-1 e LCJ1-1. "Passthrough" ora si riconosce solo dalla colonna "Virtual" = "no"; `gpu.rtx_pro_6000x8` conta come 8 RTX PRO 6000. Francoforte resta fuori. | Le vecchie pagine per cloud rimandano a quella unica: dal 2 novembre il collector non trovava tabelle. FRA1-3 non dice se la A100 è intera; l'intestazione di FRA1-2 è spezzata su due righe. |
| evroc: prezzi dall'API pubblica https://api.billing.evroc.com/api/v1/public/pricing (quella del calcolatore del sito), numero di GPU per taglia dalla tabella dei profili nella documentazione ufficiale. Valuta euro: l'API non la scrive, ma il calcolatore stampa gli stessi numeri con "€". Una taglia senza riga nella documentazione (gn-rtx6000.s) resta fuori e va nelle note del run. | La pagina della campagna ora rimanda alla pagina GPU VM, che non scrive più il prezzo nel testo. Il numero di GPU non si deduce dal prezzo (16 € = 2 × 8 €): si legge nei documenti. |
| STACKIT: nuovo collector dall'API pubblica del calcolatore (https://pim.api.stackit.cloud/v1/skus), euro all'ora, regione eu01 (Heilbronn). Il modello viene dalla generazione del flavour, come scritto nella documentazione dei machine type: n1 A100 80 GB, n2 L40S, n3 H100. La variante H100 (HGX o NVL) non si registra. | La documentazione ora dice quale GPU c'è in ogni generazione: il motivo del blocco è caduto. Le due pagine STACKIT danno varianti diverse per n3, quindi resta solo "H100". Il PDF non serve: l'API ha gli stessi prezzi. |
| Open Telekom Cloud: nuovo collector dall'API dei prezzi (`?serviceName=gpu`). Solo i prezzi "Open Linux" (gli altri sistemi aggiungono una licenza) e solo GPU intere. Siti: eu-de a Biere (gemello di Magdeburgo), eu-nl ad Amsterdam. | L'API ora elenca i flavour GPU, con H100 (p5s) e H100 NVL (p5e) a Biere/Magdeburgo. |
| 3DS Outscale, centron, Hikube: niente collector. Danno un prezzo orario della sola GPU; vCPU e memoria della VM si pagano a parte. | È la regola aperta "GPU venduta a parte dalla VM": decide Massimo. Outscale ha prezzi chiari (H100 €4,00 l'ora in eu-west-2, €4,80 nella regione SecNumCloud). |
| Gcore, Hostinger, Trooper.AI: niente collector. Gcore e Hostinger non dicono in quale regione vale il prezzo; Trooper.AI non dice se l'IVA è inclusa né dove gira ogni modello. | Un prezzo senza luogo non si può mettere nel paniere europeo. |
| Elastx (solo mensile), SwissGPU (elettricità a parte), Sesterce (capacità rivenduta), Hexabyte (lista d'attesa), cloudscale (prezzo calcolato nello script): niente collector, note aggiornate con la data. | Servono regole di metodo (mensile → orario, energia a consumo, rivendita) o dati che non ci sono. |
| AWS: g7 = RTX PRO 4500, g7e = RTX PRO 6000 Server, gr6 = L4, dalla pagina ufficiale https://docs.aws.amazon.com/ec2/latest/instancetypes/ac.html (il numero di GPU lo dà già la colonna "GPU" del listino, uguale alla pagina). g6f e gr6f danno da 1/8 a 1/2 di L4: saltate. | La pagina AWS dice modello e numero di GPU di ogni taglia. Le frazioni non sono GPU intere. |
| Azure: RTX PRO 6000 BSE v6 solo per le taglie con GPU intere (NC144ds/lds_xl = 1, NC288ds/lds_xl = 2); 24, 36 e 72 vCPU sono 1/4 o 1/2 di GPU, saltate. Le altre taglie del listino (16, 32, 64, 128 vCPU e oltre 288) non sono nella pagina ufficiale e restano segnalate. NVads V710 v5: GPU AMD per desktop virtuali, saltate. NC A10 v4: nessuna pagina ufficiale trovata, restano segnalate. | Fonte: https://learn.microsoft.com/en-us/azure/virtual-machines/sizes/gpu-accelerated/nc-rtxpro6000-bse-v6-series e .../nvadsv710-v5-series. Nessun numero di GPU dedotto dal nome o dal prezzo. |

## 16 dicembre 2026 (notte): l'ologramma della home rappresenta CompEU

| Decisione | Perché |
|---|---|
| La Venere di Canova lascia la home a un tempio greco costruito su un chip GPU: piedini sui quattro lati, circuiti che portano al tempio, il die (una griglia) al centro, colonne fatte di rocchi come unità di un rack, ognuno con una spia. Didascalia: "A Greek temple on a GPU chip". | Massimo ha chiesto un ologramma che rappresenti il progetto, con il calcolo sempre legato al classico. Il tempio dice Europa; il chip dice calcolo; insieme dicono calcolo europeo. |
| Ogni 5 secondi una luce entra dai piedini, corre sui circuiti, accende il die, sale le colonne e finisce sul frontone. Con "riduci movimento" la luce non corre e le spie restano accese. | Mostra il servizio senza parole: il calcolo entra nel tempio. |
| Il pulsante "Temple / Prices" resta: le colonne del tempio diventano le colonne dei prezzi (sovrani blu, USA arancio). | Lega l'immagine ai dati del business: lo stesso H100 costa 2,44 volte tanto sui cloud USA. |
| Il motore v3 (gruppi 20, 30, 40) è copiato in tutte e 7 le pagine, anche se oggi lo usa solo la home. | Il motore resta identico ovunque, come da regola. |

## 17 dicembre 2026: difendibilità e partner

| Scelta | Motivo |
|---|---|
| Il fossato di CompEU sono i prezzi conclusi degli affari, non il codice né i prezzi di listino. Tesi, regole e tappe in `docs/difendibilita.md`; documento completo (privato) https://claude.ai/artifact/MkHJyfECZA5KvdGYyNeG79. | Massimo: "più transazioni private hai, più fai l'indice". Codice, metodo e listini si copiano in settimane; i prezzi conclusi li vede solo chi media gli affari. |
| L'indice giornaliero resta solo su prezzi pubblici. I prezzi conclusi formeranno un secondo indice, separato: aggregato, anonimo, ritardato, con regole pubblicate prima del primo valore. | Tenere i prezzi degli affari fuori dall'indice pubblico protegge la neutralità e la riservatezza dei clienti. Le linee guida UE sugli scambi di informazioni trattano meglio i dati aggregati e vecchi. |
| Ogni accordo con un provider chiede una clausola dati (prezzo concluso, durata, quantità, GPU) e offre in cambio il rapporto sull'indice delle transazioni ("dai per ricevere"). | È il modo più rapido per far crescere i dati senza pagarli; Glassdoor usa lo stesso schema dal 2008. |
| I prezzi conclusi non entrano mai in questo repository, che è pubblico. | Sono dati riservati dei clienti e dei provider. |
| Sito: una riga in "IV · The record" della home, regola IV di How it works, la scheda "List prices" dei limiti in Method, un quinto termine per i provider in Partners. Testi corti, in inglese, al futuro dove la cosa non esiste ancora. Aggiornate anche le tappe I e II della strada nei dati della home, che però la home non mostra più dal 16 dicembre. | Massimo: "aggiungilo ovunque". Nessuna nuova sezione: la tesi entra nei punti che parlano già di prezzi, regole e provider. |
| Numeri dei cancelli, analisi dei concorrenti e lista dei partner restano nei documenti privati. | Il repository è pubblico: un concorrente non deve leggere i nostri obiettivi né chi contattiamo. |
| Lista dei provider che pagano chi porta clienti (privata): https://claude.ai/artifact/G3r52jZvXRdGuzhogjbBiL. Priorità Alta = sovrano che paga e vende GPU in Europa o in Svizzera; Media = canale senza tariffa, crediti o prezzi nell'indice senza programma; Bassa = nessun programma e nessun prezzo nell'indice. | Una regola scritta evita di scegliere i partner a sensazione. Percentuali e condizioni vengono dalla ricerca web e vanno confermate dal provider prima di firmare. |

## 17 dicembre 2026 (sera): opere scelte per la sezione, sito più chiaro, difese nuove

| Scelta | Motivo |
|---|---|
| Ogni opera è legata alla sua sezione. Home, «III · How it works»: un acquedotto romano a tre ordini porta una corrente di luce da rack di computer su una collina a una vasca sull'altra; il tratto acceso è il passo scelto, e un clic passa al successivo. Prima c'era la Rotonda di Palladio. | Massimo: "ogni opera usata deve essere contestualizzata alla sezione". L'acquedotto porta una risorsa da dove c'è a dove serve, in quattro tratti come i quattro passi. |
| Index, apertura: la Torre dei Venti di Atene, orologio pubblico del mercato antico, al posto della Venere di Thorvaldsen. Le meridiane sono circuiti dove la luce scorre come un'ombra; un clic la trasforma nei fixing di oggi. | L'indice è lo strumento pubblico del mercato, ogni giorno alla stessa ora, come la torre. |
| Why, «VIII · Our answer»: una bilancia romana, con una GPU su un piatto e monete sull'altro, al posto dell'immagine di Newton. | La risposta di CompEU è pesare e verificare prima di comprare. |
| Method, prima di «III · Versions»: tavole di legge su un muro, una per versione delle regole, con due sagome vuote per le prossime, al posto dell'incisione di Piranesi. Passando sopra una tavola, si accende e dice cosa stabilisce e se è in vigore. | Una regola nuova va su una tavola nuova e le vecchie restano: è la regola dello storico. |
| Didascalie meno esplicite: sotto le immagini niente nomi di artisti, opere, luoghi o date, solo istruzioni brevi ("Drag to turn it. Click it for today's prices."). Il piè di pagina dice solo da dove vengono le immagini; il README le elenca. | Massimo: "rendi meno esplicite descrizioni opere d'arte". |
| Tabella della home: colonna "Change" e una croce † quando il paniere è cambiato; sotto, una riga dice quali cloud sono entrati. Lo stesso segno nel ticker e nel grafico di Index. | Il 17 dicembre l'H100 sovrano è passato da 3,01 a 4,20 euro (+39,8%) perché sono entrati tre provider, non perché i prezzi siano saliti. Senza il segno il dato inganna. |
| Etichette in chiaro: "H100 · Sovereign" invece di "CSX-H100" nel ticker e nelle tavole del registro; "13 of 32 clouds" invece di "13/32"; la data "Prices of …" nell'intestazione porta all'indice. | Il sito deve essere leggibile da chi arriva la prima volta. |
| Sul telefono i prezzi vengono subito sotto il titolo della home, la statua dopo. | Su uno schermo stretto la statua spingeva i prezzi sotto la piega. |
| Difese nuove nel documento privato: marca temporale esterna, licenza d'uso dell'indice, diritto sulla banca dati, marchi, contratto tipo, dossier nel formato DORA, accordi quadro, archivio delle offerte. In `docs/difendibilita.md` solo la parte pubblica: diritto sulla banca dati e marchi restano privati. | Massimo: "se hai altre idee circa difendibilità aggiungile". La strategia legale non va mostrata ai concorrenti. |
| Il repository resta senza file di licenza. | È una scelta legale di Massimo, da fare con un legale insieme alla licenza d'uso dell'indice. |

## 19 dicembre 2026: GPU venduta a parte dalla VM

| Decisione | Perché |
|---|---|
| Massimo sceglie di aspettare: 3DS Outscale, centron e Hikube restano fuori dall'indice finché il fornitore non dichiara una macchina minima per ogni GPU. Nessuna "macchina standard" scelta da noi. | Il prezzo della sola GPU (es. Outscale H100 €4,00 l'ora) senza processori e memoria (circa €0,59 l'ora in più per 8 vCPU e 64 GB) farebbe sembrare il fornitore più economico; una macchina scelta da noi sarebbe una nostra ipotesi, non un prezzo pubblicato. |

## 19 dicembre 2026: Google Cloud

| Decisione | Perché |
|---|---|
| Collector Google Cloud dalla Cloud Billing Catalog API, prezzi in USD (convertiti con la BCE, come AWS e Azure). La chiave è il secret GitHub `GOOGLE_API_KEY`, mai nel repository. | Massimo ha creato la chiave. Il repository è pubblico. |
| Il prezzo di una macchina = GPU + vCPU × prezzo del core + GB × prezzo della memoria, con la forma della macchina presa dalla documentazione (a3-highgpu-1g: 1 H100, 26 vCPU, 234 GB). A4 (B200) ha un prezzo per "gpu slice" con vCPU e memoria inclusi. | Google fattura così ogni macchina predefinita ("each vCPU and each GB of memory is billed separately"). Non è la regola sospesa della "GPU venduta a parte": qui il fornitore dichiara la macchina esatta, come chiede la decisione di oggi. |
| Solo le regioni dove la pagina ufficiale di disponibilità elenca la famiglia (A3 High in BE, GB, DE, NL, FR; A3 Ultra BE; A2 NL; G2 BE, GB, DE, NL, CH; A4 NL). A3 Mega e A4X non ancora letti. | Il catalogo dà un prezzo anche nelle regioni dove la GPU non esiste: sarebbe un'offerta finta. |

## 19 dicembre 2026: sito pronto per il cliente, SLA di sovranità al centro

| Scelta | Motivo |
|---|---|
| Lo SLA di sovranità è al centro del sito: cinque promesse che il provider firma con il cliente in un allegato al contratto (versione sla/1 dal 19 dicembre 2026). I · Location: dati, backup e accessi degli amministratori restano nell'UE o in Svizzera, spostarli richiede il consenso scritto. II · Control: il provider e ogni proprietario sopra di lui restano sotto controllo UE o svizzero, un cambio di controllo è annunciato prima. III · Law: i dati escono solo secondo il diritto UE o svizzero, ogni altra richiesta è rifiutata dove la legge lo permette e comunicata al cliente. IV · Audit: accesso, documenti e certificati per il cliente, il suo revisore e la sua autorità. V · Exit: se una promessa salta, il cliente esce senza penale e riprende i dati in un formato aperto. | Richiesta di Massimo: enfatizzare lo SLA di sovranità. È ciò che un cliente regolato compra davvero: una garanzia scritta, non solo un prezzo. |
| Le clausole seguono i termini che DORA (regolamento UE 2022/2554, art. 30) chiede nei contratti con i fornitori IT: luoghi dei dati e preavviso dei cambi, accesso e audit, uscita e restituzione dei dati. La promessa III riprende l'idea dell'art. 48 del GDPR (ordini di autorità extra UE validi solo con un accordo internazionale). | Un responsabile compliance riconosce le clausole: non sono parole nuove da spiegare. |
| CompEU verifica le cinque promesse prima della firma e, con il monitoraggio, dopo. Se un provider cambia una clausola, l'offerta lo dice prima della scelta. Il sito aggiunge: "Your lawyer reviews the final contract." | CompEU non firma per il provider e non dà consulenza legale: nessuna promessa che non possa mantenere. |
| Home: «I · The sovereignty SLA» subito dopo l'apertura, disegnato come un tempio di cinque colonne (frontone "SOVEREIGNTY · SLA", fregio "Checked before you sign · watched after"). Passando o cliccando su una colonna, si accende di luce blu con una banda che sale, e sotto compaiono la clausola e come la verifichiamo. Sul telefono le colonne diventano cinque schede con la clausola intera. In How it works lo SLA è un allegato completo ("Annex S"), con promessa, testo del contratto e verifica per ogni punto. | Classico e futurista insieme, come il resto del sito; sul telefono il testo vince sul disegno. |
| Richiesta d'offerta come modulo nella pagina How it works («VIII · Request offers»): GPU, numero (anche un numero libero), mesi, avvio, regione, tipo di dati, società, nome, email, note. La richiesta si compone a destra mentre si sceglie; "Send by email" apre la mail già scritta, "Copy the text" la copia per chi non ha un programma di posta. Il configuratore in alto e il modulo condividono le scelte. Tutti i bottoni "Request offers" del sito portano qui. | Prima c'era un link mailto con righe vuote: senza programma di posta non funzionava, e il cliente non sapeva cosa scrivere. |
| Il modulo non ha un server: il sito resta statico, senza cookie né tracciamento (verificato: nessuna richiesta a terzi, zero cookie). | Salvare le richieste su un server vuol dire un servizio esterno e un'informativa privacy: è una scelta di Massimo. |
| Home riordinata per il cliente: apertura, SLA, come funziona, dove noleggiare, perché ora, registro, richiesta. Nell'apertura tre numeri: 5 promesse in ogni contratto, 2 giorni lavorativi per le offerte, 0 euro per il cliente. I bottoni dell'apertura sono "Request offers" e "The sovereignty SLA". | Il cliente deve capire cosa compra e come chiederlo prima di vedere i dati di mercato. |
| Menu: How it works · Sovereignty SLA · GPU prices · Why sovereignty. "The index" diventa "GPU prices" nel menu; Method resta nel piè di pagina e nella pagina dei prezzi. | Parole del cliente, non del progetto. |
| How it works: "What you get" ha sei voci (lo SLA è gratis, in ogni offerta; la scheda è una pagina per provider; il dossier, a pagamento, è la prova completa per il revisore); domande frequenti in «VII · Questions»; le regole si intitolano "Our rules, in writing". | Tre prodotti di sovranità da distinguere bene. "Rules, not promises" contraddiceva le cinque promesse. |
| Piè di pagina con quattro colonne: Service, Data, Contact (email, modulo, "No cookies, no trackers") e Notice; sotto il logo "Lugano, Switzerland"; in fondo anche "SLA sla/1". | Un sito serio dice chi è, dove, e come contattarlo. Manca l'impressum: servono ragione sociale, indirizzo e numero IDI della società. |
| Difetti corretti: la riga "new method version" compariva il 19 dicembre perché la parola "unchanged" contiene "changed"; su telefoni da 320 px l'intestazione usciva dallo schermo di 43 px; la pagina Why a 1024 px usciva di 94 px (ora i tre riquadri si impilano sotto i 1180 px); la linea dorata sotto la torre di Index usciva dal riquadro. | Controllati con Playwright: 136 link e ancore interni, errori in console, sbordamenti a 320, 360, 390, 768, 820, 1024, 1100, 1180, 1280, 1440 e 1920 px, controlli senza nome, immagini senza testo alternativo. |
| Tempi scritti in un solo modo: "two working days" (due giorni lavorativi) in tutte le pagine, al posto di "48 h", "48 hours" e "48 working hours". | "48 ore lavorative" si può leggere come sei giornate da otto ore; un cliente deve sapere quando aspettarsi le offerte. |
| Altri difetti trovati con un controllo nuovo (testo che esce dal suo riquadro, con le liste aperte, da 320 a 1440 px): nell'apertura della home le intestazioni "Sovereign" e "Change" si sovrapponevano su telefoni da 320 e 360 px (sotto 360 px la colonna della variazione sparisce); nella pagina dei prezzi, aprendo "All 11 quotes" sul telefono, i nomi dei cloud finivano sopra il prezzo di listino (ora il listino va sotto il nome); il sigillo e i due prezzi grandi di Free compute toccavano il bordo a 320 px. | Un difetto visibile su un telefono comune fa sembrare il sito non finito. |

## 19 dicembre 2026 (sera): rifiniture di design e chiarezza

| Scelta | Motivo |
|---|---|
| L'acquedotto di Home «II · How it works» ha una cornice più bassa (480 px invece di 620 su desktop) e uno zoom che segue la forma della cornice (al massimo 1,45). Se il layout cambia la forma (primo disegno, telefono, finestra ridimensionata), l'acquedotto si ricostruisce alla misura giusta. | L'acquedotto è lungo e basso: nella cornice alta galleggiava piccolo; con uno zoom fisso le due estremità uscivano dalla cornice a 1100 px e sul telefono. |
| Grafico dei prezzi: una data dell'asse troppo vicina all'ultima non si scrive. | "18 Dec" e "19 Dec" si sovrapponevano. |
| Tariffe più chiare: "Your price is never above going to the provider direct. Providers sign that." e "3–5% on large contracts, 10–15% on small ones". | "Never above going direct" e "3–5% large" non dicevano di cosa si parla. |
| Tutti i paragrafi evitano una parola sola sull'ultima riga (`p{text-wrap:pretty}`, uguale nelle sette pagine). | Una parola orfana ("you.") fa sembrare il testo trascurato. |

## 19 dicembre 2026 (notte): prova in Bitcoin e dati di ogni giorno

| Scelta | Motivo |
|---|---|
| Ogni giorno, dopo la raccolta, le teste delle due catene (ultimo record di `fixings.jsonl` e di `runs.jsonl`, con numero e hash) vanno in un file di testo in `ledger/anchors/YYYY-MM-DD.txt`; il suo SHA-256 va ai calendari pubblici di OpenTimestamps, che lo scrivono in una transazione Bitcoin. La prova è `YYYY-MM-DD.txt.ots`. | Ogni testa sigilla tutti i record prima di lei: la prova mostra che l'intero registro esisteva a quel blocco, e che nessuno (CompEU compresa) l'ha riscritto dopo. Massimo l'ha chiesto il 19 dicembre ("Aggiungi opentimestamp"). |
| La prova nasce "in attesa" e si completa ore dopo: il controllo orario di GitHub richiede ai calendari le prove della settimana ancora in attesa, le salva, ricostruisce e pubblica il sito. | I calendari mettono in Bitcoin le richieste raccolte ogni poche ore; il sito deve dire il numero del blocco lo stesso giorno. |
| Almeno 2 calendari su 4 devono accettare (come il client ufficiale). Se no, nessun file: il giro dopo riprova. Se un calendario non risponde o la prova non passa il controllo, i dati del giorno si pubblicano lo stesso, senza prova. | La prova si aggiunge ai dati, non li ferma mai. |
| `verify` controlla ogni prova: il file nomina record veri delle catene e la prova è per quel file. Il controllo "il ledger cresce solo" accetta un `.ots` cambiato solo se conserva tutto e aggiunge attestazioni. | Completare una prova riscrive il file; ogni altra modifica è rifiutata. |
| Libreria ufficiale `opentimestamps` 0.5 (di Peter Todd, licenza LGPL-3.0, usata come dipendenza, non copiata). Le prove escono come quelle di `ots stamp` e `ots upgrade`: verificato con `ots info` del client ufficiale. | Codice di riferimento, non un formato fatto in casa. |
| Sul sito: Methodology «IV · Proof» con le prove degli ultimi 7 giorni (giorno, sigillo, blocco Bitcoin con link a mempool.space, file e prova da scaricare) e come controllarle su opentimestamps.org; la riga "In Bitcoin" nel passo VII; sotto il sigillo nella pagina dei prezzi; una riga nel registro della home. "Limits" diventa V. | Il cliente e l'investitore vedono che il registro non si può riscrivere, e possono controllarlo da soli. |
| Controllo dei dati: tutte e 7 le pagine del sito pubblicato mostrano il fixing del giorno (19 dicembre); i numeri scritti a mano sono solo fatti datati (Eurostat, UBS, Synergy) e costanti del servizio (5 promesse, 2 giorni, 0 euro). | Richiesta di Massimo: ogni dato che deve cambiare cambia ogni giorno. |
| Il 15 dicembre non ha prezzi: GitHub ha saltato tutti e sette gli avvii di quel giorno. Ora il lavoro parte ogni ora dalle 05:20 UTC (il primo avvio del giorno raccoglie, gli altri si fermano in pochi secondi). | Un giorno perso è un buco dichiarato nell'indice: più avvii lo rendono improbabile. |
| Avvio manuale con "collect" spento: solo le prove Bitcoin, senza una seconda raccolta. | Per completare o creare una prova senza toccare i prezzi del giorno. |

## 20 dicembre 2026: design e numeri fermi

| Scelta | Motivo |
|---|---|
| Quando un prezzo non cambia, il sito scrive "unchanged": nella lista e nell'intestazione dell'indice, nel suggerimento sul grafico e nel nastro dei prezzi. Prima scriveva "▲ +0.0%". Un movimento piccolo ma vero (di solito il cambio euro/dollaro) mostra due o tre decimali, mai "+0.0%". | Una freccia in su su un prezzo fermo è un dato sbagliato. Il 20 dicembre tutti gli indici erano fermi. |
| Home su telefono: la catena dei sigilli diventa una colonna di tavolette compatte (da circa 1030 a 640 px), con gli stessi dati e la stessa prova "cambia un numero". Indice: le date degli annali restano su una riga. | Meno scorrimento, nessun dato in meno. |
| Methodology, «IV · Proof»: il percorso della prova (sigillo del giorno → OpenTimestamps → Bitcoin), con lo stato vero dell'ultima prova (in un blocco, in attesa, non ancora fatta). | Fa capire in un colpo d'occhio cosa vuol dire "scritto in Bitcoin". |
| Un puntino di stato accanto alla prova Bitcoin: in Methodology, in home sotto la catena dei sigilli e nel riquadro del sigillo dell'indice. Blu fisso quando la prova è in un blocco, oro che pulsa mentre aspetta (fermo se il sistema chiede meno movimento). | Lo stato si legge senza leggere il testo, come la spia «Prices of» in alto. |
| How it works, «Who it is for»: un numero romano in oro su ognuno dei quattro tipi di cliente, e la casella si illumina appena al passaggio del mouse. | Stesso ritmo classico delle cinque promesse dello SLA. |
| How it works, lo SLA: un nuovo ologramma, un portico di cinque colonne, una per promessa. Scegli una colonna (I–V): si illumina, la sua riga nell'allegato si colora e accanto compare la promessa. «What if it breaks?» la fa bruciare e dice cosa succede: puoi andartene senza penale. | Il contratto «sta in piedi» sulle cinque promesse: si capisce senza leggere l'allegato. |
| Home, testi più semplici: «working days to 3–5 checked offers»; il passo IV non ripete più che il fornitore paga (lo dice già il titolo della sezione). | Meno parole, nessuna ripetizione. |
| I dati di esempio nei file di design passano dal 16 al 20 dicembre. Il sito li sostituisce comunque con i dati del giorno. | Il canvas mostra gli stessi numeri del sito, prova Bitcoin compresa. |
