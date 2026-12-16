# BresshSec XFCE

Tema grafite e arancione per Kali Linux con XFCE, X11 e Zsh.

![Sfondo BresshSec](BresshSec.png)

## Installazione

Esegui questi comandi in una sessione grafica XFCE, senza sudo. Servono Git, Python 3 e xfconf-query.

```bash
git clone --depth 1 https://github.com/BresshSec/BresshSec-XFCE.git &&
cd BresshSec-XFCE &&
python3 install.py
```

In alternativa, [scarica lo ZIP](https://raw.githubusercontent.com/BresshSec/BresshSec-XFCE/main/BresshSec-XFCE.zip), estrailo e avvia `python3 install.py` nella cartella estratta `BresshSec`.

Apri un nuovo terminale per vedere il prompt. Esci e rientra nella sessione XFCE per aggiornare il pannello.

## Modifiche

- Imposta lo sfondo sui monitor e sugli spazi di lavoro già configurati in XFCE.
- Riduce all’88% il primo pannello con lunghezza configurata al 95% o superiore. Conserva i plugin.
- Aggiunge il prompt a `~/.zshrc` e lo stile del pannello al CSS GTK 3 dell’utente. Il risultato dipende dal tema GTK attivo.

## Ripristino

Dalla stessa cartella dello script esegui `python3 install.py --restore`, poi rientra nella sessione XFCE.

I backup rimangono in `~/.local/share/bresshsec-xfce/`. Mantienili privati perché possono contenere configurazioni personali.

Installazione e ripristino sono stati provati con impostazioni simulate. La resa grafica su Kali resta da verificare.

## Extra facoltativi disponibili nel repository Git

Dalla cartella del clone aggiornato con `git pull --ff-only`, senza ripetere l'installazione:

- `python3 extras.py center` centra il pannello superiore sulla risoluzione corrente di un singolo monitor X11. Richiede xrandr e xfconf-query. Conserva lunghezza e plugin.
- `python3 extras.py restore` ripristina la posizione. Eseguilo prima di rimuovere il tema o di ripetere la centratura dopo un cambio di risoluzione.
- `python3 extras.py menu` apre Rofi con il tema grafite per questa esecuzione. Premi Esc per uscire.
- `python3 extras.py info` mostra il monogramma e i dati di sistema con Fastfetch nel terminale corrente.

Installa i due programmi facoltativi con `sudo apt install rofi fastfetch`. Questi extra non modificano le scorciatoie o il terminale predefinito. Il file BresshSec-XFCE.zip contiene solo il tema base.

La centratura e il ripristino sono stati provati con una configurazione simulata. I temi Rofi e Fastfetch richiedono una verifica nella sessione grafica.

## Avvio rapido in XFCE

Dalla cartella del clone con Rofi e Fastfetch installati, esegui `python3 session.py` senza sudo. Lo script aggiunge a ~/.zshrc un blocco che mostra Fastfetch nelle nuove shell Zsh interattive avviate direttamente da QTerminal. Registra Super + Spazio per Rofi se la combinazione risulta libera in XFCE. Se è occupata mantiene la scorciatoia esistente.

Per annullare queste aggiunte usa `python3 session.py --restore` dalla stessa cartella, prima di spostare o eliminare il clone. Non serve reinstallare il tema base.

La gestione delle scorciatoie e del file Zsh è stata testata con impostazioni simulate.
