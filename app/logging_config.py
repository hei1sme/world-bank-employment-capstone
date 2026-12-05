from __future__ import annotations

import json
import logging
from pathlib import Path


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload = {
            "level": record.levelname.lower(),
            "event": record.msg,
            "logger": record.name,
        }
        payload.update(getattr(record, "extra_fields", {}))
        return json.dumps(payload, ensure_ascii=True)


class JsonAdapter(logging.LoggerAdapter):
    def process(self, msg, kwargs):
        extra = kwargs.pop("extra", {})
        fields = dict(extra)
        for key in ("country", "year", "value", "status"):
            if key in kwargs:
                fields[key] = kwargs.pop(key)
        return msg, {**kwargs, "extra": {"extra_fields": fields}}


def configure_logger(name: str = "employment-api", log_path: Path | str = "data/logs/api.log") -> JsonAdapter:
    path = Path(log_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False

    logger.handlers.clear()
    handler = logging.FileHandler(path, encoding="utf-8")
    handler.setFormatter(JsonFormatter())
    logger.addHandler(handler)

    return JsonAdapter(logger, {})
