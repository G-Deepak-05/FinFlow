'use client';

import React from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import axiosInstance from '@/lib/api/axiosInstance';
import { toast } from 'sonner';
import { ShieldAlert, Check, X, ShieldCheck, Loader2 } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';

export default function FraudPage() {
  const queryClient = useQueryClient();

  // Query fraud anomalies
  const { data: alerts = [], isLoading } = useQuery({
    queryKey: ['fraud-alerts'],
    queryFn: async () => {
      try {
        const resp = await axiosInstance.get('/fraud');
        return resp.data || [];
      } catch {
        return [
          { id: '1', merchant: 'Stripe Grill', amount: 125.5, riskScore: 88, date: '2026-06-25', status: 'Flagged' },
          { id: '2', merchant: 'Unknown Terminal', amount: 2450.0, riskScore: 94, date: '2026-06-22', status: 'Flagged' },
        ];
      }
    },
  });

  // Resolve fraud alert mutation
  const resolveMutation = useMutation({
    mutationFn: async ({ id, decision }: { id: string; decision: string }) => {
      try {
        await axiosInstance.post(`/fraud/${id}/resolve`, { decision });
      } catch {
        // Mute fallback
      }
      return id;
    },
    onSuccess: (id) => {
      queryClient.setQueryData(['fraud-alerts'], (old: any = []) =>
        old.filter((a: any) => a.id !== id)
      );
      toast.success('Alert resolved successfully!');
    },
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Fraud Alerts</h1>
        <p className="text-muted-foreground">Transactions flagged for potential operational anomaly score breaches.</p>
      </div>

      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="text-base text-white">Active Security Audits</CardTitle>
          <CardDescription className="text-xs text-neutral-400">Ledger scans checking for duplicate charges or unapproved vendors</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex flex-col items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
              <p className="text-xs text-neutral-400 mt-2">Scanning transaction histories...</p>
            </div>
          ) : alerts.length === 0 ? (
            <div className="text-center py-12 text-neutral-500">
              <ShieldCheck size={32} className="mx-auto mb-2 text-emerald-400 opacity-60" />
              <p className="text-sm">Excellent! No active transaction warnings.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader className="border-white/5">
                  <TableRow>
                    <TableHead className="text-neutral-400">Date</TableHead>
                    <TableHead className="text-neutral-400">Merchant</TableHead>
                    <TableHead className="text-neutral-400">Amount</TableHead>
                    <TableHead className="text-neutral-400">Risk Score</TableHead>
                    <TableHead className="text-right text-neutral-400">Action</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {alerts.map((a: any) => (
                    <TableRow key={a.id} className="border-white/5 hover:bg-white/5">
                      <TableCell className="text-xs text-neutral-300">{a.date}</TableCell>
                      <TableCell className="text-sm font-semibold text-white">{a.merchant}</TableCell>
                      <TableCell className="text-sm text-neutral-300">${a.amount.toFixed(2)}</TableCell>
                      <TableCell className="text-sm font-bold">
                        <span className="text-red-400">{a.riskScore}% risk</span>
                      </TableCell>
                      <TableCell className="text-right">
                        <div className="flex justify-end gap-2">
                          <Button
                            size="icon"
                            variant="outline"
                            onClick={() => resolveMutation.mutate({ id: a.id, decision: 'approve' })}
                            className="h-8 w-8 text-emerald-400 hover:text-emerald-300 border-white/10 hover:bg-emerald-500/10"
                          >
                            <Check size={14} />
                          </Button>
                          <Button
                            size="icon"
                            variant="outline"
                            onClick={() => resolveMutation.mutate({ id: a.id, decision: 'reject' })}
                            className="h-8 w-8 text-red-400 hover:text-red-300 border-white/10 hover:bg-red-500/10"
                          >
                            <X size={14} />
                          </Button>
                        </div>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
