import Link from 'next/link'
import Image from 'next/image'

interface NewsItem {
  id: string
  slug: string
  title: string
  summary: string
  category: string
  date: string
  readTime: string
  tags: string[]
  image: string
}

const categoryColors: Record<string, string> = {
  Models: 'bg-purple-600/20 text-purple-400 border-purple-600/30',
  Healthcare: 'bg-green-600/20 text-green-400 border-green-600/30',
  Tools: 'bg-cyan-600/20 text-cyan-400 border-cyan-600/30',
  'Creative AI': 'bg-pink-600/20 text-pink-400 border-pink-600/30',
  Policy: 'bg-yellow-600/20 text-yellow-400 border-yellow-600/30',
  Finance: 'bg-emerald-600/20 text-emerald-400 border-emerald-600/30',
}

export default function NewsCard({ item }: { item: NewsItem }) {
  const colorClass = categoryColors[item.category] || 'bg-gray-600/20 text-gray-400 border-gray-600/30'

  return (
    <Link href={`/news/${item.slug}`}>
      <div className="card-hover bg-[#111118] border border-[#1e1e2e] rounded-xl overflow-hidden h-full flex flex-col">
        {/* Image */}
        <div className="relative h-48 w-full overflow-hidden">
          <img
            src={item.image}
            alt={item.title}
            className="w-full h-full object-cover transition-transform duration-300 hover:scale-105"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-[#111118] to-transparent opacity-60" />
          <span className={`absolute top-3 left-3 text-xs font-medium px-2 py-1 rounded-md border ${colorClass}`}>
            {item.category}
          </span>
        </div>

        {/* Content */}
        <div className="p-5 flex flex-col flex-1">
          <h3 className="text-white font-semibold text-base leading-snug mb-2 line-clamp-2">
            {item.title}
          </h3>
          <p className="text-gray-400 text-sm leading-relaxed mb-4 flex-1 line-clamp-3">
            {item.summary}
          </p>

          {/* Tags */}
          <div className="flex flex-wrap gap-1 mb-4">
            {item.tags.slice(0, 3).map((tag) => (
              <span key={tag} className="text-xs text-gray-500 bg-white/5 px-2 py-0.5 rounded">
                #{tag}
              </span>
            ))}
          </div>

          {/* Footer */}
          <div className="flex items-center justify-between text-xs text-gray-500 border-t border-[#1e1e2e] pt-3">
            <span>{new Date(item.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}</span>
            <span className="flex items-center gap-1">
              <svg className="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8v4l3 3m6-3a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              {item.readTime}
            </span>
          </div>
        </div>
      </div>
    </Link>
  )
}
