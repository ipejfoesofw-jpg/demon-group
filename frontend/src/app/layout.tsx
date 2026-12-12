import type { Metadata, Viewport } from 'next'
import { Inter, JetBrains_Mono } from 'next/font/google'
import './globals.css'

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
  display: 'swap',
  weight: ['500', '600', '700', '800', '900'],
})

const jetbrainsMono = JetBrains_Mono({
  subsets: ['latin'],
  variable: '--font-mono',
  display: 'swap',
  weight: ['400', '500', '600'],
})

export const metadata: Metadata = {
  title: 'TrustGuard AI - Live Graphical Forensic Detection Company',
  description: 'AI-powered synthetic media detection platform with real-time agent orchestration',
  keywords: ['AI', 'deepfake detection', 'forensics', 'synthetic media', 'C2PA', 'attestation'],
  authors: [{ name: 'TrustGuard AI' }],
  creator: 'TrustGuard AI',
  publisher: 'TrustGuard AI',
  robots: 'index, follow',
  openGraph: {
    type: 'website',
    locale: 'en_US',
    url: 'https://trustguard.ai',
    title: 'TrustGuard AI - Live Graphical Forensic Detection Company',
    description: 'AI-powered synthetic media detection platform',
    siteName: 'TrustGuard AI',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'TrustGuard AI',
    description: 'AI-powered synthetic media detection platform',
  },
  icons: {
    icon: '/favicon.ico',
    shortcut: '/favicon-16x16.png',
    apple: '/apple-touch-icon.png',
  },
  manifest: '/site.webmanifest',
}

export const viewport: Viewport = {
  themeColor: '#0a0f1a',
  width: 'device-width',
  initialScale: 1,
  maximumScale: 5,
}

// This root layout provides fonts and global styles only.
// Actual page layouts are in route groups:
// - /(home)/layout.tsx - minimal layout for 3D Agent Town homepage
// - /(dashboard)/layout.tsx - full dashboard layout with header/sidebar for all dashboard pages
export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
      </head>
      <body className={`${inter.variable} ${jetbrainsMono.variable} font-sans bg-trustguard-bg text-white`}>
        {children}
      </body>
    </html>
  )
}