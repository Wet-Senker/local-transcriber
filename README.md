# Local Transcriber

Local Transcriber is een eenvoudige commandline-tool om audiobestanden lokaal te transcriberen met `faster-whisper`.

De tool is standaard ingesteld op Nederlands en is bedoeld voor interviews, vergaderingen, voice notes en ander gesproken audiomateriaal. De transcriptie gebeurt lokaal op je eigen computer.

## Functionaliteit

- Transcribeert audiobestanden lokaal
- Standaardtaal: Nederlands (`nl`)
- Ondersteunt losse bestanden en mappen
- Ondersteunt meerdere audioformaten
- Kan uitvoer maken als:
  - `.txt`
  - `.srt`
  - `.json`
  - alle formaten tegelijk
- Geschikt voor verdere analyse of samenvatting met ChatGPT, Claude of een andere LLM

## Ondersteunde audioformaten

De tool herkent standaard:

```text
.mp3
.m4a
.wav
.aac
.flac
.ogg
```

## Vereisten

- Python 3.10 of nieuwer
- `uv`
- `ffmpeg`

Installeer `ffmpeg` op macOS met:

```bash
brew install ffmpeg
```

## Installatie

Installeer de Python-dependencies met:

```bash
uv sync
```

Als het project nog geen lockfile heeft, kan ook:

```bash
uv add faster-whisper
```

## Gebruik

### Eén bestand transcriberen

```bash
uv run python transcribe.py input/interview.mp3
```

De uitvoer komt standaard in de map:

```text
output/
```

### Een hele map transcriberen

```bash
uv run python transcribe.py input/
```

Alle ondersteunde audiobestanden in de map worden verwerkt.

## Uitvoerformaat kiezen

### Tekstbestand

```bash
uv run python transcribe.py input/interview.mp3 --format txt
```

### SRT-ondertiteling

```bash
uv run python transcribe.py input/interview.mp3 --format srt
```

### JSON

```bash
uv run python transcribe.py input/interview.mp3 --format json
```

### Alle formaten tegelijk

```bash
uv run python transcribe.py input/interview.mp3 --format all
```

Dit maakt bijvoorbeeld:

```text
output/interview.txt
output/interview.srt
output/interview.json
```

## Model kiezen

Standaard gebruikt de tool:

```text
large-v3
```

Dat model geeft doorgaans de beste kwaliteit, maar is ook zwaarder.

### Beste kwaliteit

```bash
uv run python transcribe.py input/interview.mp3 --model large-v3
```

### Sneller

```bash
uv run python transcribe.py input/interview.mp3 --model medium
```

### Snel testen

```bash
uv run python transcribe.py input/interview.mp3 --model small
```

## Taal kiezen

Nederlands is standaard ingesteld:

```text
nl
```

Expliciet Nederlands gebruiken:

```bash
uv run python transcribe.py input/interview.mp3 --language nl
```

Andere voorbeelden:

```bash
uv run python transcribe.py input/audio.mp3 --language en
uv run python transcribe.py input/audio.mp3 --language de
uv run python transcribe.py input/audio.mp3 --language fr
```

## Aanbevolen commando voor Nederlandse interviews

Voor kwalitatieve transcriptie:

```bash
uv run python transcribe.py input/interview.mp3 --model large-v3 --language nl --format all
```

Voor snelle ruwe transcriptie:

```bash
uv run python transcribe.py input/interview.mp3 --model medium --language nl
```

## Parameters

Bekijk alle opties met:

```bash
uv run python transcribe.py --help
```

Belangrijkste opties:

| Optie | Betekenis | Standaard |
|---|---|---|
| `input` | Bestand of map met audiobestanden | verplicht |
| `--output` | Uitvoermap | `output` |
| `--model` | Whisper-model | `large-v3` |
| `--language` | Taalcode | `nl` |
| `--format` | Uitvoerformaat: `txt`, `srt`, `json`, `all` | `txt` |
| `--beam-size` | Nauwkeurigheidsinstelling | `5` |
| `--no-vad` | Schakelt voice activity detection uit | uit |
| `--device` | Device: `auto`, `cpu`, `cuda` | `auto` |
| `--compute-type` | Rekentype | `auto` |

## Voorbeeldworkflow

```text
audio opnemen
→ audiobestand in input/ zetten
→ transcriptie draaien
→ transcript controleren
→ samenvatten of analyseren met ChatGPT/Claude
```

Voor journalistiek gebruik is het transcript vooral geschikt voor overzicht, analyse en samenvatting. Controleer letterlijke citaten altijd met het originele audiobestand.

## Beperkingen

Automatische transcriptie is niet foutloos. Let vooral op:

- namen
- plaatsnamen
- dialect
- vaktermen
- rumoerige opnames
- zachte spraak
- mensen die door elkaar praten

Gebruik het transcript daarom niet blind als definitieve bron voor letterlijke citaten.

## Voorbeeldprompt voor analyse

Na transcriptie kun je het `.txt`-bestand in ChatGPT of Claude plakken met bijvoorbeeld:

```text
Vat dit interview samen voor journalistiek gebruik.

Geef:
1. de kernpunten
2. mogelijke nieuwswaarde
3. bruikbare citaten
4. openstaande vragen
5. een mogelijke artikelstructuur
```

## Projectstructuur

Een gebruikelijke projectstructuur:

```text
local-transcriber/
├── input/
├── output/
├── transcribe.py
├── pyproject.toml
├── uv.lock
└── README.md
```

## Licentie

Eigen gebruik.