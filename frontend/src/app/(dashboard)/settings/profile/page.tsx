'use client';

import React from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as zod from 'zod';
import { useAuth } from '@/hooks/useAuth';
import { toast } from 'sonner';
import { User, Save } from 'lucide-react';
import { Card, CardHeader, CardTitle, CardContent, CardDescription, CardFooter } from '@/components/ui/card';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';

const profileSchema = zod.object({
  name: zod.string().min(1, 'Name is required'),
  email: zod.string().email('Please enter a valid email address'),
});

type ProfileFormValues = zod.infer<typeof profileSchema>;

export default function ProfileSettingsPage() {
  const { user } = useAuth();
  
  const { register, handleSubmit, formState: { errors } } = useForm<ProfileFormValues>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      name: user?.name || '',
      email: user?.email || '',
    },
  });

  const onSubmit = (values: ProfileFormValues) => {
    toast.success('Profile settings updated successfully!');
  };

  return (
    <div className="space-y-6 max-w-2xl mx-auto">
      <div>
        <h1 className="text-3xl font-bold tracking-tight">Account Settings</h1>
        <p className="text-muted-foreground">Manage your personal profiles and workspace credentials.</p>
      </div>

      <Card className="border-white/5 bg-neutral-900/40 backdrop-blur-md">
        <CardHeader>
          <CardTitle className="text-base text-white flex items-center gap-2">
            <User size={18} className="text-blue-400" /> Personal Profile
          </CardTitle>
          <CardDescription className="text-xs text-neutral-400">Update your account name and email notifications</CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="space-y-2">
              <label className="text-xs font-medium text-neutral-300">Full Name</label>
              <Input
                type="text"
                placeholder="John Doe"
                {...register('name')}
                className="bg-neutral-950 border-white/10 text-white"
              />
              {errors.name && <p className="text-xs text-red-400">{errors.name.message}</p>}
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-neutral-300">Email Address</label>
              <Input
                type="email"
                placeholder="name@example.com"
                {...register('email')}
                className="bg-neutral-950 border-white/10 text-white"
              />
              {errors.email && <p className="text-xs text-red-400">{errors.email.message}</p>}
            </div>

            <Button
              type="submit"
              className="bg-gradient-to-r from-blue-600 to-teal-500 hover:from-blue-500 hover:to-teal-400 border-0 text-xs font-semibold gap-1.5"
            >
              <Save size={14} /> Save Profile
            </Button>
          </form>
        </CardContent>
      </Card>
    </div>
  );
}
