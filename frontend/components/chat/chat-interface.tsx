'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { useChat } from '@/hooks/use-chat';
import { ChatWindow } from './chat-window';
import { ChatInput } from './chat-input';
import { SessionSidebar } from './session-sidebar';
import { StatusIndicator } from './status-indicator';
import { TaskForm } from '@/components/task-form';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';
import { Button } from '@/components/ui/button';
import { X } from 'lucide-react';
import { Session } from '@/lib/types/chat';
import { chatApi } from '@/lib/api-client';

interface ChatInterfaceProps {
  initialSessionId?: string;
}

export function ChatInterface({ initialSessionId }: ChatInterfaceProps) {
  const {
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
  } = useChat({ initialSessionId, autoConnect: !!initialSessionId });

  const [sessions, setSessions] = useState<Session[]>([]);
  const [formOpen, setFormOpen] = useState(false);
  const [formData, setFormData] = useState<{
    title?: string;
    priority?: number;
    due_date_text?: string;
  }>({});

  // Load sessions on mount
  useEffect(() => {
    const loadSessions = async () => {
      try {
        const data = await chatApi.getSessions();
        setSessions(data);
      } catch (err) {
        console.error('Failed to load sessions:', err);
      }
    };
    loadSessions();
  }, []);

  // Detect ui_action in assistant messages for form fallback
  useEffect(() => {
    const lastMessage = messages[messages.length - 1];
    if (lastMessage?.role === 'assistant') {
      const uiAction = lastMessage.metadata?.ui_action;
      if (uiAction === 'open_form') {
        setFormData({
          title: lastMessage.metadata?.form_data?.title,
          priority: lastMessage.metadata?.form_data?.priority,
          due_date_text: lastMessage.metadata?.form_data?.due_date_text,
        });
        setFormOpen(true);
      }
    }
  }, [messages]);

  const handleSelectSession = useCallback(
    async (sessionId: string) => {
      await loadSession(sessionId);
    },
    [loadSession]
  );

  const handleNewSession = useCallback(async () => {
    await createSession();
    // Refresh sessions list
    try {
      const data = await chatApi.getSessions();
      setSessions(data);
    } catch (err) {
      console.error('Failed to refresh sessions:', err);
    }
  }, [createSession]);

  const handleFormSubmit = async (data: any) => {
    // Submit the form data back to the chat or create the task
    // For now, we'll just close the modal
    setFormOpen(false);
  };

  return (
    <div className="flex h-[calc(100vh-4rem)] w-full overflow-hidden">
      {/* Sidebar */}
      <SessionSidebar
        sessions={sessions}
        activeSessionId={currentSessionId || undefined}
        onSelectSession={handleSelectSession}
        onNewSession={handleNewSession}
        isLoading={isLoading}
      />

      {/* Main Chat Area */}
      <div className="flex flex-1 flex-col overflow-hidden">
        {/* Error Banner */}
        {error && (
          <div className="bg-destructive/10 border-b border-destructive/20 p-3">
            <div className="flex items-center justify-between gap-4">
              <p className="text-sm text-destructive">{error}</p>
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={retryMessage}>
                  Retry
                </Button>
                <Button variant="ghost" size="sm" onClick={clearError}>
                  <X size={16} />
                </Button>
              </div>
            </div>
          </div>
        )}

        {/* Chat Window */}
        <ChatWindow
          messages={messages}
          isLoading={isLoading}
          status={status}
          className="flex-1"
        />

        {/* Input Area */}
        <ChatInput
          onSend={sendMessage}
          isLoading={isLoading}
          disabled={!currentSessionId && !isLoading}
        />
      </div>

      {/* Form Fallback Modal */}
      <Dialog open={formOpen} onOpenChange={setFormOpen}>
        <DialogContent className="sm:max-w-[425px]">
          <DialogHeader>
            <DialogTitle>Create Task</DialogTitle>
            <DialogDescription>
              Fill in the details to create your task.
            </DialogDescription>
          </DialogHeader>
          <TaskForm onSubmit={handleFormSubmit} />
        </DialogContent>
      </Dialog>
    </div>
  );
}
