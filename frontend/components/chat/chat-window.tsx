'use client';

import React, { useEffect, useRef } from 'react';
import { MessageBubble } from './message-bubble';
import { StatusIndicator, ChatStatus } from './status-indicator';
import { Message } from '@/lib/types/chat';
import { cn } from '@/lib/utils';

interface ChatWindowProps {
  messages: Message[];
  isLoading: boolean;
  status: ChatStatus;
  className?: string;
}

export function ChatWindow({ messages, isLoading, status, className }: ChatWindowProps) {
  const scrollRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, status]);

  return (
    <div
      ref={scrollRef}
      className={cn(
        'flex flex-1 flex-col overflow-y-auto py-4 scroll-smooth',
        className
      )}
    >
      {messages.length === 0 && !isLoading && (
        <div className="flex flex-1 flex-col items-center justify-center text-center p-8">
          <div className="rounded-full bg-muted p-4 mb-4">
            <span className="text-4xl text-muted-foreground">🤖</span>
          </div>
          <h3 className="text-lg font-semibold">Welcome to Task AI</h3>
          <p className="text-sm text-muted-foreground max-w-xs mt-2">
            Ask me to create, search, or update your tasks. Try saying "Add a task to buy groceries tomorrow."
          </p>
        </div>
      )}

      <div className="flex flex-col gap-2">
        {messages.map((message, index) => (
          <MessageBubble
            key={message.id || index}
            message={message}
            isLatest={index === messages.length - 1}
          />
        ))}
      </div>

      {isLoading && (
        <StatusIndicator
          status={status}
          className="mt-2"
        />
      )}

      {/* Spacer for bottom */}
      <div className="h-4 shrink-0" />
    </div>
  );
}
