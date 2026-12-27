"""The detailed code: data, forces and command line."""
from dataclasses import fields

import pytest

from swiss_ai_jobs import PROFESSIONS, Parameters, run
from swiss_ai_jobs.cli import main
from swiss_ai_jobs.model import JOBS


# Is the input data complete? 17 professions, 28 parameters, all shares add up to 100%, 4.886 million jobs.
def test_shares_add_up():
    assert len(PROFESSIONS) == 17 and len(fields(Parameters)) == 28
    assert sum(p.share_retiring for p in PROFESSIONS) == pytest.approx(1, abs=0.01)
    assert sum(p.share_beginners for p in PROFESSIONS) == pytest.approx(1, abs=0.01)
    assert JOBS == pytest.approx(4886, abs=1)


@pytest.mark.parametrize("changes", [{}, {"avoid": 50}, {"robots": 171, "ai_speed": 2}])
def test_forces_explain_the_gap(changes):
    """The forces add up to the balance (robots are not booked as a force of their own)."""
    last = run(**changes)[-1]
    robots = changes.get("robots", 0)
    assert sum(last.forces.values()) + robots == pytest.approx(last.balance, abs=1e-6)


# Do the commands work, and does a wrong name give an error?
def test_command_line(tmp_path, capsys):
    assert main(["run", "--set", "ai_speed=2", "--csv", str(tmp_path / "x.csv")]) == 0
    assert (tmp_path / "x.csv").read_text().count("\n") == 19
    assert main(["parameters"]) == 0
    assert "ai_speed" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["run", "--set", "nonsense=1"])
