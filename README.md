# BresshSec XFCE · Graphite e Tokyo Night

## Tokyo Night Studio

Finestra GTK con terminale VTE e Zsh. Dal clone in XFCE esegui

~~~sh
sudo apt install -y python3-gi gir1.2-gtk-3.0 gir1.2-vte-2.91 fonts-dejavu-core fastfetch zsh
source ./switch.zsh --install
btpro
~~~

### Terminale predefinito in XFCE

Dopo aver provato btpro, dalla cartella del progetto esegui una volta senza sudo

~~~sh
/usr/bin/python3 default_terminal.py install
~~~

Usa Ctrl+Alt+T, il lanciatore del terminale nel pannello o Tokyo Night Studio nel menu. I comandi personalizzati restano invariati. Le richieste XFCE con comandi da eseguire continuano a usare QTerminal. Mantieni il clone nella stessa posizione. Il backup è in ~/.local/share/bt-terminal/default.json salvo percorsi XDG personalizzati.

Per ripristinare la configurazione precedente esegui

~~~sh
/usr/bin/python3 default_terminal.py restore
~~~

Avvio diretto con /usr/bin/python3 ~/BresshSec-XFCE/studio.py. Mantieni il clone sul disco. La scritta ASCII legge il nome locale di bt (impostalo con python3 terminal.py --brand NOME). Fastfetch e il nome occupano cinque righe scorrevoli. Nelle finestre strette appaiono due righe di testo. Il compositore XFCE permette di vedere lo sfondo sotto la superficie blu al 92% di opacità. Per regolare una singola finestra usa `BT_OPACITY=85 btpro` (da 1 a 100, dove 100 è opaco). I dati sono rilevati all'apertura. Usa btinfo per ristampare la testata e Ctrl+L per pulire lo schermo. Ctrl+Maiusc+C/V copia o incolla, Ctrl+Maiusc+N apre una finestra. Per le icone del prompt sono opzionali fonts-powerline e fonts-font-awesome. Il ramo compare nelle cartelle Git e la durata dopo un secondo. Il profilo bt originale resta disponibile.

## Bressh Terminal

Lo sfondo del profilo bt usa l'82% di trasparenza. Regolalo con `python3 terminal.py --transparency 65` e apri una nuova finestra. Valori da 0 a 95. Serve il compositore XFCE attivo. I nomi brevi restano a blocchi anche se QTerminal comunica una larghezza ridotta durante l'avvio. 

Per cambiare l'avatar del tuo account XFCE usa `python3 avatar.py /percorso/immagine.png` senza sudo. Lo script usa PyGObject, GdkPixbuf, ~/.face e, se presente, AccountsService. Può cambiare anche l'immagine al login. `python3 avatar.py --restore` recupera il backup locale in ~/.local/share/bt-avatar. Il nome utente resta invariato.

Per un banner personale usa `python3 terminal.py --brand NOME` con 1–14 lettere A-Z, poi apri `bt`. Il nome rimane nella configurazione locale dell'utente in `~/.config/bt-terminal/wordmark` o nella directory XDG equivalente. Il profilo mostra un simbolo rosso, il nome in caratteri a blocchi, Fastfetch e un prompt Zsh a segmenti. Su finestre strette usa una versione compatta. Per tornare al banner precedente usa `python3 terminal.py --brand --reset`. Le modifiche valgono per le nuove finestre del profilo.

Con Full attivo, prova il profilo separato da XFCE con `python3 terminal.py`. Non serve sudo. Alla prima apertura verifica il prompt nella nuova finestra. Chiudi la finestra per concludere la prova. Il profilo QTerminal viene creato in una directory temporanea e le modifiche apportate alle preferenze nella finestra separata non vengono salvate in quella standard.

- `source ./switch.zsh --install` rende disponibile il comando `bt` in Zsh se il nome è libero.
- `python3 terminal.py --install` aggiunge **Bressh Terminal** al menu delle applicazioni. `python3 terminal.py --remove` rimuove la voce. Mantieni il clone nel percorso originale.
- Il prompt compatto segue la palette del tema e mostra percorso, branch o commit Git, ambiente Python, host SSH, ora ed eventuali errori. Il timer compare dopo due secondi. Il banner iniziale sostituisce Fastfetch solo in questo profilo.
- Usa JetBrains Mono se presente, altrimenti Cascadia Mono, DejaVu Sans Mono o il monospace di sistema. Scorrimento di 20.000 righe, trasparenza configurabile e margine di 15 px. Per schede singole il menu e la barra delle schede sono nascosti.

Il launcher controlla la sintassi dello script Zsh prima dell'avvio. Per aprire il terminale standard restano disponibili le scorciatoie XFCE esistenti.

## Neon e avvio animato

| Tokyo Night | BresshSec |
|---|---|
| ![B in azzurro e viola](tokyo-boot.gif) | ![B in ambra](bressh-boot.gif) |

Con Full già installato, aggiorna il clone da Zsh:

```zsh
cd ~/BresshSec-XFCE && git pull --ff-only && source ./switch.zsh --install && neon
```

Il comando `neon` conserva la palette attiva, centra le icone della lista finestre con margini interni azzerati, imposta a 22 px le icone del pannello e aggiunge accenti a pannello, Rofi, Thunar e notifiche GTK. Chiudi e riapri le applicazioni per ricaricare il CSS. Il risultato dipende dal tema GTK. `sobrio` toglie gli accenti mantenendo la correzione delle icone. Entrambe le scelte seguono i comandi `tokyo`, `bressh` e `tema`. Per riportare anche la dimensione delle icone al valore iniziale usa `python3 theme.py restore`.

L'animazione di avvio è opzionale e separata. [Istruzioni per Plymouth e ripristino](AVVIO.md).

Tema grafite e arancione per Kali Linux con XFCE 4.20, X11, QTerminal e Zsh.

| BresshSec | Tokyo Night |
|---|---|
| ![Grafite](BresshSec.png) | ![Tokyo](TokyoNight.png) |

[Scarica il pacchetto Full](https://raw.githubusercontent.com/BresshSec/BresshSec-XFCE/main/BresshSec-XFCE-Full.zip) · [Guida alle singole funzioni](BASE.md)

## Comandi rapidi per Zsh con Full attivo

Anche `Bressh` con l'iniziale maiuscola attiva BresshSec.

Dal clone originale esegui una sola volta, senza sudo:

```zsh
git pull --ff-only && source ./switch.zsh --install
```

Puoi usare `tema` per alternare le due versioni, `tokyo` per Tokyo Night e `bressh` per BresshSec da qualsiasi cartella. Partendo da Full originale, il primo `tema` attiva Tokyo Night. I nomi già occupati vengono lasciati invariati. Il comando aggiorna il prompt e riavvia brevemente il pannello XFCE. Se QTerminal mantiene la palette precedente, chiudilo e riaprilo.

Per disattivare questi comandi nelle nuove shell, dal clone esegui `python3 theme.py --disable`. L'attivazione aggiunge una sola riga di caricamento a ~/.zshrc con il percorso del clone. Lascia il clone nella stessa posizione.

## Se hai già Full attivo

Aggiorna il clone con `git pull --ff-only`. Dalla stessa cartella scegli **un solo comando**, senza sudo.

| Comando | Risultato |
|---|---|
| `python3 theme.py bressh` | Grafite e arancione, monogramma geometrico, icona terminale e margini del pannello rivisti |
| `python3 theme.py tokyo` | Tokyo sotto la pioggia, dettagli azzurri e viola, torre in Fastfetch, Rofi, pannello, prompt, cartelle e palette QTerminal coordinati |
| `python3 theme.py restore` | Aspetto originale di Full, senza disinstallare il tema |

Salva il lavoro ed esci e rientra in XFCE per ricaricare il CSS e le icone. Super + Spazio apre il menu se la scorciatoia è attiva. Il selettore conserva i plugin e rifiuta le modifiche quando trova contenuti inattesi nei file gestiti. Conserva il clone nella posizione attuale. Le applicazioni che incorporano la propria icona possono ignorare il tema. Le anteprime mostrano gli sfondi.

## Aggiornamento dalla versione base

Se hai già installato il tema con Git, usa il clone originale. Non estrarre una seconda copia sopra il clone. Da un terminale della sessione grafica:

```bash
cd ~/BresshSec-XFCE
git pull --ff-only
sudo apt install xfce4-genmon-plugin rofi fastfetch
python3 full.py --check
```

Per una nuova installazione, clona il repository oppure estrai lo ZIP Full. Dalla cartella del progetto installa le dipendenze indicate sopra, esegui `python3 install.py` una sola volta e poi `python3 full.py --check`.

## Applicazione e ripristino

Chiudi le preferenze del pannello e le altre finestre di QTerminal. Dopo il controllo, esegui **senza sudo**:

```bash
python3 full.py --apply
```

Il pannello viene chiuso e riavviato per aggiornare i plugin. Se non ricompare, premi Alt + F2 e avvia `xfce4-panel`. Scegli un tema con uno dei comandi sopra, poi esci e rientra in XFCE. Conserva la cartella del progetto perché le scorciatoie la utilizzano.

Per rimuovere soltanto Full esegui `python3 full.py --restore` e rientra nella sessione. Le aggiunte di session.py già presenti prima di Full vengono conservate. Per rimuovere anche le fasi precedenti segui [la guida base](BASE.md) in ordine inverso. I backup privati in `~/.local/share/bresshsec-xfce/full/` possono contenere dati personali. Non pubblicarli.

## Cosa cambia

- Pannello superiore centrato da 38 px, con bordo trasparente e angoli arrotondati. L'effetto flottante dipende dal compositore e dal tema GTK. Larghezza e plugin esistenti vengono conservati. La B sostituisce l'icona del menu se il plugin supporta la proprietà button-icon.
- Il monitor Genmon aggiunge CPU, RAM, VPN e IPv4 ogni quattro secondi. IP indica l'indirizzo locale dell'interfaccia della route IPv4 predefinita. Il monitor non interroga servizi esterni. Considera che l'indirizzo sarà visibile durante le condivisioni schermo.
- VPN mostra NM per un profilo VPN attivo in NetworkManager, WG per WireGuard, TUN? per una possibile interfaccia tunnel, — se non rilevata e ? se lo stato non è disponibile. Non verifica la protezione del traffico.
- Le cartelle generiche diventano arancioni. Le icone speciali e quelle delle applicazioni vengono ereditate dal tema precedente.
- QTerminal riceve la palette BresshGraphite. Lo script imposta il colore e il 10% di trasparenza se trova il gruppo General nella configurazione standard. Se la finestra resta blu, seleziona BresshGraphite dalle preferenze di QTerminal dopo averlo riaperto.
- Fastfetch parte nelle nuove shell Zsh aperte direttamente da QTerminal. **Super + Spazio** apre Rofi se la combinazione è libera in XFCE. Puoi sempre usare `python3 extras.py menu` dalla cartella del progetto. Esc chiude il menu.

## Verifiche

`python3 test_full.py` simula installazione e ripristino, scorciatoia occupata, modifiche successive, errore parziale, Genmon precedente alla 4.2 e calcolo delle statistiche. Test eseguiti in simulazione. La resa grafica di Full va verificata in XFCE. Lo ZIP BresshSec-XFCE.zip precedente contiene solo il tema base.
