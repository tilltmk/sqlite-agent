"""
Demo script für den SQLite AI Agent
Zeigt wie man den Agenten programmatisch nutzen kann.
"""

import asyncio
from src.agent import SQLiteAgent


async def main():
    """Hauptfunktion für die Demo."""

    print("🤖 SQLite AI Agent Demo")
    print("=" * 50)
    print()

    # Agent initialisieren
    print("📦 Initialisiere Agent...")
    agent = SQLiteAgent(
        model="llama3.2",
        db_path="demo.db"
    )

    # Beispieldaten erstellen
    print("📊 Erstelle Beispieldaten...")
    agent.initialize_sample_data()
    print("✅ Beispieldaten erstellt!")
    print()

    # Beispiel-Queries
    queries = [
        "Zeige mir alle Tabellen in der Datenbank",
        "Wie viele Kunden haben wir?",
        "Zeige mir die 3 teuersten Bestellungen"
    ]

    for i, query in enumerate(queries, 1):
        print(f"\n{'=' * 50}")
        print(f"Query {i}: {query}")
        print('=' * 50)
        print()

        # Stream die Antwort
        async for chunk in agent.chat_stream(query):
            if chunk['type'] == 'content':
                print(chunk['content'], end='', flush=True)
            elif chunk['type'] == 'tool_call':
                print(f"\n\n🔧 Tool: {chunk['tool_name']}")
                print(f"📝 Arguments: {chunk['arguments']}")
            elif chunk['type'] == 'tool_result':
                print(f"✅ Result: {chunk['result']}")
                print()
            elif chunk['type'] == 'error':
                print(f"\n❌ Error: {chunk['content']}")

        print("\n")

    print("\n" + "=" * 50)
    print("✨ Demo abgeschlossen!")
    print("=" * 50)


if __name__ == "__main__":
    print("\n⚠️  Hinweis: Stelle sicher, dass Ollama läuft!")
    print("   Start: ollama serve")
    print("   Model: ollama pull llama3.2")
    print()

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n\n👋 Demo beendet!")
    except Exception as e:
        print(f"\n❌ Fehler: {e}")
        print("\nStelle sicher, dass:")
        print("1. Ollama läuft (ollama serve)")
        print("2. Das Model verfügbar ist (ollama pull llama3.2)")
