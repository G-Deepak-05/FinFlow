'use client';

import React, { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { FileText, FileSpreadsheet, Loader2, Download, CheckCircle } from 'lucide-react';

export default function ReportsPage() {
  const [generatingId, setGeneratingId] = useState<string | null>(null);

  const reportTemplates = [
    { id: 'pl-statement', name: 'Profit & Loss Statement', description: 'Monthly income summary compared to core service expenses.', format: 'PDF', icon: FileText },
    { id: 'expense-ledger', name: 'Expense Ledger Detail', description: 'Complete transaction report filtered by department and category.', format: 'Spreadsheet', icon: FileSpreadsheet },
    { id: 'tax-summary', name: 'Corporate Tax Summary', description: 'End-of-year tax deduction categories and computed totals.', format: 'PDF', icon: FileText },
  ];

  const handleGenerate = (id: string, name: string) => {
    setGeneratingId(id);
    setTimeout(() => {
      setGeneratingId(null);
      toast.success(`Generated report "${name}"! Initiating download.`);
    }, 2000);
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Reports</h1>
        <p className="text-muted-foreground">Download or schedule corporate financial report sheets.</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
        {reportTemplates.map((template) => {
          const Icon = template.icon;
          const isPending = generatingId === template.id;

          return (
            <Card key={template.id} className="border-white/5 bg-neutral-900/40 flex flex-col justify-between">
              <CardHeader>
                <div className="flex justify-between items-center mb-2">
                  <div className="p-2 bg-neutral-950 rounded-lg text-blue-400">
                    <Icon size={20} />
                  </div>
                  <span className={`text-[10px] px-1.5 py-0.5 rounded font-semibold ${
                    template.format === 'PDF' ? 'bg-red-500/10 text-red-400' : 'bg-green-500/10 text-green-400'
                  }`}>
                    {template.format}
                  </span>
                </div>
                <CardTitle className="text-base text-white">{template.name}</CardTitle>
                <CardDescription className="text-xs text-neutral-400 leading-relaxed pt-1">
                  {template.description}
                </CardDescription>
              </CardHeader>
              <CardFooter className="pt-2 border-t border-white/5">
                <Button
                  onClick={() => handleGenerate(template.id, template.name)}
                  disabled={isPending}
                  className="w-full bg-neutral-950 hover:bg-neutral-800 border border-white/10 hover:border-white/20 gap-1.5 text-xs text-neutral-300"
                >
                  {isPending ? (
                    <>
                      <Loader2 size={12} className="animate-spin text-blue-500" /> Generating...
                    </>
                  ) : (
                    <>
                      <Download size={12} /> Generate & Download
                    </>
                  )}
                </Button>
              </CardFooter>
            </Card>
          );
        })}
      </div>
    </div>
  );
}
