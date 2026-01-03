'use client';

import React from 'react';
import { Loader2, Database, Search, Edit3, Trash2, BrainCircuit } from 'lucide-react';
import { cn } from '@/lib/utils';

export type ChatStatus = 'thinking' | 'create_task' | 'query_tasks' | 'update_task' | 'delete_task' | null;

interface StatusIndicatorProps {
  status: ChatStatus;
  className?: string;
}

const STATUS_CONFIG = {
  thinking: {
    icon: BrainCircuit,
    text: 'Thinking...',
    color: 'text-blue-500'
  },
  create_task: {
    icon: Database,
    text: 'Creating task...',
    color: 'text-green-500'
  },
  query_tasks: {
    icon: Search,
    text: 'Searching tasks...',
    color: 'text-purple-500'
  },
  update_task: {
    icon: Edit3,
    text: 'Updating task...',
    color: 'text-amber-500'
  },
  delete_task: {
    icon: Trash2,
    text: 'Deleting task...',
    color: 'text-red-500'
  }
};

export function StatusIndicator({ status, className }: StatusIndicatorProps) {
  if (!status) return null;

  const config = STATUS_CONFIG[status as keyof typeof STATUS_CONFIG] || STATUS_CONFIG.thinking;
  const Icon = config.icon;

  return (
    <div className={cn('flex items-center gap-2 px-4 py-2 text-xs font-medium animate-pulse', className)}>
      <div className="relative flex items-center justify-center">
        <Loader2 className="h-4 w-4 animate-spin text-muted-foreground/40" />
        <Icon className={cn('absolute h-2.5 w-2.5', config.color)} />
      </div>
      <span className="text-muted-foreground">{config.text}</span>
    </div>
  );
}
