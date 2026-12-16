# BresshSec Motion per Kali in VirtualBox

La B ripete un ciclo di 48 fotogrammi durante il caricamento grafico di Kali. Le anteprime GIF mostrano il movimento su una tela ridotta. La durata visibile dipende dall'avvio della VM. Il firmware VirtualBox, la schermata di GRUB e il login restano distinti.

## Controllo

Dalla cartella del repository aggiornato, salva il lavoro e valuta uno snapshot della VM prima di modificare l'avvio.

```bash
sudo apt install plymouth plymouth-themes
python3 -I boot.py check
```

Controlla il tema corrente, la disponibilità del tema spinner, lo spazio in /boot e il parametro splash. Se il controllo restituisce errori, fermati e risolvili prima di procedere. Con splash attivo scegli **una** variante:

```bash
sudo python3 -I boot.py tokyo
```

Per l'ambra usa invece `sudo python3 -I boot.py bressh`. Il programma copia le risorse dei dialoghi di spinner, verifica l'archivio dei fotogrammi, salva il nome del tema originale in /var/lib/bresshsec-plymouth/previous e seleziona il tema con plymouth-set-default-theme -R. Aspetta che la rigenerazione dell'initramfs sia finita senza errori prima di riavviare. Se fallisce, lo script tenta di ripristinare il tema precedente. In caso di errore controlla l'esito prima di riavviare.

## Se splash è assente

Solo su Kali con GRUB e initramfs-tools, se vuoi abilitare lo splash in modo persistente, usa `sudo python3 -I boot.py tokyo --splash` oppure `sudo python3 -I boot.py bressh --splash`. Questa opzione aggiunge il parametro tramite /etc/default/grub.d/91-bresshsec-splash.cfg e lancia update-grub. Il comando standard si ferma senza modificare GRUB se manca splash. Un avvio molto rapido o un driver grafico che si inizializza tardi possono abbreviare o nascondere l'animazione.

## Ripristino

```bash
sudo python3 -I boot.py restore
```

Ripristina il tema precedente, rigenera l'initramfs e rimuove il frammento GRUB solo se è stato creato dal programma ed è ancora invariato. Le directory dei temi restano disponibili. Il cambio di palette del desktop non richiede privilegi e non riscrive l'initramfs.

## Test

`python3 test_boot.py` richiede Pillow, verifica i fotogrammi e simula installazione e ripristino su directory temporanee. `motion.py` è il generatore delle animazioni. Per eseguire il tema basta l'archivio motion.zip incluso. Non è stato eseguito un avvio reale della VM per questi test.

Riferimenti tecnici: [manuale Debian](https://manpages.debian.org/trixie/plymouth/plymouth-set-default-theme.1.en.html) e [plugin two-step](https://github.com/deepin-community/plymouth/blob/master/src/plugins/splash/two-step/plugin.c).
