import React from 'react';

export default function HeroBanner({ onOpenChat }) {
  return (
    <div className="relative overflow-hidden rounded-2xl border border-emerald-800 bg-emerald-900 px-8 py-12 shadow-lg text-white sm:px-12 sm:py-16">
      {/* Decorative background visual cue structure layout */}
      <div className="absolute inset-0 opacity-10 bg-[radial-gradient(#fff_1px,transparent_1px)] [background-size:16px_16px]" />
      
      <div className="relative max-w-2xl">
        <span className="inline-flex items-center rounded-full bg-emerald-800 px-3 py-1 text-xs font-semibold tracking-wide uppercase border border-emerald-700">
          AI-POWERED • VOICE & TEXT • MULTILINGUAL
        </span>
        <h1 className="mt-4 text-3xl font-extrabold tracking-tight text-white sm:text-4xl md:text-5xl">
          Every citizen deserves to know their <span className="text-orange-400">rights.</span>
        </h1>
        <p className="mt-4 text-base text-emerald-100 max-w-xl leading-relaxed">
          SchemeBot helps you discover government welfare schemes, instantly verify your eligibility, and understand the exact steps to apply — in your own language, by text or voice.
        </p>
        
        <div className="mt-8">
          <button
            onClick={onOpenChat}
            className="inline-flex items-center gap-2 rounded-xl bg-white px-6 py-3 text-sm font-bold text-emerald-900 shadow-sm hover:bg-slate-100 transition duration-150 transform active:scale-98"
          >
            <span>Find Schemes For You</span>
            <svg className="h-4 w-4" fill="none" viewBox="0 0 24 24" strokeWidth="2.5" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}
