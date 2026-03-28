'use client'

import { useState } from 'react'
import NewsCard from '@/components/NewsCard'
import newsData from '@/data/news.json'

const categories = ['All', 'Models', 'Healthcare', 'Tools', 'Creative AI', 'Policy']

export default function NewsPage() {
  const [activeCategory, setActiveCategory] = useState('All')
  const [search, setSearch] = useState('')

  const filtered = newsData.filter((item) => {
    const matchCategory = activeCategory === 'All' || item.category === activeCategory
    const matchSearch =
      search === '' ||
      item.title.toLowerCase().includes(search.toLowerCase()) ||
      item.summary.toLowerCase().includes(search.toLowerCase()) ||
      item.tags.some((t) => t.toLowerCase().includes(search.toLowerCase()))
    return matchCategory && matchSearch
  })

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Header */}
      <div className="mb-10">
        <div className="inline-flex items-center gap-2 text-xs text-purple-400 bg-purple-600/10 border border-purple-600/20 px-3 py-1 rounded-full mb-4">
          <span className="w-1.5 h-1.5 rounded-full bg-purple-400 animate-pulse" />
          Updated regularly
        </div>
        <h1 className="text-3xl md:text-4xl font-bold text-white mb-3">AI News</h1>
        <p className="text-gray-400 max-w-xl">
          The latest breakthroughs, product launches, and policy changes in the world of artificial intelligence — simplified.
        </p>
      </div>

      {/* Search */}
      <div className="relative mb-6">
        <svg className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
        <input
          type="text"
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search news by title, topic, or tag..."
          className="w-full pl-9 pr-4 py-3 rounded-xl bg-[#111118] border border-[#1e1e2e] text-white placeholder-gray-500 text-sm focus:outline-none focus:border-purple-600/50 transition-colors"
        />
      </div>

      {/* Category Filter */}
      <div className="flex flex-wrap gap-2 mb-8">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-all ${
              activeCategory === cat
                ? 'bg-purple-600 text-white'
                : 'bg-[#111118] border border-[#1e1e2e] text-gray-400 hover:text-white hover:border-purple-600/40'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Results count */}
      <p className="text-sm text-gray-500 mb-6">
        Showing <span className="text-white font-medium">{filtered.length}</span> articles
        {activeCategory !== 'All' && <span> in <span className="text-purple-400">{activeCategory}</span></span>}
        {search && <span> matching "<span className="text-purple-400">{search}</span>"</span>}
      </p>

      {/* Grid */}
      {filtered.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((item) => (
            <NewsCard key={item.id} item={item} />
          ))}
        </div>
      ) : (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">🔍</div>
          <p className="text-gray-400">No articles found. Try a different search or category.</p>
        </div>
      )}
    </div>
  )
}
