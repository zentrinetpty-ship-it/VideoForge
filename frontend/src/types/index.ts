export interface User {
  id: string;
  email: string;
  name: string;
  avatar?: string;
  subscription?: string;
  createdAt: string;
}

export interface Session {
  user: User;
  accessToken: string;
  refreshToken: string;
  expiresAt: number;
}

export interface Project {
  id: string;
  userId: string;
  title: string;
  description?: string;
  topic?: string;
  status: ProjectStatus;
  category?: VideoCategory;
  aspectRatio: string;
  resolution: string;
  duration: number;
  sceneCount: number;
  imageStyle: string;
  thumbnailUrl?: string;
  createdAt: string;
  updatedAt: string;
}

export type ProjectStatus = 
  | "draft"
  | "researching"
  | "generating_script"
  | "generating_assets"
  | "editing"
  | "rendering"
  | "completed"
  | "failed";

export type VideoCategory =
  | "explainer"
  | "tutorial"
  | "cartoon"
  | "animation"
  | "history"
  | "documentary"
  | "book_summary"
  | "product"
  | "social_media"
  | "corporate"
  | "storytelling"
  | "news";

export type ImageStyle =
  | "realistic"
  | "3d_animation"
  | "2d_cartoon"
  | "anime"
  | "hand_drawn"
  | "sketch"
  | "minimalist"
  | "flat"
  | "cinematic"
  | "vintage"
  | "watercolor"
  | "artistic";

export interface Script {
  id: string;
  projectId: string;
  content: string;
  tone: string;
  language: string;
  wordCount: number;
  estimatedDuration: number;
  scenes: Scene[];
  version: number;
  createdAt: string;
}

export interface Scene {
  id: string;
  projectId: string;
  scriptId: string;
  sceneNumber: number;
  title: string;
  description: string;
  narration: string;
  visualDescription: string;
  duration: number;
  startTime: number;
  endTime: number;
  shotType: ShotType;
  transitionIn: TransitionType;
  transitionOut: TransitionType;
  imageUrl?: string;
  status: "pending" | "generating" | "completed" | "failed";
}

export type ShotType =
  | "wide"
  | "medium"
  | "close_up"
  | "extreme_close_up"
  | "establishing"
  | "over_shoulder"
  | "pov"
  | "aerial"
  | "insert";

export type TransitionType =
  | "cut"
  | "fade"
  | "dissolve"
  | "slide"
  | "wipe"
  | "zoom"
  | "spin"
  | "flip"
  | "morph"
  | "push";

export interface Character {
  id: string;
  projectId: string;
  name: string;
  description: string;
  appearancePrompt: string;
  clothingPrompt: string;
  facialFeatures: string;
  referenceImages: string[];
  voiceId?: string;
  embeddingVector?: number[];
}

export interface Asset {
  id: string;
  projectId: string;
  name: string;
  type: AssetType;
  source: AssetSource;
  url: string;
  thumbnailUrl?: string;
  duration?: number;
  metadata: AssetMetadata;
  tags: string[];
  createdAt: string;
}

export type AssetType =
  | "image"
  | "video"
  | "audio"
  | "music"
  | "sfx"
  | "voice"
  | "font"
  | "effect";

export type AssetSource = "generated" | "uploaded" | "stock";

export interface AssetMetadata {
  width?: number;
  height?: number;
  format?: string;
  size?: number;
  bitrate?: number;
  sampleRate?: number;
  channels?: number;
  fps?: number;
  duration?: number;
  dominantColor?: string;
  aiPrompt?: string;
  aiModel?: string;
  aiSeed?: number;
}

export interface Timeline {
  id: string;
  projectId: string;
  duration: number;
  tracks: Track[];
  settings: TimelineSettings;
  version: number;
  updatedAt: string;
}

export interface Track {
  id: string;
  type: TrackType;
  name: string;
  index: number;
  clips: TimelineClip[];
  isMuted: boolean;
  isSolo: boolean;
  isLocked: boolean;
  volume: number;
}

export type TrackType =
  | "voice"
  | "music"
  | "sfx"
  | "video_main"
  | "video_broll"
  | "overlay"
  | "text"
  | "shape"
  | "vfx";

export interface TimelineClip {
  id: string;
  trackId: string;
  assetId?: string;
  sceneId?: string;
  startTime: number;
  endTime: number;
  duration: number;
  trimStart: number;
  trimEnd: number;
  position: Position;
  scale: Scale;
  rotation: number;
  opacity: number;
  speed: number;
  effects: Effect[];
  keyframes: Keyframe[];
  blendMode: BlendMode;
}

export interface Position {
  x: number;
  y: number;
}

export interface Scale {
  x: number;
  y: number;
}

export type BlendMode =
  | "normal"
  | "multiply"
  | "screen"
  | "overlay"
  | "soft_light"
  | "hard_light"
  | "color_dodge"
  | "color_burn"
  | "darken"
  | "lighten"
  | "difference"
  | "exclusion"
  | "hue"
  | "saturation"
  | "color"
  | "luminosity";

export interface Effect {
  id: string;
  type: EffectType;
  name: string;
  params: Record<string, number | string | boolean>;
  startTime: number;
  endTime: number;
}

export type EffectType =
  | "brightness"
  | "contrast"
  | "saturation"
  | "hue"
  | "blur"
  | "sharpen"
  | "color_grade"
  | "vignette"
  | "grain"
  | "chromatic_aberration"
  | "glitch"
  | "pixelate"
  | "edge"
  | "emboss"
  | "sepia"
  | "grayscale"
  | "invert"
  | "threshold";

export interface Keyframe {
  id: string;
  time: number;
  property: string;
  value: number | Position | Scale;
  easing: EasingFunction;
}

export type EasingFunction =
  | "linear"
  | "ease_in"
  | "ease_out"
  | "ease_in_out"
  | "bounce"
  | "elastic"
  | "back_in"
  | "back_out"
  | "circ_in"
  | "circ_out"
  | "expo_in"
  | "expo_out";

export interface TimelineSettings {
  aspectRatio: string;
  resolution: string;
  frameRate: number;
  snapToGrid: boolean;
  gridSize: number;
  showSafeZones: boolean;
  showWaveforms: boolean;
  autoSave: boolean;
  autoSaveInterval: number;
}

export interface ExportSettings {
  format: "mp4" | "mov" | "avi" | "webm";
  codec: "h264" | "hevc" | "prores" | "vp9";
  resolution: string;
  frameRate: number;
  bitrate: string;
  quality: "draft" | "standard" | "high" | "maximum";
  audioCodec: "aac" | "opus" | "pcm";
  audioBitrate: string;
}

export interface Export {
  id: string;
  projectId: string;
  status: "queued" | "processing" | "completed" | "failed" | "cancelled";
  format: string;
  resolution: string;
  quality: string;
  settings: ExportSettings;
  progress: number;
  fileUrl?: string;
  fileSize?: number;
  errorMessage?: string;
  startedAt?: string;
  completedAt?: string;
  createdAt: string;
}

export interface ApiResponse<T> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
  meta?: {
    page?: number;
    perPage?: number;
    total?: number;
    totalPages?: number;
  };
}

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  perPage: number;
  totalPages: number;
}
