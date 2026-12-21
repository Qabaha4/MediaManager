import logging
import threading
from enum import Enum

from media_manager.config import MediaManagerConfig
from media_manager.indexer.schemas import IndexerQueryResult
from media_manager.torrent.download_clients.abstract_download_client import (
    AbstractDownloadClient,
)
from media_manager.torrent.download_clients.qbittorrent import QbittorrentDownloadClient
from media_manager.torrent.download_clients.sabnzbd import SabnzbdDownloadClient
from media_manager.torrent.download_clients.transmission import (
    TransmissionDownloadClient,
)
from media_manager.torrent.schemas import Torrent, TorrentStatus

log = logging.getLogger(__name__)


class DownloadClientType(Enum):
    """Types of download clients supported"""

    TORRENT = "torrent"
    USENET = "usenet"


class DownloadManager:
    """
    Manages download clients and routes downloads to the appropriate client
    based on the content type (torrent vs usenet).
    Only one torrent client and one usenet client are active at a time.
    """

    def __init__(self) -> None:
        self._torrent_client: AbstractDownloadClient | None = None
        self._usenet_client: AbstractDownloadClient | None = None
        self.config = MediaManagerConfig().torrents
        self._initialized = False
        self._init_lock = threading.Lock()

    def _ensure_clients(self) -> None:
        """Initialize download clients lazily, off the async event loop.

        Client constructors perform blocking network I/O (login/connection tests),
        so eagerly building them from synchronous FastAPI/Taskiq dependencies would
        stall the whole server when a client is unreachable.
        """
        if self._initialized:
            return
        with self._init_lock:
            if self._initialized:
                return
            self._initialize_clients()
            self._initialized = True

    def _initialize_clients(self) -> None:
        """Initialize and register the default download clients"""

        # Initialize torrent clients (prioritize qBittorrent, fallback to Transmission)
        if self.config.qbittorrent.enabled:
            try:
                self._torrent_client = QbittorrentDownloadClient()
            except Exception:
                log.exception("Failed to initialize qBittorrent client")

        # If qBittorrent is not available or failed, try Transmission
        if self._torrent_client is None and self.config.transmission.enabled:
            try:
                self._torrent_client = TransmissionDownloadClient()
            except Exception:
                log.exception("Failed to initialize Transmission client")

        # Initialize SABnzbd client for usenet
        if self.config.sabnzbd.enabled:
            try:
                self._usenet_client = SabnzbdDownloadClient()
            except Exception:
                log.exception("Failed to initialize SABnzbd client")

        active_clients = []
        if self._torrent_client:
            active_clients.append(f"torrent ({self._torrent_client.name})")
        if self._usenet_client:
            active_clients.append(f"usenet ({self._usenet_client.name})")
        if active_clients:
            log.debug("Active download clients: %s", ", ".join(active_clients))

    def _get_appropriate_client(
        self, indexer_result: IndexerQueryResult | Torrent
    ) -> AbstractDownloadClient:
        """
        Select the appropriate download client based on the indexer result

        :param indexer_result: The indexer query result to determine client type
        :return: The appropriate download client
        :raises RuntimeError: If no suitable client is available
        """
        self._ensure_clients()
        # Use the usenet flag from the indexer result to determine the client type
        if indexer_result.usenet:
            if not self._usenet_client:
                msg = "No usenet download client configured"
                raise RuntimeError(msg)
            return self._usenet_client
        if not self._torrent_client:
            msg = "No torrent download client configured"
            raise RuntimeError(msg)
        return self._torrent_client

    def download(self, indexer_result: IndexerQueryResult) -> Torrent:
        """
        Download content using the appropriate client

        :param indexer_result: The indexer query result to download
        :return: The torrent object representing the download
        """
        log.info(f"Processing download request for: {indexer_result.title}")

        client = self._get_appropriate_client(indexer_result)
        return client.download_torrent(indexer_result)

    def remove_torrent(self, torrent: Torrent, delete_data: bool = False) -> None:
        """
        Remove a torrent using the appropriate client

        :param torrent: The torrent to remove
        :param delete_data: Whether to delete the downloaded data
        """
        log.info(f"Removing torrent: {torrent.title}")

        client = self._get_appropriate_client(torrent)
        client.remove_torrent(torrent, delete_data)

    def get_torrent_status(self, torrent: Torrent) -> TorrentStatus:
        """
        Get the status of a torrent using the appropriate client

        :param torrent: The torrent to get status for
        :return: The current status of the torrent
        """
        client = self._get_appropriate_client(torrent)
        return client.get_torrent_status(torrent)

    def pause_torrent(self, torrent: Torrent) -> None:
        """
        Pause a torrent using the appropriate client

        :param torrent: The torrent to pause
        """
        log.info(f"Pausing torrent: {torrent.title}")

        client = self._get_appropriate_client(torrent)
        client.pause_torrent(torrent)

    def resume_torrent(self, torrent: Torrent) -> None:
        """
        Resume a torrent using the appropriate client

        :param torrent: The torrent to resume
        """
        log.info(f"Resuming torrent: {torrent.title}")

        client = self._get_appropriate_client(torrent)
        client.resume_torrent(torrent)


    def get_live_info(self, torrent_hash: str) -> dict | None:
        """Best-effort live telemetry for a torrent hash from the active client."""
        self._ensure_clients()
        client = self._torrent_client
        if client is None:
            return None
        try:
            if client.name == "qbittorrent":
                client.api_client.auth_log_in()
                try:
                    info_list = client.api_client.torrents_info(torrent_hashes=torrent_hash)
                finally:
                    client.api_client.auth_log_out()
                if not info_list:
                    return None
                info = info_list[0]
                eta = info.get("eta")
                return {
                    "progress": info.get("progress"),
                    "download_speed": info.get("dlspeed"),
                    "upload_speed": info.get("upspeed"),
                    "eta_seconds": eta if isinstance(eta, int) and eta >= 0 else None,
                    "downloaded_bytes": info.get("downloaded"),
                    "total_bytes": info.get("size"),
                    "state": info.get("state"),
                }
            if client.name == "transmission":
                torrent = client._client.get_torrent(torrent_hash)
                if torrent is None:
                    return None
                progress = getattr(torrent, "percent_done", None)
                if progress is None:
                    progress = getattr(torrent, "progress", None)
                eta = getattr(torrent, "eta", None)
                return {
                    "progress": progress,
                    "download_speed": getattr(torrent, "rate_download", None) or getattr(torrent, "download_speed", None),
                    "upload_speed": getattr(torrent, "rate_upload", None) or getattr(torrent, "upload_speed", None),
                    "eta_seconds": eta if isinstance(eta, (int, float)) and eta >= 0 else None,
                    "downloaded_bytes": getattr(torrent, "downloaded_ever", None),
                    "total_bytes": getattr(torrent, "total_size", None),
                    "state": getattr(torrent, "status", None),
                }
        except Exception:
            log.debug("get_live_info failed for %s", torrent_hash, exc_info=True)
            return None
        return None
