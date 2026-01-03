/**
 * Client-side providers for application.
 *
 * Includes TanStack Query for server state management.
 * Reference: plan.md (R005 - TanStack Query)
 * Task: T029 (Phase 3: Scenario A - Authentication Frontend)
 */

"use client";

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(
    () =>
      new QueryClient({
        defaultOptions: {
          queries: {
            retry: false,
            refetchOnWindowFocus: false,
          },
        },
      })
  );

  return (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
}
