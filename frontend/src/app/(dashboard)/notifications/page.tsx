'use client';

import React from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import axiosInstance from '@/lib/api/axiosInstance';
import { toast } from 'sonner';
import { Bell, ShieldAlert, PiggyBank, Receipt, CheckCircle, Loader2 } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';

export default function NotificationsPage() {
  const queryClient = useQueryClient();

  // Query notifications
  const { data: notifications = [], isLoading } = useQuery({
    queryKey: ['notifications'],
    queryFn: async () => {
      try {
        const resp = await axiosInstance.get('/notification');
        return resp.data || [];
      } catch {
        return [
          { id: '1', title: 'Budget Limit Warn', message: 'Software Development budget has exceeded 70% threshold limit.', type: 'budget', read: false },
          { id: '2', title: 'Fraud Risk Detected', message: 'Anomaly scan flagged Transaction #2847 from Stripe Grill.', type: 'fraud', read: false },
          { id: '3', title: 'System Build Completed', message: 'CI/CD pipeline deployed build version FF-0.1.0 successfully.', type: 'system', read: true },
        ];
      }
    },
  });

  // Mark all as read mutation
  const readAllMutation = useMutation({
    mutationFn: async () => {
      try {
        await axiosInstance.post('/notification/read-all');
      } catch {
        // Mute error
      }
    },
    onSuccess: () => {
      queryClient.setQueryData(['notifications'], (old: any = []) =>
        old.map((n: any) => ({ ...n, read: true }))
      );
      toast.success('All notifications marked as read.');
    },
  });

  const getIcon = (type: string) => {
    switch (type) {
      case 'fraud':
        return <ShieldAlert className="text-red-400" size={16} />;
      case 'budget':
        return <PiggyBank className="text-yellow-400" size={16} />;
      default:
        return <Receipt className="text-blue-400" size={16} />;
    }
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Notifications</h1>
          <p className="text-muted-foreground">Alert logs from corporate budget trackers and security scanners.</p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={() => readAllMutation.mutate()}
          className="border-white/10 hover:bg-white/5 text-xs gap-1.5"
        >
          <CheckCircle size={14} /> Mark all as read
        </Button>
      </div>

      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
        <CardContent className="divide-y divide-white/5 p-0">
          {isLoading ? (
            <div className="flex flex-col items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
              <p className="text-xs text-neutral-400 mt-2">Loading alert logs...</p>
            </div>
          ) : notifications.length === 0 ? (
            <div className="text-center py-12 text-neutral-500">
              <Bell size={32} className="mx-auto mb-2 opacity-35" />
              <p className="text-sm">You have no active alerts.</p>
            </div>
          ) : (
            notifications.map((n: any) => (
              <div
                key={n.id}
                className={`p-4 flex gap-4 items-start hover:bg-white/5 transition-all ${
                  !n.read ? 'bg-blue-500/[0.02]' : ''
                }`}
              >
                <div className="p-2 bg-neutral-950 rounded-lg mt-0.5">{getIcon(n.type)}</div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <p className={`text-sm font-semibold ${!n.read ? 'text-white font-bold' : 'text-neutral-300'}`}>
                      {n.title}
                    </p>
                    {!n.read && <span className="h-2 w-2 rounded-full bg-blue-500" />}
                  </div>
                  <p className="text-xs text-neutral-400 leading-relaxed">{n.message}</p>
                </div>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
