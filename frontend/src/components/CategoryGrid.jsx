import React from 'react';

const categories = [
  { id: 1, title: 'Agriculture, Rural & Environment', count: '852 Schemes', icon: '🌾' },
  { id: 2, title: 'Banking, Financial Services and Insurance', count: '329 Schemes', icon: '🏛️' },
  { id: 3, title: 'Business & Entrepreneurship', count: '763 Schemes', icon: '🤝' },
  { id: 4, title: 'Education & Learning', count: '1,108 Schemes', icon: '🎓' },
  { id: 5, title: 'Health & Wellness', count: '286 Schemes', icon: '❤️' },
  { id: 6, title: 'Housing & Shelter', count: '136 Schemes', icon: '🏠' },
  { id: 7, title: 'Skills & Employment', count: '400 Schemes', icon: '🛠️' },
  { id: 8, title: 'Social welfare & Empowerment', count: '1,447 Schemes', icon: '✊' },
];

export default function CategoryGrid() {
  return (
    <div className="mt-8 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      {categories.map((cat) => (
        <div
          key={cat.id}
          className="group relative flex flex-col items-center text-center rounded-xl border border-gray-200 bg-white p-6 shadow-xs transition-all duration-200 hover:-translate-y-1 hover:border-emerald-300 hover:shadow-md cursor-pointer"
        >
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-slate-50 text-2xl group-hover:bg-emerald-50 transition duration-200">
            {cat.icon}
          </div>
          <h3 className="mt-4 text-sm font-bold text-slate-800 group-hover:text-emerald-700 transition">
            {cat.title}
          </h3>
          <p className="mt-1 text-xs font-semibold text-emerald-600 bg-emerald-50/60 px-2 py-0.5 rounded-full">
            {cat.count}
          </p>
        </div>
      ))}
    </div>
  );
}
