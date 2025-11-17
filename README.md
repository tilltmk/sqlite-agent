# 🤖 SQLite AI Agent

Ein intelligenter KI-Agent, der mit SQLite-Datenbanken interagieren kann. Der Agent nutzt Ollama für lokale LLM-Inferenz und bietet ein modernes Web-Interface mit Echtzeit-Streaming.

## ✨ Features

- **🗄️ SQLite-Integration**: Sichere Datenbankabfragen mit automatischer Schema-Erkennung
- **🤖 Ollama-Integration**: Lokale LLM-Inferenz mit Streaming-Unterstützung
- **🔧 Tool Calling**: Automatische Nutzung von Datenbanktools basierend auf natürlicher Sprache
- **🌐 Web Interface**: Moderne, responsive Chat-Oberfläche
- **⚡ Echtzeit-Streaming**: Server-Sent Events für Live-Antworten
- **🔒 Sicherheit**: Nur SELECT-Queries erlaubt, keine Datenmanipulation
- **📊 Schema-Inspektion**: Automatische Analyse der Datenbankstruktur

## 🏗️ Architektur

```
sqlite-agent/
├── src/
│   ├── __init__.py         # Package-Initialisierung
│   ├── agent.py            # KI-Agent mit Tool-Calling
│   ├── sqlite_tool.py      # SQLite-Tool-Implementation
│   └── server.py           # FastAPI Web-Server
├── templates/
│   └── index.html          # Web-Interface
├── requirements.txt        # Python-Abhängigkeiten
├── start.sh               # Linux/Mac Startup-Script
├── start.bat              # Windows Startup-Script
└── README.md              # Diese Datei
```

## 🚀 Schnellstart

### Voraussetzungen

1. **Python 3.8+** installiert
2. **Ollama** installiert und laufend
   - Download: https://ollama.ai
   - Nach Installation: `ollama serve`
   - Model herunterladen: `ollama pull llama3.2`

### Installation & Start

#### Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

#### Windows:
```cmd
start.bat
```

#### Manueller Start:
```bash
# Virtual Environment erstellen
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# oder
venv\Scripts\activate  # Windows

# Dependencies installieren
pip install -r requirements.txt

# Server starten
python -m uvicorn src.server:app --host 0.0.0.0 --port 8000 --reload
```

### Zugriff

Öffne deinen Browser und navigiere zu: **http://localhost:8000**

## 💡 Verwendung

### Beispiel-Queries

Nach dem Start kannst du dem Agenten Fragen in natürlicher Sprache stellen:

- "Zeige mir alle Tabellen in der Datenbank"
- "Welche Kunden haben wir?"
- "Zeige mir die letzten 5 Bestellungen"
- "Wie viele Bestellungen hat jeder Kunde?"
- "Welche Produkte wurden am häufigsten bestellt?"
- "Zeige mir alle Bestellungen von Kunden aus Deutschland"

### Web Interface Features

- **Schema anzeigen**: Zeigt die komplette Datenbankstruktur
- **Beispieldaten laden**: Lädt Testdaten (Kunden + Bestellungen)
- **Chat zurücksetzen**: Startet eine neue Konversation
- **Echtzeit-Streaming**: Sieh die Antwort während sie generiert wird
- **Tool-Visualisierung**: Sieh welche Datenbankabfragen ausgeführt werden

## 🔧 API-Endpunkte

### `POST /api/chat/stream`
Streamt Chat-Antworten vom Agenten.

**Request:**
```json
{
  "message": "Zeige mir alle Kunden",
  "model": "llama3.2"
}
```

**Response:** Server-Sent Events Stream
```
data: {"type": "content", "content": "Ich frage..."}
data: {"type": "tool_call", "tool_name": "query_database", "arguments": {...}}
data: {"type": "tool_result", "tool_name": "query_database", "result": {...}}
data: {"type": "done", "content": ""}
```

### `POST /api/init`
Initialisiert den Agenten mit optionalen Beispieldaten.

**Request:**
```json
{
  "model": "llama3.2",
  "db_path": "data.db",
  "create_sample_data": true
}
```

### `GET /api/schema`
Gibt das komplette Datenbankschema zurück.

### `POST /api/reset`
Setzt die Konversationshistorie zurück.

### `GET /api/health`
Health-Check Endpunkt.

## 🛠️ Konfiguration

### Eigene Datenbank verwenden

```python
from src.agent import SQLiteAgent

# Agent mit eigener Datenbank erstellen
agent = SQLiteAgent(
    model="llama3.2",
    db_path="/path/to/your/database.db"
)
```

### Anderes Ollama-Model verwenden

Unterstützte Models:
- `llama3.2` (Standard, empfohlen)
- `llama3.1`
- `mistral`
- `codellama`
- Und alle anderen Ollama-kompatiblen Models

```bash
# Model herunterladen
ollama pull mistral

# Im Code verwenden
agent = SQLiteAgent(model="mistral")
```

### Custom System Prompt

```python
custom_prompt = """Du bist ein Experte für SQL-Datenbanken.
Antworte immer auf Deutsch und erkläre deine Queries."""

agent = SQLiteAgent(
    model="llama3.2",
    system_prompt=custom_prompt
)
```

## 📊 SQLite-Tool Details

Das SQLite-Tool bietet folgende Funktionen:

### Sichere Queries
- ✅ Nur `SELECT`-Statements erlaubt
- ❌ `INSERT`, `UPDATE`, `DELETE`, `DROP` blockiert
- 🔒 Automatisches LIMIT für große Resultsets
- 🛡️ SQL-Injection-Schutz

### Schema-Inspektion
```python
# Alle Tabellen anzeigen
tables = agent.db_tool.list_tables()

# Tabellen-Schema anzeigen
schema = agent.db_tool.describe_table("customers")

# Komplettes Schema
full_schema = agent.db_tool.get_schema()
```

### Query-Ausführung
```python
# Query ausführen
result = agent.db_tool.execute_query(
    "SELECT * FROM customers WHERE country = 'Germany'",
    max_results=10
)

print(result['columns'])  # ['id', 'name', 'email', 'country']
print(result['rows'])     # [(...), (...), ...]
```

## 🎨 Web Interface Anpassung

Das HTML-Template liegt in `templates/index.html` und kann frei angepasst werden:

- **Farben**: Ändere die CSS-Gradients in den `style`-Tags
- **Layout**: Responsive Design mit Flexbox
- **Animationen**: Smooth transitions und fade-ins
- **Streaming**: EventSource API für SSE

## 🔍 Troubleshooting

### Ollama verbindet nicht
```bash
# Prüfe ob Ollama läuft
curl http://localhost:11434/api/tags

# Starte Ollama
ollama serve
```

### Model nicht gefunden
```bash
# Liste verfügbare Models
ollama list

# Lade llama3.2
ollama pull llama3.2
```

### Port bereits in Verwendung
```bash
# Ändere Port in start.sh oder start.bat
python -m uvicorn src.server:app --port 8080
```

### Python-Dependencies fehlen
```bash
# Reinstalliere alle Dependencies
pip install -r requirements.txt --force-reinstall
```

## 📚 Technologie-Stack

- **Backend**: FastAPI, Uvicorn
- **AI/ML**: Ollama Python Client
- **Database**: SQLite3
- **Frontend**: Vanilla JavaScript, Server-Sent Events
- **Styling**: Custom CSS mit Gradients & Animations

## 🔐 Sicherheitshinweise

- Der Agent führt **nur** SELECT-Queries aus
- Keine Datenmanipulation möglich (INSERT/UPDATE/DELETE)
- Automatisches LIMIT für große Resultsets
- SQL-Injection-Schutz durch Parameter-Validation

## 🤝 Mitwirken

Verbesserungsvorschläge und Pull Requests sind willkommen!

## 📄 Lizenz

MIT License - Frei verwendbar für kommerzielle und private Projekte

## 🎯 Roadmap

- [ ] Unterstützung für PostgreSQL/MySQL
- [ ] Multi-Database-Support
- [ ] Export-Funktionen (CSV, JSON)
- [ ] Visualisierungen (Charts, Graphs)
- [ ] User-Authentication
- [ ] Query-Historie
- [ ] Favoriten-System für häufige Queries

## 📞 Support

Bei Fragen oder Problemen:
1. Prüfe die Troubleshooting-Sektion
2. Stelle sicher, dass Ollama läuft
3. Überprüfe die Logs im Terminal

---

**Viel Spaß mit deinem SQLite AI Agent! 🚀**
