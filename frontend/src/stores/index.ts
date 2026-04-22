// Zustand stores for VideoForge

import { create } from "zustand";
import { Project, Timeline, Asset, User } from "@/types";

// ============================================================================
// Project Store
// ============================================================================

interface ProjectState {
  currentProject: Project | null;
  projects: Project[];
  isLoading: boolean;
  error: string | null;
  
  setCurrentProject: (project: Project | null) => void;
  setProjects: (projects: Project[]) => void;
  addProject: (project: Project) => void;
  updateProject: (id: string, updates: Partial<Project>) => void;
  removeProject: (id: string) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
}

export const useProjectStore = create<ProjectState>((set) => ({
  currentProject: null,
  projects: [],
  isLoading: false,
  error: null,
  
  setCurrentProject: (project) => set({ currentProject: project }),
  setProjects: (projects) => set({ projects }),
  addProject: (project) => set((state) => ({
    projects: [project, ...state.projects],
  })),
  updateProject: (id, updates) => set((state) => ({
    projects: state.projects.map((p) =>
      p.id === id ? { ...p, ...updates } : p
    ),
    currentProject: state.currentProject?.id === id
      ? { ...state.currentProject, ...updates }
      : state.currentProject,
  })),
  removeProject: (id) => set((state) => ({
    projects: state.projects.filter((p) => p.id !== id),
    currentProject: state.currentProject?.id === id ? null : state.currentProject,
  })),
  setLoading: (loading) => set({ isLoading: loading }),
  setError: (error) => set({ error }),
}));

// ============================================================================
// Editor Store
// ============================================================================

interface EditorState {
  currentTime: number;
  duration: number;
  zoom: number;
  selectedClipIds: string[];
  selectedTrackIds: string[];
  playbackState: "playing" | "paused" | "buffering";
  isDragging: boolean;
  dragData: unknown;
  tool: "select" | "trim" | "razor" | "zoom" | "hand";
  snapEnabled: boolean;
  gridSize: number;
  showWaveforms: boolean;
  showSafeZones: boolean;
  previewScale: number;
  isFullscreen: boolean;
  
  // Actions
  setCurrentTime: (time: number) => void;
  setDuration: (duration: number) => void;
  play: () => void;
  pause: () => void;
  seek: (time: number) => void;
  setZoom: (zoom: number) => void;
  zoomIn: () => void;
  zoomOut: () => void;
  selectClip: (id: string, multi?: boolean) => void;
  deselectAll: () => void;
  setTool: (tool: EditorState["tool"]) => void;
  toggleSnap: () => void;
  setPlaybackState: (state: EditorState["playbackState"]) => void;
  toggleFullscreen: () => void;
  setPreviewScale: (scale: number) => void;
}

export const useEditorStore = create<EditorState>((set, get) => ({
  currentTime: 0,
  duration: 60,
  zoom: 1,
  selectedClipIds: [],
  selectedTrackIds: [],
  playbackState: "paused",
  isDragging: false,
  dragData: null,
  tool: "select",
  snapEnabled: true,
  gridSize: 1,
  showWaveforms: true,
  showSafeZones: false,
  previewScale: 0.5,
  isFullscreen: false,
  
  setCurrentTime: (time) => set({ currentTime: Math.max(0, Math.min(time, get().duration)) }),
  setDuration: (duration) => set({ duration }),
  play: () => set({ playbackState: "playing" }),
  pause: () => set({ playbackState: "paused" }),
  seek: (time) => set({ currentTime: Math.max(0, Math.min(time, get().duration)) }),
  setZoom: (zoom) => set({ zoom: Math.max(0.1, Math.min(zoom, 10)) }),
  zoomIn: () => set((state) => ({ zoom: Math.min(state.zoom * 1.2, 10) })),
  zoomOut: () => set((state) => ({ zoom: Math.max(state.zoom / 1.2, 0.1) })),
  selectClip: (id, multi = false) => set((state) => ({
    selectedClipIds: multi
      ? state.selectedClipIds.includes(id)
        ? state.selectedClipIds.filter((i) => i !== id)
        : [...state.selectedClipIds, id]
      : [id],
  })),
  deselectAll: () => set({ selectedClipIds: [], selectedTrackIds: [] }),
  setTool: (tool) => set({ tool }),
  toggleSnap: () => set((state) => ({ snapEnabled: !state.snapEnabled })),
  setPlaybackState: (playbackState) => set({ playbackState }),
  toggleFullscreen: () => set((state) => ({ isFullscreen: !state.isFullscreen })),
  setPreviewScale: (scale) => set({ previewScale: scale }),
}));

// ============================================================================
// Asset Store
// ============================================================================

interface AssetState {
  assets: Asset[];
  selectedAssetIds: string[];
  isLoading: boolean;
  uploadProgress: Record<string, number>;
  
  setAssets: (assets: Asset[]) => void;
  addAsset: (asset: Asset) => void;
  updateAsset: (id: string, updates: Partial<Asset>) => void;
  removeAsset: (id: string) => void;
  selectAsset: (id: string, multi?: boolean) => void;
  setUploadProgress: (id: string, progress: number) => void;
  setLoading: (loading: boolean) => void;
}

export const useAssetStore = create<AssetState>((set) => ({
  assets: [],
  selectedAssetIds: [],
  isLoading: false,
  uploadProgress: {},
  
  setAssets: (assets) => set({ assets }),
  addAsset: (asset) => set((state) => ({
    assets: [asset, ...state.assets],
  })),
  updateAsset: (id, updates) => set((state) => ({
    assets: state.assets.map((a) =>
      a.id === id ? { ...a, ...updates } : a
    ),
  })),
  removeAsset: (id) => set((state) => ({
    assets: state.assets.filter((a) => a.id !== id),
  })),
  selectAsset: (id, multi = false) => set((state) => ({
    selectedAssetIds: multi
      ? state.selectedAssetIds.includes(id)
        ? state.selectedAssetIds.filter((i) => i !== id)
        : [...state.selectedAssetIds, id]
      : [id],
  })),
  setUploadProgress: (id, progress) => set((state) => ({
    uploadProgress: { ...state.uploadProgress, [id]: progress },
  })),
  setLoading: (loading) => set({ isLoading: loading }),
}));

// ============================================================================
// Auth Store
// ============================================================================

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  
  setUser: (user: User | null) => void;
  login: (user: User) => void;
  logout: () => void;
  setLoading: (loading: boolean) => void;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  isAuthenticated: false,
  isLoading: true,
  
  setUser: (user) => set({ user, isAuthenticated: !!user }),
  login: (user) => set({ user, isAuthenticated: true, isLoading: false }),
  logout: () => set({ user: null, isAuthenticated: false, isLoading: false }),
  setLoading: (loading) => set({ isLoading: loading }),
}));

// ============================================================================
// UI Store
// ============================================================================

interface UIState {
  sidebarOpen: boolean;
  rightPanelOpen: boolean;
  activePanel: string;
  theme: "dark" | "light";
  notifications: Notification[];
  
  toggleSidebar: () => void;
  toggleRightPanel: () => void;
  setActivePanel: (panel: string) => void;
  addNotification: (notification: Omit<Notification, "id" | "timestamp">) => void;
  removeNotification: (id: string) => void;
  clearNotifications: () => void;
}

interface Notification {
  id: string;
  type: "success" | "error" | "warning" | "info";
  title: string;
  message: string;
  timestamp: number;
}

export const useUIStore = create<UIState>((set) => ({
  sidebarOpen: true,
  rightPanelOpen: true,
  activePanel: "properties",
  theme: "dark",
  notifications: [],
  
  toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),
  toggleRightPanel: () => set((state) => ({ rightPanelOpen: !state.rightPanelOpen })),
  setActivePanel: (panel) => set({ activePanel: panel }),
  addNotification: (notification) => set((state) => ({
    notifications: [
      {
        ...notification,
        id: Math.random().toString(36).substr(2, 9),
        timestamp: Date.now(),
      },
      ...state.notifications,
    ].slice(0, 10),
  })),
  removeNotification: (id) => set((state) => ({
    notifications: state.notifications.filter((n) => n.id !== id),
  })),
  clearNotifications: () => set({ notifications: [] }),
}));
