'use client';

import { useState, useEffect, useRef, useCallback } from 'react';
import { chatApi, ChatResponse } from '@/lib/api-client';
import { Message, Session } from '@/lib/types/chat';

interface UseChatOptions {
  initialSessionId?: string;
  autoConnect?: boolean;
}

interface UseChatReturn {
  messages: Message[];
  isLoading: boolean;
  error: string | null;
  currentSessionId: string | null;
  status: 'idle' | 'thinking' | 'create_task' | 'query_tasks' | 'update_task' | 'delete_task' | null;
  sendMessage: (content: string) => Promise<void>;
  retryMessage: () => Promise<void>;
  clearError: () => void;
  createSession: () => Promise<void>;
  loadSession: (sessionId: string) => Promise<void>;
  messagesEndRef: React.RefObject<HTMLDivElement>;
}

export function useChat(options: UseChatOptions = {}): UseChatReturn {
  const { initialSessionId, autoConnect = false } = options;

  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [currentSessionId, setCurrentSessionId] = useState<string | null>(initialSessionId || null);
  const [status, setStatus] = useState<UseChatReturn['status']>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);

  // Auto-scroll to bottom on new messages
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, status]);

  // Determine status from metadata
  const getStatusFromMetadata = (
    metadata?: ChatResponse['metadata']
  ): UseChatReturn['status'] => {
    if (!metadata?.tool_calls?.length) return null;

    const latestToolCall = metadata.tool_calls[metadata.tool_calls.length - 1];
    switch (latestToolCall.tool_call) {
      case 'create_task':
        return 'create_task';
      case 'query_tasks':
        return 'query_tasks';
      case 'update_task':
        return 'update_task';
      case 'delete_task':
        return 'delete_task';
      default:
        return 'thinking';
    }
  };

  // Load session history
  const loadSession = useCallback(async (sessionId: string) => {
    try {
      setIsLoading(true);
      setError(null);

      const response = await chatApi.getSessionMessages(sessionId);
      setMessages(response.messages);
      setCurrentSessionId(sessionId);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to load conversation';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Create new session
  const createSession = useCallback(async () => {
    try {
      setIsLoading(true);
      setError(null);

      const session = await chatApi.createSession();
      setCurrentSessionId(session.id);
      setMessages([]);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to create session';
      setError(message);
    } finally {
      setIsLoading(false);
    }
  }, []);

  // Send message
  const sendMessage = useCallback(async (content: string) => {
    if (!content.trim() || isLoading) return;

    // Optimistic update: add user message immediately
    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content: content.trim(),
      created_at: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessage]);
    setError(null);
    setStatus('thinking');
    setIsLoading(true);

    try {
      const response = await chatApi.sendMessage({
        message: content,
        session_id: currentSessionId || undefined,
      });

      // Add assistant message
      const assistantMessage: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: response.message,
        created_at: new Date().toISOString(),
        metadata: response.metadata,
      };

      setMessages((prev) => [...prev, assistantMessage]);

      // Update session ID if this was a new session
      if (response.session_id !== currentSessionId) {
        setCurrentSessionId(response.session_id);
      }

      setStatus(null);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Failed to send message';
      setError(message);

      // Remove optimistic user message on error
      setMessages((prev) => prev.slice(0, -1));
    } finally {
      setIsLoading(false);
    }
  }, [currentSessionId, isLoading]);

  // Retry last failed message
  const retryMessage = useCallback(async () => {
    const lastUserMessage = [...messages]
      .reverse()
      .find((m) => m.role === 'user');

    if (lastUserMessage && error) {
      await sendMessage(lastUserMessage.content);
    }
  }, [messages, error, sendMessage]);

  // Clear error
  const clearError = useCallback(() => {
    setError(null);
  }, []);

  // Auto-load session if provided
  useEffect(() => {
    if (autoConnect && initialSessionId) {
      loadSession(initialSessionId);
    }
  }, [autoConnect, initialSessionId, loadSession]);

  return {
    messages,
    isLoading,
    error,
    currentSessionId,
    status,
    sendMessage,
    retryMessage,
    clearError,
    createSession,
    loadSession,
    messagesEndRef,
  };
}
