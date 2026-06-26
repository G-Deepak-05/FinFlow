'use client';

import React from 'react';
import { useQuery } from '@tanstack/react-query';
import axiosInstance from '@/lib/api/axiosInstance';
import {
  TrendingUp,
  TrendingDown,
  DollarSign,
  Briefcase,
  AlertTriangle,
  Sparkles,
  ArrowRight,
  Plus,
  Loader2,
} from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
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
} from 'recharts';

// Mock values for dashboard components when api fails
const mockSummary = {
  totalRevenue: 128500,
  revenueChange: 12.5,
  netIncome: 92400,
  netIncomeChange: 8.2,
  ebitda: 104200,
  ebitdaChange: -2.4,
};

const mockCashFlowData = [
  { name: 'Jan', inflow: 4000, outflow: 2400 },
  { name: 'Feb', inflow: 3000, outflow: 1398 },
  { name: 'Mar', inflow: 2000, outflow: 9800 },
  { name: 'Apr', inflow: 2780, outflow: 3908 },
  { name: 'May', inflow: 1890, outflow: 4800 },
  { name: 'Jun', inflow: 2390, outflow: 3800 },
  { name: 'Jul', inflow: 3490, outflow: 4300 },
];

const mockSpendingData = [
  { name: 'Marketing', amount: 2400 },
  { name: 'Operations', amount: 4567 },
  { name: 'Engineering', amount: 8900 },
  { name: 'Sales', amount: 3908 },
  { name: 'General', amount: 1890 },
];

export default function DashboardPage() {
  // Fetch dashboard summary
  const { data: summary = mockSummary, isLoading: loadingSummary } = useQuery({
    queryKey: ['dashboard-summary'],
    queryFn: async () => {
      try {
        const resp = await axiosInstance.get('/analytics/spending');
        // Synthesize summary details
        return {
          totalRevenue: 154000,
          revenueChange: 14.2,
          netIncome: 110500,
          netIncomeChange: 9.6,
          ebitda: 125000,
          ebitdaChange: 4.5,
        };
      } catch {
        return mockSummary;
      }
    },
  });

  // Fetch budgets
  const { data: budgets = [], isLoading: loadingBudgets } = useQuery({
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

  // Fetch recommendations
  const { data: recommendations = [] } = useQuery({
    queryKey: ['recommendations'],
    queryFn: async () => {
      try {
        const resp = await axiosInstance.get('/recommendation');
        return resp.data || [];
      } catch {
        return [
          { id: '1', title: 'Reduce Software spend', description: 'Consolidate multiple SaaS seats and save approx. $1,200/mo.' },
          { id: '2', title: 'Optimize cash deposits', description: 'Yield can be increased by 1.8% by moving idle balances to high yield fund.' },
        ];
      }
    },
  });

  return (
    <div className="space-y-8">
      {/* Upper Welcome banner */}
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">Executive Dashboard</h1>
          <p className="text-muted-foreground">Welcome to FinFlow. Here is your enterprise financial summary.</p>
        </div>
        <div className="flex items-center gap-3">
          <Button className="bg-blue-600 hover:bg-blue-500 gap-1.5">
            <Plus size={16} /> Add Expense
          </Button>
          <Button variant="outline" className="border-border hover:bg-muted text-foreground">
            Generate Report
          </Button>
        </div>
      </div>

      {/* Anomaly Alerts Banner */}
      <div className="rounded-lg border border-destructive/20 bg-destructive/10 p-4 text-destructive-foreground flex items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <AlertTriangle className="h-5 w-5 text-destructive animate-bounce" />
          <div>
            <p className="text-sm font-semibold text-white">Potential Anomaly Detected</p>
            <p className="text-xs text-neutral-400">Expense ID #2847 has a high probability score of anomalous transaction behavior.</p>
          </div>
        </div>
        <Button variant="link" className="text-destructive font-semibold text-xs hover:underline flex items-center gap-1">
          Investigate <ArrowRight size={12} />
        </Button>
      </div>

      {/* Summary Stat Cards */}
      <div className="grid gap-4 md:grid-cols-3">
        <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-neutral-400">Total Account Revenue</CardTitle>
            <DollarSign className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-white">${summary.totalRevenue.toLocaleString()}</div>
            <p className="text-xs text-emerald-400 mt-1 flex items-center gap-1">
              <TrendingUp size={12} /> +{summary.revenueChange}% <span className="text-neutral-500">from last month</span>
            </p>
          </CardContent>
        </Card>

        <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-neutral-400">Net Operational Income</CardTitle>
            <Briefcase className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-white">${summary.netIncome.toLocaleString()}</div>
            <p className="text-xs text-emerald-400 mt-1 flex items-center gap-1">
              <TrendingUp size={12} /> +{summary.netIncomeChange}% <span className="text-neutral-500">from last month</span>
            </p>
          </CardContent>
        </Card>

        <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
          <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
            <CardTitle className="text-sm font-medium text-neutral-400">Adjusted EBITDA Margin</CardTitle>
            <TrendingDown className="h-4 w-4 text-destructive" />
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold text-white">${summary.ebitda.toLocaleString()}</div>
            <p className="text-xs text-rose-400 mt-1 flex items-center gap-1">
              <TrendingDown size={12} /> {summary.ebitdaChange}% <span className="text-neutral-500">from last month</span>
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Main Charts Row */}
      <div className="grid gap-4 md:grid-cols-2">
        <Card className="border-white/5 bg-neutral-900/40">
          <CardHeader>
            <CardTitle className="text-base text-white">Cash Flow Dynamics</CardTitle>
            <CardDescription className="text-xs text-neutral-400">Monthly capital inflows and operational outflows</CardDescription>
          </CardHeader>
          <CardContent className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={mockCashFlowData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="inflowGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                  </linearGradient>
                  <linearGradient id="outflowGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#10b981" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <XAxis dataKey="name" stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#171717', borderColor: '#262626' }} />
                <Area type="monotone" dataKey="inflow" name="Inflow" stroke="#3b82f6" fillOpacity={1} fill="url(#inflowGrad)" />
                <Area type="monotone" dataKey="outflow" name="Outflow" stroke="#10b981" fillOpacity={1} fill="url(#outflowGrad)" />
              </AreaChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>

        <Card className="border-white/5 bg-neutral-900/40">
          <CardHeader>
            <CardTitle className="text-base text-white">Department Spending</CardTitle>
            <CardDescription className="text-xs text-neutral-400">Total expenditures categorized by department</CardDescription>
          </CardHeader>
          <CardContent className="h-[300px] w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={mockSpendingData} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <XAxis dataKey="name" stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <YAxis stroke="#888888" fontSize={12} tickLine={false} axisLine={false} />
                <Tooltip contentStyle={{ backgroundColor: '#171717', borderColor: '#262626' }} />
                <Bar dataKey="amount" name="Spending ($)" fill="#10b981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </CardContent>
        </Card>
      </div>

      {/* Budgets & AI Recommendations Row */}
      <div className="grid gap-4 md:grid-cols-2">
        {/* Budgets Progress */}
        <Card className="border-white/5 bg-neutral-900/40">
          <CardHeader>
            <CardTitle className="text-base text-white">Department Budgets</CardTitle>
            <CardDescription className="text-xs text-neutral-400">Operational budget thresholds and current usage</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {budgets.map((b: any) => {
              const usagePercent = Math.min((b.spent / b.limit) * 100, 100);
              return (
                <div key={b.id} className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="font-medium text-neutral-300">{b.name}</span>
                    <span className="text-muted-foreground">
                      ${b.spent.toLocaleString()} / ${b.limit.toLocaleString()} ({Math.round(usagePercent)}%)
                    </span>
                  </div>
                  <Progress value={usagePercent} className="h-2 bg-neutral-800" />
                </div>
              );
            })}
          </CardContent>
        </Card>

        {/* AI Recommendations */}
        <Card className="border-white/5 bg-neutral-900/40">
          <CardHeader>
            <CardTitle className="text-base text-white flex items-center gap-1.5">
              <Sparkles size={16} className="text-emerald-400" /> AI-Powered Recommendations
            </CardTitle>
            <CardDescription className="text-xs text-neutral-400">ML suggestions derived from ledger anomaly scans</CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            {recommendations.map((rec: any) => (
              <div key={rec.id} className="p-3 rounded-lg border border-white/5 bg-neutral-950/60 hover:border-emerald-500/20 transition-all">
                <p className="text-sm font-semibold text-white mb-1">{rec.title}</p>
                <p className="text-xs text-neutral-400 leading-relaxed">{rec.description}</p>
              </div>
            ))}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
