"use client";

import { motion } from "framer-motion";
import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a0f] via-[#12121a] to-[#1a1a25]">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 border-b border-white/10 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#14b8a6] to-[#6366f1] flex items-center justify-center">
              <span className="text-white font-bold text-lg">V</span>
            </div>
            <span className="text-xl font-bold text-white">VideoForge</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/dashboard" className="text-gray-400 hover:text-white transition-colors">
              Dashboard
            </Link>
            <Link
              href="/projects/new"
              className="px-4 py-2 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white rounded-lg hover:opacity-90 transition-opacity"
            >
              Get Started
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-6">
        <div className="max-w-7xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 30 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <span className="inline-block px-4 py-1.5 rounded-full bg-[#14b8a6]/10 text-[#14b8a6] text-sm font-medium mb-6">
              AI-Powered Video Creation
            </span>
            <h1 className="text-5xl md:text-7xl font-bold text-white mb-6 leading-tight">
              Create Videos Like
              <br />
              <span className="bg-gradient-to-r from-[#14b8a6] via-[#6366f1] to-[#f59e0b] bg-clip-text text-transparent">
                Never Before
              </span>
            </h1>
            <p className="text-xl text-gray-400 max-w-2xl mx-auto mb-10">
              Research topics, generate scripts, create storyboards, and edit with a professional timeline.
              All powered by AI.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link
                href="/projects/new"
                className="px-8 py-4 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white rounded-xl text-lg font-semibold hover:opacity-90 transition-all hover:shadow-lg hover:shadow-[#14b8a6]/25"
              >
                Start Creating Free
              </Link>
              <button className="px-8 py-4 border border-white/20 text-white rounded-xl text-lg font-semibold hover:bg-white/5 transition-colors">
                Watch Demo
              </button>
            </div>
          </motion.div>

          {/* Feature Grid */}
          <motion.div
            className="grid grid-cols-1 md:grid-cols-3 gap-6 mt-20"
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.2 }}
          >
            {[
              {
                icon: "🔍",
                title: "AI Research",
                description: "Automatic topic research with fact-checking and source aggregation",
              },
              {
                icon: "📝",
                title: "Script Generation",
                description: "AI-powered script writing with scene breakdown and timing",
              },
              {
                icon: "🎨",
                title: "Storyboard",
                description: "Visual scene planning with consistent character generation",
              },
              {
                icon: "🎬",
                title: "Pro Editor",
                description: "Timeline-based editor with tracks, transitions, and effects",
              },
              {
                icon: "🎤",
                title: "Voice Synthesis",
                description: "AI voices and narration generation in multiple languages",
              },
              {
                icon: "🎵",
                title: "Music & Audio",
                description: "Background music, sound effects, and audio editing tools",
              },
            ].map((feature, index) => (
              <motion.div
                key={index}
                className="p-6 rounded-2xl bg-white/5 border border-white/10 hover:border-[#14b8a6]/50 transition-colors"
                whileHover={{ scale: 1.02 }}
              >
                <div className="text-4xl mb-4">{feature.icon}</div>
                <h3 className="text-xl font-semibold text-white mb-2">{feature.title}</h3>
                <p className="text-gray-400">{feature.description}</p>
              </motion.div>
            ))}
          </motion.div>

          {/* Video Categories */}
          <motion.div
            className="mt-20"
            initial={{ opacity: 0, y: 40 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6, delay: 0.4 }}
          >
            <h2 className="text-3xl font-bold text-white mb-8">Create Any Type of Video</h2>
            <div className="flex flex-wrap justify-center gap-3">
              {[
                { name: "Explainer", icon: "💡", color: "from-yellow-500 to-amber-500" },
                { name: "Cartoon", icon: "🎬", color: "from-pink-500 to-rose-500" },
                { name: "History", icon: "📜", color: "from-amber-600 to-yellow-600" },
                { name: "Book Summary", icon: "📚", color: "from-emerald-500 to-teal-500" },
                { name: "Tutorial", icon: "📖", color: "from-blue-500 to-cyan-500" },
                { name: "Product", icon: "🛍️", color: "from-purple-500 to-violet-500" },
                { name: "TikTok/Reels", icon: "📱", color: "from-rose-500 to-pink-500" },
                { name: "Documentary", icon: "🎥", color: "from-slate-500 to-gray-500" },
              ].map((cat, index) => (
                <span
                  key={index}
                  className={`px-5 py-2.5 rounded-full bg-gradient-to-r ${cat.color} bg-opacity-10 border border-white/10 text-white flex items-center gap-2 hover:scale-105 transition-transform cursor-pointer`}
                >
                  <span>{cat.icon}</span>
                  <span className="font-medium">{cat.name}</span>
                </span>
              ))}
            </div>
          </motion.div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-6 border-t border-white/10">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-4xl font-bold text-white mb-6">
            Ready to Create Your First Video?
          </h2>
          <p className="text-gray-400 text-xl mb-8">
            Join thousands of creators using VideoForge to bring their ideas to life.
          </p>
          <Link
            href="/projects/new"
            className="inline-flex items-center px-8 py-4 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white rounded-xl text-lg font-semibold hover:opacity-90 transition-all"
          >
            Start Creating Now →
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-white/10 py-10 px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-2">
            <div className="w-6 h-6 rounded bg-gradient-to-br from-[#14b8a6] to-[#6366f1] flex items-center justify-center">
              <span className="text-white font-bold text-xs">V</span>
            </div>
            <span className="text-white font-semibold">VideoForge</span>
          </div>
          <p className="text-gray-500 text-sm">
            © 2026 VideoForge. All rights reserved.
          </p>
        </div>
      </footer>
    </div>
  );
}
