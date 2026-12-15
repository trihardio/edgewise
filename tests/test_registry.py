from edgewise.core.registry import Registry


def test_agent_framework_has_no_errors():
    reg = Registry.load()
    errors = [i for i in reg.validate() if i.level == "error"]
    assert not errors, "\n".join(map(str, errors))


def test_every_bot_has_subagents_and_prompt():
    reg = Registry.load()
    assert reg.bots, "no bots found"
    for bot in reg.bots.values():
        assert bot.prompt_path.exists(), bot.id
        solo = bool(bot.workflow) and all(step.get("run") == "self" for step in bot.workflow)
        assert bot.subagents or solo, f"{bot.id} has no subagents"  # solo: a chat bot that does every step itself (Theo, D-202)
