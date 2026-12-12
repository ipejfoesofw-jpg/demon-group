'use client'

import { forwardRef, HTMLAttributes } from 'react'
import { cn } from '@/lib/utils'

export interface AvatarProps extends HTMLAttributes<HTMLDivElement> {
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl'
  shape?: 'circle' | 'square'
}

export const Avatar = forwardRef<HTMLDivElement, AvatarProps>(
  ({ className, size = 'md', shape = 'circle', children, ...props }, ref) => {
    const sizeClasses = {
      xs: 'w-6 h-6 text-xs',
      sm: 'w-8 h-8 text-sm',
      md: 'w-10 h-10 text-base',
      lg: 'w-12 h-12 text-lg',
      xl: 'w-16 h-16 text-xl',
    }

    const shapeClasses = {
      circle: 'rounded-full',
      square: 'rounded-xl',
    }

    return (
      <div
        ref={ref}
        className={cn(
          'inline-flex items-center justify-center font-medium bg-trustguard-teal/20 text-trustguard-teal overflow-hidden',
          sizeClasses[size],
          shapeClasses[shape],
          className
        )}
        {...props}
      >
        {children}
      </div>
    )
  }
)

Avatar.displayName = 'Avatar'

export interface AvatarImageProps extends HTMLAttributes<HTMLImageElement> {
  src: string
  alt?: string
}

export const AvatarImage = forwardRef<HTMLImageElement, AvatarImageProps>(
  ({ className, src, alt, ...props }, ref) => (
    <img
      ref={ref}
      src={src}
      alt={alt}
      className={cn('w-full h-full object-cover', className)}
      {...props}
    />
  )
)

AvatarImage.displayName = 'AvatarImage'

export interface AvatarFallbackProps extends HTMLAttributes<HTMLDivElement> {
  delay?: number
}

export const AvatarFallback = forwardRef<HTMLDivElement, AvatarFallbackProps>(
  ({ className, delay = 0, children, ...props }, ref) => {
    return (
      <div
        ref={ref}
        className={cn('w-full h-full flex items-center justify-center bg-trustguard-teal/20 text-trustguard-teal font-medium', className)}
        style={{ animationDelay: `${delay}ms` }}
        {...props}
      >
        {children}
      </div>
    )
  }
)

AvatarFallback.displayName = 'AvatarFallback'