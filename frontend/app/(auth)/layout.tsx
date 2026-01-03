/**
 * Authentication layout with centered card design.
 *
 * Reference: spec.md Section 5.1 (Login/Register Pages)
 * Task: T026 (Phase 3: Scenario A - Authentication Frontend)
 */

import type { Metadata } from "next";

export const metadata: Metadata = {
  title: "Authentication - Todo App",
  description: "Login or register to manage your tasks",
};

export default function AuthLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-slate-50 to-slate-100 dark:from-slate-900 dark:to-slate-800 p-4">
      <div className="w-full max-w-md">
        {/* App branding */}
        <div className="text-center mb-8">
          <h1 className="text-4xl font-bold text-slate-900 dark:text-slate-100 mb-2">
            Todo App
          </h1>
          <p className="text-slate-600 dark:text-slate-400">
            Phase II Full-Stack Web Application
          </p>
        </div>

        {/* Auth form card */}
        {children}
      </div>
    </div>
  );
}
