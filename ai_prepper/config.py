from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path


SUPPORTED_EXTENSIONS = {".docx", ".xlsx", ".pptx", ".pdf", ".epub", ".html", ".htm"}


@dataclass(slots=True)
class AppConfig:
    mode: str
    input_dir: Path
    output_root: Path
    timestamp: str
    verbose: bool = False

    @property
    def mode_output_dir(self) -> Path:
        return self.output_root / self.mode / self.timestamp


def default_timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")
