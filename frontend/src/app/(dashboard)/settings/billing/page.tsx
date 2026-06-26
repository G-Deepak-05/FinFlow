'use client';

import React from 'react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription, CardFooter } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { toast } from 'sonner';
import { CreditCard, Check, Shield } from 'lucide-react';

export default function BillingSettingsPage() {
  const currentPlan = {
    name: 'Enterprise Pro',
    price: '$299/month',
    features: [
      'Up to 16 microservice adapters',
      'Real-time ML anomaly checks',
      'Immutable compliance audit logs',
      'Unlimited workspace member seats',
    ],
  };

  const handleUpdate = () => {
    toast.success('Redirecting to stripe checkout billing portal...');
  };

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Billing & Subscriptions</h1>
        <p className="text-muted-foreground">Manage your payment methods and subscription licenses.</p>
      </div>

      {/* Plan Details Card */}
      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
        <CardHeader>
          <div className="flex justify-between items-start gap-2">
            <div>
              <CardTitle className="text-base text-white flex items-center gap-2">
                <CreditCard size={18} className="text-blue-400" /> Subscription Plan
              </CardTitle>
              <CardDescription className="text-xs text-neutral-400">Current tier details</CardDescription>
            </div>
            <span className="text-xs px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 font-semibold">
              Active plan
            </span>
          </div>
        </CardHeader>
        <CardContent className="space-y-6">
          <div>
            <p className="text-lg font-bold text-white">{currentPlan.name}</p>
            <p className="text-2xl font-extrabold text-white mt-1">{currentPlan.price}</p>
          </div>

          <ul className="space-y-2">
            {currentPlan.features.map((feature, idx) => (
              <li key={idx} className="flex items-center gap-2 text-xs text-neutral-300">
                <Check size={14} className="text-emerald-400 shrink-0" />
                <span>{feature}</span>
              </li>
            ))}
          </ul>
        </CardContent>
        <CardFooter className="border-t border-white/5 pt-4">
          <Button
            onClick={handleUpdate}
            className="bg-blue-600 hover:bg-blue-500 text-xs font-semibold gap-1.5"
          >
            Manage Billing Portal
          </Button>
        </CardFooter>
      </Card>
    </div>
  );
}
