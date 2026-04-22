import { useParams } from "next/navigation";
import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import {
  BookOpen, Image as ImageIcon, Mic, Wand2, Sparkles, Play, Pause,
  ChevronDown, ChevronUp, Clock, FileText, CheckCircle, AlertCircle, Loader2,
  Film, Music, Download, Volume2, RefreshCw
} from "lucide-react";
import Link from "next/link";
import api from "@/lib/api";

// API types match backend response
interface SceneDetail {
  id: string;
  scene_number: number;
  title: string;
  description: string;
  narration: string;
  visual_description: string;
  duration: number;
  start_time: number;
  end_time: number;
  shot_type: string;
  transition_in: string;
  transition_out: string;
  image_url?: string;
  status: string;
}

interface ScriptDetail {
  id: string;
  content: string;
  tone: string;
  language: string;
  word_count: number;
  estimated_duration: number;
  scenes: SceneDetail[];
  version: number;
  created_at: string;
}

interface ProjectDetail {
  id: string;
  title: string;
  description?: string;
  topic?: string;
  status: string;
  image_style: string;
  duration: number;
  scene_count: number;
  aspect_ratio: string;
  resolution: string;
  created_at: string;
  updated_at: string;
  settings?: Record<string, any>;
  script?: ScriptDetail;
}

export default function ProjectDetailPage() {
  const params = useParams();
  const projectId = params.id as string;

  const [project, setProject] = useState<ProjectDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [tasks, setTasks] = useState<Record<string, { status: string; message: string }>>({});
  const [scriptCollapsed, setScriptCollapsed] = useState(false);
  const [generatingAll, setGeneratingAll] = useState(false);

  const fetchProject = useCallback(async () => {
    try {
      const res: any = await api.get(`/api/projects/${projectId}`);
      setProject(res);
    } catch (err) {
      console.error("Failed to fetch project", err);
    } finally {
      setLoading(false);
    }
  }, [projectId]);

  useEffect(() => {
    fetchProject();
  }, [fetchProject]);

  // Auto-refresh on interval while tasks are running
  useEffect(() => {
    const isRunning = Object.values(tasks).some(
      (t) => t.status === "running" || t.status === "queued"
    );
    if (!isRunning) return;
    const interval = setInterval(fetchProject, 3000);
    return () => clearInterval(interval);
  }, [tasks, fetchProject]);

  const updateTask = (name: string, status: string, message: string) => {
    setTasks((prev) => ({ ...prev, [name]: { status, message } }));
  };

  const startResearch = async () => {
    if (!project?.topic) return;
    updateTask("research", "queued", "Researching topic...");
    try {
      await api.post(`/api/projects/${projectId}/research`);
      updateTask("research", "running", "Researching...");
    } catch (err) {
      updateTask("research", "failed", "Research failed");
    }
  };

  const generateScript = async () => {
    if (!project?.topic) return;
    updateTask("script", "queued", "Writing script...");
    try {
      await api.post("/api/scripts/generate", {
        topic: project.topic,
        tone: project.settings?.tone || "professional",
        language: "en",
        target_duration: project.duration,
        scene_count: project.scene_count || 5,
      }, { params: { project_id: projectId } });
      updateTask("script", "running", "Writing...");
    } catch (err) {
      updateTask("script", "failed", "Script generation failed");
    }
  };

  const generateImages = async () => {
    updateTask("images", "queued", "Generating scene images...");
    try {
      await api.post(`/api/projects/${projectId}/generate-images`);
      updateTask("images", "running", "Generating...");
    } catch (err) {
      updateTask("images", "failed", "Image generation failed");
    }
  };

  const generateVoice = async () => {
    updateTask("voice", "queued", "Synthesizing voiceover...");
    try {
      await api.post(`/api/projects/${projectId}/generate-voice`);
      updateTask("voice", "running", "Generating...");
    } catch (err) {
      updateTask("voice", "failed", "Voice generation failed");
    }
  };

  const autoGenerateAll = async () => {
    if (!project?.topic) return;
    setGeneratingAll(true);

    // 1. Research
    updateTask("research", "running", "Researching...");
    await startResearch();
    await new Promise((r) => setTimeout(r, 2000));

    // 2. Script
    updateTask("script", "running", "Writing...");
    await generateScript();
    await new Promise((r) => setTimeout(r, 500));

    // 3. Images
    updateTask("images", "running", "Generating...");
    await generateImages();
    await new Promise((r) => setTimeout(r, 500));

    // 4. Voice
    updateTask("voice", "running", "Synthesizing...");
    await generateVoice();

    setGeneratingAll(false);
    fetchProject();
  };

  const delay = (ms: number) => new Promise((r) => setTimeout(r, ms));

  if (loading) return <FullPageLoader />;
  if (!project) return <div className="text-white text-center p-20">Project not found</div>;

  const isBusy = Object.values(tasks).some(
    (t) => t.status === "running" || t.status === "queued"
  );

  return (
    <div className="min-h-screen bg-[#0a0a0f] text-white">
      {/* Header */}
      <header className="border-b border-white/10 bg-[#12121a]/80 backdrop-blur-md sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Link href="/dashboard" className="text-gray-400 hover:text-white">
              ← Dashboard
            </Link>
            <div className="w-px h-6 bg-white/10" />
            <div>
              <h1 className="text-lg font-bold">{project.title}</h1>
              <p className="text-xs text-gray-500">{project.topic || "No topic"}</p>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <StatusBadge status={project.status} />
            <button
              onClick={autoGenerateAll}
              disabled={isBusy || generatingAll}
              className="flex items-center gap-2 px-4 py-2 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] rounded-lg text-sm font-semibold hover:opacity-90 disabled:opacity-50 transition-all"
            >
              {generatingAll ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Sparkles className="w-4 h-4" />
              )}
              Auto-Generate All
            </button>
          </div>
        </div>
      </header>

      {/* Task Progress */}
      <AnimatePresence>
        {Object.keys(tasks).length > 0 && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            className="bg-[#12121a]/80 border-b border-white/10 overflow-hidden"
          >
            <div className="max-w-7xl mx-auto px-6 py-3 flex items-center gap-6">
              {Object.entries(tasks).map(([name, task]) => (
                <TaskChip
                  key={name}
                  name={taskLabel(name)}
                  status={task.status}
                  message={task.message}
                />
              ))}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      <div className="max-w-7xl mx-auto px-6 py-8 grid grid-cols-12 gap-6">
        {/* Left: Script + Scenes */}
        <div className="col-span-8 space-y-6">
          {/* Script Section */}
          <section className="bg-[#12121a] rounded-2xl border border-white/10 overflow-hidden">
            <div
              className="px-6 py-4 flex items-center justify-between cursor-pointer hover:bg-white/5"
              onClick={() => setScriptCollapsed(!scriptCollapsed)}
            >
              <div className="flex items-center gap-3">
                <FileText className="w-5 h-5 text-[#14b8a6]" />
                <h2 className="font-semibold">Script</h2>
                {project.script && (
                  <span className="text-xs text-gray-500">
                    {project.script.word_count} words · {project.script.scenes?.length || 0} scenes
                  </span>
                )}
              </div>
              <div className="flex items-center gap-2">
                {!project.script && (
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      generateScript();
                    }}
                    disabled={isBusy}
                    className="px-3 py-1.5 bg-[#14b8a6]/20 text-[#14b8a6] rounded-lg text-xs font-medium hover:bg-[#14b8a6]/30 disabled:opacity-50 transition-all"
                  >
                    <Wand2 className="w-3 h-3 inline mr-1" />
                    Generate
                  </button>
                )}
                {scriptCollapsed ? (
                  <ChevronDown className="w-4 h-4 text-gray-500" />
                ) : (
                  <ChevronUp className="w-4 h-4 text-gray-500" />
                )}
              </div>
            </div>

            {!scriptCollapsed && (
              <div className="px-6 pb-6">
                {project.script ? (
                  <div className="space-y-4">
                    <p className="text-gray-300 text-sm leading-relaxed whitespace-pre-wrap">
                      {project.script.content}
                    </p>
                    <div className="flex items-center gap-2">
                      <button
                        onClick={generateImages}
                        disabled={isBusy}
                        className="px-3 py-1.5 bg-[#6366f1]/20 text-[#6366f1] rounded-lg text-xs font-medium hover:bg-[#6366f1]/30 disabled:opacity-50"
                      >
                        <ImageIcon className="w-3 h-3 inline mr-1" />
                        Generate Scene Images
                      </button>
                      <button
                        onClick={generateVoice}
                        disabled={isBusy}
                        className="px-3 py-1.5 bg-[#f59e0b]/20 text-[#f59e0b] rounded-lg text-xs font-medium hover:bg-[#f59e0b]/30 disabled:opacity-50"
                      >
                        <Mic className="w-3 h-3 inline mr-1" />
                        Generate Voiceover
                      </button>
                    </div>
                  </div>
                ) : (
                  <EmptyState
                    icon={BookOpen}
                    title="No script yet"
                    action="Click 'Generate' to write a script"
                  />
                )}
              </div>
            )}
          </section>

          {/* Scenes Grid */}
          <section>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold flex items-center gap-2">
                <Film className="w-5 h-5 text-[#6366f1]" />
                Scenes
                {project.script?.scenes?.length ? (
                  <span className="text-sm text-gray-500">
                    ({project.script.scenes.length})
                  </span>
                ) : null}
              </h2>
            </div>

            <div className="grid grid-cols-2 gap-4">
              {project.script?.scenes?.length ? (
                project.script.scenes.map((scene) => (
                  <SceneCard key={scene.id} scene={scene} />
                ))
              ) : (
                <div className="col-span-2 text-center py-12 bg-[#12121a] rounded-2xl border border-white/10">
                  <Film className="w-10 h-10 text-gray-600 mx-auto mb-3" />
                  <p className="text-gray-500 text-sm">No scenes yet</p>
                  <p className="text-gray-600 text-xs mt-1">Generate a script first</p>
                </div>
              )}
            </div>
          </section>
        </div>

        {/* Right: Settings + Actions */}
        <div className="col-span-4 space-y-6">
          {/* Settings */}
          <section className="bg-[#12121a] rounded-2xl border border-white/10 p-5">
            <h3 className="font-semibold mb-4">Settings</h3>
            <div className="space-y-3 text-sm">
              <Row label="Duration" value={`${project.duration}s`} />
              <Row label="Style" value={project.image_style} />
              <Row label="Resolution" value={project.resolution} />
              <Row label="Aspect Ratio" value={project.aspect_ratio} />
              <Row label="Scenes" value={String(project.scene_count)} />
            </div>
          </section>

          {/* Research Summary */}
          {project.settings?.research && (
            <section className="bg-[#12121a] rounded-2xl border border-white/10 p-5">
              <h3 className="font-semibold mb-3 flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-blue-400" />
                Research Summary
              </h3>
              <p className="text-gray-400 text-xs leading-relaxed max-h-40 overflow-y-auto pr-2">
                {project.settings.research.summary}
              </p>
              {project.settings.research.key_points?.length > 0 && (
                <ul className="mt-3 space-y-1">
                  {project.settings.research.key_points.slice(0, 4).map((kp: string, i: number) => (
                    <li key={i} className="text-gray-500 text-xs flex items-center gap-1.5">
                      <span className="w-1 h-1 rounded-full bg-blue-400" />
                      {kp}
                    </li>
                  ))}
                </ul>
              )}
            </section>
          )}

          {/* Quick Actions */}
          <section className="bg-[#12121a] rounded-2xl border border-white/10 p-5">
            <h3 className="font-semibold mb-4">Quick Actions</h3>
            <div className="space-y-2">
              <ActionButton
                icon={BookOpen}
                label="Research Topic"
                desc="Gather info on the topic"
                onClick={startResearch}
                disabled={isBusy}
                color="blue"
              />
              <ActionButton
                icon={FileText}
                label="Write Script"
                desc="AI writes the full script"
                onClick={generateScript}
                disabled={isBusy}
                color="teal"
              />
              <ActionButton
                icon={ImageIcon}
                label="Generate Scenes"
                desc="Create images for all scenes"
                onClick={generateImages}
                disabled={isBusy}
                color="indigo"
              />
              <ActionButton
                icon={Mic}
                label="Generate Voiceover"
                desc="Synthesize narration audio"
                onClick={generateVoice}
                disabled={isBusy}
                color="amber"
              />
            </div>
          </section>

          {/* Export */}
          <section className="bg-[#12121a] rounded-2xl border border-white/10 p-5">
            <h3 className="font-semibold mb-3">Export</h3>
            <button
              onClick={async () => {
                try {
                  await api.post(`/api/exports/projects/${projectId}`, {
                    settings: {
                      format: "mp4",
                      resolution: project.resolution,
                      quality: "high",
                    },
                  });
                  alert("Export queued!");
                } catch (e) {
                  alert("Export failed");
                }
              }}
              className="w-full flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-[#14b8a6] to-[#6366f1] rounded-xl font-semibold text-white hover:opacity-90 transition-all disabled:opacity-50"
              disabled={!project.script || isBusy}
            >
              <Download className="w-4 h-4" />
              Export Video
            </button>
          </section>
        </div>
      </div>
    </div>
  );
}

/* ---- Sub-components ---- */

function StatusBadge({ status }: { status: string }) {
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
  const labels: Record<string, string> = {
    draft: "Draft",
    researching: "Researching",
    generating_script: "Writing",
    generating_assets: "Assets",
    editing: "Editing",
    rendering: "Rendering",
    completed: "Done",
    failed: "Failed",
  };
  return (
    <span
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium text-white ${
        colors[status] || "bg-gray-500"
      }`}
    >
      <span className="w-1.5 h-1.5 rounded-full bg-white/80" />
      {labels[status] || status}
    </span>
  );
}

function TaskChip({
  name,
  status,
  message,
}: {
  name: string;
  status: string;
  message: string;
}) {
  const iconMap: Record<string, React.ElementType> = {
    queued: Loader2,
    running: Loader2,
    completed: CheckCircle,
    failed: AlertCircle,
  };
  const Icon = iconMap[status] || Loader2;
  const color =
    status === "completed"
      ? "text-green-400"
      : status === "failed"
      ? "text-red-400"
      : status === "queued"
      ? "text-gray-400"
      : "text-yellow-400";

  return (
    <div className={`flex items-center gap-2 text-xs ${color}`}>
      <Icon
        className={`w-3.5 h-3.5 ${
          status === "running" || status === "queued" ? "animate-spin" : ""
        }`}
      />
      <span className="font-medium">{name}:</span>
      <span className="opacity-80">{message}</span>
    </div>
  );
}

function taskLabel(name: string) {
  const map: Record<string, string> = {
    research: "Research",
    script: "Script",
    images: "Images",
    voice: "Voice",
  };
  return map[name] || name;
}

function SceneCard({ scene }: { scene: SceneDetail }) {
  const [audioPlaying, setAudioPlaying] = useState(false);

  const toggleAudio = () => {
    setAudioPlaying((p) => !p);
  };

  const statusColor =
    scene.status === "completed"
      ? "green"
      : scene.status === "failed"
      ? "red"
      : scene.status === "generating"
      ? "yellow"
      : "gray";

  return (
    <motion.div
      layout
      className="bg-[#12121a] rounded-xl border border-white/10 overflow-hidden hover:border-[#14b8a6]/30 transition-colors"
    >
      {/* Image */}
      <div className="aspect-video bg-black/30 relative overflow-hidden">
        {scene.image_url ? (
          <img
            src={scene.image_url}
            alt={scene.title}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="flex items-center justify-center h-full text-gray-600">
            <ImageIcon className="w-8 h-8 opacity-30" />
            <span className="ml-2 text-xs opacity-50">No image yet</span>
          </div>
        )}
        <div className="absolute top-2 left-2 bg-black/60 backdrop-blur-sm rounded-lg px-2 py-0.5 text-xs font-medium">
          Scene {scene.scene_number}
        </div>
        <div className="absolute top-2 right-2 bg-black/60 backdrop-blur-sm rounded-lg px-2 py-0.5 text-xs font-medium capitalize">
          <span className={`text-${statusColor}-400`}>{scene.status}</span>
        </div>
        <div className="absolute bottom-2 right-2 bg-black/60 backdrop-blur-sm rounded-lg px-2 py-0.5 text-xs font-mono flex items-center gap-1">
          <Clock className="w-3 h-3" />
          {Math.round(scene.duration)}s
        </div>
      </div>
      {/* Info */}
      <div className="p-4 space-y-2">
        <h4 className="font-medium text-sm line-clamp-1">{scene.title}</h4>
        <p className="text-gray-500 text-xs line-clamp-2 leading-relaxed">
          {scene.description}
        </p>
        <p className="text-[#14b8a6]/70 text-xs line-clamp-1 italic">
          {scene.narration.slice(0, 80)}...
        </p>
        <div className="flex items-center justify-between pt-1">
          <div className="flex items-center gap-2">
            <span className="text-[10px] px-2 py-0.5 rounded bg-white/5 text-gray-400">
              {scene.shot_type}
            </span>
            <span className="text-[10px] px-2 py-0.5 rounded bg-white/5 text-gray-400">
              {scene.transition_in} → {scene.transition_out}
            </span>
          </div>
          <button
            onClick={toggleAudio}
            className="p-1.5 rounded-lg bg-white/5 hover:bg-white/10 transition-colors"
          >
            {audioPlaying ? (
              <Pause className="w-3.5 h-3.5 text-gray-400" />
            ) : (
              <Volume2 className="w-3.5 h-3.5 text-gray-400" />
            )}
          </button>
        </div>
      </div>
    </motion.div>
  );
}

function ActionButton({
  icon: Icon,
  label,
  desc,
  onClick,
  disabled,
  color,
}: {
  icon: React.ElementType;
  label: string;
  desc: string;
  onClick: () => void;
  disabled: boolean;
  color: string;
}) {
  const colors: Record<string, string> = {
    blue: "hover:bg-blue-500/20 hover:border-blue-500/30",
    teal: "hover:bg-[#14b8a6]/20 hover:border-[#14b8a6]/30",
    indigo: "hover:bg-[#6366f1]/20 hover:border-[#6366f1]/30",
    amber: "hover:bg-[#f59e0b]/20 hover:border-[#f59e0b]/30",
  };

  return (
    <button
      onClick={onClick}
      disabled={disabled}
      className={`w-full flex items-center gap-3 p-3 rounded-xl border border-white/10 bg-white/5 ${
        colors[color] || colors.teal
      } transition-all disabled:opacity-50 text-left group`}
    >
      <div className="w-9 h-9 rounded-lg bg-white/10 flex items-center justify-center group-hover:scale-110 transition-transform">
        <Icon className="w-4 h-4" />
      </div>
      <div className="flex-1 min-w-0">
        <div className="text-sm font-medium">{label}</div>
        <div className="text-xs text-gray-500">{desc}</div>
      </div>
    </button>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-gray-500">{label}</span>
      <span className="text-gray-300 font-medium">{value}</span>
    </div>
  );
}

function EmptyState({
  icon: Icon,
  title,
  action,
}: {
  icon: React.ElementType;
  title: string;
  action: string;
}) {
  return (
    <div className="text-center py-8">
      <Icon className="w-10 h-10 text-gray-600 mx-auto mb-3" />
      <p className="text-gray-500 text-sm">{title}</p>
      <p className="text-gray-600 text-xs mt-1">{action}</p>
    </div>
  );
}

function FullPageLoader() {
  return (
    <div className="min-h-screen bg-[#0a0a0f] flex items-center justify-center">
      <div className="flex flex-col items-center gap-3">
        <Loader2 className="w-8 h-8 text-[#14b8a6] animate-spin" />
        <p className="text-gray-400 text-sm">Loading project...</p>
      </div>
    </div>
  );
}
