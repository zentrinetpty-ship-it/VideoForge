"use client";

import { useState } from "react";
import { motion } from "framer-motion";
import {
  ArrowRight,
  ArrowLeft,
  Type,
  Settings,
  Layout,
  Zap,
  Check,
  Clock,
  Image,
  MonitorPlay,
  Sparkles,
} from "lucide-react";
import Link from "next/link";

import api from "@/lib/api";

const steps = [
  { id: "topic", label: "Topic", icon: Type },
  { id: "settings", label: "Settings", icon: Settings },
  { id: "review", label: "Review", icon: Check },
];

const categories = [
  { id: "explainer", label: "Explainer", icon: Zap },
  { id: "tutorial", label: "Tutorial", icon: MonitorPlay },
  { id: "book_summary", label: "Book Summary", icon: Type },
  { id: "history", label: "History", icon: Clock },
  { id: "documentary", label: "Documentary", icon: Image },
  { id: "storytelling", label: "Storytelling", icon: Sparkles },
  { id: "product", label: "Product", icon: Layout },
  { id: "social_media", label: "Social Media", icon: Zap },
];

const imageStyles = [
  { id: "realistic", label: "Realistic", description: "Photorealistic, cinematic" },
  { id: "3d_animation", label: "3D Animation", description: "CGI, Pixar-style" },
  { id: "anime", label: "Anime", description: "Japanese animation style" },
  { id: "cinematic", label: "Cinematic", description: "Film look, dramatic" },
  { id: "minimalist", label: "Minimalist", description: "Clean, simple" },
  { id: "artistic", label: "Artistic", description: "Painterly, creative" },
];

export default function NewProjectPage() {
  const [currentStep, setCurrentStep] = useState(0);
  const [isSubmitting, setIsSubmitting] = useState(false);

  const [topic, setTopic] = useState("");
  const [description, setDescription] = useState("");
  const [category, setCategory] = useState("explainer");
  const [duration, setDuration] = useState(120); // seconds
  const [sceneCount, setSceneCount] = useState(5);
  const [imageStyle, setImageStyle] = useState("realistic");
  const [aspectRatio, setAspectRatio] = useState("16:9");
  const [resolution, setResolution] = useState("1080p");
  const [tone, setTone] = useState("professional");

  const canContinue = () => {
    if (currentStep === 0) return topic.trim().length >= 3;
    return true;
  };

  const handleCreate = async () => {
    setIsSubmitting(true);
    
    try {
      const res = await api.post("/api/projects", {
        title: topic || "Untitled",
        topic,
        description,
        category,
        duration,
        scene_count: sceneCount,
        image_style: imageStyle,
        aspect_ratio: aspectRatio,
        resolution,
        frame_rate: 30,
      });
      
      window.location.href = `/projects/${res.data.id}`;
    } catch (err) {
      console.error("Failed to create project:", err);
      setIsSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0a0a0f] via-[#12121a] to-[#1a1a25]">
      {/* Nav */}
      <nav className="border-b border-white/10 px-6 h-16 flex items-center justify-between">
        <Link href="/dashboard" className="flex items-center gap-2">
          <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#14b8a6] to-[#6366f1] flex items-center justify-center">
            <span className="text-white font-bold text-sm">V</span>
          </div>
          <span className="text-lg font-bold text-white">VideoForge</span>
        </Link>
      </nav>

      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="max-w-2xl mx-auto px-6 py-12"
      >
        {/* Stepper */}
        <div className="flex items-center justify-center gap-4 mb-10">
          {steps.map((step, i) => (
            <div key={step.id} className="flex items-center gap-3">
              <div
                className={`w-10 h-10 rounded-full flex items-center justify-center transition-colors ${
                  i <= currentStep
                    ? "bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white"
                    : "bg-white/5 text-gray-500 border border-white/10"
                }`}
              >
                <step.icon className="w-5 h-5" />
              </div>
              <span className={`text-sm font-medium ${i <= currentStep ? "text-white" : "text-gray-500"}`}>
                {step.label}
              </span>
              {i < steps.length - 1 && <div className="w-12 h-px bg-white/10 ml-3" />}
            </div>
          ))}
        </div>

        {/* Step 1: Topic */}
        {currentStep === 0 && (
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/5 border border-white/10 rounded-2xl p-8"
          >
            <h2 className="text-2xl font-bold text-white mb-2">What's your video about?</h2>
            <p className="text-gray-400 mb-6">Enter the topic and we'll do the research.</p>

            <div className="space-y-5">
              <div>
                <label className="block text-sm text-gray-400 mb-2">Topic *</label>
                <input
                  type="text"
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="e.g., The History of the Internet, How Blockchain Works, The Rise of AI"
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-gray-600 focus:outline-none focus:border-[#14b8a6] transition-colors"
                />
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-2">Description (optional)</label>
                <textarea
                  value={description}
                  onChange={(e) => setDescription(e.target.value)}
                  placeholder="Briefly describe what you want the video to cover..."
                  rows={3}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white placeholder-gray-600 focus:outline-none focus:border-[#14b8a6] transition-colors resize-none"
                />
              </div>

              <div>
                <label className="block text-sm text-gray-400 mb-3">Category</label>
                <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                  {categories.map((cat) => (
                    <button
                      key={cat.id}
                      onClick={() => setCategory(cat.id)}
                      className={`p-3 rounded-xl border text-left transition-all ${
                        category === cat.id
                          ? "border-[#14b8a6] bg-[#14b8a6]/10"
                          : "border-white/10 bg-white/5 hover:border-white/20"
                      }`}
                    >
                      <cat.icon className={`w-5 h-5 mb-1 ${category === cat.id ? "text-[#14b8a6]" : "text-gray-500"}`} />
                      <div className="text-sm font-medium text-white">{cat.label}</div>
                    </button>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-2">Duration</label>
                  <select
                    value={duration}
                    onChange={(e) => setDuration(Number(e.target.value))}
                    className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#14b8a6]"
                  >
                    <option value={30}>30 seconds</option>
                    <option value={60}>1 minute</option>
                    <option value={120}>2 minutes</option>
                    <option value={180}>3 minutes</option>
                    <option value={300}>5 minutes</option>
                    <option value={600}>10 minutes</option>
                    <option value={900}>15 minutes</option>
                    <option value={1200}>20 minutes</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-2">Scenes</label>
                  <select
                    value={sceneCount}
                    onChange={(e) => setSceneCount(Number(e.target.value))}
                    className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#14b8a6]"
                  >
                    <option value={3}>3 scenes</option>
                    <option value={5}>5 scenes</option>
                    <option value={7}>7 scenes</option>
                    <option value={10}>10 scenes</option>
                    <option value={15}>15 scenes</option>
                    <option value={20}>20 scenes</option>
                  </select>
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {/* Step 2: Settings */}
        {currentStep === 1 && (
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/5 border border-white/10 rounded-2xl p-8"
          >
            <h2 className="text-2xl font-bold text-white mb-2">Visual & Style</h2>
            <p className="text-gray-400 mb-6">Customize the look of your video.</p>

            <div className="space-y-6">
              {/* Image Style */}
              <div>
                <label className="block text-sm text-gray-400 mb-3">Image Style</label>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
                  {imageStyles.map((style) => (
                    <button
                      key={style.id}
                      onClick={() => setImageStyle(style.id)}
                      className={`p-4 rounded-xl border text-left transition-all ${
                        imageStyle === style.id
                          ? "border-[#14b8a6] bg-[#14b8a6]/10"
                          : "border-white/10 bg-white/5 hover:border-white/20"
                      }`}
                    >
                      <div className="text-sm font-medium text-white mb-1">{style.label}</div>
                      <div className="text-xs text-gray-500">{style.description}</div>
                    </button>
                  ))}
                </div>
              </div>

              {/* Aspect Ratio + Resolution */}
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm text-gray-400 mb-2">Aspect Ratio</label>
                  <div className="flex gap-2">
                    {["16:9", "9:16", "1:1", "4:3"].map((ar) => (
                      <button
                        key={ar}
                        onClick={() => setAspectRatio(ar)}
                        className={`py-2 px-4 rounded-lg border text-sm font-medium transition-all ${
                          aspectRatio === ar
                            ? "border-[#14b8a6] bg-[#14b8a6]/10 text-white"
                            : "border-white/10 bg-white/5 text-gray-400 hover:border-white/20"
                        }`}
                      >
                        {ar}
                      </button>
                    ))}
                  </div>
                </div>
                <div>
                  <label className="block text-sm text-gray-400 mb-2">Resolution</label>
                  <div className="flex gap-2">
                    {["720p", "1080p", "4K"].map((res) => (
                      <button
                        key={res}
                        onClick={() => setResolution(res)}
                        className={`py-2 px-4 rounded-lg border text-sm font-medium transition-all ${
                          resolution === res
                            ? "border-[#14b8a6] bg-[#14b8a6]/10 text-white"
                            : "border-white/10 bg-white/5 text-gray-400 hover:border-white/20"
                        }`}
                      >
                        {res}
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              {/* Tone */}
              <div>
                <label className="block text-sm text-gray-400 mb-2">Tone</label>
                <select
                  value={tone}
                  onChange={(e) => setTone(e.target.value)}
                  className="w-full bg-white/5 border border-white/10 rounded-lg px-4 py-3 text-white focus:outline-none focus:border-[#14b8a6]"
                >
                  <option value="professional">Professional</option>
                  <option value="casual">Casual</option>
                  <option value="dramatic">Dramatic</option>
                  <option value="humorous">Humorous</option>
                  <option value="inspirational">Inspirational</option>
                  <option value="educational">Educational</option>
                </select>
              </div>
            </div>
          </motion.div>
        )}

        {/* Step 3: Review */}
        {currentStep === 2 && (
          <motion.div
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            className="bg-white/5 border border-white/10 rounded-2xl p-8"
          >
            <h2 className="text-2xl font-bold text-white mb-2">Review & Create</h2>
            <p className="text-gray-400 mb-6">Everything looks good? Let's go!</p>

            <div className="space-y-4 bg-white/[0.03] rounded-xl p-6">
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Topic</span>
                <span className="text-white font-medium text-right">{topic || "Untitled"}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Category</span>
                <span className="text-white font-medium capitalize">{category.replace("_", " ")}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Duration</span>
                <span className="text-white font-medium">{duration < 60 ? `${duration}s` : `${Math.floor(duration / 60)}m ${duration % 60}s`}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Scenes</span>
                <span className="text-white font-medium">{sceneCount}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Image Style</span>
                <span className="text-white font-medium capitalize">{imageStyle.replace("_", " ")}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Aspect Ratio</span>
                <span className="text-white font-medium">{aspectRatio}</span>
              </div>
              <div className="flex justify-between py-2 border-b border-white/5">
                <span className="text-gray-400">Resolution</span>
                <span className="text-white font-medium">{resolution}</span>
              </div>
              <div className="flex justify-between py-2">
                <span className="text-gray-400">Tone</span>
                <span className="text-white font-medium capitalize">{tone}</span>
              </div>
            </div>
          </motion.div>
        )}

        {/* Navigation */}
        <div className="flex justify-between mt-8">
          <button
            onClick={() => setCurrentStep(Math.max(0, currentStep - 1))}
            disabled={currentStep === 0}
            className="flex items-center gap-2 px-6 py-3 rounded-lg border border-white/10 text-white hover:bg-white/5 transition-colors disabled:opacity-30"
          >
            <ArrowLeft className="w-4 h-4" />
            Back
          </button>

          {currentStep < steps.length - 1 ? (
            <button
              onClick={() => setCurrentStep(Math.min(steps.length - 1, currentStep + 1))}
              disabled={!canContinue()}
              className="flex items-center gap-2 px-6 py-3 rounded-lg bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white font-semibold hover:opacity-90 transition-opacity disabled:opacity-30"
            >
              Next
              <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button
              onClick={handleCreate}
              disabled={isSubmitting}
              className="flex items-center gap-2 px-8 py-3 rounded-lg bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white font-bold hover:opacity-90 transition-opacity disabled:opacity-50"
            >
              {isSubmitting ? (
                <>
                  <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
                  Creating...
                </>
              ) : (
                <>
                  <Sparkles className="w-5 h-5" />
                  Create Project
                </>
              )}
            </button>
          )}
        </div>
      </motion.div>
    </div>
  );
}
