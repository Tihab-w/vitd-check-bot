# VitD Check – Telegram bot for vitamin D deficiency *risk* screening

A Telegram bot that asks a short questionnaire (buttons + free text), estimates the **risk** of low vitamin D, explains the result in plain language (English, Amharic, Arabic) and recommends seeing a doctor. It **never diagnoses** and never gives doses.

```
User ──► Telegram ──► bot/handlers.py ──► core/assessment.py
                                            ├─ core/safety.py    red flags, injection defence, output guard
                                            ├─ core/scoring.py   deterministic weighted score (config/scoring_weights.json)
                                            └─ core/ai.py        Claude: extra factors + explanation (may only RAISE the level)
                                          db/ (SQLite or PostgreSQL): hashed user id, answers, level, date
```

## Project layout

```
main.py                    entry point
config/scoring_weights.json  clinician-editable weights and thresholds
core/   config.py  questions.py  scoring.py  safety.py  ai.py  assessment.py  i18n.py
bot/    handlers.py  keyboards.py  flow.py
db/     models.py  repo.py
tests/  scoring, safety, AI parsing, assessment, flow/i18n, database
Dockerfile  docker-compose.yml  requirements.txt  .env.example
```

---

## Step-by-step: from zero to a running bot

### 1. Create the bot in Telegram (2 min)
1. Open Telegram, search for **@BotFather**, send `/newbot`.
2. Choose a display name (e.g. `VitD Check`) and a username ending in `bot` (e.g. `my_vitd_check_bot`).
3. BotFather replies with a **token** like `123456:ABC...`. Keep it secret.
4. Optional polish: `/setdescription`, `/setabouttext`, `/setuserpic`. Commands are registered automatically when the bot starts.

### 2. Get a Claude API key (optional but recommended)
1. Go to <https://console.anthropic.com>, create an account, add billing, create an API key.
2. If you leave `ANTHROPIC_API_KEY` empty the bot still works in **rule-based mode** (scoring + template message, no AI explanation, no AI red-flag check).

### 3. Configure
```bash
cp .env.example .env
```
Edit `.env`:

| Variable | What to put |
|---|---|
| `TELEGRAM_BOT_TOKEN` | token from BotFather |
| `ANTHROPIC_API_KEY` | key from step 2 (or empty) |
| `MODEL_NAME` | defaults to `claude-sonnet-5-5` |
| `HASH_SALT` | **required**. Generate: `python -c "import secrets; print(secrets.token_hex(32))"`. Never change it later (history would become unreachable). |
| `ADMIN_IDS` | your numeric Telegram ID (ask @userinfobot) so `/stats` works |
| `DB_URL` | default SQLite file `data/vitd.db`; PostgreSQL: `postgresql+psycopg2://user:pass@host/db` (also install `psycopg2-binary`) |
| `DAILY_LIMIT` | assessments per user per 24 h (default 5) |

### 4. Run locally
```bash
python3 -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest                      # all tests should pass
python main.py              # leave running; press Ctrl+C to stop
```
Open your bot in Telegram and send `/start`.

**Try these test scenarios**
- Pick several symptoms/risk factors → expect MODERATE/HIGH and a "see a doctor" message.
- Choose "Previously told I had low vitamin D" only → at least MODERATE (safety rule).
- Free text `I have chest pain` → the flow stops with an emergency message.
- Free text `I take anticonvulsants` (with AI key) → the AI may raise the level.
- Choose "Under 18" → parent/guardian notice. Try `/history`, `/deletemydata`, `/restart`, Back buttons, and closing Telegram mid-way then `/start` to resume.

### 5. Deploy 24/7 on a VPS with Docker
```bash
# on a Linux server with Docker installed
git clone <your repo> vitd-check-bot && cd vitd-check-bot     # or scp the folder
cp .env.example .env && nano .env
docker compose up -d --build
docker compose logs -f          # watch it start
```
The bot uses long polling, so **no domain, HTTPS or open ports are needed**. Data lives in `./data` – back it up. Update later with `git pull && docker compose up -d --build`. Any small VPS (1 vCPU / 512 MB) is enough.

---

## Customising

**Scoring weights / thresholds** – edit `config/scoring_weights.json` (a clinician can do this), then restart (`docker compose restart`). Keys are the option names in `core/questions.py`. `min_level_rules` force a minimum level (e.g. "previously low vitamin D" → at least MODERATE). The file is validated at startup; a bad file stops the bot with a clear error.

**Translations / wording** – every user-facing string is in `core/i18n.py` (`en`, `am`, `ar`). Missing keys fall back to English. `pytest` checks that all languages have the same keys and placeholders.

**Add a new checkbox option** (e.g. "joint pain"):
1. add its key to the list in `core/questions.py`
2. add `opt_<key>` in all three languages in `core/i18n.py`
3. add its weight in `config/scoring_weights.json`
4. run `pytest`

**Add a language** – add a new block to `TEXT` and `LANGS` in `core/i18n.py` and the language name in `core/ai.py` (`LANGUAGE_NAMES`). Red-flag keywords per language are in `core/safety.py`.

**Change the AI behaviour** – the system prompt is `SYSTEM_PROMPT` in `core/ai.py`. Whatever you change, the code still enforces: the AI can only raise the level, its text must pass `is_safe_ai_text`, and red flags stop the flow.

## Commands
`/start` · `/restart` · `/cancel` · `/language` · `/history` · `/privacy` · `/deletemydata` · `/help` · `/stats` (admins only)

## Safety design (what protects users)
- **Hybrid**: a deterministic score is the floor; Claude can raise but never lower the level.
- **Red flags** (chest pain, trouble breathing, seizures, suspected fracture after a fall, severe weakness, self-harm, pregnancy complications) are detected by keywords (EN/AR/AM) and by the AI. They stop the questionnaire and tell the user to seek urgent care. Detection deliberately over-triggers.
- **No doses or diagnoses**: AI output is blocked if it contains doses/units/lab thresholds or "you are deficient" style claims; the user then sees the standard template instead.
- **Prompt injection**: free text is sanitised (`<`/`>` and control characters removed, 1000 chars max), fenced as untrusted data, and text that looks like an instruction to the AI is not forwarded to it.
- **Privacy**: only a keyed hash of the Telegram ID, the answers, level and date are stored. Free text is never stored or logged. Unfinished sessions expire after 24 h. `/deletemydata` erases everything. HTTP logs are silenced because Telegram URLs contain the bot token.

## Known limitations (be honest with your users)
- Keyword red-flag detection is imperfect, especially for Arabic and Amharic phrasing, and over-triggers on some phrases. The AI check is a second layer, not a guarantee.
- The default scoring weights are **illustrative, not clinically validated**.
- Arabic and Amharic texts were machine-written: have native (ideally medical) speakers review them.
- Messages remain in the user's Telegram chat history; `/deletemydata` removes only what the bot stores.
- The location the user types is stored with their answers (as a free-text field, 100 chars max).

## Troubleshooting
| Problem | Fix |
|---|---|
| `Configuration error: HASH_SALT ...` | generate a salt (step 3) |
| Bot does not answer | check the token; make sure only one instance runs (`Conflict: terminated by other getUpdates`) |
| No AI explanation | key empty/invalid or API down → the bot intentionally falls back to the template; check `docker compose logs` for `AI attempt ... failed` |
| `/stats` says "Not authorised" | put your numeric ID in `ADMIN_IDS`, restart |
| Weights change has no effect | restart the bot |

---

## Pre-launch checklist (medical, legal, operations)

**Medical**
- [ ] A licensed clinician reviews the questions, scoring weights, thresholds, recommendation wording and red-flag list.
- [ ] Decide and document the intended use ("screening / education, not diagnosis") and the target population (adults only? minors?).
- [ ] Native medical reviewers check the Arabic and Amharic texts.
- [ ] Test with realistic and adversarial inputs (including other languages and slang) and record results.
- [ ] Add local emergency numbers / crisis lines for your target countries to the red-flag message.

**Legal / regulatory**
- [ ] Check whether software like this counts as a *medical device* (e.g. EU MDR / UK MHRA / US FDA software-as-a-medical-device rules) in each country you serve. Risk-scoring that influences care decisions can be regulated; get advice before a public launch.
- [ ] Privacy policy and consent text reviewed by a lawyer (GDPR / UK GDPR / local health-data laws). Health information is special-category data.
- [ ] Data-processing terms with Anthropic and your hosting provider; check data-residency and retention settings.
- [ ] Decide a retention period for stored results and document how users exercise access/erasure rights.
- [ ] Terms of use with a clear disclaimer, minimum age and limitation of liability.
- [ ] Telegram bot rules: honest bot description; no collection of unnecessary personal data.

**Operations / security**
- [ ] `.env` never committed; rotate the Telegram token and API key if leaked.
- [ ] `HASH_SALT` backed up securely (losing it orphans history).
- [ ] Database and `data/` backups; disk encryption on the server.
- [ ] Monitor logs for `AI attempt ... failed`; set an Anthropic spend limit.
- [ ] Keep dependencies updated; run `pytest` before each deploy.
