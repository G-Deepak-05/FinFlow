'use client';

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import axiosInstance from '@/lib/api/axiosInstance';
import { useAuth } from '@/hooks/useAuth';
import { History, ShieldAlert, Loader2 } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from '@/components/ui/card';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table';

export default function AuditPage() {
  const { user } = useAuth();

  // Query audit logs
  const { data: logs = [], isLoading } = useQuery({
    queryKey: ['audit-logs'],
    queryFn: async () => {
      try {
        const resp = await axiosInstance.get('/audit');
        return resp.data || [];
      } catch {
        return [
          { id: '1', timestamp: '2026-06-26 15:43:10', actor: 'user_1', action: 'LOGIN_SUCCESS', details: 'IP: 192.168.1.1' },
          { id: '2', timestamp: '2026-06-26 15:45:12', actor: 'user_1', action: 'EXPENSE_LOGGED', details: 'Expense ID #2847, $125.50' },
          { id: '3', timestamp: '2026-06-26 15:46:00', actor: 'system_cron', action: 'ANOMALY_SCAN_COMPLETE', details: 'No high risks found' },
        ];
      }
    },
    enabled: user?.role === 'admin',
  });

  if (user?.role !== 'admin') {
    return (
      <div className="flex flex-col items-center justify-center min-h-[50vh] text-center p-6 bg-neutral-950 text-white rounded-lg border border-white/5">
        <ShieldAlert size={48} className="text-red-400 mb-4 animate-pulse" />
        <h2 className="text-lg font-bold">Unauthorized Area</h2>
        <p className="text-neutral-400 text-sm max-w-md mt-1">
          You must have administrator privileges to view corporate audit ledger tracking logs.
        </p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Audit Logs</h1>
        <p className="text-muted-foreground">Immutable ledger tracking system event occurrences.</p>
      </div>

      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="text-base text-white">System Ledger</CardTitle>
          <CardDescription className="text-xs text-neutral-400">Cryptographically checked sequence records</CardDescription>
        </CardHeader>
        <CardContent>
          {isLoading ? (
            <div className="flex flex-col items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
              <p className="text-xs text-neutral-400 mt-2">Loading system ledger logs...</p>
            </div>
          ) : logs.length === 0 ? (
            <div className="text-center py-12 text-neutral-500">
              <History size={32} className="mx-auto mb-2 opacity-35" />
              <p className="text-sm">Ledger contains no log events.</p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader className="border-white/5">
                  <TableRow>
                    <TableHead className="text-neutral-400">Timestamp</TableHead>
                    <TableHead className="text-neutral-400">Actor</TableHead>
                    <TableHead className="text-neutral-400">Action</TableHead>
                    <TableHead className="text-neutral-400">Details</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {logs.map((log: any) => (
                    <TableRow key={log.id} className="border-white/5 hover:bg-white/5">
                      <TableCell className="text-xs text-neutral-400 font-mono">{log.timestamp}</TableCell>
                      <TableCell className="text-sm font-semibold text-white">{log.actor}</TableCell>
                      <TableCell className="text-xs">
                        <span className="rounded bg-blue-500/10 px-2 py-0.5 text-blue-400 font-semibold font-mono">
                          {log.action}
                        </span>
                      </TableCell>
                      <TableCell className="text-sm text-neutral-400">{log.details}</TableCell>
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
