import json

from app.logging_config import configure_logger


def test_structured_log_writes_to_temporary_file(tmp_path):
    log_path = tmp_path / "test.log"
    logger = configure_logger("test-logger", log_path)

    logger.info("prediction_completed", country="USA", year=2023, value=60.0)

    line = log_path.read_text(encoding="utf-8").strip()
    event = json.loads(line)
    assert event["event"] == "prediction_completed"
    assert event["country"] == "USA"
    assert event["year"] == 2023
