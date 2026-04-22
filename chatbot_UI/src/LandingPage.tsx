import React from 'react';
import { ArrowRight, Droplets, Globe, MessageSquare } from 'lucide-react';

const LandingPage = ({ onStartChat }: { onStartChat: () => void }) => {
  return (
    <div className="min-h-screen bg-gradient-to-b from-cyan-50 to-white text-slate-900">
      {/* Navbar */}
      <nav className="flex justify-between items-center p-6 max-w-7xl mx-auto">
        <div className="flex items-center gap-2 font-bold text-2xl text-cyan-700">
          <Droplets className="text-cyan-500" /> AquaMitra
        </div>
      </nav>
      {/* Hero Section (centered, large heading + CTAs + stats) */}
      <main className="relative overflow-hidden">
        <div className="absolute inset-0 pointer-events-none">
          <div className="absolute -left-24 -top-24 w-[900px] h-[900px] bg-gradient-to-tr from-cyan-100/60 to-white opacity-60 rounded-full blur-3xl" />
        </div>

        <div className="max-w-7xl mx-auto px-6 py-10">
          <div className="text-center max-w-4xl mx-auto">
            <span className="inline-flex items-center justify-center bg-cyan-50 text-cyan-700 px-4 py-1 rounded-full text-sm font-semibold mb-6 shadow-sm">
              ✨ AI-Powered Groundwater Research
            </span>

            <h1 className="text-[4.5rem] md:text-[5.5rem] font-extrabold leading-tight mb-6">
              <span className="block text-slate-900">Groundwater insights</span>
              <span className="block bg-clip-text text-transparent bg-gradient-to-r from-cyan-500 to-blue-500">made simple with AI</span>
            </h1>

            <p className="text-xl text-slate-600 mb-10">
              Meet AquaMitra — your AI-powered groundwater chatbot, integrated with INGRES. Get instant access to research data, policy insights, and environmental analysis.
            </p>

            <div className="flex items-center justify-center gap-4">
              <button onClick={onStartChat} className="inline-flex items-center gap-3 bg-emerald-500 hover:bg-emerald-600 text-white px-6 py-3 rounded-full font-semibold shadow-lg transform transition active:scale-95">
                Ask AquaMitra <ArrowRight size={18} />
              </button>
            </div>
          </div>
        </div>
      </main>

      {/* Features — blended with hero background */}
      <section className="max-w-7xl mx-auto px-6 py-20 -mt-12 bg-gradient-to-b from-cyan-50/80 to-white/80">
        <div className="text-center mb-12">
          <h2 className="text-4xl font-extrabold text-slate-900">Powerful Features for Groundwater Research</h2>
          <p className="mt-4 text-cyan-600 max-w-2xl mx-auto">
            AquaMitra combines cutting-edge AI with comprehensive groundwater datasets to provide researchers, policymakers, and citizens with the tools they need for informed decision-making.
          </p>
        </div>

       
          <div className="rounded-2xl border border-cyan-100 bg-white/60 p-8 shadow-sm flex flex-col justify-between h-full min-h-[260px]">
            <div>
              <div className="w-12 h-12 bg-gradient-to-br from-cyan-400 to-blue-400 rounded-full flex items-center justify-center mb-6 text-white">
                <MessageSquare size={20} />
              </div>
              <h3 className="text-xl font-semibold text-slate-800 mb-3">AI-Powered Q&A</h3>
              <p className="text-slate-500 mb-4">Get instant answers about groundwater datasets with natural language queries. Our AI understands complex geological and hydrological concepts.</p>
            </div>
            <span className="inline-block bg-emerald-50 text-emerald-600 px-4 py-2 rounded-full text-sm font-medium mt-4">Ask anything about groundwater data in plain English</span>
          </div>

          <div className="rounded-2xl border border-cyan-100 bg-white/60 p-8 shadow-sm flex flex-col justify-between h-full min-h-[260px]">
            <div>
              <div className="w-12 h-12 bg-gradient-to-br from-cyan-400 to-blue-400 rounded-full flex items-center justify-center mb-6 text-white">
                <Droplets size={20} />
              </div>
              <h3 className="text-xl font-semibold text-slate-800 mb-3">Integrated Datasets</h3>
              <p className="text-slate-500 mb-4">Access curated groundwater datasets from multiple sources, standardized and ready for analysis and research.</p>
            </div>
            <span className="inline-block bg-emerald-50 text-emerald-600 px-4 py-2 rounded-full text-sm font-medium mt-4">One platform, all the data you need</span>
          </div>
        
      </section>
    </div>
  );
};
export default LandingPage;