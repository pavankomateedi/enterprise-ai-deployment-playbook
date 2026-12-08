from playbook.cli import main


def test_eval_command_passes():
    assert main(["eval"]) == 0


def test_demo_command_shows_agreement_and_review(capsys):
    assert main(["demo"]) == 0
    out = capsys.readouterr().out
    assert "DEMO-WATER: accepted" in out
    assert "DEMO-JUICE: human_review" in out
    assert "DEMO-VIT: accepted" in out
