'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';
import {
  LayoutDashboard,
  Receipt,
  PiggyBank,
  BarChart3,
  FileText,
  Bot,
  Bell,
  ShieldAlert,
  Settings,
  History,
  HelpCircle,
  ChevronLeft,
  ChevronRight,
  LogOut,
  Sparkles,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { cn } from '@/lib/utils';

export function Sidebar() {
  const pathname = usePathname();
  const { user, logout } = useAuth();
  const [isCollapsed, setIsCollapsed] = useState(false);

  const menuItems = [
    { name: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
    { name: 'Expenses', href: '/expenses', icon: Receipt },
    { name: 'Budgets', href: '/budgets', icon: PiggyBank },
    { name: 'Analytics', href: '/analytics', icon: BarChart3 },
    { name: 'Reports', href: '/reports', icon: FileText },
    { name: 'AI Assistant', href: '/ai', icon: Bot, highlight: true },
    { name: 'Notifications', href: '/notifications', icon: Bell, badge: 3 },
    { name: 'Fraud Alerts', href: '/fraud', icon: ShieldAlert, alert: true },
  ];

  const bottomItems = [
    { name: 'Audit Logs', href: '/audit', icon: History, role: 'admin' },
    { name: 'Settings', href: '/settings/profile', icon: Settings },
    { name: 'Help', href: '/help', icon: HelpCircle },
  ];

  const filteredBottomItems = bottomItems.filter(
    (item) => !item.role || (user && user.role === item.role)
  );

  return (
    <aside
      className={cn(
        "flex flex-col border-r border-border bg-card text-card-foreground transition-all duration-300",
        isCollapsed ? "w-16" : "w-64"
      )}
    >
      {/* Sidebar Header */}
      <div className="flex h-16 items-center justify-between px-4 border-b border-border">
        {!isCollapsed && (
          <Link href="/dashboard" className="flex items-center gap-2 font-bold text-xl tracking-tight text-primary">
            <span className="bg-gradient-to-r from-blue-500 to-emerald-500 bg-clip-text text-transparent">FinFlow</span>
          </Link>
        )}
        {isCollapsed && (
          <div className="w-8 h-8 rounded bg-gradient-to-r from-blue-500 to-emerald-500 flex items-center justify-center font-bold text-white text-xs mx-auto">
            FF
          </div>
        )}
        <Button
          variant="ghost"
          size="icon"
          onClick={() => setIsCollapsed(!isCollapsed)}
          className="h-8 w-8 text-muted-foreground hidden md:flex"
        >
          {isCollapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
        </Button>
      </div>

      {/* Main Menu */}
      <nav className="flex-1 space-y-1 py-4 px-2 overflow-y-auto">
        {menuItems.map((item) => {
          const isActive = pathname.startsWith(item.href);
          const Icon = item.icon;

          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "group flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-all",
                isActive
                  ? "bg-accent text-accent-foreground shadow-sm"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground",
                item.highlight && "text-emerald-400 font-semibold"
              )}
            >
              <Icon
                size={18}
                className={cn(
                  "shrink-0",
                  isActive ? "text-accent-foreground" : "text-muted-foreground group-hover:text-foreground",
                  item.highlight && "text-emerald-400 group-hover:text-emerald-300",
                  item.alert && "text-destructive"
                )}
              />
              {!isCollapsed && <span className="flex-1 truncate">{item.name}</span>}
              {!isCollapsed && item.badge && (
                <span className="rounded bg-blue-500/10 px-1.5 py-0.5 text-xs font-semibold text-blue-400">
                  {item.badge}
                </span>
              )}
              {!isCollapsed && item.alert && (
                <span className="h-2 w-2 rounded-full bg-destructive animate-pulse" />
              )}
            </Link>
          );
        })}
      </nav>

      {/* Bottom Menu & User Info */}
      <div className="border-t border-border p-2 space-y-1">
        {filteredBottomItems.map((item) => {
          const isActive = pathname.startsWith(item.href);
          const Icon = item.icon;

          return (
            <Link
              key={item.name}
              href={item.href}
              className={cn(
                "group flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-all",
                isActive
                  ? "bg-accent text-accent-foreground"
                  : "text-muted-foreground hover:bg-muted hover:text-foreground"
              )}
            >
              <Icon
                size={18}
                className={cn(
                  "shrink-0",
                  isActive ? "text-accent-foreground" : "text-muted-foreground group-hover:text-foreground"
                )}
              />
              {!isCollapsed && <span className="truncate">{item.name}</span>}
            </Link>
          );
        })}

        <button
          onClick={logout}
          className="group flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm font-medium text-destructive hover:bg-destructive/10 transition-all"
        >
          <LogOut size={18} className="shrink-0 text-destructive" />
          {!isCollapsed && <span className="truncate">Sign out</span>}
        </button>

        {/* User Card */}
        {!isCollapsed && user && (
          <div className="mt-4 flex items-center gap-3 rounded-lg bg-muted/50 p-3">
            <div className="h-9 w-9 rounded-full bg-blue-600 flex items-center justify-center text-white font-semibold">
              {user.name.charAt(0).toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-xs font-semibold text-foreground truncate">{user.name}</p>
              <p className="text-[10px] text-muted-foreground truncate">{user.email}</p>
            </div>
          </div>
        )}
      </div>
    </aside>
  );
}
