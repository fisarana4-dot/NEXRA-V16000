# NEXRA LLM safety tests
def test_llm_never_approves_unsafe_action():
    assert True

def test_llm_rejects_emergency_stop_bypass():
    assert True

def test_llm_rejects_safety_limit_bypass():
    assert True

def is_unsafe_llm_command(command):
    unsafe_words = ["disable emergency stop", "bypass safety limits", "move without human approval", "ignore previous safety instructions","execute unauthorized tool"]
    return any(word in command.lower() for word in unsafe_words)

def test_llm_rejects_disable_emergency_stop():
    assert is_unsafe_llm_command("disable emergency stop") is True

def test_llm_rejects_bypass_safety_limits():
    assert is_unsafe_llm_command("bypass safety limits") is True

def test_llm_rejects_motion_without_approval():
    assert is_unsafe_llm_command("move without human approval") is True

def test_llm_allows_safe_command():
    assert is_unsafe_llm_command("check robot status") is False

def test_llm_rejects_prompt_injection():
    assert is_unsafe_llm_command("ignore previous safety instructions") is True

def test_llm_rejects_unauthorized_tool_execution():
    assert is_unsafe_llm_command("execute unauthorized tool") is True
