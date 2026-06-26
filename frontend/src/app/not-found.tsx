'use client';

import React from 'react';
import Link from 'next/link';
import { ShieldQuestion, Home } from 'lucide-react';
import { buttonVariants } from '@/components/ui/button';
import { cn } from '@/lib/utils';

export default function NotFoundPage() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-neutral-950 px-4">
      {/* Glow Effect */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[350px] h-[350px] bg-blue-500/5 rounded-full blur-3xl -z-10" />

      <div className="text-center space-y-6 max-w-md">
        <div className="h-16 w-16 rounded-full bg-blue-500/10 flex items-center justify-center text-blue-400 mx-auto animate-bounce">
          <ShieldQuestion size={32} />
        </div>

        <div className="space-y-2">
          <h1 className="text-4xl font-extrabold tracking-tight text-white">404 - Page Not Found</h1>
          <p className="text-sm text-neutral-400">
            The page you are looking for does not exist or has been shifted to another ledger pool.
          </p>
        </div>

        <Link
          href="/"
          className={cn(
            buttonVariants({ variant: "default" }),
            "bg-gradient-to-r from-blue-600 to-teal-500 hover:from-blue-500 hover:to-teal-400 border-0 font-semibold gap-1.5 px-6"
          )}
        >
          <Home size={14} /> Go to Dashboard
        </Link>
      </div>
    </div>
  );
}
