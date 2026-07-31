import { useLocale } from '../context/LocaleContext'
import { SUPPORTED_LANGUAGES } from '../lib/locale'
import type { LanguageCode } from '../lib/locale'

interface HeaderProps {
  toggleSidebar: () => void
}

export default function Header({ toggleSidebar }: HeaderProps) {
  const { language, setLanguage, t } = useLocale()

  return (
    <header className="bg-white shadow-sm border-b border-gray-200 sticky top-0 z-50">
      <div className="flex items-center justify-between px-6 py-4">
        <div className="flex items-center space-x-4">
          <button
            onClick={toggleSidebar}
            className="p-2 rounded-lg hover:bg-gray-100 transition-colors"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>

          <div>
            <h1 className="text-2xl font-bold text-gray-900">{t('appTitle')}</h1>
            <p className="text-sm text-gray-500">{t('appSubtitle')}</p>
          </div>
        </div>

        <div className="flex items-center space-x-4">
          <select
            value={language}
            onChange={(e) => setLanguage(e.target.value as LanguageCode)}
            aria-label="Language"
            className="text-sm border border-gray-300 rounded-lg px-2 py-1.5 bg-white text-gray-700 hover:bg-gray-50"
          >
            {SUPPORTED_LANGUAGES.map((lang) => (
              <option key={lang.code} value={lang.code}>{lang.label}</option>
            ))}
          </select>

          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
            <span className="text-sm text-gray-600">{t('backendRunning')}</span>
          </div>

          <div className="px-3 py-1 bg-blue-100 text-blue-800 rounded-full text-sm font-medium">
            Microservices Architecture
          </div>
        </div>
      </div>
    </header>
  )
}
