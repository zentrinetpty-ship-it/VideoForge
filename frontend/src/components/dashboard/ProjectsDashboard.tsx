"use client";

import { motion } from "framer-motion";
import Link from "next/link";
import { useState, useEffect } from "react";
import { Plus, Folder, Clock, Calendar, MoreVertical } from "lucide-react";
import { User, Project } from "@/types";
import { formatDuration, formatDate } from "@/lib/utils";
import api from "@/lib/api";

interface ProjectsDashboardProps {
  user: User;
}

export function ProjectsDashboard({ user }: ProjectsDashboardProps) {
  const [projects, setProjects] = useState<Project[]>([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    api.get("/api/projects?page=1&per_page=50")
      .then((res) => setProjects(res.data.items || []))
      .catch(() => setProjects(mockProjects))
      .finally(() => setIsLoading(false));
  }, []);
  const getStatusColor = (status: Project["status"]) => {
    const colors: Record<string, string> = {
      draft: "bg-gray-500",
      researching: "bg-blue-500",
      generating_script: "bg-purple-500",
      generating_assets: "bg-yellow-500",
      editing: "bg-orange-500",
      rendering: "bg-pink-500",
      completed: "bg-green-500",
      failed: "bg-red-500",
    };
    return colors[status] || "bg-gray-500";
  };

  const getStatusLabel = (status: Project["status"]) => {
    const labels: Record<string, string> = {
      draft: "Draft",
      researching: "Researching",
      generating_script: "Writing Script",
      generating_assets: "Generating Assets",
      editing: "Editing",
      rendering: "Rendering",
      completed: "Completed",
      failed: "Failed",
    };
    return labels[status] || status;
  };

  return (
    <div className="min-h-screen bg-[#0a0a0f]">
      {/* Header */}
      <header className="border-b border-white/10 bg-[#12121a]/50 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-4">
            <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#14b8a6] to-[#6366f1] flex items-center justify-center">
              <span className="text-white font-bold text-xl">V</span>
            </div>
            <span className="text-xl font-bold text-white">VideoForge</span>
          </div>

          <div className="flex items-center gap-4">
            <Link
              href="/projects/new"
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white rounded-lg font-medium hover:opacity-90 transition-opacity"
            >
              <Plus className="w-4 h-4" />
              New Project
            </Link>

            <div className="flex items-center gap-3 pl-4 border-l border-white/10">
              <span className="text-gray-300">{user.name}</span>
              {user.avatar ? (
                <img
                  src={user.avatar}
                  alt={user.name}
                  className="w-9 h-9 rounded-full border-2 border-white/10"
                />
              ) : (
                <div className="w-9 h-9 rounded-full bg-gradient-to-br from-[#14b8a6] to-[#6366f1] flex items-center justify-center text-white font-semibold">
                  {user.name.charAt(0).toUpperCase()}
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-6 py-8">
        {/* Welcome */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h1 className="text-3xl font-bold text-white mb-2">
            Welcome back, {user.name.split(" ")[0]}! 👋
          </h1>
          <p className="text-gray-400">
            Here&apos;s an overview of your video projects
          </p>
        </motion.div>

        {/* Stats */}
        <motion.div
          className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8"
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
        >
          {[
            { label: "Total Projects", value: "12", icon: Folder, color: "from-blue-500 to-cyan-500" },
            { label: "In Progress", value: "4", icon: Clock, color: "from-yellow-500 to-orange-500" },
            { label: "Completed", value: "7", icon: Calendar, color: "from-green-500 to-emerald-500" },
            { label: "This Month", value: "3", icon: Calendar, color: "from-purple-500 to-pink-500" },
          ].map((stat, index) => (
            <div
              key={index}
              className="p-6 rounded-2xl bg-white/5 border border-white/10"
            >
              <div className={`w-10 h-10 rounded-lg bg-gradient-to-r ${stat.color} flex items-center justify-center mb-4`}>
                <stat.icon className="w-5 h-5 text-white" />
              </div>
              <div className="text-3xl font-bold text-white mb-1">{stat.value}</div>
              <div className="text-sm text-gray-400">{stat.label}</div>
            </div>
          ))}
        </motion.div>

        {/* Projects Grid */}
        <div className="mb-6 flex items-center justify-between">
          <h2 className="text-xl font-semibold text-white">Your Projects</h2>
          <div className="flex items-center gap-2">
            <select className="px-3 py-2 rounded-lg bg-white/5 border border-white/10 text-white text-sm focus:outline-none focus:border-[#14b8a6]">
              <option value="all">All Projects</option>
              <option value="active">Active</option>
              <option value="completed">Completed</option>
            </select>
          </div>
        </div>

        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <div
                key={i}
                className="h-64 rounded-2xl bg-white/5 border border-white/10 animate-pulse"
              />
            ))}
          </div>
        ) : projects.length === 0 ? (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="text-center py-20"
          >
            <div className="text-6xl mb-4">🎬</div>
            <h3 className="text-xl font-semibold text-white mb-2">No projects yet</h3>
            <p className="text-gray-400 mb-6">Create your first video project to get started</p>
            <Link
              href="/projects/new"
              className="inline-flex items-center gap-2 px-6 py-3 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] text-white rounded-xl font-medium hover:opacity-90 transition-opacity"
            >
              <Plus className="w-5 h-5" />
              Create Project
            </Link>
          </motion.div>
        ) : (
          <motion.div
            className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
          >
            {projects.map((project, index) => (
              <motion.div
                key={project.id}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                <Link href={`/projects/${project.id}`}>
                  <div className="group h-full p-5 rounded-2xl bg-white/5 border border-white/10 hover:border-[#14b8a6]/50 transition-all cursor-pointer">
                    {/* Thumbnail */}
                    <div className="aspect-video rounded-xl bg-gradient-to-br from-[#1a1a25] to-[#12121a] mb-4 overflow-hidden relative">
                      {project.thumbnailUrl ? (
                        <img
                          src={project.thumbnailUrl}
                          alt={project.title}
                          className="w-full h-full object-cover"
                        />
                      ) : (
                        <div className="absolute inset-0 flex items-center justify-center">
                          <span className="text-4xl">📹</span>
                        </div>
                      )}
                      <div className="absolute bottom-2 right-2 px-2 py-1 bg-black/80 rounded text-xs text-white">
                        {formatDuration(project.duration)}
                      </div>
                    </div>

                    {/* Info */}
                    <div className="flex items-start justify-between">
                      <div className="flex-1 min-w-0">
                        <h3 className="text-white font-medium truncate group-hover:text-[#14b8a6] transition-colors">
                          {project.title}
                        </h3>
                        <p className="text-sm text-gray-500 truncate">
                          {project.category} • {project.resolution}
                        </p>
                      </div>
                      <button className="p-1.5 hover:bg-white/10 rounded-lg transition-colors">
                        <MoreVertical className="w-4 h-4 text-gray-500" />
                      </button>
                    </div>

                    {/* Status and Date */}
                    <div className="flex items-center justify-between mt-4 pt-4 border-t border-white/5">
                      <div className="flex items-center gap-2">
                        <div className={`w-2 h-2 rounded-full ${getStatusColor(project.status)}`} />
                        <span className="text-xs text-gray-400">{getStatusLabel(project.status)}</span>
                      </div>
                      <span className="text-xs text-gray-500">{formatDate(project.updatedAt)}</span>
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </motion.div>
        )}
      </main>
    </div>
  );
}

const mockProjects: Project[] = [
  {
    id: "1",
    userId: "user1",
    title: "The History of AI",
    description: "An explainer video about the evolution of artificial intelligence",
    topic: "Artificial Intelligence History",
    status: "editing",
    category: "history",
    aspectRatio: "16:9",
    resolution: "1080p",
    duration: 485,
    sceneCount: 12,
    imageStyle: "realistic",
    createdAt: "2026-01-15T10:00:00Z",
    updatedAt: "2026-01-20T14:30:00Z",
  },
  {
    id: "2",
    userId: "user1",
    title: "Healthy Cooking Tips",
    description: "5 tips for healthy meal preparation",
    topic: "Healthy Cooking",
    status: "completed",
    category: "tutorial",
    aspectRatio: "9:16",
    resolution: "1080p",
    duration: 180,
    sceneCount: 8,
    imageStyle: "cinematic",
    thumbnailUrl: "https://images.unsplash.com/photo-1556910103-1c02745a30bf?w=400",
    createdAt: "2026-01-10T09:00:00Z",
    updatedAt: "2026-01-18T16:45:00Z",
  },
  {
    id: "3",
    userId: "user1",
    title: "Solar System Explained",
    description: "Animated explanation of our solar system",
    topic: "Solar System",
    status: "generating_assets",
    category: "explainer",
    aspectRatio: "16:9",
    resolution: "4K",
    duration: 720,
    sceneCount: 15,
    imageStyle: "3d_animation",
    createdAt: "2026-01-20T13:00:00Z",
    updatedAt: "2026-01-21T08:15:00Z",
  },
  {
    id: "4",
    userId: "user1",
    title: "Book Summary: Atomic Habits",
    description: "Summary of James Clear's Atomic Habits",
    topic: "Atomic Habits by James Clear",
    status: "researching",
    category: "book_summary",
    aspectRatio: "16:9",
    resolution: "1080p",
    duration: 360,
    sceneCount: 10,
    imageStyle: "minimalist",
    createdAt: "2026-01-21T06:00:00Z",
    updatedAt: "2026-01-21T08:00:00Z",
  },
];
