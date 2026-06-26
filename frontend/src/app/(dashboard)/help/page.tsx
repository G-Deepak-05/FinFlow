'use client';

import React from 'react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { HelpCircle, Shield, PiggyBank, Terminal } from 'lucide-react';

export default function HelpPage() {
  const docs = [
    {
      title: 'ML Anomaly Flags',
      icon: Shield,
      content: 'Our ML system scans every expense log for anomaly probability metrics based on department averages. If a transaction has a high risk score, it will be flagged for investigation.',
    },
    {
      title: 'Managing Budgets',
      icon: PiggyBank,
      content: 'You can create budgets for divisions. Setting warnings alerts the slack/email webhooks when spent amount exceeds 75% or 90% threshold marks.',
    },
    {
      title: 'REST Gateway APIs',
      icon: Terminal,
      content: 'FinFlow exposes standard REST APIs via the Traefik Gateway proxy on port 80. All endpoints require Bearer JWT authorization tokens.',
    },
  ];

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold tracking-tight flex items-center gap-2">
          <HelpCircle size={28} className="text-blue-500" /> Help Center
        </h1>
        <p className="text-muted-foreground">Learn how to configure workspace rules and interpret anomaly logs.</p>
      </div>

      <div className="grid gap-6 md:grid-cols-3">
        {docs.map((doc, idx) => {
          const Icon = doc.icon;
          return (
            <Card key={idx} className="border-white/5 bg-neutral-900/40">
              <CardHeader className="flex flex-row items-center gap-2 pb-2">
                <Icon size={18} className="text-blue-400" />
                <CardTitle className="text-base text-white">{doc.title}</CardTitle>
              </CardHeader>
              <CardContent>
                <p className="text-xs text-neutral-400 leading-relaxed">{doc.content}</p>
              </CardContent>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
