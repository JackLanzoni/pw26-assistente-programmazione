# Prepara l'ambiente di sviluppo del PW 26.
# Si lancia con "source avvia.sh": con "bash avvia.sh" la cartella e
# l'ambiente conda varrebbero solo dentro lo script.

cd "$(dirname "${BASH_SOURCE[0]}")" || return 1
conda activate pw26 || return 1

# Docker Desktop: lo apre se è spento e aspetta che sia pronto (al massimo 2 minuti)
if ! docker info > /dev/null 2>&1; then
    echo "Avvio Docker Desktop..."
    open -a Docker
    for _ in $(seq 60); do
        docker info > /dev/null 2>&1 && break
        sleep 2
    done
fi
docker info > /dev/null 2>&1 || { echo "Docker non è partito"; return 1; }

# Container della base dati: aspetta che PostgreSQL accetti connessioni (al massimo 30 secondi)
docker compose up -d || return 1
for _ in $(seq 30); do
    docker compose exec -T db pg_isready -q && break
    sleep 1
done
docker compose exec -T db pg_isready || return 1

# Ollama, per il modello
if ! curl -s -o /dev/null http://localhost:11434; then
    echo "Avvio Ollama..."
    open -a Ollama
fi

echo "Pronto: $(pwd)"
