from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class FrameworkConfig:
    suite: str
    strict_async: bool = True


def test_framework_configuration_smoke() -> None:
    cfg = FrameworkConfig(suite="storefront-qa-suite")
    assert cfg.suite == "storefront-qa-suite"
    assert cfg.strict_async is True
