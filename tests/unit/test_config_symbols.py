from pathlib import Path

import yaml


def test_symbols_yaml_valid() -> None:
    cfg = yaml.safe_load(Path("config/symbols.yaml").read_text())
    assert "symbols" in cfg
    assert len(cfg["symbols"]) == 8
    assert "AAPL" in cfg["symbols"]
    assert cfg["yfinance"]["auto_adjust"] is False
    assert cfg["yfinance"]["multi_level_index"] is False
