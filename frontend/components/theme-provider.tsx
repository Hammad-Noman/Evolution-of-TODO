/**
 * Theme provider component for dark/light mode support.
 *
 * Reference: spec.md Section 5.2 (Scenario E.1 - Dark/Light Mode)
 * Task: T054 (Phase 6: Modern UX Patterns)
 */

"use client";

import * as React from "react";
import { ThemeProvider as NextThemesProvider } from "next-themes";

export function ThemeProvider({
  children,
  ...props
}: React.ComponentProps<typeof NextThemesProvider>) {
  return <NextThemesProvider {...props}>{children}</NextThemesProvider>;
}
