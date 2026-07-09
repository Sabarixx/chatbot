import React from 'react';

export default function Navbar({ onOpenChat }) {
  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-200 bg-white/95 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
        {/* Emblem & Branding Logo Space */}
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-50 text-emerald-700 font-bold text-xl border border-emerald-200">
            my
          </div>
          <div>
            <span className="text-xl font-bold text-slate-900 tracking-tight">
              my<span className="text-emerald-700">Scheme</span>
            </span>
            <span className="ml-2 hidden rounded bg-orange-100 px-1.5 py-0.5 text-[10px] font-bold text-orange-700 uppercase sm:inline-block">
              Govt. of India
            </span>
          </div>
        </div>

        {/* Accessibility & Interface Adjustments */}
        <div className="flex items-center gap-4">
          <div className="hidden items-center gap-1 text-xs font-medium text-slate-600 sm:flex">
            <button className="rounded px-2 py-1 hover:bg-slate-100 transition">English</button>
            <span className="text-slate-300">|</span>
            <button className="rounded px-2 py-1 hover:bg-slate-100 font-hindi transition">हिन्दी</button>
          </div>

          <button
            onClick={onOpenChat}
            className="inline-flex items-center justify-center rounded-lg bg-emerald-700 px-4 py-2 text-sm font-semibold text-white shadow-sm hover:bg-emerald-800 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-emerald-700 transition duration-150 transform active:scale-95"
          >
            Open Assistant
          </button>
        </div>
      </div>
    </header>
  );
}
