'use client';

import React from 'react';
import { Button } from '@/components/ui/button';
import { Session } from '@/lib/types/chat';
import { MessageSquare, Plus, Clock, Search } from 'lucide-react';
import { cn } from '@/lib/utils';
import { format } from 'date-fns';

interface SessionSidebarProps {
  sessions: Session[];
  activeSessionId?: string;
  onSelectSession: (sessionId: string) => void;
  onNewSession: () => void;
  isLoading?: boolean;
}

export function SessionSidebar({
  sessions,
  activeSessionId,
  onSelectSession,
  onNewSession,
  isLoading
}: SessionSidebarProps) {
  return (
    <div className="flex h-full w-64 flex-col border-r bg-muted/30">
      <div className="p-4">
        <Button
          onClick={onNewSession}
          className="w-full justify-start gap-2 h-9"
          variant="outline"
        >
          <Plus size={16} />
          <span>New Chat</span>
        </Button>
      </div>

      <div className="flex-1 overflow-y-auto px-2">
        <div className="flex flex-col gap-1 py-2">
          {sessions.length === 0 && !isLoading && (
            <div className="flex flex-col items-center justify-center p-8 text-center opacity-50">
              <MessageSquare size={32} className="mb-2" />
              <p className="text-xs">No conversations yet</p>
            </div>
          )}

          {sessions.map((session) => (
            <button
              key={session.id}
              onClick={() => onSelectSession(session.id)}
              className={cn(
                'group flex w-full flex-col items-start gap-1 rounded-md px-3 py-2 text-left text-sm transition-colors hover:bg-muted',
                activeSessionId === session.id
                  ? 'bg-muted font-medium'
                  : 'text-muted-foreground'
              )}
            >
              <div className="flex w-full items-center justify-between gap-2">
                <span className="truncate">{session.title || 'New Chat'}</span>
              </div>
              <div className="flex items-center gap-1 text-[10px] opacity-60">
                <Clock size={10} />
                <span>
                  {format(new Date(session.started_at), 'MMM d, h:mm a')}
                </span>
              </div>
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}
