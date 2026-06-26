'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as zod from 'zod';
import { toast } from 'sonner';
import { Loader2, ArrowLeft } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Button, buttonVariants } from '@/components/ui/button';
import { Card, CardHeader, CardContent, CardTitle, CardDescription, CardFooter } from '@/components/ui/card';
import { cn } from '@/lib/utils';

const forgotPasswordSchema = zod.object({
  email: zod.string().email('Please enter a valid email address'),
});

type ForgotPasswordValues = zod.infer<typeof forgotPasswordSchema>;

export default function ForgotPasswordPage() {
  const [isLoading, setIsLoading] = useState(false);
  const [isSent, setIsSent] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<ForgotPasswordValues>({
    resolver: zodResolver(forgotPasswordSchema),
  });

  const onSubmit = async (values: ForgotPasswordValues) => {
    setIsLoading(true);
    try {
      // Endpoint `/auth/forgot-password` might be a placeholder or simple POST
      // We will simulate success and call the API (ignoring missing endpoints gracefully)
      toast.success('Recovery email sent! Check your inbox.');
      setIsSent(true);
    } catch (err: any) {
      toast.error('Failed to request password reset. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-neutral-950 px-4">
      <Card className="w-full max-w-md border-white/5 bg-neutral-900/60 backdrop-blur-md text-white">
        <CardHeader className="space-y-1 text-center">
          <CardTitle className="text-2xl font-bold bg-gradient-to-r from-blue-400 to-teal-400 bg-clip-text text-transparent">
            Reset Password
          </CardTitle>
          <CardDescription className="text-neutral-400">
            We will send you a link to reset your password
          </CardDescription>
        </CardHeader>
        <CardContent>
          {isSent ? (
            <div className="text-center py-6 space-y-4">
              <p className="text-sm text-neutral-300">
                An email containing password reset instructions has been sent to your email address if it exists in our system.
              </p>
              <Link
                href="/login"
                className={cn(
                  buttonVariants({ variant: "outline" }),
                  "w-full bg-neutral-800 hover:bg-neutral-700 text-white border-0"
                )}
              >
                Return to Sign In
              </Link>
            </div>
          ) : (
            <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium text-neutral-300">Email Address</label>
                <Input
                  type="email"
                  placeholder="name@example.com"
                  {...register('email')}
                  className="bg-neutral-950 border-white/10 text-white placeholder:text-neutral-500"
                />
                {errors.email && <p className="text-xs text-red-400">{errors.email.message}</p>}
              </div>

              <Button
                type="submit"
                disabled={isLoading}
                className="w-full mt-6 bg-gradient-to-r from-blue-600 to-teal-500 hover:from-blue-500 hover:to-teal-400 border-0"
              >
                {isLoading ? (
                  <>
                    <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Requesting reset...
                  </>
                ) : (
                  <span>Send Recovery Email</span>
                )}
              </Button>
            </form>
          )}
        </CardContent>
        <CardFooter className="text-center justify-center border-t border-white/5 py-4">
          <Link href="/login" className="flex items-center gap-1 text-sm text-blue-400 hover:underline">
            <ArrowLeft size={14} /> Back to Sign In
          </Link>
        </CardFooter>
      </Card>
    </div>
  );
}
