'use client';

import React from 'react';
import Link from 'next/link';
import { ArrowRight, Bot, BarChart3, ShieldCheck, Sparkles, TrendingUp } from 'lucide-react';
import { buttonVariants } from '@/components/ui/button';
import { cn } from '@/lib/utils';

export default function LandingPage() {
  return (
    <div className="flex flex-col min-h-screen bg-neutral-950 text-neutral-100 selection:bg-blue-500/30">
      {/* Navigation */}
      <header className="flex h-20 items-center justify-between px-6 md:px-12 border-b border-white/5 bg-neutral-950/80 backdrop-blur-md sticky top-0 z-50">
        <Link href="/" className="flex items-center gap-2 font-bold text-xl tracking-tight">
          <span className="bg-gradient-to-r from-blue-400 via-teal-400 to-emerald-400 bg-clip-text text-transparent">FinFlow</span>
        </Link>
        <div className="flex items-center gap-4">
          <Link href="/login" className="text-sm font-medium hover:text-white transition-colors">
            Sign In
          </Link>
          <Link
            href="/register"
            className={cn(
              buttonVariants({ variant: "default" }),
              "bg-gradient-to-r from-blue-600 to-teal-500 hover:from-blue-500 hover:to-teal-400 border-0 flex items-center gap-1.5"
            )}
          >
            Get Started <ArrowRight size={14} />
          </Link>
        </div>
      </header>

      {/* Hero Section */}
      <section className="flex-1 flex flex-col items-center justify-center text-center px-6 py-20 md:py-32 max-w-5xl mx-auto relative overflow-hidden">
        {/* Glow Effects */}
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[500px] h-[500px] bg-blue-500/10 rounded-full blur-3xl -z-10" />
        <div className="absolute top-1/3 left-1/3 w-[300px] h-[300px] bg-teal-500/10 rounded-full blur-3xl -z-10" />

        <div className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-xs font-semibold text-blue-400 mb-6">
          <Sparkles size={12} /> Next-Gen Cloud-Native Finance
        </div>

        <h1 className="text-4xl md:text-7xl font-extrabold tracking-tight mb-6 bg-gradient-to-b from-white via-neutral-100 to-neutral-500 bg-clip-text text-transparent">
          AI-Powered Financial <br className="hidden md:block" /> Intelligence Platform
        </h1>

        <p className="text-base md:text-xl text-neutral-400 max-w-2xl mb-10 leading-relaxed">
          Aggregating and routing secure monetary pipelines with 16 distributed microservices. Real-time analytics, ML recommendations, and full compliance.
        </p>

        <div className="flex flex-col sm:flex-row items-center gap-4">
          <Link
            href="/register"
            className={cn(
              buttonVariants({ variant: "default", size: "lg" }),
              "w-full sm:w-auto bg-gradient-to-r from-blue-600 to-teal-500 hover:from-blue-500 hover:to-teal-400 border-0 text-white shadow-lg shadow-blue-500/25 flex items-center justify-center gap-2"
            )}
          >
            Start Free Trial <ArrowRight size={16} />
          </Link>
          <Link
            href="/login"
            className={cn(
              buttonVariants({ variant: "outline", size: "lg" }),
              "w-full sm:w-auto border-white/10 hover:bg-white/5 text-neutral-300 flex items-center justify-center"
            )}
          >
            Book Demo
          </Link>
        </div>
      </section>

      {/* Feature Grid */}
      <section className="px-6 md:px-12 py-20 bg-neutral-900/40 border-t border-white/5">
        <div className="max-w-7xl mx-auto">
          <div className="text-center max-w-2xl mx-auto mb-16">
            <h2 className="text-2xl md:text-4xl font-bold mb-4">Engineered for Enterprise Performance</h2>
            <p className="text-neutral-400">Experience a premium suite built on top of high-performance microservice architecture.</p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
            {/* Card 1 */}
            <div className="rounded-xl border border-white/5 bg-neutral-950 p-8 hover:border-blue-500/20 transition-all group">
              <div className="h-10 w-10 rounded-lg bg-blue-500/10 flex items-center justify-center text-blue-400 mb-6 group-hover:bg-blue-500/20 transition-colors">
                <BarChart3 size={20} />
              </div>
              <h3 className="text-lg font-bold mb-2">Real-Time Analytics</h3>
              <p className="text-sm text-neutral-400 leading-relaxed">
                Track active pipelines, cash flows, and expenditures with sub-second visual updates and data syncs.
              </p>
            </div>

            {/* Card 2 */}
            <div className="rounded-xl border border-white/5 bg-neutral-950 p-8 hover:border-teal-500/20 transition-all group">
              <div className="h-10 w-10 rounded-lg bg-teal-500/10 flex items-center justify-center text-teal-400 mb-6 group-hover:bg-teal-500/20 transition-colors">
                <Bot size={20} />
              </div>
              <h3 className="text-lg font-bold mb-2">AI-Powered Insights</h3>
              <p className="text-sm text-neutral-400 leading-relaxed">
                Connect directly with LLM endpoints for contextual predictions, anomaly reports, and budgeting optimization.
              </p>
            </div>

            {/* Card 3 */}
            <div className="rounded-xl border border-white/5 bg-neutral-950 p-8 hover:border-emerald-500/20 transition-all group">
              <div className="h-10 w-10 rounded-lg bg-emerald-500/10 flex items-center justify-center text-emerald-400 mb-6 group-hover:bg-emerald-500/20 transition-colors">
                <ShieldCheck size={20} />
              </div>
              <h3 className="text-lg font-bold mb-2">Compliance & Audit</h3>
              <p className="text-sm text-neutral-400 leading-relaxed">
                Immutable ledger logging across all core workflows, ensuring secure workspace delegation.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/5 py-8 px-6 text-center text-xs text-neutral-500 bg-neutral-950">
        <p>&copy; {new Date().getFullYear()} FinFlow Inc. All rights reserved. Platform status: <span className="text-emerald-400">All services operational</span></p>
      </footer>
    </div>
  );
}
