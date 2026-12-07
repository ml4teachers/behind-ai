# Erklärvideos für behind-ai.ch (Manim + Gemini 3.8 TTS + Cloudflare R2)

Dieses Verzeichnis enthält die vollständige, zweisprachige (**DE + EN**) Video-Pipeline im Stil von **3Blue1Brown** (basierend auf [Manim Community](https://www.manim.community/)), exakt abgestimmt auf das Designsystem von **behind-ai.ch** (Inter, JetBrains Mono, Sky-Akzent `#7DD3FC`, Chart-Farben 1–8) und vertont mit **Google Gemini TTS (`gemini-3.8-flash-tts`)** über das bestehende Vertex-AI-Projekt.

Alle **21 inhaltlichen Unterseiten** besitzen fertige DE- und EN-Videos (42 Videos, 1080p60 + Poster + WebVTT-Untertitel).

---

## 1. Dateistruktur

```text
videos/
├── pyproject.toml         # Python-Abhängigkeiten (manim, google-auth, requests, ...)
├── render.py              # CLI: Auto-Discovery, isolierte parallele Renders, MP4 + Poster + VTT
├── build_manifest.py      # Generiert src/lib/video-manifest.ts mit exakten DE/EN-Laufzeiten
├── upload_r2.py           # Synchronisiert public/videos/* direkt in deinen Cloudflare-R2-Bucket
├── fonts/
│   ├── Inter-Variable.ttf          # Exakte behind-ai-Schriftart
│   └── JetBrainsMono-Variable.ttf  # Monospace für Vektoren & Zahlen
├── lib/
│   ├── theme.py           # behind-ai Farbpalette (Dark & Light) & UI-Bausteine
│   └── voiceover.py       # BehindAIScene + zweisprachiges Gemini TTS + WebVTT-Export
└── scenes/
    ├── <slug>.py          # Zweisprachige Manim-Szene (COPY = {"de": ..., "en": ...})
    └── <slug>.meta.json   # Automatisch erzeugte Laufzeiten (DE & EN)

public/videos/             # Gerenderte Web-Assets (gitignored! Lokal für pnpm dev, Prod auf R2)
├── <slug>.de.mp4 / .poster.png / .vtt
└── <slug>.en.mp4 / .poster.png / .vtt
```

---

## 2. Einmaliges Setup (macOS)

```bash
brew install cairo pango pkgconf ffmpeg
cd videos
PKG_CONFIG_PATH="/opt/homebrew/lib/pkgconfig:$PKG_CONFIG_PATH" uv sync
```

Authentifizierung: `videos/lib/voiceover.py` lädt automatisch `GOOGLE_APPLICATION_CREDENTIALS` aus `.env.local` (oder `gcp-service-account.json` im Projekt-Root).

---

## 3. Videos rendern & aktualisieren

```bash
cd videos

# Alle vorhandenen Slugs anzeigen
uv run python render.py --list

# Schnelle Vorschau (480p15) auf Deutsch ohne Publizieren
uv run python render.py embeddings --lang de --quality low --no-publish

# Finale 1080p60-Version für DE und EN rendern & nach public/videos/ exportieren
uv run python render.py embeddings --lang all --quality high

# Laufzeiten-Manifest für die Website neu erzeugen
uv run python build_manifest.py
```

### Optionale Flags & Umgebungsvariablen

| Option / Env | Standard | Beschreibung |
|---|---|---|
| `--lang de\|en\|all` | `de` | Sprache(n) (`de` → `de-DE`, `en` → `en-US`) |
| `--quality low\|medium\|high` | `high` | 480p15 / 720p30 / 1080p60 |
| `--theme dark\|light` | `dark` | `behind-ai` `.dark` Slate (`#1A1B1E`) oder `:root` Weiss |
| `--voice <Name>` / `BEHIND_AI_VOICE` | `Charon` | Gemini-TTS-Stimme (`Charon`, `Orus`, `Kore`, `Sulafat`, …) |
| `BEHIND_AI_TTS_MODEL` | `gemini-3.8-flash-tts` | Überschreibt das Primärmodell |
| `--poster-at <Sekunden>` | `POSTER_AT` aus Szene | Zeitstempel fürs Vorschaubild |

> **Parallel-Sicherheit & Audio-Cache:** Jeder Render nutzt ein eigenes `--media_dir` (`videos/media/<slug>_<lang>`) und atomares TTS-Caching in `videos/.cache/tts/` (SHA-256). Reine Animationsänderungen lösen keine neuen TTS-API-Aufrufe aus.

---

## 4. Hosting auf Cloudflare R2 (0 CHF Egress, schultauglich)

Lokal liegen die gerenderten Videos in `public/videos/` (gitignored, damit Git und Vercel schlank bleiben) und funktionieren bei `pnpm dev` sofort unter `/videos/...`.

Für die Produktion auf **behind-ai.ch**:

1. **R2-Bucket erstellen** in Cloudflare (z. B. `behind-ai-videos`) und öffentliche Custom Domain verbinden (z. B. `videos.behind-ai.ch`).
2. **CORS-Regel im R2-Bucket hinterlegen** (wichtig, damit die `.vtt`-Untertitel über `<track>` von `behind-ai.ch` geladen werden dürfen):
   ```json
   [
     {
       "AllowedOrigins": ["https://behind-ai.ch", "https://www.behind-ai.ch", "http://localhost:3000"],
       "AllowedMethods": ["GET", "HEAD"],
       "AllowedHeaders": ["Range"],
       "ExposeHeaders": ["Content-Length", "Content-Range"],
       "MaxAgeSeconds": 86400
     }
   ]
   ```
3. **Alle 126 Dateien (42× MP4, Poster, VTT) hochladen:**
   ```bash
   # Variante A: mit R2 S3-Credentials in .env.local (optional: uv add boto3)
   cd videos && uv run python upload_r2.py --dry-run
   cd videos && uv run python upload_r2.py

   # Variante B: direkt via Wrangler CLI (`npx wrangler login` einmalig)
   cd videos && uv run python upload_r2.py --method wrangler --bucket behind-ai-videos
   ```
4. **In Vercel eine einzige Environment Variable setzen:**
   ```env
   NEXT_PUBLIC_VIDEO_BASE_URL=https://videos.behind-ai.ch
   ```
   Danach laden alle 21 Seiten Video, Poster und DE/EN-Untertitel automatisch direkt ab Cloudflare R2 – werbefrei, ohne Tracking und ohne Schul-Firewall-Probleme.

---

## 5. Neue Seite hinzufügen (falls später neue Seiten entstehen)

1. `videos/scenes/<slug>.py` nach Vorlage von `videos/scenes/embeddings.py` anlegen (`SCENE_CLASS`, `POSTER_AT = {"de": ..., "en": ...}`, `COPY = {"de": {...}, "en": {...}}`).
2. `cd videos && uv run python render.py <slug> --lang all --quality high && uv run python build_manifest.py` ausführen.
3. In `src/app/<slug>/page.tsx` im `<Accordion>`:
   ```tsx
   <ExplainerVideoAccordionItem slug="<slug>" title={t('<prefix>.title')} />
   ```
4. `uv run python upload_r2.py` zum Hochladen auf R2 ausführen.
