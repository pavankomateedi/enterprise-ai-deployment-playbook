"""Reference implementation for enterprise AI deployment patterns.

The package is deliberately small: a pluggable model interface, a
primary/secondary validator that fails closed, and an eval gate over a
synthetic golden set. No API keys are required.
"""

from playbook.eval_gate import GateReport, evaluate, load_golden
from playbook.models import LanguageModel, ScriptedModel
from playbook.validator import Decision, PrimarySecondaryValidator

__version__ = "0.1.0"

__all__ = [
    "Decision",
    "GateReport",
    "LanguageModel",
    "PrimarySecondaryValidator",
    "ScriptedModel",
    "evaluate",
    "load_golden",
]
