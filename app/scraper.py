from __future__ import annotations

import logging
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
import httpx

from .config import AIFA_LIST_URL, HTTP_TIMEOUT_SECONDS

logger = logging.getLogger(__name__)


class AIFADownloadError(RuntimeError):
    pass


SUPPORTED_EXTENSIONS = (".xlsx", ".ods", ".csv")


def _find_shortage_file(html: str, page_url: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    candidates: list[tuple[int, str]] = []
    for anchor in soup.find_all("a", href=True):
        href = anchor["href"]
        url = urljoin(page_url, href)
        if not url.lower().split("?")[0].endswith(SUPPORTED_EXTENSIONS):
            continue
        # AIFA's link label is often merely "Download"; inspect its enclosing
        # content as well, while favouring the comprehensive shortage list.
        context = " ".join(anchor.parent.stripped_strings).lower() if anchor.parent else ""
        label = " ".join(anchor.stripped_strings).lower()
        haystack = f"{label} {context} {url.lower()}"
        if "carent" not in haystack:
            continue
        score = 0
        if "elenco farmaci carenti" in haystack or "lista dei farmaci temporaneamente carenti" in haystack:
            score += 10
        if "completo" in haystack:
            score += 10
        if url.lower().split("?")[0].endswith(".xlsx"):
            score += 3
        candidates.append((score, url))
    if not candidates:
        raise AIFADownloadError("Could not find a Farmaci carenti spreadsheet on the AIFA page")
    return max(candidates, key=lambda candidate: candidate[0])[1]


def download_latest_shortages(destination: str | Path) -> Path:
    destination = Path(destination)
    try:
        with httpx.Client(timeout=httpx.Timeout(HTTP_TIMEOUT_SECONDS), follow_redirects=True) as client:
            page = client.get(AIFA_LIST_URL)
            page.raise_for_status()
            workbook_url = _find_shortage_file(page.text, str(page.url))
            response = client.get(workbook_url)
            response.raise_for_status()
    except (httpx.HTTPError, AIFADownloadError) as exc:
        logger.error("AIFA download failed: %s", exc)
        raise AIFADownloadError("AIFA is currently unreachable or its file could not be downloaded") from exc

    extension = next((suffix for suffix in SUPPORTED_EXTENSIONS if workbook_url.lower().split("?")[0].endswith(suffix)), ".xlsx")
    output = destination / f"farmaci_carenti{extension}"
    output.write_bytes(response.content)
    return output
