import type { Metadata } from 'next'
import './globals.css'
import Navbar from '@/components/Navbar'
import Footer from '@/components/Footer'

export const metadata: Metadata = {
  title: {
    default: 'The AI Reality — AI News & Use Cases',
    template: '%s | The AI Reality',
  },
  description: 'Free AI news, breakthroughs, and real-world use cases explained in simple language. No login required. Follow @theai_reality on Instagram.',
  keywords: 'AI news, artificial intelligence, AI use cases, machine learning, AI tools, free AI resources',
  authors: [{ name: 'The AI Reality' }],
  openGraph: {
    title: 'The AI Reality — AI News & Use Cases',
    description: 'Free AI news and real-world use cases. No login required.',
    type: 'website',
    siteName: 'The AI Reality',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'The AI Reality',
    description: 'Free AI news and real-world use cases. No login required.',
  },
  robots: {
    index: true,
    follow: true,
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="min-h-screen flex flex-col bg-[#0a0a0f]">
        <Navbar />
        <main className="flex-1">
          {children}
        </main>
        <Footer />
      </body>
    </html>
  )
}
