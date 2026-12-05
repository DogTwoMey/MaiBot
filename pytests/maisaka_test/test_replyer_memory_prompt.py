from types import SimpleNamespace

import pytest

from src.chat.replyer.maisaka_generator_base import BaseMaisakaReplyGenerator


def test_build_request_messages_places_reference_info_after_history(monkeypatch: pytest.MonkeyPatch) -> None:
    """Replyer 应将当轮记忆参考置于历史之后，保持 system prompt 的 KV 缓存前缀稳定。"""
    generator = object.__new__(BaseMaisakaReplyGenerator)
    generator.chat_stream = SimpleNamespace(is_group_session=True)
    captured_context: dict[str, str] = {}

    monkeypatch.setattr(generator, "_resolve_session_id", lambda stream_id: "session-a")
    monkeypatch.setattr(generator, "_resolve_prompt_profile", lambda model_info=None: "standard")
    monkeypatch.setattr(generator, "_build_chat_attention_block", lambda session_id: "")
    monkeypatch.setattr(generator, "_build_replyer_output_instruction", lambda: "output")
    monkeypatch.setattr(generator, "_build_personality_prompt", lambda: "identity")
    monkeypatch.setattr(generator, "_select_reply_style", lambda: "style")
    monkeypatch.setattr(generator, "_select_temporary_reply_style", lambda: "")
    monkeypatch.setattr(generator, "_build_history_messages", lambda history, visual: [])
    monkeypatch.setattr(generator, "_build_final_user_message", lambda **kwargs: "final")
    monkeypatch.setattr(
        "src.chat.replyer.maisaka_generator_base.build_system_guidance_prompt",
        lambda bot_name: f"system guidance for {bot_name}",
    )

    def fake_load_prompt(prompt_name: str, **context: str) -> str:
        assert prompt_name == "maisaka_replyer"
        captured_context.update(context)
        return "system prompt"

    monkeypatch.setattr(generator, "_load_prompt", fake_load_prompt, raising=False)

    items = generator._build_request_messages(
        chat_history=[],
        reply_message=None,
        reply_reason="",
        reply_tool_args={"reference_info": "用户喜欢深夜打游戏"},
    )

    assert "long_term_memory_block" not in captured_context
    assert captured_context["system_guidance"].startswith("system guidance for")
    assert items[0].parts[0].text == "system prompt"
    assert any("用户喜欢深夜打游戏" in part.text for item in items[1:] for part in item.parts)
