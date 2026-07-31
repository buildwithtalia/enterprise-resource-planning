import { createContext, useContext, useMemo, useState, ReactNode } from 'react'
import { LanguageCode, SUPPORTED_LANGUAGES, detectBrowserLanguage } from '../lib/locale'

const STORAGE_KEY = 'erp.language'

const TRANSLATIONS: Record<LanguageCode, Record<string, string>> = {
  en: {
    dashboard: 'Dashboard', architecture: 'Architecture', humanResources: 'Human Resources',
    payroll: 'Payroll', accounting: 'Accounting', finance: 'Finance', billing: 'Billing',
    procurement: 'Procurement', supplyChain: 'Supply Chain', inventory: 'Inventory',
    appTitle: 'ERP', appSubtitle: 'Enterprise Resource Planning System', backendRunning: 'Backend Running',
  },
  es: {
    dashboard: 'Panel', architecture: 'Arquitectura', humanResources: 'Recursos Humanos',
    payroll: 'Nómina', accounting: 'Contabilidad', finance: 'Finanzas', billing: 'Facturación',
    procurement: 'Adquisiciones', supplyChain: 'Cadena de Suministro', inventory: 'Inventario',
    appTitle: 'ERP', appSubtitle: 'Sistema de Planificación de Recursos Empresariales', backendRunning: 'Backend Activo',
  },
  fr: {
    dashboard: 'Tableau de bord', architecture: 'Architecture', humanResources: 'Ressources Humaines',
    payroll: 'Paie', accounting: 'Comptabilité', finance: 'Finance', billing: 'Facturation',
    procurement: 'Achats', supplyChain: 'Chaîne Logistique', inventory: 'Inventaire',
    appTitle: 'ERP', appSubtitle: "Système de Planification des Ressources d'Entreprise", backendRunning: 'Backend Actif',
  },
  de: {
    dashboard: 'Dashboard', architecture: 'Architektur', humanResources: 'Personalwesen',
    payroll: 'Gehaltsabrechnung', accounting: 'Buchhaltung', finance: 'Finanzen', billing: 'Abrechnung',
    procurement: 'Beschaffung', supplyChain: 'Lieferkette', inventory: 'Lagerbestand',
    appTitle: 'ERP', appSubtitle: 'Enterprise-Resource-Planning-System', backendRunning: 'Backend Läuft',
  },
  ja: {
    dashboard: 'ダッシュボード', architecture: 'アーキテクチャ', humanResources: '人事',
    payroll: '給与計算', accounting: '経理', finance: '財務', billing: '請求',
    procurement: '調達', supplyChain: 'サプライチェーン', inventory: '在庫',
    appTitle: 'ERP', appSubtitle: '企業資源計画システム', backendRunning: 'バックエンド稼働中',
  },
  pt: {
    dashboard: 'Painel', architecture: 'Arquitetura', humanResources: 'Recursos Humanos',
    payroll: 'Folha de Pagamento', accounting: 'Contabilidade', finance: 'Finanças', billing: 'Faturamento',
    procurement: 'Compras', supplyChain: 'Cadeia de Suprimentos', inventory: 'Inventário',
    appTitle: 'ERP', appSubtitle: 'Sistema de Planejamento de Recursos Empresariais', backendRunning: 'Backend Ativo',
  },
}

interface LocaleContextValue {
  language: LanguageCode
  setLanguage: (lang: LanguageCode) => void
  t: (key: string) => string
}

const LocaleContext = createContext<LocaleContextValue | undefined>(undefined)

function initialLanguage(): LanguageCode {
  const stored = localStorage.getItem(STORAGE_KEY) as LanguageCode | null
  if (stored && SUPPORTED_LANGUAGES.some((l) => l.code === stored)) return stored
  return detectBrowserLanguage()
}

export function LocaleProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<LanguageCode>(initialLanguage)

  const setLanguage = (lang: LanguageCode) => {
    setLanguageState(lang)
    localStorage.setItem(STORAGE_KEY, lang)
  }

  const t = useMemo(() => {
    const dict = TRANSLATIONS[language] || TRANSLATIONS.en
    return (key: string) => dict[key] ?? TRANSLATIONS.en[key] ?? key
  }, [language])

  return <LocaleContext.Provider value={{ language, setLanguage, t }}>{children}</LocaleContext.Provider>
}

export function useLocale(): LocaleContextValue {
  const ctx = useContext(LocaleContext)
  if (!ctx) throw new Error('useLocale must be used within a LocaleProvider')
  return ctx
}
