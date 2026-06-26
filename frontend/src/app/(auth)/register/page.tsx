'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import * as zod from 'zod';
import { toast } from 'sonner';
import { Loader2, ArrowRight } from 'lucide-react';
import axiosInstance from '@/lib/api/axiosInstance';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { Card, CardHeader, CardContent, CardTitle, CardDescription, CardFooter } from '@/components/ui/card';

const registerSchema = zod
  .object({
    firstName: zod.string().min(1, 'First name is required'),
    lastName: zod.string().min(1, 'Last name is required'),
    email: zod.string().email('Please enter a valid email address'),
    password: zod.string().min(6, 'Password must be at least 6 characters'),
    confirmPassword: zod.string().min(6, 'Confirm password must be at least 6 characters'),
  })
  .refine((data) => data.password === data.confirmPassword, {
    message: "Passwords don't match",
    path: ['confirmPassword'],
  });

type RegisterFormValues = zod.infer<typeof registerSchema>;

export default function RegisterPage() {
  const router = useRouter();
  const [isLoading, setIsLoading] = useState(false);

  const {
    register,
    handleSubmit,
    formState: { errors },
  } = useForm<RegisterFormValues>({
    resolver: zodResolver(registerSchema),
  });

  const onSubmit = async (values: RegisterFormValues) => {
    setIsLoading(true);
    try {
      await axiosInstance.post('/auth/register', {
        email: values.email,
        password: values.password,
        first_name: values.firstName,
        last_name: values.lastName,
        roles: ['user'],
      });

      toast.success('Registration successful! Please sign in.');
      router.push('/login');
    } catch (err: any) {
      const errorMsg = err.response?.data?.detail || 'Registration failed. Please try again.';
      toast.error(errorMsg);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-neutral-950 px-4">
      {/* Glow Effect */}
      <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[400px] h-[400px] bg-teal-500/5 rounded-full blur-3xl -z-10" />

      <Card className="w-full max-w-md border-white/5 bg-neutral-900/60 backdrop-blur-md text-white">
        <CardHeader className="space-y-1 text-center">
          <CardTitle className="text-2xl font-bold bg-gradient-to-r from-teal-400 to-emerald-400 bg-clip-text text-transparent">
            Create an account
          </CardTitle>
          <CardDescription className="text-neutral-400">
            Get started with AI-powered financial intelligence today
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="text-xs font-medium text-neutral-300">First Name</label>
                <Input
                  type="text"
                  placeholder="John"
                  {...register('firstName')}
                  className="bg-neutral-950 border-white/10 text-white placeholder:text-neutral-500"
                />
                {errors.firstName && <p className="text-xs text-red-400">{errors.firstName.message}</p>}
              </div>
              <div className="space-y-2">
                <label className="text-xs font-medium text-neutral-300">Last Name</label>
                <Input
                  type="text"
                  placeholder="Doe"
                  {...register('lastName')}
                  className="bg-neutral-950 border-white/10 text-white placeholder:text-neutral-500"
                />
                {errors.lastName && <p className="text-xs text-red-400">{errors.lastName.message}</p>}
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-neutral-300">Email Address</label>
              <Input
                type="email"
                placeholder="name@example.com"
                {...register('email')}
                className="bg-neutral-950 border-white/10 text-white placeholder:text-neutral-500"
              />
              {errors.email && <p className="text-xs text-red-400">{errors.email.message}</p>}
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-neutral-300">Password</label>
              <Input
                type="password"
                placeholder="••••••••"
                {...register('password')}
                className="bg-neutral-950 border-white/10 text-white placeholder:text-neutral-500"
              />
              {errors.password && <p className="text-xs text-red-400">{errors.password.message}</p>}
            </div>

            <div className="space-y-2">
              <label className="text-xs font-medium text-neutral-300">Confirm Password</label>
              <Input
                type="password"
                placeholder="••••••••"
                {...register('confirmPassword')}
                className="bg-neutral-950 border-white/10 text-white placeholder:text-neutral-500"
              />
              {errors.confirmPassword && (
                <p className="text-xs text-red-400">{errors.confirmPassword.message}</p>
              )}
            </div>

            <Button
              type="submit"
              disabled={isLoading}
              className="w-full mt-6 bg-gradient-to-r from-teal-500 to-emerald-500 hover:from-teal-400 hover:to-emerald-400 border-0"
            >
              {isLoading ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" /> Registering...
                </>
              ) : (
                <span className="flex items-center gap-1.5 justify-center">
                  Register <ArrowRight size={14} />
                </span>
              )}
            </Button>
          </form>
        </CardContent>
        <CardFooter className="text-center justify-center border-t border-white/5 py-4">
          <p className="text-sm text-neutral-400">
            Already have an account?{' '}
            <Link href="/login" className="text-blue-400 hover:underline">
              Sign In
            </Link>
          </p>
        </CardFooter>
      </Card>
    </div>
  );
}
