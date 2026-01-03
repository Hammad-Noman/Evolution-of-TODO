/**
 * Landing page - Simple version to debug loading issue.
 *
 * Reference: spec.md Section 5.2 (Landing Page)
 */

"use client";

import { Button } from "@/components/ui/button";
import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-4">
      <div className="max-w-2xl w-full text-center space-y-8">
        {/* Hero Section */}
        <div className="space-y-4">
          <h1 className="text-5xl font-bold text-slate-900 dark:text-slate-100">
            Todo App
          </h1>
          <p className="text-xl text-slate-600 dark:text-slate-400">
            Stay organized and boost your productivity
          </p>
        </div>

        {/* CTA Buttons */}
        <div className="flex gap-4 justify-center flex-wrap">
          <Link href="/register">
            <Button size="lg" className="px-8">
              Get Started
            </Button>
          </Link>
          <Link href="/login">
            <Button size="lg" variant="outline" className="px-8">
              Sign In
            </Button>
          </Link>
        </div>

        {/* Footer */}
        <div className="pt-8 text-sm text-slate-500 dark:text-slate-500">
          Phase II Full-Stack Todo Application
        </div>
      </div>
    </div>
  );
}
