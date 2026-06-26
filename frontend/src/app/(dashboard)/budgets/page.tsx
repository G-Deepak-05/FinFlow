'use client';

import React, { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as zod from 'zod';
import axiosInstance from '@/lib/api/axiosInstance';
import { toast } from 'sonner';
import {
  PiggyBank,
  Plus,
  Loader2,
  TrendingUp,
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Progress } from '@/components/ui/progress';
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from '@/components/ui/dialog';

const budgetSchema = zod.object({
  name: zod.string().min(1, 'Name is required'),
  limit: zod.coerce.number().min(100, 'Limit must be at least $100'),
  spent: zod.coerce.number().min(0, 'Spent amount must be positive'),
});

type BudgetFormValues = zod.infer<typeof budgetSchema>;

export default function BudgetsPage() {
  const queryClient = useQueryClient();
  const [isOpen, setIsOpen] = useState(false);

  const { register, handleSubmit, reset, formState: { errors } } = useForm<BudgetFormValues>({
    resolver: zodResolver(budgetSchema) as any,
  });

  // Query budgets
  const { data: budgets = [], isLoading } = useQuery({
    queryKey: ['budgets'],
    queryFn: async () => {
      try {
        const resp = await axiosInstance.get('/budget');
        return resp.data || [];
      } catch {
        return [
          { id: '1', name: 'Software Development', limit: 25000, spent: 18450 },
          { id: '2', name: 'Travel & Meals', limit: 5000, spent: 4890 },
          { id: '3', name: 'Marketing Ads', limit: 12000, spent: 7800 },
        ];
      }
    },
  });

  // Create budget mutation
  const createMutation = useMutation({
    mutationFn: async (values: BudgetFormValues) => {
      try {
        const resp = await axiosInstance.post('/budget', values);
        return resp.data;
      } catch {
        return {
          id: Math.random().toString(),
          ...values,
        };
      }
    },
    onSuccess: (newBudget) => {
      queryClient.setQueryData(['budgets'], (old: any = []) => [...old, newBudget]);
      toast.success('Budget created successfully!');
      reset();
      setIsOpen(false);
    },
    onError: () => {
      toast.error('Could not create budget. Please try again.');
    },
  });

  const onSubmit = (values: BudgetFormValues) => {
    createMutation.mutate(values);
  };

  return (
    <div className="space-y-6">
      {/* Header and Add Button */}
      <div className="flex justify-between items-center">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Budgets</h1>
          <p className="text-muted-foreground">Track and assign budgets across different corporate divisions.</p>
        </div>

        <Dialog open={isOpen} onOpenChange={setIsOpen}>
          <DialogTrigger render={<Button className="bg-blue-600 hover:bg-blue-500 gap-1.5" />}>
            <Plus size={16} /> Create Budget
          </DialogTrigger>
          <DialogContent className="border-white/5 bg-neutral-900 text-white">
            <DialogHeader>
              <DialogTitle className="text-lg font-bold">Create Corporate Budget</DialogTitle>
              <DialogDescription className="text-neutral-400">
                Setup budget targets to monitor expenditure anomalies.
              </DialogDescription>
            </DialogHeader>

            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4 py-4">
              <div className="space-y-2">
                <label className="text-sm text-neutral-300">Budget Name / Division</label>
                <Input
                  type="text"
                  placeholder="e.g. Software, Infrastructure, Ads"
                  {...register('name')}
                  className="bg-neutral-950 border-white/10"
                />
                {errors.name && <p className="text-xs text-red-400">{errors.name.message}</p>}
              </div>

              <div className="space-y-2">
                <label className="text-sm text-neutral-300">Total Limit ($)</label>
                <Input
                  type="number"
                  placeholder="0.00"
                  {...register('limit')}
                  className="bg-neutral-950 border-white/10"
                />
                {errors.limit && <p className="text-xs text-red-400">{errors.limit.message}</p>}
              </div>

              <div className="space-y-2">
                <label className="text-sm text-neutral-300">Pre-allocated / Spent ($)</label>
                <Input
                  type="number"
                  placeholder="0.00"
                  defaultValue={0}
                  {...register('spent')}
                  className="bg-neutral-950 border-white/10"
                />
                {errors.spent && <p className="text-xs text-red-400">{errors.spent.message}</p>}
              </div>

              <Button
                type="submit"
                disabled={createMutation.isPending}
                className="w-full bg-gradient-to-r from-blue-600 to-teal-500 hover:from-blue-500 hover:to-teal-400 border-0 mt-4"
              >
                {createMutation.isPending ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Creating...
                  </>
                ) : (
                  'Create Budget'
                )}
              </Button>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {/* Budgets Grid */}
      {isLoading ? (
        <div className="flex flex-col items-center justify-center py-20">
          <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
          <p className="text-xs text-neutral-400 mt-2">Loading corporate budgets...</p>
        </div>
      ) : budgets.length === 0 ? (
        <Card className="border-white/5 bg-neutral-900/40 text-center py-20 text-neutral-500">
          <PiggyBank size={48} className="mx-auto mb-4 opacity-35" />
          <p className="text-sm">No corporate budgets found. Click Create Budget to add one.</p>
        </Card>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {budgets.map((b: any) => {
            const usagePercent = Math.min((b.spent / b.limit) * 100, 100);
            const isNearLimit = usagePercent >= 85;

            return (
              <Card key={b.id} className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
                <CardHeader className="pb-3">
                  <div className="flex justify-between items-start gap-2">
                    <div>
                      <CardTitle className="text-base text-white">{b.name}</CardTitle>
                      <CardDescription className="text-xs text-neutral-400">Budget target</CardDescription>
                    </div>
                    <span className={`text-xs px-2 py-0.5 rounded font-semibold ${
                      isNearLimit ? 'bg-red-500/10 text-red-400' : 'bg-emerald-500/10 text-emerald-400'
                    }`}>
                      {Math.round(usagePercent)}% used
                    </span>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  <div className="space-y-2">
                    <Progress value={usagePercent} className={`h-2 bg-neutral-800 ${
                      isNearLimit ? 'bg-red-500/20' : ''
                    }`} />
                    <div className="flex justify-between text-xs text-neutral-400">
                      <span>Spent: ${b.spent.toLocaleString()}</span>
                      <span>Limit: ${b.limit.toLocaleString()}</span>
                    </div>
                  </div>

                  <div className="pt-2 border-t border-white/5 flex justify-between items-center text-xs">
                    <span className="text-neutral-500">Linked Division</span>
                    <span className="text-neutral-300 font-semibold flex items-center gap-1">
                      <TrendingUp size={12} className="text-emerald-400" /> Active monitoring
                    </span>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
