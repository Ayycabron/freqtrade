# Freqtrade : installation prête à l'emploi

Version installée : **Freqtrade 2026.11 (branche `stable`)**, Python 3.13, CCXT 4.5.94.

Ce dossier contient un Freqtrade complet avec :

- un environnement virtuel `.venv` avec toutes les dépendances, y compris hyperopt et plotting ;
- `user_data/config.json` : configuration **dry-run** (argent fictif, 1000 USDT) sur Binance spot, 12 paires USDT, interface web FreqUI activée sur `http://127.0.0.1:8080` ;
- `user_data/strategies/sample_strategy.py` : la stratégie d'exemple `SampleStrategy` (RSI + Bollinger + TEMA) ;
- `user_data/.frequi_credentials.txt` : le mot de passe FreqUI généré (utilisateur `freqtrader`) ;
- `user_data/config_kraken.json` : la même config en EUR sur Kraken, utilisée pour valider l'installation ;
- `user_data/frequi_dryrun_kraken.png` et `user_data/frequi_trade_view.png` : captures de FreqUI prises sur cette installation.

Les deux configs contiennent `"aiohttp_trust_env": true` dans `ccxt_async_config`. C'est nécessaire seulement derrière un proxy HTTP, sans effet ailleurs. Tu peux le laisser.

Aucune clé API n'est nécessaire en dry-run. Le bot utilise les prix réels de Binance mais n'envoie aucun ordre.

---

## 1. Installation sur ta machine (Linux / macOS / WSL)

```bash
git clone -b stable https://github.com/freqtrade/freqtrade.git
```

```bash
cd freqtrade
```

```bash
./setup.sh -i
```

Le script installe Python, crée `.venv`, installe TA-Lib et FreqUI, puis propose de créer une config. Réponds **non** à la création de config et copie plutôt le `user_data/config.json` de ce dossier.

Alternative Docker, sans rien installer :

```bash
docker compose pull
```

```bash
docker compose run --rm freqtrade create-userdir --userdir user_data
```

Copie ensuite `user_data/config.json` et `user_data/strategies/sample_strategy.py`, puis :

```bash
docker compose up -d
```

Le `docker-compose.yml` du dépôt expose déjà FreqUI sur le port 8080.

## 1 bis. Installation sur Windows (sans WSL)

Le script `setup.sh` est pour Linux et macOS. Sur Windows, utilise `setup.ps1` dans **PowerShell**, pas dans `cmd`.

1. Installe Python 3.12 ou 3.13 depuis https://www.python.org/downloads/windows/ en cochant **« Add python.exe to PATH »**.
2. Ouvre PowerShell dans le dossier cloné :

```powershell
cd C:\Users\theoh\freqtrade
```

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

```powershell
.\setup.ps1
```

   Quand le script demande quels fichiers de dépendances installer, valide le choix par défaut (tout). Il crée `.venv`, installe les dépendances et FreqUI.

3. À chaque nouvelle session PowerShell, active l'environnement :

```powershell
.\.venv\Scripts\Activate.ps1
```

```powershell
freqtrade --version
```

4. Copie `config.json` (téléchargé depuis la conversation) dans `C:\Users\theoh\freqtrade\user_data\`, puis reprends à l'étape 4 ci-dessous. Les commandes `freqtrade ...` sont identiques sur Windows.

Alternative : Docker Desktop pour Windows, puis les commandes `docker compose` de la section 1.

## 2. Activer l'environnement et vérifier (Linux / macOS)

```bash
source .venv/bin/activate
```

```bash
freqtrade --version
```

## 3. Installer l'interface web FreqUI (une seule fois)

```bash
freqtrade install-ui
```

## 4. Télécharger des données historiques

```bash
freqtrade download-data --config user_data/config.json --timeframe 5m 1h --days 90
```

## 5. Backtester la stratégie d'exemple

```bash
freqtrade backtesting --config user_data/config.json --strategy SampleStrategy --timeframe 5m --timerange 20250901-
```

## 6. Lancer le bot en dry-run avec FreqUI

```bash
freqtrade trade --config user_data/config.json --strategy SampleStrategy --logfile user_data/logs/freqtrade.log
```

Arrêt propre : `Ctrl+C`, ou le bouton Stop dans FreqUI. Pour tourner en permanence, utilise `freqtrade.service` (systemd, fichier fourni à la racine) ou Docker.

Ouvre ensuite `http://127.0.0.1:8080`, utilisateur `freqtrader`, mot de passe dans `user_data/.frequi_credentials.txt`.

## 7. Passer en réel (plus tard, après des semaines de dry-run concluant)

1. Crée une clé API Binance **sans droit de retrait**, restreinte à ton IP.
2. Renseigne `exchange.api_key` et `exchange.secret` dans `user_data/config.json`.
3. Mets `"dry_run": false` et fixe `"stake_amount"` à un montant fixe en USDT au lieu de `"unlimited"`.
4. Change `listen_ip_address` seulement si tu exposes FreqUI derrière un reverse proxy HTTPS.

## 8. Écrire ta propre stratégie

```bash
freqtrade new-strategy --strategy MaStrategie --template full
```

Le fichier est créé dans `user_data/strategies/`. Doc : https://www.freqtrade.io/en/stable/strategy-customization/

## Correspondance avec ProfitTrailer

| ProfitTrailer | Freqtrade |
|---|---|
| PAIRS.properties / DCA / INDICATORS | une classe Python dans `user_data/strategies/` |
| Trailing buy / sell | `trailing_stop`, `trailing_stop_positive`, `custom_exit()` |
| DCA | `position_adjustment_enable` + `adjust_trade_position()` |
| Sell only mode | `/stopentry` dans Telegram ou FreqUI |
| Monitor web | FreqUI sur le port 8080 |
| ProfitTrailer.jar via pm2 | `freqtrade.service` (systemd) ou Docker |

Documentation officielle : https://www.freqtrade.io/en/stable/
Stratégies communautaires : https://github.com/freqtrade/freqtrade-strategies

---

## Validation effectuée dans la session Claude (1er déc. 2026)

| Étape | Résultat |
|---|---|
| Installation (`.venv`, dépendances, hyperopt, plot) | OK, `freqtrade 2026.11`, CCXT 4.5.94 |
| FreqUI | OK, compilé depuis les sources de freqtrade/frequi |
| Chargement des marchés + bot en dry-run | OK sur Kraken (Binance refuse les IP américaines, d'où Kraken pour le test) |
| Téléchargement de données | OK, 4 jours de trades Kraken convertis en bougies 5m |
| Backtest `SampleStrategy` BTC/EUR + ETH/EUR, 5m, 27/11 au 01/12 | 6 trades, 5 gagnants, +2,12 %, drawdown 0,37 % |

Le backtest ne prouve rien sur la stratégie : 4 jours et 6 trades, c'est un test de plomberie, pas une validation. `SampleStrategy` est un exemple pédagogique, pas une stratégie à utiliser en réel.
