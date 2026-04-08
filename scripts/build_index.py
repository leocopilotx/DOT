from pathlib import Path
import sys

# Add project root explicitly so this script behaves the same whether invoked as
# `python scripts/build_index.py` or from a different working directory.
# This keeps index rebuild instructions reproducible for evaluators.
sys.path.append(str(Path(__file__).resolve().parents[1]))

from app.services.search_service import build_index


if __name__ == "__main__":
    # Dedicated rebuild entrypoint ensures semantic artifacts can be regenerated
    # after corpus changes without needing to start the API server.
    build_index()
