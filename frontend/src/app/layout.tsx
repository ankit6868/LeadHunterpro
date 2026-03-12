import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'LeadHunter Pro — Live Web Sales Intelligence',
  description: 'Find companies actively buying — powered by TinyFish web agents',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
