import json
import logging
from collections.abc import AsyncIterator

from fastapi.responses import StreamingResponse

from media_manager.indexer.schemas import IndexerQueryResult

log = logging.getLogger(__name__)


def stream_indexer_results(
    batches: AsyncIterator[list[IndexerQueryResult]],
) -> StreamingResponse:
    """
    Convert an async iterator of result batches into an NDJSON HTTP stream.

    Each line is one JSON object:
    - {"type": "batch", "torrents": [...]}
    - {"type": "done", "count": N}
    - {"type": "error", "message": "..."}
    """

    async def generate() -> AsyncIterator[str]:
        total = 0
        try:
            async for batch in batches:
                if not batch:
                    continue
                total += len(batch)
                payload = ",".join(item.model_dump_json() for item in batch)
                yield '{"type":"batch","torrents":[' + payload + "]}\n"
            yield json.dumps({"type": "done", "count": total}) + "\n"
        except Exception as exc:
            log.exception("Streaming torrent search failed")
            yield (
                json.dumps({"type": "error", "message": str(exc) or "Search failed"})
                + "\n"
            )
        finally:
            aclose = getattr(batches, "aclose", None)
            if callable(aclose):
                try:
                    await aclose()
                except Exception:
                    log.debug("Closing torrent search stream failed", exc_info=True)

    return StreamingResponse(
        generate(),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
