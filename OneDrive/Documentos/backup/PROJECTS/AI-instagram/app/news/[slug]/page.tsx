import { notFound } from 'next/navigation'
import Link from 'next/link'
import newsData from '@/data/news.json'
import NewsCard from '@/components/NewsCard'

export async function generateStaticParams() {
  return newsData.map((item) => ({ slug: item.slug }))
}

export async function generateMetadata({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params
  const article = newsData.find((item) => item.slug === slug)
  if (!article) return {}
  return {
    title: `${article.title} — The AI Reality`,
    description: article.summary,
  }
}

const categoryColors: Record<string, string> = {
  Models: 'bg-purple-600/20 text-purple-400 border-purple-600/30',
  Healthcare: 'bg-green-600/20 text-green-400 border-green-600/30',
  Tools: 'bg-cyan-600/20 text-cyan-400 border-cyan-600/30',
  'Creative AI': 'bg-pink-600/20 text-pink-400 border-pink-600/30',
  Policy: 'bg-yellow-600/20 text-yellow-400 border-yellow-600/30',
}

export default async function ArticlePage({ params }: { params: Promise<{ slug: string }> }) {
  const { slug } = await params
  const article = newsData.find((item) => item.slug === slug)

  if (!article) notFound()

  const related = newsData
    .filter((item) => item.slug !== slug && item.category === article.category)
    .slice(0, 3)

  const colorClass = categoryColors[article.category] || 'bg-gray-600/20 text-gray-400 border-gray-600/30'

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Back link */}
      <Link
        href="/news"
        className="inline-flex items-center gap-1 text-sm text-gray-500 hover:text-purple-400 transition-colors mb-8"
      >
        <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
        </svg>
        Back to News
      </Link>

      {/* Article Header */}
      <div className="mb-8">
        <div className="flex flex-wrap items-center gap-3 mb-4">
          <span className={`text-xs font-medium px-2 py-1 rounded-md border ${colorClass}`}>
            {article.category}
          </span>
          <span className="text-gray-500 text-xs">
            {new Date(article.date).toLocaleDateString('en-US', { month: 'long', day: 'numeric', year: 'numeric' })}
          </span>
          <span className="text-gray-500 text-xs flex items-center gap-1">
            <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
            </svg>
            {article.readTime}
          </span>
        </div>

        <h1 className="text-2xl md:text-4xl font-bold text-white leading-tight mb-4">
          {article.title}
        </h1>
        <p className="text-gray-400 text-lg leading-relaxed">{article.summary}</p>
      </div>

      {/* Hero Image */}
      <div className="relative rounded-xl overflow-hidden mb-10 h-64 md:h-80">
        <img
          src={article.image}
          alt={article.title}
          className="w-full h-full object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-[#0a0a0f]/80 to-transparent" />
      </div>

      {/* Article Body */}
      <article className="prose prose-invert prose-lg max-w-none mb-10">
        {article.content.split('\n\n').map((paragraph, i) => (
          <p key={i} className="text-gray-300 leading-relaxed mb-5 text-base">
            {paragraph}
          </p>
        ))}
      </article>

      {/* Tags */}
      <div className="flex flex-wrap gap-2 mb-10 pt-6 border-t border-[#1e1e2e]">
        {article.tags.map((tag) => (
          <span key={tag} className="text-xs text-gray-500 bg-white/5 border border-[#1e1e2e] px-3 py-1 rounded-lg">
            #{tag}
          </span>
        ))}
      </div>

      {/* Instagram Share */}
      <div className="mb-14 p-6 rounded-xl bg-gradient-to-r from-purple-600/10 to-pink-600/10 border border-purple-600/20 flex flex-col sm:flex-row items-center gap-4 justify-between">
        <div>
          <p className="text-white font-semibold text-sm">Enjoyed this article?</p>
          <p className="text-gray-400 text-xs mt-0.5">Follow us on Instagram for daily AI insights</p>
        </div>
        <a
          href="https://www.instagram.com/theai_reality/"
          target="_blank"
          rel="noopener noreferrer"
          className="shrink-0 inline-flex items-center gap-2 px-4 py-2 rounded-lg bg-gradient-to-r from-purple-600 to-pink-600 text-white text-sm font-medium hover:opacity-90 transition-opacity"
        >
          <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 2.163c3.204 0 3.584.012 4.85.07 3.252.148 4.771 1.691 4.919 4.919.058 1.265.069 1.645.069 4.849 0 3.205-.012 3.584-.069 4.849-.149 3.225-1.664 4.771-4.919 4.919-1.266.058-1.644.07-4.85.07-3.204 0-3.584-.012-4.849-.07-3.26-.149-4.771-1.699-4.919-4.92-.058-1.265-.07-1.644-.07-4.849 0-3.204.013-3.583.07-4.849.149-3.227 1.664-4.771 4.919-4.919 1.266-.057 1.645-.069 4.849-.069zM12 0C8.741 0 8.333.014 7.053.072 2.695.272.273 2.69.073 7.052.014 8.333 0 8.741 0 12c0 3.259.014 3.668.072 4.948.2 4.358 2.618 6.78 6.98 6.98C8.333 23.986 8.741 24 12 24c3.259 0 3.668-.014 4.948-.072 4.354-.2 6.782-2.618 6.979-6.98.059-1.28.073-1.689.073-4.948 0-3.259-.014-3.667-.072-4.947-.196-4.354-2.617-6.78-6.979-6.98C15.668.014 15.259 0 12 0zm0 5.838a6.162 6.162 0 100 12.324 6.162 6.162 0 000-12.324zM12 16a4 4 0 110-8 4 4 0 010 8zm6.406-11.845a1.44 1.44 0 100 2.881 1.44 1.44 0 000-2.881z" />
          </svg>
          @theai_reality
        </a>
      </div>

      {/* Related Articles */}
      {related.length > 0 && (
        <div>
          <h2 className="text-xl font-bold text-white mb-6">More in {article.category}</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {related.map((item) => (
              <NewsCard key={item.id} item={item} />
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
