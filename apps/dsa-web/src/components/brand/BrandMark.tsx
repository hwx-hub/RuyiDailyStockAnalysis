import type React from 'react';
import { cn } from '../../utils/cn';

type BrandMarkProps = {
  variant?: 'icon' | 'lockup';
  size?: 'sm' | 'md' | 'lg';
  tone?: 'light' | 'dark';
  collapsed?: boolean;
  className?: string;
};

const iconSizeClass: Record<NonNullable<BrandMarkProps['size']>, string> = {
  sm: 'h-8 w-8',
  md: 'h-10 w-10',
  lg: 'h-16 w-16',
};

const textSizeClass: Record<NonNullable<BrandMarkProps['size']>, string> = {
  sm: 'text-sm',
  md: 'text-base',
  lg: 'text-3xl',
};

export const BrandMark: React.FC<BrandMarkProps> = ({
  variant = 'lockup',
  size = 'md',
  tone = 'dark',
  collapsed = false,
  className,
}) => {
  const textPrimary = tone === 'light' ? 'text-slate-950' : 'text-white';
  const textSecondary = tone === 'light' ? 'text-slate-600' : 'text-slate-300';

  return (
    <div className={cn('flex min-w-0 items-center gap-2.5', className)}>
      <img
        src="/brand/icon.svg"
        alt="如意金股"
        className={cn(iconSizeClass[size], 'shrink-0 rounded-[0.85rem] shadow-[0_12px_28px_var(--nav-brand-shadow)]')}
        draggable={false}
      />
      {variant === 'lockup' && !collapsed ? (
        <div className="min-w-0 leading-none">
          <p className={cn('truncate font-semibold tracking-normal', textPrimary, textSizeClass[size])}>如意金股</p>
          {size === 'lg' ? (
            <p className={cn('mt-2 truncate text-sm font-medium tracking-normal', textSecondary)}>RuyiDailyStockAnalysis</p>
          ) : null}
        </div>
      ) : null}
    </div>
  );
};
