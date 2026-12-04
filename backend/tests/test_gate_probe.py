"""Temporary probe used to verify the GitHub merge gate fails on red checks."""


def test_gate_probe_fails_on_purpose():
    assert False, "intentional failure to verify the gate"
