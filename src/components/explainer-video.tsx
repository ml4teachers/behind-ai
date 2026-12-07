'use client'

import { PlayCircle } from 'lucide-react'
import {
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from '@/components/ui/accordion'
import { useTranslations } from '@/lib/i18n/use-translations'
import { useUIStore } from '@/lib/store'
import { useMounted } from '@/lib/use-mounted'
import { defaultLocale, type Locale } from '@/lib/i18n/config'
import { VIDEO_DURATIONS } from '@/lib/video-manifest'

const DEFAULT_VIDEO_BASE_URL =
  process.env.NODE_ENV === 'production'
    ? 'https://pub-10512d96a8b747f9a392c450af6e5e76.r2.dev'
    : '/videos'

const VIDEO_BASE_URL = (
  process.env.NEXT_PUBLIC_VIDEO_BASE_URL || DEFAULT_VIDEO_BASE_URL
).replace(/\/+$/, '')

export interface ExplainerVideoProps {
  /** Slug matching `<VIDEO_BASE_URL>/<slug>.<lang>.mp4` */
  slug: string
  /** Optional explicit language override; defaults to the active UI locale (DE/EN) */
  lang?: Locale
  /** Optional accessible title / aria-label */
  title?: string
  /** Optional short caption shown below the player */
  caption?: string
}

export const ExplainerVideo = ({
  slug,
  lang,
  title,
  caption,
}: ExplainerVideoProps) => {
  const t = useTranslations()
  const mounted = useMounted()
  const storeLocale = useUIStore((s) => s.locale)
  const activeLang: Locale = lang ?? (mounted ? storeLocale : defaultLocale)
  const basePath = `${VIDEO_BASE_URL}/${slug}.${activeLang}`
  const isCrossOrigin = /^https?:\/\//i.test(VIDEO_BASE_URL)

  return (
    <div className="space-y-3">
      <div className="overflow-hidden rounded-xl border border-border bg-[#1A1B1E] shadow-sm">
        <video
          key={`${slug}-${activeLang}`}
          className="aspect-video w-full block"
          controls
          playsInline
          preload="metadata"
          crossOrigin={isCrossOrigin ? 'anonymous' : undefined}
          poster={`${basePath}.poster.png`}
          aria-label={title ?? t('common.explainerVideo')}
        >
          <source src={`${basePath}.mp4`} type="video/mp4" />
          <track
            kind="subtitles"
            src={`${basePath}.vtt`}
            srcLang={activeLang}
            label={t('common.explainerVideoSubtitles')}
          />
          {t('common.explainerVideoFallback')}
        </video>
      </div>
      {caption && (
        <p className="text-sm leading-relaxed text-muted-foreground">{caption}</p>
      )}
    </div>
  )
}

export interface ExplainerVideoAccordionItemProps extends ExplainerVideoProps {
  /** Optional manual duration override; otherwise read automatically from `VIDEO_DURATIONS` */
  duration?: string | { de: string; en: string }
  /** Accordion item value (default: 'video') */
  value?: string
}

/**
 * Drop-in AccordionItem to place alongside "Mehr dazu" on any behind-ai subpage.
 * Automatically switches between DE and EN video + subtitles with the site locale,
 * and loads from Cloudflare R2 when NEXT_PUBLIC_VIDEO_BASE_URL is configured.
 */
export const ExplainerVideoAccordionItem = ({
  duration,
  value = 'video',
  ...videoProps
}: ExplainerVideoAccordionItemProps) => {
  const t = useTranslations()
  const mounted = useMounted()
  const storeLocale = useUIStore((s) => s.locale)
  const activeLang: Locale = videoProps.lang ?? (mounted ? storeLocale : defaultLocale)

  const manifestEntry = VIDEO_DURATIONS[videoProps.slug]
  const resolvedDuration =
    typeof duration === 'string'
      ? duration
      : duration
        ? duration[activeLang]
        : manifestEntry?.[activeLang]

  return (
    <AccordionItem value={value}>
      <AccordionTrigger className="text-base">
        <span className="inline-flex items-center gap-2">
          <PlayCircle className="h-4 w-4 shrink-0 text-primary" aria-hidden="true" />
          <span>{t('common.explainerVideo')}</span>
          {resolvedDuration && (
            <span className="text-xs font-normal text-muted-foreground">
              · {resolvedDuration}
            </span>
          )}
        </span>
      </AccordionTrigger>
      <AccordionContent className="pt-1 pb-5">
        <ExplainerVideo {...videoProps} />
      </AccordionContent>
    </AccordionItem>
  )
}
