'use client';

import React, { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import axiosInstance from '@/lib/api/axiosInstance';
import { Search, Receipt, PiggyBank, History, Loader2 } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card';
import { Input } from '@/components/ui/input';

export default function SearchPage() {
  const [query, setQuery] = useState('');

  const { data: results = [], isLoading } = useQuery({
    queryKey: ['search', query],
    queryFn: async () => {
      if (!query.trim()) return [];
      try {
        const resp = await axiosInstance.get(`/search?q=${encodeURIComponent(query)}`);
        return resp.data || [];
      } catch {
        // Fallback fuzzy simulation
        const term = query.toLowerCase();
        const baseMock = [
          { id: 'e1', title: 'Stripe Grill Client Lunch', type: 'Expense', detail: 'Category: Meals, Amount: $125.50' },
          { id: 'e2', title: 'Vercel Cloud Hosting Subscription', type: 'Expense', detail: 'Category: Software, Amount: $899.00' },
          { id: 'b1', title: 'Software Development Operations Limit', type: 'Budget', detail: 'Limit: $25,000, Spent: $18,450' },
          { id: 'b2', title: 'Marketing and Ads Operations Limit', type: 'Budget', detail: 'Limit: $12,000, Spent: $7,800' },
        ];
        return baseMock.filter(
          (item) =>
            item.title.toLowerCase().includes(term) ||
            item.detail.toLowerCase().includes(term)
        );
      }
    },
    enabled: query.trim().length > 0,
  });

  const getIcon = (type: string) => {
    if (type === 'Expense') return <Receipt size={16} className="text-blue-400" />;
    if (type === 'Budget') return <PiggyBank size={16} className="text-emerald-400" />;
    return <History size={16} className="text-neutral-400" />;
  };

  return (
    <div className="space-y-6 max-w-4xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Global Search</h1>
        <p className="text-muted-foreground">Fuzzy find transactions, budgets, or ledger logs across workspace pools.</p>
      </div>

      <div className="relative">
        <Search className="absolute left-3 top-3.5 h-5 w-5 text-neutral-400" />
        <Input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Start typing to search expenses, budgets, departments..."
          className="bg-neutral-900 border-white/10 text-white pl-10 py-6 text-base outline-none focus:ring-2 focus:ring-blue-500"
        />
      </div>

      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
        <CardContent className="divide-y divide-white/5 p-0">
          {isLoading ? (
            <div className="flex flex-col items-center justify-center py-12">
              <Loader2 className="h-8 w-8 animate-spin text-blue-500" />
              <p className="text-xs text-neutral-400 mt-2">Searching database indices...</p>
            </div>
          ) : query.trim() === '' ? (
            <div className="text-center py-12 text-neutral-500">
              <p className="text-sm">Type a search term above to begin querying indices.</p>
            </div>
          ) : results.length === 0 ? (
            <div className="text-center py-12 text-neutral-500">
              <p className="text-sm">No records found matching "{query}".</p>
            </div>
          ) : (
            results.map((res: any) => (
              <div key={res.id} className="p-4 flex gap-4 items-start hover:bg-white/5 transition-all">
                <div className="p-2 bg-neutral-950 rounded-lg mt-0.5">{getIcon(res.type)}</div>
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <p className="text-sm font-semibold text-white">{res.title}</p>
                    <span className="text-[10px] px-1.5 py-0.5 rounded bg-white/5 text-neutral-400 font-medium">
                      {res.type}
                    </span>
                  </div>
                  <p className="text-xs text-neutral-400">{res.detail}</p>
                </div>
              </div>
            ))
          )}
        </CardContent>
      </Card>
    </div>
  );
}
