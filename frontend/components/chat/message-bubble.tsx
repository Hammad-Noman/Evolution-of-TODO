'use client';

import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { cn } from '@/lib/utils';
import { Message } from '@/lib/types/chat';
import { User, Bot, ThumbsUp, ThumbsDown } from 'lucide-react';
import { chatApi } from '@/lib/api-client';

interface MessageBubbleProps {
  message: Message;
  isLatest?: boolean;
}

export function MessageBubble({ message, isLatest }: MessageBubbleProps) {
  const isUser = message.role === 'user';
  const isAssistant = message.role === 'assistant';
  const [feedback, setFeedback] = useState<'up' | 'down' | null>(null);
  const [isSubmitting, setIsSubmitting] = useState(false);

  if (message.role === 'system' && process.env.NODE_ENV === 'production') {
    return null;
  }

  const submitFeedback = async (sentiment: 'up' | 'down') => {
    if (feedback || isSubmitting || !isAssistant) return;

    try {
      setIsSubmitting(true);
      await chatApi.submitFeedback(message.id, sentiment);
      setFeedback(sentiment);
    } catch (err) {
      console.error('Failed to submit feedback:', err);
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div
      className={cn(
        'flex w-full mb-4 gap-3 px-4',
        isUser ? 'flex-row-reverse' : 'flex-row'
      )}
    >
      <div
        className={cn(
          'flex h-8 w-8 shrink-0 select-none items-center justify-center rounded-md border shadow',
          isUser ? 'bg-primary text-primary-foreground' : 'bg-secondary text-secondary-foreground'
        )}
      >
        {isUser ? <User size={18} /> : <Bot size={18} />}
      </div>
      <div
        className={cn(
          'flex max-w-[80%] flex-col gap-2 rounded-lg px-4 py-2 text-sm shadow-sm',
          isUser
            ? 'bg-primary text-primary-foreground'
            : 'bg-muted text-muted-foreground'
        )}
      >
        {isAssistant ? (
          <div className="prose prose-sm dark:prose-invert max-w-none break-words">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {message.content}
            </ReactMarkdown>
          </div>
        ) : (
          <div className="whitespace-pre-wrap break-words">{message.content}</div>
        )}

        {message.metadata?.error && (
          <div className="mt-2 rounded bg-destructive/15 p-2 text-xs text-destructive">
            {message.metadata.error}
          </div>
        )}

        {/* Feedback buttons for assistant messages */}
        {isAssistant && (
          <div className="flex items-center gap-1 pt-2 mt-1 border-t border-current/10">
            <button
              onClick={() => submitFeedback('up')}
              disabled={feedback !== null || isSubmitting}
              className={cn(
                'flex items-center justify-center h-6 w-6 rounded hover:bg-current/10 transition-colors',
                feedback === 'up' && 'text-green-500 bg-green-500/10',
                feedback !== null && 'opacity-50 cursor-not-allowed'
              )}
              title="Thumbs up"
            >
              <ThumbsUp size={14} />
            </button>
            <button
              onClick={() => submitFeedback('down')}
              disabled={feedback !== null || isSubmitting}
              className={cn(
                'flex items-center justify-center h-6 w-6 rounded hover:bg-current/10 transition-colors',
                feedback === 'down' && 'text-red-500 bg-red-500/10',
                feedback !== null && 'opacity-50 cursor-not-allowed'
              )}
              title="Thumbs down"
            >
              <ThumbsDown size={14} />
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
