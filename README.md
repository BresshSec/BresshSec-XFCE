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
