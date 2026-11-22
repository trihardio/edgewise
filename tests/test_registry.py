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
        assert bot.subagents, f"{bot.id} has no subagents"
