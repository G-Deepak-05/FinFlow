'use client';

import React, { useState } from 'react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  BarChart,
  Bar,
  LineChart,
  Line,
  CartesianGrid,
} from 'recharts';
import { Calendar, Download, TrendingUp, Filter } from 'lucide-react';

const mockDailyTrend = [
  { name: '01 Jun', spending: 200 },
  { name: '05 Jun', spending: 1200 },
  { name: '10 Jun', spending: 600 },
  { name: '15 Jun', spending: 3100 },
  { name: '20 Jun', spending: 1800 },
  { name: '25 Jun', spending: 900 },
  { name: '30 Jun', spending: 2400 },
];

const mockCategoryBreakdown = [
  { name: 'Infrastructure', spent: 15400, limit: 20000 },
  { name: 'Marketing', spent: 8900, limit: 10000 },
  { name: 'Salaries & Wages', spent: 45000, limit: 50000 },
  { name: 'Office Supplies', spent: 1200, limit: 2000 },
  { name: 'Travel & Meals', spent: 4890, limit: 6000 },
];

export default function AnalyticsPage() {
  const [timeframe, setTimeframe] = useState('30d');

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Analytics</h1>
          <p className="text-muted-foreground">Deep financial insights and trend analysis.</p>
        </div>
        <div className="flex items-center gap-2">
          <div className="flex border border-white/10 rounded-md overflow-hidden bg-neutral-900">
            <button
              onClick={() => setTimeframe('7d')}
              className={`px-3 py-1.5 text-xs font-semibold ${timeframe === '7d' ? 'bg-blue-600 text-white' : 'text-neutral-400 hover:text-white'}`}
            >
              7 Days
            </button>
            <button
              onClick={() => setTimeframe('30d')}
              className={`px-3 py-1.5 text-xs font-semibold ${timeframe === '30d' ? 'bg-blue-600 text-white' : 'text-neutral-400 hover:text-white'}`}
            >
              30 Days
            </button>
            <button
              onClick={() => setTimeframe('90d')}
              className={`px-3 py-1.5 text-xs font-semibold ${timeframe === '90d' ? 'bg-blue-600 text-white' : 'text-neutral-400 hover:text-white'}`}
            >
              90 Days
            </button>
          </div>
          <Button variant="outline" className="border-border hover:bg-muted text-xs gap-1.5 h-8">
            <Download size={14} /> Export CSV
          </Button>
        </div>
      </div>

      {/* Main Charts Grid */}
      <div className="grid gap-6 md:grid-cols-3">
        {/* Spending Trend Line Chart */}
        <Card className="border-white/5 bg-neutral-900/40 col-span-2">
          <CardHeader>
            <CardTitle className="text-base text-white">Daily Spending Velocity</CardTitle>
            <CardDescription className="text-xs text-neutral-400">Total expenditures logged sequentially</CardDescription>
          </CardHeader>
          <CardContent className="h-[300px]">
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={mockDailyTrend} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#262626" />
                <XAxis dataKey="name" stroke="#888888" fontSize={11} tickLine={false} />
                <YAxis stroke="#888888" fontSize={11} tickLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#171717', borderColor: '#262626' }} />
                <Line type="monotone" dataKey="spending" name="Spending ($)" stroke="#3b82f6" strokeWidth={2} dot={{ r: 4 }} activeDot={{ r: 6 }} />
              </LineChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        {/* Highlight Stats */}
        <div className="space-y-6">
          <Card className="border-white/5 bg-neutral-900/40">
            <CardHeader className="pb-2">
              <CardTitle className="text-xs font-medium text-neutral-400">Peak Spending Day</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-white">15 June</div>
              <p className="text-xs text-neutral-500 mt-1">Total outflow: $3,100 logged via AWS bills.</p>
            </CardContent>
          </Card>
          <Card className="border-white/5 bg-neutral-900/40">
            <CardHeader className="pb-2">
              <CardTitle className="text-xs font-medium text-neutral-400">Average Daily Rate</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-white">$1,514.28</div>
              <p className="text-xs text-emerald-400 mt-1 flex items-center gap-1">
                <TrendingUp size={12} /> Down 4.2% <span className="text-neutral-500">from previous period</span>
              </p>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Category Breakdown Bar Chart */}
      <Card className="border-white/5 bg-neutral-900/40">
        <CardHeader>
          <CardTitle className="text-base text-white">Category Allocation limits vs actuals</CardTitle>
          <CardDescription className="text-xs text-neutral-400">Compares budgeted limits against actual costs</CardDescription>
        </CardHeader>
        <CardContent className="h-[300px]">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={mockCategoryBreakdown} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
              <XAxis dataKey="name" stroke="#888888" fontSize={11} tickLine={false} />
              <YAxis stroke="#888888" fontSize={11} tickLine={false} />
              <Tooltip contentStyle={{ backgroundColor: '#171717', borderColor: '#262626' }} />
              <Bar dataKey="spent" name="Spent ($)" fill="#3b82f6" radius={[4, 4, 0, 0]} />
              <Bar dataKey="limit" name="Limit ($)" fill="#262626" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </CardContent>
      </Card>
    </div>
  );
}
