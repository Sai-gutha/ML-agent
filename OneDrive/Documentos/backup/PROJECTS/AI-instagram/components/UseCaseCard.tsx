interface UseCase {
  id: string
  title: string
  category: string
  description: string
  tools: string[]
  impact: string
  icon: string
  realExample: string
}

const categoryColors: Record<string, string> = {
  Healthcare: 'bg-green-600/20 text-green-400 border-green-600/30',
  Coding: 'bg-cyan-600/20 text-cyan-400 border-cyan-600/30',
  Business: 'bg-purple-600/20 text-purple-400 border-purple-600/30',
  Education: 'bg-yellow-600/20 text-yellow-400 border-yellow-600/30',
  'Art & Design': 'bg-pink-600/20 text-pink-400 border-pink-600/30',
  Finance: 'bg-emerald-600/20 text-emerald-400 border-emerald-600/30',
  Agriculture: 'bg-lime-600/20 text-lime-400 border-lime-600/30',
  Legal: 'bg-orange-600/20 text-orange-400 border-orange-600/30',
  Communication: 'bg-blue-600/20 text-blue-400 border-blue-600/30',
}

export default function UseCaseCard({ item }: { item: UseCase }) {
  const colorClass = categoryColors[item.category] || 'bg-gray-600/20 text-gray-400 border-gray-600/30'

  return (
    <div className="card-hover bg-[#111118] border border-[#1e1e2e] rounded-xl p-5 flex flex-col gap-4 h-full">
      {/* Header */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-3">
          <span className="text-3xl">{item.icon}</span>
          <div>
            <h3 className="text-white font-semibold text-base leading-tight">{item.title}</h3>
            <span className={`inline-block mt-1 text-xs font-medium px-2 py-0.5 rounded border ${colorClass}`}>
              {item.category}
            </span>
          </div>
        </div>
      </div>

      {/* Description */}
      <p className="text-gray-400 text-sm leading-relaxed">{item.description}</p>

      {/* Impact */}
      <div className="bg-purple-600/10 border border-purple-600/20 rounded-lg px-3 py-2">
        <p className="text-xs text-purple-300 font-medium">
          <span className="text-purple-500 mr-1">Impact:</span>
          {item.impact}
        </p>
      </div>

      {/* Real Example */}
      <div className="bg-white/5 rounded-lg px-3 py-2">
        <p className="text-xs text-gray-400 leading-relaxed">
          <span className="text-gray-300 font-medium mr-1">Real Example:</span>
          {item.realExample}
        </p>
      </div>

      {/* Tools */}
      <div className="flex flex-wrap gap-1 mt-auto pt-2 border-t border-[#1e1e2e]">
        {item.tools.map((tool) => (
          <span key={tool} className="text-xs bg-white/5 text-gray-400 px-2 py-0.5 rounded">
            {tool}
          </span>
        ))}
      </div>
    </div>
  )
}
