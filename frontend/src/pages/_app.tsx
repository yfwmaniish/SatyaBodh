import type { AppProps } from 'next/app'
import { UIProvider } from '@/contexts/UIContext'
import { Toast } from '@/components/ui/Toast'
import '@/styles/globals.css'

export default function App({ Component, pageProps }: AppProps) {
  return (
    <UIProvider>
      <Component {...pageProps} />
      <Toast />
    </UIProvider>
  )
}
