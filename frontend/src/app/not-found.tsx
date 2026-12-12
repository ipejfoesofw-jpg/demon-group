'use client'

import Link from 'next/link'
import { Home, RotateCcw } from 'lucide-react'
import { Button } from '@/components/ui/Button'

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-trustguard-bg px-4">
      <div className="text-center">
        <h1 className="text-9xl font-bold text-trustguard-teal/20 mb-4">404</h1>
        <h2 className="text-3xl font-bold text-white mb-4">Page Not Found</h2>
        <p className="text-gray-400 mb-8 max-w-md mx-auto">
          The page you're looking for doesn't exist or has been moved.
        </p>
        <div className="flex gap-4 justify-center">
          <Button onClick={() => window.location.href = '/'} className="gap-2">
            <Home className="h-4 w-4" />
            Go Home
          </Button>
          <Button variant="outline" onClick={() => window.history.back()} className="gap-2">
            <RotateCcw className="h-4 w-4" />
            Go Back
          </Button>
        </div>
      </div>
    </div>
  )
}