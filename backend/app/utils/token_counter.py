"""Token counting and context pruning utilities.

Reference: spec.md Section 4.2 (Session Management).
Task: T-002 (Session Management Service).
"""

from typing import List, Dict


def count_tokens(text: str) -> int:
    """Count tokens in text using GPT-4 tokenizer (cl100k_base).

    Uses tiktoken library for accurate token counting.

    Args:
        text: Input text to tokenize.

    Returns:
        Number of tokens in the text.

    Example:
        >>> count_tokens("Hello, world!")
        4
    """
    try:
        import tiktoken
    except ImportError:
        # Fallback: rough estimate (1 token ≈ 4 chars for English)
        return len(text) // 4

    encoding = tiktoken.get_encoding("cl100k_base")
    tokens = encoding.encode(text)
    return len(tokens)


def prune_context(messages: List[Dict], max_tokens: int) -> List[Dict]:
    """Prune oldest messages until total tokens fit within limit.

    Uses FIFO (First In, First Out) strategy: removes oldest messages first.

    Args:
        messages: List of message dictionaries with 'role' and 'content' keys.
        max_tokens: Maximum total tokens allowed (excluding system prompt).

    Returns:
        Pruned list of messages with token count <= max_tokens.

    Example:
        >>> messages = [
        ...     {"role": "user", "content": "Hello"},
        ...     {"role": "assistant", "content": "Hi there!"},
        ...     {"role": "user", "content": "How are you?"}
        ... ]
        >>> pruned = prune_context(messages, max_tokens=10)
        >>> len(pruned) <= 3
        True
    """
    # Keep system messages (they should not be pruned)
    system_messages = [msg for msg in messages if msg.get("role") == "system"]
    conversation_messages = [msg for msg in messages if msg.get("role") != "system"]

    # Count tokens for each message
    message_tokens = [
        {"message": msg, "tokens": count_tokens(msg.get("content", ""))}
        for msg in conversation_messages
    ]

    # Keep removing oldest messages until we fit within limit
    total_tokens = sum(item["tokens"] for item in message_tokens)
    while total_tokens > max_tokens and message_tokens:
        removed = message_tokens.pop(0)  # Remove oldest (FIFO)
        total_tokens -= removed["tokens"]

    # Return system messages + remaining conversation (in order)
    pruned = system_messages + [item["message"] for item in message_tokens]
    return pruned
