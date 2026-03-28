'use client'

import { useState } from 'react'
import UseCaseCard from '@/components/UseCaseCard'
import usecasesData from '@/data/usecases.json'

const categories = ['All', 'Healthcare', 'Coding', 'Business', 'Education', 'Art & Design', 'Finance', 'Agriculture', 'Legal', 'Communication']

export default function UseCasesPage() {
  const [activeCategory, setActiveCategory] = useState('All')
  const [search, setSearch] = useState('')

  const filtered = usecasesData.filter((item) => {
    const matchCategory = activeCategory === 'All' || item.category === activeCategory
    const matchSearch =
      search === '' ||
      item.title.toLowerCase().includes(search.toLowerCase()) ||
      item.description.toLowerCase().includes(search.toLowerCase()) ||
      item.tools.some((t) => t.toLowerCase().includes(search.toLowerCase()))
    return matchCategory && matchSearch
  })

  return (
    <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
      {/* Header */}
      <div className="mb-10">
        <div className="inline-flex items-center gap-2 text-xs text-cyan-400 bg-cyan-600/10 border border-cyan-600/20 px-3 py-1 rounded-full mb-4">
          <span className="text-lg">🌍</span>
          Real-world AI in action
        </div>
        <h1 className="text-3xl md:text-4xl font-bold text-white mb-3">AI Use Case Gallery</h1>
        <p className="text-gray-400 max-w-xl">
          Discover how AI is solving real problems across industries — from healthcare to farming, legal to music. Real tools. Real impact. Real examples.
        </p>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 md:grid-cols-3 gap-4 mb-8 p-4 rounded-xl bg-[#111118] border border-[#1e1e2e]">
        <div className="text-center">
          <div className="text-xl font-bold gradient-text">{usecasesData.length}</div>
          <div className="text-xs text-gray-500">Use Cases</div>
        </div>
        <div className="text-center border-x border-[#1e1e2e]">
          <div className="text-xl font-bold gradient-text">{categories.length - 1}</div>
          <div className="text-xs text-gray-500">Industries</div>
        </div>
        <div className="text-center">
          <div className="text-xl font-bold gradient-text">Real</div>
          <div className="text-xs text-gray-500">Examples Only</div>
        </div>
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
          placeholder="Search by industry, tool, or use case..."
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
        Showing <span className="text-white font-medium">{filtered.length}</span> use cases
        {activeCategory !== 'All' && <span> in <span className="text-purple-400">{activeCategory}</span></span>}
        {search && <span> matching "<span className="text-purple-400">{search}</span>"</span>}
      </p>

      {/* Grid */}
      {filtered.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filtered.map((item) => (
            <UseCaseCard key={item.id} item={item} />
          ))}
        </div>
      ) : (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">🔍</div>
          <p className="text-gray-400">No use cases found. Try a different search or category.</p>
        </div>
      )}

      {/* Bottom CTA */}
      <div className="mt-16 text-center p-8 rounded-2xl border border-[#1e1e2e] bg-[#111118]">
        <p className="text-gray-400 text-sm mb-3">Want more AI use cases in your feed?</p>
        <a
          href="https://www.instagram.com/theai_reality/"
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-gradient-to-r from-purple-600 to-pink-600 text-white text-sm font-medium hover:opacity-90 transition-opacity"
        >
          Follow @theai_reality on Instagram
        </a>
      </div>
    </div>
  )
}
